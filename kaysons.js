/* Kaysons — interface behaviour shared by every page.
   Each part is isolated: a failure in one never stops the others, and every page reads without this file. */
(() => {
  "use strict";
  window.KAYSONS_READY = true;
  const doc = document;
  const root = doc.documentElement;
  const $ = (s, r = doc) => r.querySelector(s);
  const $$ = (s, r = doc) => Array.from(r.querySelectorAll(s));
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const mq = (q) => window.matchMedia(q).matches;
  const reduce = mq("(prefers-reduced-motion: reduce)");
  const fine = mq("(hover: hover) and (pointer: fine)");
  const config = window.KAYSONS_SITE_CONFIG || {};
  const safe = (name, fn) => { try { fn(); } catch (error) { if (window.console) console.warn("Kaysons: " + name + " skipped", error); } };
  const store = (area) => ({
    get(k) { try { return window[area].getItem(k); } catch (_) { return null; } },
    set(k, v) { try { window[area].setItem(k, v); } catch (_) {} },
    del(k) { try { window[area].removeItem(k); } catch (_) {} },
  });
  const local = store("localStorage");
  const session = store("sessionStorage");
  const sheetOpen = () => !!$(".sheet:target");
  const menuOpen = () => root.classList.contains("menu-open");
  /* The stylesheet is sized in rem and grows on large screens, so pixel values are measured, never assumed. */
  const unit = () => (parseFloat(getComputedStyle(root).fontSize) || 16) / 16;
  let headerPx = 0;
  const headerProbe = doc.createElement("i");
  headerProbe.style.cssText = "position:fixed;left:0;top:0;width:0;height:var(--header);visibility:hidden;pointer-events:none";
  const headerHeight = () => {
    if (!headerPx) {
      if (!headerProbe.isConnected && doc.body) doc.body.append(headerProbe);
      headerPx = headerProbe.offsetHeight || 84 * unit();
    }
    return headerPx;
  };

  /* ---- One frame loop for everything that follows the scroll or the pointer ---- */
  const state = { y: window.scrollY, vy: 0, vh: window.innerHeight, vw: root.clientWidth, t: 0, dt: 0.016, u: unit(), ms: 16.7, slow: false };
  const subs = [];
  let dirty = true;
  let lastY = state.y;
  let lastT = performance.now();
  const frame = (now) => {
    const elapsed = now - lastT;
    state.dt = Math.min(0.05, Math.max(0.001, elapsed / 1000));
    lastT = now;
    /* real frame time, smoothed; long gaps (a hidden tab) are not counted */
    if (elapsed < 250) state.ms = lerp(state.ms, elapsed, 0.06);
    state.slow = state.slow ? state.ms > 22 : state.ms > 31;
    state.t = now / 1000;
    state.y = window.scrollY;
    const changed = dirty || state.y !== lastY;
    state.vy = lerp(state.vy, (state.y - lastY) / state.dt, 0.18);
    if (Math.abs(state.vy) < 0.5) state.vy = 0;
    lastY = state.y;
    dirty = false;
    for (const s of subs) { if (s.always || changed) { try { s.fn(state); } catch (_) {} } }
    requestAnimationFrame(frame);
  };
  const onFrame = (fn, always = false) => { subs.push({ fn, always }); dirty = true; };
  window.addEventListener("resize", () => { state.vh = window.innerHeight; state.vw = root.clientWidth; state.u = unit(); headerPx = 0; dirty = true; });
  requestAnimationFrame(frame);

  /* ---- First screen: wait for the opening curtain on the first page of a visit ---- */
  const introActive = !root.classList.contains("seen") && !reduce;
  const readyDelay = introActive ? 1000 : 60;
  safe("entrance", () => {
    $$(".ln").forEach((line, i) => line.style.setProperty("--i", i));
    setTimeout(() => root.classList.add("is-ready"), readyDelay);
  });

  /* ---- Reveal on scroll ---- */
  safe("reveal", () => {
    $$("[data-stagger]").forEach((group) =>
      Array.from(group.children).forEach((child, i) => {
        if (!child.hasAttribute("data-reveal")) child.setAttribute("data-reveal", "");
        child.style.setProperty("--i", i % 6);
      }));
    const reveals = $$("[data-reveal]");
    if (reduce || !("IntersectionObserver" in window)) { reveals.forEach((el) => el.classList.add("is-in")); return; }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-in");
        io.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -7% 0px", threshold: 0.06 });
    setTimeout(() => reveals.forEach((el) => io.observe(el)), introActive ? readyDelay - 150 : 0);
  });

  /* ---- Scroll-linked details: progress line, parallax, drawn rule ---- */
  safe("scroll details", () => {
    const progress = $(".progress");
    const parallax = reduce ? [] : $$("[data-parallax]");
    const draws = $$("[data-draw]");
    onFrame(({ y, vh }) => {
      const max = Math.max(1, root.scrollHeight - vh);
      if (progress) progress.style.transform = `scaleX(${clamp(y / max, 0, 1)})`;
      parallax.forEach((el) => {
        const r = el.parentElement.getBoundingClientRect();
        if (r.bottom < -100 || r.top > vh + 100) return;
        const offset = (r.top + r.height / 2 - vh / 2) / vh;
        el.style.transform = `translate3d(0, ${(offset * -Number(el.dataset.parallax || 6)).toFixed(2)}%, 0)`;
      });
      draws.forEach((el) => {
        const r = el.getBoundingClientRect();
        el.style.setProperty("--p", reduce ? 1 : clamp((vh * 0.9 - r.top) / (vh * 0.55), 0, 1).toFixed(3));
      });
    });
  });

  /* ---- Smooth scrolling for notched mouse wheels.
          Touch, trackpads and free-spinning wheels already scroll smoothly and stay native;
          so does everything when this device is not holding a steady frame rate. ---- */
  let glideTo = (y) => window.scrollTo({ top: y, behavior: reduce ? "auto" : "smooth" });
  const smooth = fine && !reduce;
  safe("smooth scroll", () => {
    if (!smooth) return;
    let target = window.scrollY, current = window.scrollY, raf = 0, last = 0;
    const maxScroll = () => Math.max(0, root.scrollHeight - window.innerHeight);
    const stop = () => { if (raf) cancelAnimationFrame(raf); raf = 0; target = current = window.scrollY; };
    const step = (t) => {
      const dt = Math.min(0.05, (t - last) / 1000 || 0.016);
      last = t;
      current += (target - current) * (1 - Math.exp(-dt * 10));
      if (Math.abs(target - current) < 0.4) { current = target; raf = 0; }
      window.scrollTo(0, current);
      if (raf) raf = requestAnimationFrame(step);
    };
    const apply = () => root.classList.toggle("smooth-js", !state.slow);
    glideTo = (y) => {
      apply();
      if (state.slow) { stop(); window.scrollTo({ top: y, behavior: "smooth" }); return; }
      target = clamp(y, 0, maxScroll());
      if (!raf) { current = window.scrollY; last = performance.now(); raf = requestAnimationFrame(step); }
    };
    const scrollsItself = (node) => {
      for (let el = node; el && el !== doc.body && el.nodeType === 1; el = el.parentElement) {
        const o = getComputedStyle(el).overflowY;
        if ((o === "auto" || o === "scroll") && el.scrollHeight > el.clientHeight + 1) return true;
      }
      return false;
    };
    /* a notched wheel reports whole clicks (multiples of 120); trackpads report small arbitrary amounts */
    const notched = (event) => event.deltaMode === 1 ||
      (typeof event.wheelDeltaY === "number" && event.wheelDeltaY !== 0 && Math.abs(event.wheelDeltaY) % 120 === 0);
    let lastWheel = 0, gestureNotched = false;
    apply();
    window.addEventListener("wheel", (event) => {
      if (event.ctrlKey || event.metaKey || sheetOpen() || menuOpen()) return;
      if (Math.abs(event.deltaX) > Math.abs(event.deltaY)) return;
      if (event.timeStamp - lastWheel > 220) gestureNotched = notched(event);
      lastWheel = event.timeStamp;
      apply();
      if (!gestureNotched || state.slow) { if (raf) stop(); return; }
      if (scrollsItself(event.target)) return;
      event.preventDefault();
      const lines = event.deltaMode === 1 ? 36 : event.deltaMode === 2 ? window.innerHeight : 1;
      /* on a tall window one click covers a little more ground, so chapters take the same number of clicks */
      const gain = clamp(window.innerHeight / 820, 1, 1.7);
      glideTo((raf ? target : window.scrollY) + event.deltaY * lines * gain);
    }, { passive: false });
    window.addEventListener("scroll", () => { if (!raf) { target = current = window.scrollY; } }, { passive: true });
    /* dragging the scrollbar or using the keyboard takes over at once */
    window.addEventListener("pointerdown", (event) => { if (raf && event.clientX >= root.clientWidth) stop(); }, { passive: true });
    window.addEventListener("keydown", (event) => {
      if (raf && ["ArrowUp", "ArrowDown", "PageUp", "PageDown", "Home", "End", " "].includes(event.key)) stop();
    });
    doc.addEventListener("click", (event) => {
      const link = event.target.closest('a[href^="#"]');
      if (!link) return;
      const el = doc.getElementById(link.getAttribute("href").slice(1));
      if (!el || el.classList.contains("sheet")) return;
      event.preventDefault();
      glideTo(el.getBoundingClientRect().top + window.scrollY - headerHeight());
    });
  });

  window.KAYSONS = { $, $$, clamp, lerp, reduce, fine, state, onFrame, safe, readyDelay, unit, headerHeight, glideTo: (y) => glideTo(y) };

  /* ---- Phone menu ---- */
  const menuBtn = $(".menu-btn");
  const menu = $(".menu");
  const setMenu = (open) => {
    if (!menuBtn || !menu) return;
    root.classList.toggle("menu-open", open);
    menuBtn.setAttribute("aria-expanded", String(open));
    menuBtn.textContent = open ? "Close" : "Menu";
    if (open) menu.removeAttribute("inert"); else menu.setAttribute("inert", "");
  };
  safe("menu", () => {
    if (!menuBtn || !menu) return;
    $$("ul a", menu).forEach((a, i) => a.style.setProperty("--i", i));
    menu.setAttribute("inert", "");
    menuBtn.addEventListener("click", () => setMenu(!menuOpen()));
    const wide = window.matchMedia("(min-width: 900px)");
    const onWide = () => setMenu(false);
    if (wide.addEventListener) wide.addEventListener("change", onWide); else if (wide.addListener) wide.addListener(onWide);
  });

  /* ---- Pointer companion, magnetic buttons, ember under the placeholders (mouse only) ---- */
  safe("pointer", () => {
    if (!fine || reduce) return;
    const cursor = $(".cursor");
    const label = cursor && $("b", cursor);
    let x = -100, y = -100, cx = -100, cy = -100, magnet = null, seenY = window.scrollY;
    const describe = (el) => {
      if (!cursor || !el) return;
      const tagged = el.closest("[data-cursor]");
      const text = tagged ? tagged.getAttribute("data-cursor") : "";
      if (text) label.textContent = text;
      cursor.classList.toggle("has-label", !!text);
      cursor.classList.toggle("is-link", !text && !!el.closest("a, button, summary, label, select"));
    };
    doc.addEventListener("pointermove", (event) => {
      if (event.pointerType && event.pointerType !== "mouse") return;
      x = event.clientX; y = event.clientY;
      const el = event.target instanceof Element ? event.target : null;
      if (cursor && el) { cursor.classList.add("is-on"); describe(el); }
      /* magnetic */
      const m = el && el.closest(".btn, .nav-cta, .menu-btn");
      if (magnet && magnet !== m) { magnet.style.transform = ""; magnet = null; }
      if (m) {
        const r = m.getBoundingClientRect();
        m.style.transform = `translate3d(${((x - (r.left + r.width / 2)) * 0.22).toFixed(1)}px, ${((y - (r.top + r.height / 2)) * 0.32).toFixed(1)}px, 0)`;
        magnet = m;
      }
      /* ember */
      const link = el && el.closest("a");
      const ph = (el && el.closest(".ph")) || (link && link.querySelector(":scope > .ph"));
      if (ph) {
        const r = ph.getBoundingClientRect();
        ph.style.setProperty("--mx", (x - r.left).toFixed(0) + "px");
        ph.style.setProperty("--my", (y - r.top).toFixed(0) + "px");
      }
    }, { passive: true });
    doc.addEventListener("pointerleave", () => cursor && cursor.classList.remove("is-on"));
    doc.addEventListener("mouseleave", () => cursor && cursor.classList.remove("is-on"));
    if (cursor) onFrame((st) => {
      /* the page moved under a still pointer: look again at what is beneath it */
      if (st.y !== seenY && x >= 0) { seenY = st.y; describe(doc.elementFromPoint(x, y)); }
      if (Math.abs(cx - x) < 0.05 && Math.abs(cy - y) < 0.05) return;
      cx = lerp(cx, x, 0.24); cy = lerp(cy, y, 0.24);
      cursor.style.transform = `translate3d(${cx.toFixed(1)}px, ${cy.toFixed(1)}px, 0)`;
    }, true);
  });

  /* ---- Industries line: drifts on its own, and with the scroll ---- */
  safe("marquee", () => {
    if (reduce) return;
    const rows = $$("[data-marquee]").map((el) => ({ el, track: $(".mq-track", el), x: 0, speed: 60 }));
    if (!rows.length) return;
    root.classList.add("mq-js");
    onFrame(({ vy, dt, vh, u }) => {
      rows.forEach((row) => {
        const r = row.el.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        const half = row.track.scrollWidth / 2;
        row.speed = lerp(row.speed, 60 * u + clamp(vy, -2600, 2600) * 0.5, 0.08);
        row.x -= row.speed * dt;
        if (row.x <= -half) row.x += half;
        if (row.x > 0) row.x -= half;
        row.track.style.transform = `translate3d(${row.x.toFixed(1)}px, 0, 0) skewX(${clamp(-vy / 320, -7, 7).toFixed(2)}deg)`;
      });
    }, true);
  });

  /* ---- Local time at the works ---- */
  safe("clock", () => {
    const clocks = $$("[data-clock]");
    if (!clocks.length) return;
    const fmt = new Intl.DateTimeFormat("en-GB", { hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "Asia/Kolkata" });
    const tick = () => { const now = fmt.format(new Date()); clocks.forEach((el) => { el.textContent = now; }); };
    tick();
    setInterval(tick, 15000);
  });

  /* ---- Map: loads from Google only when it comes into view ---- */
  safe("map", () => {
    $$("[data-map]").forEach((box) => {
      const load = () => {
        if (box.dataset.loaded) return;
        box.dataset.loaded = "1";
        const frameEl = doc.createElement("iframe");
        frameEl.title = "Map showing the Kaysons works at Vitthal Udyognagar";
        frameEl.loading = "lazy";
        frameEl.referrerPolicy = "no-referrer-when-downgrade";
        frameEl.src = box.dataset.map;
        box.append(frameEl);
      };
      if (!("IntersectionObserver" in window)) return load();
      const io = new IntersectionObserver((entries) => { if (entries.some((e) => e.isIntersecting)) { load(); io.disconnect(); } }, { rootMargin: "300px" });
      io.observe(box);
    });
  });

  /* ---- Product filter ---- */
  safe("filter", () => {
    const filter = $(".filter");
    if (!filter) return;
    const buttons = $$("button[data-filter]", filter);
    const items = $$(".grid > li");
    const count = $(".filter-count", filter);
    const top = () => filter.getBoundingClientRect().top + window.scrollY - headerHeight();
    const apply = (group, animate = true) => {
      const run = () => {
        let shown = 0;
        items.forEach((li) => {
          const show = group === "all" || li.dataset.group === group;
          li.hidden = !show;
          if (show) { shown += 1; li.classList.add("is-in"); }
        });
        buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.filter === group)));
        if (count) count.textContent = shown + (shown === 1 ? " range" : " ranges");
      };
      if (animate && !reduce && doc.startViewTransition) doc.startViewTransition(run); else run();
    };
    buttons.forEach((b) => b.addEventListener("click", () => {
      apply(b.dataset.filter);
      b.scrollIntoView({ block: "nearest", inline: "center", behavior: reduce ? "auto" : "smooth" });
      if (window.scrollY > top()) glideTo(top());
    }));
    const fromHash = () => {
      const m = location.hash.match(/^#group-(.+)$/);
      if (!m || !buttons.some((b) => b.dataset.filter === m[1])) return;
      apply(m[1], false);
      window.scrollTo(0, top());
    };
    fromHash();
    window.addEventListener("hashchange", fromHash);
  });

  /* ---- Range sheets: opened by the URL fragment; this adds keyboard and focus handling ---- */
  safe("sheets", () => {
    let opener = null;
    doc.addEventListener("click", (event) => {
      const tile = event.target.closest && event.target.closest("a.tile");
      if (tile) opener = tile;
    });
    doc.addEventListener("keydown", (event) => {
      if (event.key !== "Escape") return;
      if (menuOpen()) { setMenu(false); menuBtn.focus(); }
      if (sheetOpen()) location.hash = "_";
    });
    window.addEventListener("hashchange", () => {
      const sheet = $(".sheet:target");
      if (sheet) {
        $(".sheet-panel", sheet).scrollTop = 0;
        const close = $(".sheet-close", sheet);
        if (close) close.focus({ preventScroll: true });
      } else if (opener) {
        opener.focus({ preventScroll: true });
        opener = null;
      }
    });
  });

  /* ---- Carry the chosen range into the enquiry form ---- */
  safe("enquire", () => {
    $$("[data-enquire]").forEach((link) =>
      link.addEventListener("click", () => session.set("kaysons-enquiry", link.dataset.enquire)));
  });

  /* ---- Enquiry form ---- */
  const emailConfig = config.emailjs || {};
  const emailConfigured = ["publicKey", "serviceId", "templateId"].every(
    (key) => typeof emailConfig[key] === "string" && emailConfig[key].trim().length > 3);
  const loadScript = (src, id) => new Promise((resolve, reject) => {
    let el = doc.getElementById(id);
    if (el && el.dataset.loaded === "true") return resolve();
    if (el) el.remove();
    el = doc.createElement("script");
    el.id = id; el.src = src; el.async = true;
    el.onload = () => { el.dataset.loaded = "true"; resolve(); };
    el.onerror = () => { el.remove(); reject(new Error("Script unavailable")); };
    doc.head.append(el);
  });
  const timed = (promise, ms) => new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("Not confirmed")), ms);
    promise.then((v) => { clearTimeout(timer); resolve(v); }, (e) => { clearTimeout(timer); reject(e); });
  });
  let track = () => {};

  safe("form", () => {
    const form = $("#enquiry-form");
    if (!form) return;
    const submit = $(".form-submit", form);
    const submitLabel = $("span", submit);
    const status = $(".form-status", form);
    const product = $("#product");
    const prepared = $(".prepared");
    const requested = session.get("kaysons-enquiry");
    if (requested) {
      const norm = (t) => t.replace(/ /g, " ").trim();
      const option = Array.from(product.options).find((o) => norm(o.textContent) === norm(requested));
      if (option) product.value = option.value;
      session.del("kaysons-enquiry");
    }
    if (emailConfigured) {
      submitLabel.textContent = "Send enquiry";
      $(".form-intro", form).textContent = "The enquiry is emailed to the Kaysons sales office.";
    }
    const validate = (field) => {
      const error = $("#" + field.id + "-error");
      if (!error) return field.checkValidity();
      let message = "";
      if (field.type === "checkbox") { if (!field.checked) message = "Please confirm so that we can reply."; }
      else if (!field.value.trim()) message = "Required";
      else if (field.validity.typeMismatch) message = "Enter a valid email address";
      else if (!field.validity.valid) message = "Check this value";
      error.textContent = message;
      if (message) { field.setAttribute("aria-invalid", "true"); field.setAttribute("aria-describedby", error.id); }
      else { field.removeAttribute("aria-invalid"); field.removeAttribute("aria-describedby"); }
      return !message;
    };
    $$("[required]", form).forEach((field) => {
      field.addEventListener("blur", () => { if (field.value || field.getAttribute("aria-invalid")) validate(field); });
      ["input", "change"].forEach((type) => field.addEventListener(type, () => { if (field.getAttribute("aria-invalid")) validate(field); }));
    });
    const compose = () => {
      const data = new FormData(form);
      const value = (name) => String(data.get(name) || "").trim();
      const productName = product.value ? product.selectedOptions[0].textContent.trim() : "Not specified";
      const subject = "Website enquiry: " + (product.value ? productName : "product selection");
      const text = [
        "Name: " + value("from_name"),
        "Company: " + value("company"),
        "Email: " + value("reply_to"),
        "Phone: " + value("phone"),
        "Product: " + productName,
        "",
        "Requirement:",
        value("message"),
      ].join("\n");
      return { subject, text, productName, href: "mailto:sales@kaysonstechno.com?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(text) };
    };
    const showPrepared = (mail) => {
      $("#prepared-text").value = mail.subject + "\n\n" + mail.text;
      $("#prepared-mail").href = mail.href;
      $("#copy-enquiry").textContent = "Copy text";
      prepared.hidden = false;
    };
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const trap = $('[name="website"]', form);
      if (trap && trap.value) return;
      const invalid = $$("[required]", form).filter((field) => !validate(field));
      status.className = "form-status";
      if (invalid.length) {
        status.classList.add("is-error");
        status.textContent = "Complete the marked fields.";
        invalid[0].focus();
        return;
      }
      const mail = compose();
      if (!emailConfigured) {
        showPrepared(mail);
        status.textContent = "The enquiry is prepared. Open your email application to send it.";
        prepared.scrollIntoView({ block: "nearest" });
        return;
      }
      submit.disabled = true;
      submitLabel.textContent = "Sending";
      prepared.hidden = true;
      try {
        await timed(loadScript("https://cdn.jsdelivr.net/npm/@emailjs/browser@4/dist/email.min.js", "emailjs-sdk"), 10000);
        if (!window.emailjs || !window.emailjs.send) throw new Error("Email service unavailable");
        const params = Object.fromEntries(new FormData(form).entries());
        params.product = mail.productName;
        params.subject = mail.subject;
        params.to_email = "sales@kaysonstechno.com";
        await timed(window.emailjs.send(emailConfig.serviceId, emailConfig.templateId, params, { publicKey: emailConfig.publicKey }), 15000);
        status.textContent = "The enquiry has been sent to the Kaysons sales office.";
        form.reset();
        track("generate_lead", { form_name: "contact_enquiry" });
      } catch (_) {
        status.classList.add("is-error");
        status.textContent = "Delivery could not be confirmed. The details are kept below so that you can email them.";
        showPrepared(mail);
      } finally {
        submit.disabled = false;
        submitLabel.textContent = "Send enquiry";
      }
    });
    const copy = $("#copy-enquiry");
    if (copy) copy.addEventListener("click", async (event) => {
      const button = event.currentTarget;
      const text = $("#prepared-text");
      try {
        if (!navigator.clipboard || !navigator.clipboard.writeText) throw new Error("Clipboard unavailable");
        await navigator.clipboard.writeText(text.value);
        button.textContent = "Copied";
      } catch (_) {
        text.focus(); text.select();
        button.textContent = "Text selected";
      }
    });
  });

  /* ---- Analytics: only with a valid measurement ID and the visitor's consent ---- */
  safe("analytics", () => {
    const analyticsId = String((config.analytics && config.analytics.measurementId) || "").trim();
    if (!/^G-[A-Z0-9]+$/i.test(analyticsId)) return;
    const consentKey = "kaysons-analytics-consent";
    let consent = local.get(consentKey);
    let loaded = false;
    track = (name, values = {}) => { if (consent === "granted" && loaded && typeof window.gtag === "function") window.gtag("event", name, values); };
    const loadAnalytics = () => {
      if (consent !== "granted" || loaded) return;
      loaded = true;
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag("consent", "default", { analytics_storage: "granted", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
      window.gtag("js", new Date());
      window.gtag("config", analyticsId, { allow_google_signals: false, allow_ad_personalization_signals: false });
      loadScript("https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(analyticsId), "kaysons-ga4").catch(() => {});
    };
    const showConsent = () => {
      if ($(".consent")) return;
      const panel = doc.createElement("aside");
      panel.className = "consent";
      panel.setAttribute("aria-label", "Analytics preference");
      panel.innerHTML = "<strong>Website analytics</strong><p>May Kaysons record anonymous usage statistics to improve this website? Enquiry details are never included.</p><div><button type=\"button\" data-consent=\"granted\">Allow</button><button type=\"button\" data-consent=\"denied\">Decline</button></div>";
      doc.body.append(panel);
      $$("[data-consent]", panel).forEach((button) => button.addEventListener("click", () => {
        consent = button.dataset.consent;
        local.set(consentKey, consent);
        if (consent === "granted") loadAnalytics();
        else window["ga-disable-" + analyticsId] = true;
        panel.remove();
      }));
    };
    $$("[data-manage-consent]").forEach((button) => { button.hidden = false; button.addEventListener("click", showConsent); });
    if (consent === "granted") loadAnalytics();
    else if (consent !== "denied") showConsent();
  });
})();
