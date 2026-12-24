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
    state.slow = state.slow ? state.ms > 30 : state.ms > 40;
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
  const arriving = root.classList.contains("arriving") && !reduce;
  const readyDelay = introActive ? 1000 : arriving ? 280 : 60;
  safe("entrance", () => {
    $$(".ln").forEach((line, i) => line.style.setProperty("--i", i));
    setTimeout(() => root.classList.add("is-ready"), readyDelay);
  });

  /* ---- Reveal on scroll ---- */
  safe("reveal", () => {
    $$("[data-stagger]").forEach((group) =>
      Array.from(group.children).forEach((child, i) => {
        if (!child.hasAttribute("data-reveal") && !child.hasAttribute("data-lines")) child.setAttribute("data-reveal", "");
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
    setTimeout(() => reveals.forEach((el) => io.observe(el)), introActive || arriving ? readyDelay - 150 : 0);
  });

  /* ---- Headings rise line by line out of a mask. The heading is split only for the movement and is plain text again after it ---- */
  safe("headings", () => {
    const heads = $$("[data-lines]");
    const plain = (el) => { if (el._text != null) { el.textContent = el._text; el._text = null; } el.classList.add("is-split", "is-in"); };
    if (reduce || !("IntersectionObserver" in window)) { heads.forEach(plain); return; }
    const split = (el) => {
      const text = el.textContent.trim(), words = text.split(/\s+/);
      el.textContent = "";
      const spans = words.map((w, i) => { const s = doc.createElement("span"); s.textContent = w; if (i) el.append(" "); el.append(s); return s; });
      const lines = []; let top = null;
      spans.forEach((s, i) => { if (top === null || Math.abs(s.offsetTop - top) > 4) { lines.push([]); top = s.offsetTop; } lines[lines.length - 1].push(words[i]); });
      el.textContent = "";
      lines.forEach((l, i) => {
        const m = doc.createElement("span"), s = doc.createElement("span");
        m.className = "hl"; s.style.setProperty("--l", i); s.textContent = l.join(" ");
        if (i) el.append(" ");
        m.append(s); el.append(m);
      });
      el._text = text; el.classList.add("is-split");
    };
    const io = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (!en.isIntersecting) return;
      io.unobserve(en.target);
      const el = en.target;
      void el.offsetWidth;
      el.classList.add("is-in");
      setTimeout(() => plain(el), 1700);
    }), { rootMargin: "0px 0px -8% 0px", threshold: 0.1 });
    let done = false;
    const go = () => { if (done) return; done = true; heads.forEach((el) => { try { split(el); io.observe(el); } catch (_) { plain(el); } }); };
    setTimeout(() => {
      if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(go);
      setTimeout(go, 900);
    }, Math.max(0, readyDelay - 60));
    window.addEventListener("resize", () => { if (done) heads.forEach((el) => { if (el._text != null) { io.unobserve(el); plain(el); } }); });
  });

  /* ---- The header steps aside while reading down and returns as soon as the page moves up ---- */
  safe("header", () => {
    const hdr = $(".hdr");
    if (!hdr) return;
    let mark = window.scrollY, away = false;
    onFrame(({ y, vh }) => {
      if (y > mark) { if (!away && y > vh * 0.4 && y - mark > 60) away = true; if (away) mark = y; }
      else if (y < mark) { if (away && mark - y > 10) away = false; if (!away) mark = y; }
      if (y < vh * 0.4) away = false;
      const moved = y > 24; if (moved !== hdr._moved) { hdr._moved = moved; root.classList.toggle("scrolled", moved); }
      const hide = away && !menuOpen() && !hdr.contains(doc.activeElement);
      if (hide !== hdr._away) { hdr._away = hide; root.classList.toggle("hdr-away", hide); }
    });
  });

  /* ---- From page to page: the page dips softly into the night colour and the next one opens out of it. The header stays put ---- */
  safe("page change", () => {
    if (arriving) setTimeout(() => root.classList.remove("arriving"), 1100);
    window.addEventListener("pageshow", (ev) => { if (ev.persisted) root.classList.remove("leaving", "menu-open"); });
    if (reduce) return;
    const goes = (a) => {
      if (!a || a.target || a.hasAttribute("download") || a.protocol !== location.protocol || a.host !== location.host) return false;
      const file = (p) => p.replace(/\/$/, "/index.html");
      return /\.html$/.test(file(a.pathname)) && file(a.pathname) !== file(location.pathname);
    };
    const fetched = new Set();
    doc.addEventListener("pointerover", (ev) => {
      const a = ev.target.closest && ev.target.closest("a[href]");
      if (!/^http/.test(location.protocol) || !goes(a) || fetched.has(a.pathname)) return;
      fetched.add(a.pathname);
      const l = doc.createElement("link"); l.rel = "prefetch"; l.href = a.pathname; doc.head.append(l);
    }, { passive: true });
    doc.addEventListener("click", (ev) => {
      if (ev.defaultPrevented || ev.button || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      const a = ev.target.closest("a[href]");
      if (!goes(a) || root.classList.contains("leaving")) return;
      ev.preventDefault();
      session.set("k-nav", "1");
      root.classList.remove("arriving");
      root.classList.add("leaving");
      setTimeout(() => { location.href = a.href; }, 440);
      setTimeout(() => root.classList.remove("leaving"), 4000);          /* the next page never came: give this one back */
    });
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
      current += (target - current) * (1 - Math.exp(-dt * 7.5));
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
      const y = el.getBoundingClientRect().top + window.scrollY - (el.querySelector(".ch-pin") ? 0 : headerHeight());
      stop(); tween(clamp(y, 0, maxScroll()));
      if (window.history && history.replaceState) history.replaceState(null, "", "#" + el.id);
    });
    /* links within a page: one movement that starts and ends gently, however far it goes; any input takes over */
    let tw = 0;
    const tween = (to) => {
      const from = window.scrollY, t0 = performance.now(), ms = clamp(500 + Math.abs(to - from) * 0.28, 600, 1500);
      root.classList.add("smooth-js"); cancelAnimationFrame(tw);
      const run = (now) => {
        const k = clamp((now - t0) / ms, 0, 1), e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
        window.scrollTo(0, from + (to - from) * e);
        tw = k < 1 ? requestAnimationFrame(run) : 0;
      };
      tw = requestAnimationFrame(run);
    };
    ["wheel", "pointerdown", "keydown", "touchstart"].forEach((t) => window.addEventListener(t, () => { cancelAnimationFrame(tw); tw = 0; }, { passive: true }));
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
      if (!cursor._click) { cursor._click = true; doc.addEventListener("click", () => cursor.classList.remove("has-label")); }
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
      /* cards that light up under the pointer */
      const spot = el && el.closest("[data-spot]");
      if (spot) {
        const r = spot.getBoundingClientRect();
        spot.style.setProperty("--mx", (x - r.left).toFixed(0) + "px");
        spot.style.setProperty("--my", (y - r.top).toFixed(0) + "px");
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

  /* ---- Product groups: image accordion. One panel is open; hover, click or the arrow keys change it ---- */
  safe("accordion", () => {
    const acc = $("[data-accordion]");
    if (!acc) return;
    const items = $$(".acc-item", acc);
    const heads = items.map((item) => $(".acc-head", item));
    const open = (item) => {
      items.forEach((it, i) => {
        const on = it === item;
        it.classList.toggle("is-open", on);
        heads[i].setAttribute("aria-expanded", String(on));
      });
    };
    items.forEach((item, i) => {
      let timer = 0;
      item.addEventListener("click", (event) => {
        if (event.target.closest("a") || item.classList.contains("is-open")) return;
        open(item);
        /* on a phone the panels stack, so keep the opened one in view once it has settled */
        if (!fine) setTimeout(() => {
          const r = item.getBoundingClientRect();
          if (r.top < headerHeight()) glideTo(r.top + window.scrollY - headerHeight() - 8);
        }, 640);
      });
      if (fine) {
        item.addEventListener("pointerenter", () => { timer = setTimeout(() => open(item), 110); });
        item.addEventListener("pointerleave", () => clearTimeout(timer));
      }
      heads[i].addEventListener("keydown", (event) => {
        const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[event.key];
        if (!step) return;
        event.preventDefault();
        const n = (i + step + items.length) % items.length;
        open(items[n]);
        heads[n].focus();
      });
    });
    const fromHash = () => {
      const m = location.hash.match(/^#group-(.+)$/);
      const item = m && items.find((it) => it.dataset.group === m[1]);
      if (!item) return;
      open(item);
      window.scrollTo(0, Math.max(0, acc.getBoundingClientRect().top + window.scrollY - headerHeight() - 16));
    };
    fromHash();
    window.addEventListener("hashchange", fromHash);
  });

  /* ---- Range sheets: opened by the URL fragment; this adds keyboard and focus handling ---- */
  safe("sheets", () => {
    let opener = null;
    doc.addEventListener("click", (event) => {
      const tile = event.target.closest && event.target.closest(".acc-ranges a");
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

  /* ---- Enquiry form: three steps; sent through EmailJS, with a reCAPTCHA check, when site-config.js is filled in ---- */
  const emailConfig = config.emailjs || {};
  const emailConfigured = ["publicKey", "serviceId", "templateId"].every(
    (key) => typeof emailConfig[key] === "string" && emailConfig[key].trim().length > 3);
  const captchaKey = String((config.recaptcha && config.recaptcha.siteKey) || "").trim();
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
    const steps = $$(".step", form);
    const marks = $$(".form-steps li", form);
    const back = $("[data-back]", form);
    const next = $("[data-next]", form);
    const nav = $(".form-nav", form);
    const submit = $(".form-submit", form);
    const submitLabel = $("span", submit);
    const status = $(".form-status", form);
    const product = $("#product");
    const prepared = $(".prepared", form);
    const sent = $(".sent", form);
    const captchaBox = $("[data-captcha]", form);
    const captchaError = $("#captcha-error");
    const requested = session.get("kaysons-enquiry");
    if (requested) {
      const norm = (t) => t.replace(/\u00a0/g, " ").trim();
      const option = Array.from(product.options).find((o) => norm(o.textContent) === norm(requested));
      if (option) product.value = option.value;
      session.del("kaysons-enquiry");
    }

    /* an optional single-choice chip can be cleared by choosing it again */
    $$('.chip input[type="radio"]', form).forEach((input) => {
      input.addEventListener("click", () => {
        if (input.dataset.on === "1") { input.checked = false; input.dataset.on = ""; return; }
        $$('input[name="' + input.name + '"]', form).forEach((other) => { other.dataset.on = ""; });
        input.dataset.on = "1";
      });
    });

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
    const say = (text, error) => { status.className = "form-status" + (error ? " is-error" : ""); status.textContent = text; };
    const check = (scope) => {
      const invalid = $$("[required]", scope).filter((field) => !validate(field));
      if (!invalid.length) return true;
      say("Complete the marked fields.", true);
      invalid[0].focus();
      return false;
    };

    /* captcha: loaded only when the last step is reached */
    let captchaId = null;
    let captchaState = emailConfigured && captchaKey ? "idle" : "off";
    const loadCaptcha = () => {
      if (captchaState !== "idle") return;
      captchaState = "loading";
      captchaBox.hidden = false;
      window.kaysonsCaptchaReady = () => {
        try { captchaId = window.grecaptcha.render(captchaBox, { sitekey: captchaKey }); captchaState = "ready"; }
        catch (_) { captchaState = "failed"; captchaBox.hidden = true; }
      };
      loadScript("https://www.google.com/recaptcha/api.js?onload=kaysonsCaptchaReady&render=explicit", "kaysons-recaptcha")
        .catch(() => { captchaState = "failed"; captchaBox.hidden = true; });
    };

    /* steps */
    let current = 0;
    const show = (index, move) => {
      form.classList.toggle("is-back", index < current);
      current = index;
      steps.forEach((step, i) => step.classList.toggle("is-current", i === index));
      marks.forEach((mark, i) => { mark.classList.toggle("on", i === index); mark.classList.toggle("done", i < index); });
      back.hidden = index === 0;
      next.hidden = index === steps.length - 1;
      submit.hidden = index !== steps.length - 1;
      say("");
      if (index === steps.length - 1) loadCaptcha();
      if (!move) return;
      const top = form.getBoundingClientRect().top + window.scrollY - headerHeight() - 16;
      if (window.scrollY > top) glideTo(top);
      const first = $("input, select, textarea", steps[index]);
      if (fine && first) first.focus({ preventScroll: true });
    };
    form.classList.add("steps-on");
    show(0, false);
    next.addEventListener("click", () => { if (check(steps[current])) show(current + 1, true); });
    back.addEventListener("click", () => show(current - 1, true));
    form.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && event.target.matches("input") && current < steps.length - 1) { event.preventDefault(); next.click(); }
    });

    const compose = () => {
      const data = new FormData(form);
      const one = (name) => String(data.get(name) || "").trim();
      const many = (name) => data.getAll(name).map((v) => String(v).trim()).filter(Boolean).join(", ");
      const unit = (name, suffix) => (one(name) ? one(name) + " " + suffix : "");
      const productName = product.value ? product.selectedOptions[0].textContent.replace(/\u00a0/g, " ").trim() : "";
      const size = ["size_length", "size_width", "size_height"].map(one);
      const sections = [
        ["Contact", [["Company", one("company")], ["Contact person", one("from_name")], ["Email", one("reply_to")], ["Telephone", one("phone")],
          ["Country", one("country")], ["City", one("city")], ["Project or reference", one("project")]]],
        ["Area of application", [["Gas atmosphere", many("gas_zone")], ["Dust atmosphere", many("dust_zone")], ["Gas group", one("gas_group")],
          ["Temperature class", one("temperature_class")], ["Ingress protection", one("ingress_protection")], ["Installation", one("installation")],
          ["Ambient temperature", one("ambient")], ["Certification required", many("certification")]]],
        ["Requirement", [["Product", productName], ["Quantity", one("quantity")], ["Delivery required by", one("required_by")]]],
        ["Technical details", [["Rated voltage", [unit("rated_voltage", "V"), one("supply")].filter(Boolean).join(" ")], ["Rated current", unit("rated_current", "A")],
          ["Frequency", unit("frequency", "Hz")], ["Power", unit("power", "kW")],
          ["Enclosure size, L x W x H", size.some(Boolean) ? size.map((v) => v || "?").join(" x ") + " mm" : ""], ["Material", one("material")],
          ["Number of cable entries", one("entries")], ["Thread", one("thread")], ["Cable", one("cable")], ["Cable outer diameter", unit("cable_diameter", "mm")]]],
        ["Further information", [["Documents available", many("documents")], ["Similar equipment supplied before", one("supplied_before")]]],
      ];
      const lines = [];
      sections.forEach(([title, rows]) => {
        const filled = rows.filter(([, value]) => value);
        if (!filled.length) return;
        lines.push(title);
        filled.forEach(([label, value]) => lines.push("  " + label + ": " + value));
        lines.push("");
      });
      lines.push("Requirement", one("message"));
      const subject = "Website enquiry: " + one("company") + (productName ? ", " + productName : "");
      const text = lines.join("\n");
      const params = { company: one("company"), from_name: one("from_name"), reply_to: one("reply_to"), phone: one("phone"), country: one("country"),
        product: productName || "Not specified", message: one("message"), summary: text, subject, to_email: "sales@kaysonstechno.com" };
      return { subject, text, params, email: one("reply_to"), href: "mailto:sales@kaysonstechno.com?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(text) };
    };
    const showPrepared = (mail, note) => {
      $("#prepared-text").value = mail.subject + "\n\n" + mail.text;
      $("#prepared-mail").href = mail.href;
      $("#copy-enquiry").textContent = "Copy text";
      if (note) $("[data-prepared-note]", prepared).textContent = note;
      prepared.hidden = false;
      prepared.scrollIntoView({ block: "nearest" });
    };

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const trap = $('[name="website"]', form);
      if (trap && trap.value) return;
      /* the first step with a missing field is shown again */
      const bad = steps.findIndex((step) => $$("[required]", step).some((field) => !validate(field)));
      if (bad >= 0) { show(bad, true); check(steps[bad]); return; }
      const mail = compose();
      captchaError.textContent = "";
      if (!emailConfigured) {
        showPrepared(mail);
        say("The enquiry is ready. Open your email application to send it.");
        return;
      }
      if (captchaState === "ready") {
        const token = window.grecaptcha.getResponse(captchaId);
        if (!token) { captchaError.textContent = "Tick the box to confirm that you are not a robot."; say("One more step before sending.", true); return; }
        mail.params["g-recaptcha-response"] = token;
      } else if (captchaState !== "off") {
        showPrepared(mail, "The verification service could not be loaded, so the enquiry cannot be sent from this page. Send it from your email application instead.");
        say("The enquiry could not be sent from this page.", true);
        return;
      }
      submit.disabled = true;
      submitLabel.textContent = "Sending";
      prepared.hidden = true;
      try {
        const response = await timed(fetch("https://api.emailjs.com/api/v1.0/email/send", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ service_id: emailConfig.serviceId.trim(), template_id: emailConfig.templateId.trim(), user_id: emailConfig.publicKey.trim(), template_params: mail.params }),
        }), 20000);
        if (!response.ok) throw new Error("Not accepted");
        steps.forEach((step) => { step.hidden = true; });
        nav.hidden = true;
        $(".form-steps", form).hidden = true;
        $("[data-sent-email]", sent).textContent = mail.email;
        sent.hidden = false;
        say("");
        sent.focus({ preventScroll: true });
        sent.scrollIntoView({ block: "nearest" });
        track("generate_lead", { form_name: "contact_enquiry" });
      } catch (_) {
        if (captchaState === "ready") { try { window.grecaptcha.reset(captchaId); } catch (e) { /* the widget may be gone */ } }
        say("The enquiry could not be sent. Your details are kept below so that you can email them.", true);
        showPrepared(mail, "Sending from this page did not succeed. Send the enquiry from your email application, or copy the text into an email to sales@kaysonstechno.com.");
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
