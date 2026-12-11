/* Kaysons — home page. Needs kaysons.js and stage.js.
   One live model carries the page: the scroll position decides how it stands, the stage draws it.
   Without WebGL 2, or with reduced motion, the page reads as plain sections with still pictures. */
(() => {
  "use strict";
  const K = window.KAYSONS;
  if (!K) return;
  window.KAYSONS_HOME = true;
  const { $, $$, clamp, lerp, reduce, fine, onFrame, safe } = K;
  const root = document.documentElement;
  const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const mix4 = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
  const pin = !reduce;
  root.classList.toggle("pin-on", pin);
  /* 0 at the moment a pinned section sticks, 1 when it lets go */
  const progressOf = (el, vh) => {
    const r = el.getBoundingClientRect();
    const span = r.height - vh;
    return span > 1 ? clamp(-r.top / span, 0, 1) : 0;
  };

  /* ================= Statement: the sentence fills in as it is read ================= */
  safe("statement", () => {
    const section = $(".statement");
    const text = $("[data-scrub]");
    if (!section || !text) return;
    const words = text.textContent.trim().split(/\s+/);
    text.setAttribute("aria-label", words.join(" "));
    text.innerHTML = words.map((w) => `<span class="w" aria-hidden="true">${w}</span>`).join(" ");
    const spans = $$(".w", text);
    let shown = -1;
    onFrame(({ vh }) => {
      const r = section.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      const approach = clamp((vh - r.top) / vh, 0, 1) * 0.18;
      const lit = Math.round(clamp(approach + progressOf(section, vh) * 1.08, 0, 1) * spans.length);
      if (lit === shown) return;
      shown = lit;
      spans.forEach((w, i) => w.classList.toggle("on", i < lit));
    });
  });

  /* ================= The stage ================= */
  safe("stage", () => {
    const canvas = $("#stage");
    const S = window.KStage;
    if (!canvas || !S || reduce || !S.supported()) return;
    const stage = S.create(canvas, { ver: canvas.dataset.ver });
    if (!stage) return;
    root.classList.add("stage-on");
    window.KAYSONS_STAGE = stage;
    const wrap = $(".stage-wrap");
    const hero = $(".ch-hero"), xr = $(".ch-xray"), ap = $(".ch-apart"), rg = $(".ch-range"), statement = $(".statement");
    const items = $$(".range-list li"), objects = items.map((li) => li.dataset.object);
    const steps = $$(".apart-steps li"), note = $("[data-note]");
    const tagSets = { xray: $$('[data-tags="xray"] li'), apart: $$('[data-tags="apart"] li') };
    const hint = $("[data-hint]");
    if (hint) hint.textContent = fine ? hint.dataset.fine : hint.dataset.touch;
    const T = stage.target;
    const VIEW = { kjc: [24, -8], gland: [-24, 13], operators: [-34, -9], plug: [-46, -8], head: [-22, 15] };
    const R = {};          /* the rectangle the model must fit in, per chapter, as fractions of the window */
    let wide = true, vis = 1, shownStep = -2, shownItem = -2, tagX = 0, tagA = 0, zone = "hero", ready = false;

    const below = (el, vh) => { const p = el.closest(".ch-pin"); return (el.offsetTop + el.offsetHeight + (p ? 0 : 0)) / vh; };
    const layout = () => {
      const vw = window.innerWidth, vh = window.innerHeight;
      wide = vw >= 900;
      if (wide) {
        R.hero = [0.47, 0.13, 0.97, 0.94]; R.xray = [0.43, 0.12, 0.97, 0.93]; R.apart = [0.40, 0.14, 0.985, 0.93];
        R.rest = [0.28, 0.12, 0.72, 0.88]; R.range = [0.54, 0.15, 0.96, 0.87];
      } else {
        const top = (sel, gap) => { const el = $(sel); return el ? clamp(below(el, vh) + gap, 0.2, 0.62) : 0.4; };
        const list = $(".range-in");
        R.hero = [0.06, top(".hero-copy", 0.02), 0.94, 0.905];
        R.xray = [0.07, top(".ch-xray .ch-copy", 0.02), 0.93, 0.90];
        R.apart = [0.09, top(".ch-apart .ch-copy", 0.02), 0.91, 0.84];
        R.rest = [0.14, 0.2, 0.86, 0.8];
        R.range = [0.14, 0.115, 0.86, list ? clamp(list.offsetTop / vh - 0.03, 0.3, 0.6) : 0.48];
      }
    };
    layout();
    window.addEventListener("resize", layout);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);

    const fade = (el, o) => { o = Math.round(o * 100) / 100; if (el._co !== o) { el._co = o; el.style.setProperty("--co", o); } };
    /* where the model should stand for the present scroll position */
    const compute = ({ vh }) => {
      const rx = xr.getBoundingClientRect(), ra = ap.getBoundingClientRect(), rr = rg.getBoundingClientRect(), hs = statement.offsetHeight;
      let object = "kjc", yaw, pitch, explode = 0, xray = 0, rect, sway = 1, show = 1, step = -1, item = -1;
      tagX = 0; tagA = 0;
      const ya = wide ? -56 : -34, pa = wide ? -13 : -57;      /* the view for the parts laid out: sideways on a wide window, upwards on a phone */
      if (rx.top > 0) {
        zone = "hero";
        const k = clamp(1 - rx.top / vh, 0, 1);
        yaw = lerp(-30, -26, k); pitch = -8; rect = mix4(R.hero, R.xray, smooth(0.15, 1, k));
      } else if (ra.top > 0) {
        zone = "xray";
        const p = progressOf(xr, vh);
        yaw = lerp(-26, 8, p); pitch = lerp(-8, -5, p); rect = R.xray; sway = 0.5;
        xray = smooth(0.04, 0.32, p) * (1 - smooth(0.84, 0.985, p));
        tagX = smooth(0.30, 0.42, p) * (1 - smooth(0.76, 0.84, p));
      } else if (ra.bottom > vh) {
        zone = "apart";
        const p = progressOf(ap, vh), turn = smooth(0, 0.3, p);
        yaw = lerp(8, ya, turn); pitch = lerp(-5, pa, turn); rect = mix4(R.xray, R.apart, smooth(0, 0.22, p)); sway = 0.25;
        explode = clamp((p - 0.05) / 0.77, 0, 1);
        tagA = 1; step = p < 0.02 ? -1 : explode < 0.36 ? 0 : explode < 0.68 ? 1 : 2;
      } else if (rr.top > 0) {
        zone = "rest";
        const k = clamp(1 - rr.top / (vh + hs), 0, 1);
        explode = 1 - smooth(0.02, 0.42, k); tagA = 1 - smooth(0, 0.12, k); step = k < 0.1 ? 2 : -1;
        yaw = lerp(ya, VIEW.kjc[0], smooth(0.05, 0.7, k)); pitch = lerp(pa, VIEW.kjc[1], smooth(0.05, 0.6, k));
        rect = k < 0.5 ? mix4(R.apart, R.rest, smooth(0.1, 0.5, k)) : mix4(R.rest, R.range, smooth(0.62, 1, k));
        show = 1 - 0.68 * smooth(0.22, 0.42, k) * (1 - smooth(0.74, 0.96, k)); sway = 0.6;
        if (k > 0.82) item = 0;
      } else {
        zone = "range";
        const p = progressOf(rg, vh), f = p * objects.length;
        item = Math.min(objects.length - 1, Math.floor(f));
        const q = f - item;
        object = objects[item];
        yaw = VIEW[object][0] + (q - 0.5) * 14; pitch = VIEW[object][1]; rect = R.range; sway = 0.7;
        explode = object === "kjc" ? 0 : smooth(0.16, 0.74, q) * 0.94;
        show = 1 - clamp((vh - rr.bottom) / (vh * 0.55), 0, 1);
      }
      fade(hero, smooth(0.3, 0.72, rx.top / vh));
      for (const [el, r] of [[xr, rx], [ap, ra], [rg, rr]]) fade(el, (1 - smooth(0.03, 0.24, r.top / vh)) * smooth(0.6, 0.9, r.bottom / vh));
      T.object = object; T.yaw = yaw; T.pitch = pitch; T.explode = explode; T.xray = xray; T.sway = sway;
      for (let i = 0; i < 4; i++) T.rect[i] = rect[i];
      if (Math.abs(show - vis) > 0.002) { vis = show; wrap.style.setProperty("--stage", vis.toFixed(3)); }
      stage.active = ready && vis > 0.01;
      if (step !== shownStep) { shownStep = step; steps.forEach((li, i) => li.classList.toggle("is-on", i === step)); }
      if (item !== shownItem) {
        shownItem = item;
        items.forEach((li, i) => li.classList.toggle("is-on", i === item));
        if (note && item >= 0) note.textContent = objects[item] === "kjc" ? note.dataset.cad : note.dataset.ill;
      }
    };
    onFrame(compute, true);

    /* part labels follow the model */
    const widths = new Map();
    const place = (li, a, o, cx) => {
      if (!a || o < 0.01) { if (li._o !== 0) { li._o = 0; li.style.setProperty("--o", 0); } return; }
      if (!widths.has(li)) widths.set(li, li.offsetWidth);
      const w = widths.get(li), vw = window.innerWidth;
      let flip = a.x < cx;
      if (!flip && a.x + w > vw - 6) flip = true;
      if (flip && a.x - w < 6) flip = false;
      if (flip !== li._f) { li._f = flip; li.classList.toggle("flip", flip); }
      li.style.setProperty("--x", a.x.toFixed(1) + "px"); li.style.setProperty("--y", a.y.toFixed(1) + "px");
      li._o = o; li.style.setProperty("--o", o.toFixed(3));
    };
    stage.onframe = (st) => {
      const A = st.anchors, box = st.box || { cx: 0, cy: 0 }, isK = st.current === "kjc";
      for (const li of tagSets.xray) place(li, isK && A[li.dataset.a], tagX, box.cx);
      for (const li of tagSets.apart) {
        const a = isK && A[li.dataset.a];
        const o = a ? tagA * (li.dataset.a === "body" ? smooth(0.45, 0.7, st.state.explode) : smooth(0.45, 0.8, a.open)) : 0;
        place(li, a, o, box.cx);
      }
      wrap.style.setProperty("--gx", box.cx.toFixed(0) + "px"); wrap.style.setProperty("--gy", box.cy.toFixed(0) + "px");
    };

    /* dragging turns the model; with a mouse, hovering over it on the first screen looks inside */
    const free = (el) => !(el && el.closest && el.closest("a, button, input, select, textarea, h1, h2, p, ol, .hdr, .menu"));
    const inRect = (x, y) => { const r = stage.state.rect, vw = window.innerWidth, vh = window.innerHeight; return x > r[0] * vw && x < r[2] * vw && y > r[1] * vh && y < r[3] * vh; };
    let held = null;
    window.addEventListener("pointerdown", (ev) => {
      if (!ready || vis < 0.5 || ev.button > 0 || !free(ev.target) || !ev.target.closest(".ch")) return;
      held = { id: ev.pointerId, x: ev.clientX, y: ev.clientY, touch: ev.pointerType !== "mouse" };
      stage.drag.held = true; stage.drag.vyaw = 0;
      if (!held.touch) root.classList.add("grabbing");
    });
    window.addEventListener("pointermove", (ev) => {
      if (held && ev.pointerId === held.id) {
        const dx = ev.clientX - held.x, dy = ev.clientY - held.y;
        held.x = ev.clientX; held.y = ev.clientY;
        stage.grab(dx * 0.32, held.touch ? 0 : dy * 0.16);
      }
      if (fine && ev.pointerType === "mouse") {
        const on = !held && zone === "hero" && window.scrollY < window.innerHeight * 0.35 && free(ev.target) && inRect(ev.clientX, ev.clientY);
        stage.lens.x = ev.clientX; stage.lens.y = ev.clientY; stage.lens.on = on ? 1 : 0;
        stage.lens.size = Math.min(window.innerWidth, window.innerHeight) * 0.17;
      }
    }, { passive: true });
    const release = (ev) => { if (held && (!ev || ev.pointerId === held.id)) { held = null; stage.drag.held = false; stage.drag.idle = 0; root.classList.remove("grabbing"); } };
    window.addEventListener("pointerup", release); window.addEventListener("pointercancel", release); window.addEventListener("blur", () => release());
    document.addEventListener("mouseleave", () => { stage.lens.on = 0; });

    /* a slow graphics chip gets a smaller picture instead of a stuttering one */
    let slowFor = 0, quality = 1;
    onFrame((st) => {
      if (!st.slow || !stage.active) { slowFor = 0; return; }
      slowFor += st.dt;
      if (slowFor > 1.4 && quality > 0.5) { quality = Math.max(0.5, quality - 0.2); stage.quality = quality; slowFor = 0; }
    }, true);
    stage.onlost = () => { root.classList.remove("stage-on", "stage-ready"); stage.active = false; };

    /* for the test run: stop the clock and step it by hand */
    window.KAYSONS_HOME_STEP = (ms, snap) => { compute({ vh: window.innerHeight }); if (snap) stage.jump(); stage.render(ms); };

    const intro = !root.classList.contains("seen");
    stage.show("kjc").then(() => {
      ready = true;
      compute({ vh: window.innerHeight });
      stage.render(performance.now());
      if (window.scrollY < 40 && !window.KAYSONS_NO_INTRO) {
        /* the enclosure comes together as the page opens */
        const s = stage.state;
        s.explode = 0.92; s.yaw = T.yaw - 64; s.pitch = T.pitch + 9;
        stage.speed = 2.4;
        setTimeout(() => { stage.speed = 9; }, 1900);
      }
      setTimeout(() => root.classList.add("stage-ready"), intro ? 650 : 30);
      stage.start();
      let i = 0;
      const next = () => { const n = objects.filter((o) => o !== "kjc")[i++]; if (n) stage.load(n).then(next, next); };
      setTimeout(next, 1200);
    }).catch(() => { root.classList.remove("stage-on"); });
  });
})();
