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
    const hero = $(".ch-hero"), ap = $(".ch-apart"), rg = $(".ch-range"), statement = $(".statement");
    const items = $$(".range-list li"), objects = items.map((li) => li.dataset.object);
    const note = $("[data-note]");
    const tagSets = { apart: $$('[data-tags="apart"] li') };
    const hint = $("[data-hint]");
    if (hint) hint.textContent = fine ? hint.dataset.fine : hint.dataset.touch;
    const T = stage.target;
    const VIEW = { kjc: [24, -8], gland: [-24, 13], operators: [-34, -9], plug: [-46, -8], head: [-28, 12] };
    const R = {};          /* the rectangle the model must fit in, per chapter, as fractions of the window */
    let wide = true, vis = 1, shownItem = -2, tagA = 0, zone = "hero", ready = false;

    const below = (el, vh) => { const p = el.closest(".ch-pin"); return (el.offsetTop + el.offsetHeight + (p ? 0 : 0)) / vh; };
    const layout = () => {
      const vw = window.innerWidth, vh = window.innerHeight;
      wide = vw >= 900;
      if (wide) {
        R.hero = [0.477, 0.13, 0.977, 0.94]; R.apart = [0.40, 0.14, 0.985, 0.93];
        R.rest = [0.60, 0.17, 0.98, 0.86]; R.range = [0.54, 0.15, 0.96, 0.87];
      } else {
        const top = (sel, gap) => { const el = $(sel); return el ? clamp(below(el, vh) + gap, 0.2, 0.62) : 0.4; };
        const list = $(".range-in");
        R.hero = [0.045, top(".hero-copy", 0.02), 0.925, 0.905];
        R.apart = [0.09, top(".ch-apart .ch-copy", 0.02), 0.91, 0.93];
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
      const rs = statement.getBoundingClientRect(), rr = rg.getBoundingClientRect(), ra = ap.getBoundingClientRect();
      let object = "kjc", yaw, pitch, explode = 0, xray = 0, rect, sway = 1, show = 1, item = -1;
      tagA = 0;
      const ya = wide ? -56 : -34, pa = wide ? -13 : -57;      /* the view for the parts laid out: sideways on a wide window, upwards on a phone */
      if (rr.top > 0) {
        /* first screen, then the statement: the enclosure steps back behind the sentence */
        const ks = clamp(1 - rs.top / vh, 0, 1), kr = clamp(1 - rr.top / vh, 0, 1);
        zone = ks < 0.12 ? "hero" : "rest";
        yaw = lerp(lerp(-30, -8, smooth(0, 1, ks)), VIEW.kjc[0], smooth(0, 1, kr)); pitch = -8;
        rect = kr > 0 ? mix4(R.rest, R.range, smooth(0.2, 1, kr)) : mix4(R.hero, R.rest, smooth(0.15, 0.9, ks));
        show = 1 - (wide ? 0.3 : 0.86) * smooth(0.3, 0.8, ks) * (1 - smooth(0.3, 0.92, kr)); sway = 1 - 0.4 * ks;
        item = 0;
      } else if (rr.bottom > vh) {
        zone = "range";
        const p = progressOf(rg, vh), f = p * objects.length;
        item = Math.min(objects.length - 1, Math.floor(f));
        const q = f - item;
        object = objects[item];
        yaw = VIEW[object][0] + (q - 0.5) * 14; pitch = VIEW[object][1]; rect = R.range; sway = 0.7;
        explode = object === "kjc" ? 0 : smooth(0.16, 0.74, q) * 0.94;
      } else if (ra.top > 0) {
        /* between the product groups and the works: back to the enclosure */
        zone = "turn"; item = objects.length - 1;
        const k = clamp(1 - ra.top / vh, 0, 1);
        yaw = lerp(VIEW.kjc[0], 8, smooth(0, 1, k)); pitch = lerp(-8, -5, k); rect = mix4(R.range, R.apart, smooth(0.1, 1, k)); sway = 0.5;
      } else if (ra.bottom > vh) {
        zone = "apart";
        const p = progressOf(ap, vh), turn = smooth(0.2, 0.46, p);
        yaw = lerp(8, ya, turn); pitch = lerp(-5, pa, turn); rect = R.apart; sway = 0.25;
        xray = smooth(0.02, 0.1, p) * (1 - smooth(0.2, 0.3, p));
        explode = clamp((p - 0.28) / 0.6, 0, 1);
        tagA = 1;
      } else {
        zone = "after";
        /* the parts leave with the section, at the speed of the page, so nothing hangs behind or leaves a gap */
        const k = clamp((vh - ra.bottom) / vh, 0, 1.2), a = R.apart;
        yaw = ya; pitch = pa; explode = 1; tagA = 1 - smooth(0.1, 0.4, k); sway = 0.25;
        rect = [a[0], a[1] - k, a[2], a[3] - k];
        stage.state.rect[1] = rect[1]; stage.state.rect[3] = rect[3];
        show = 1 - smooth(0.45, 0.95, k);
      }
      fade(hero, smooth(0.25, 0.7, rs.top / vh));
      fade(rg, (1 - smooth(0.03, 0.24, rr.top / vh)) * smooth(0.6, 0.9, rr.bottom / vh));
      fade(ap, (1 - smooth(0.03, 0.24, ra.top / vh)) * smooth(0.2, 0.6, ra.bottom / vh));
      /* on a phone the plug's dark cable and the head's lifted cover pull the eye off the middle: shift the picture so that what is seen is centred */
      if (!wide && zone === "range") { const n = { plug: -0.062, head: -0.022 }[object] || 0; if (n) rect = [rect[0] + n, rect[1], rect[2] + n, rect[3]]; }
      T.object = object; T.yaw = yaw; T.pitch = pitch; T.explode = explode; T.xray = xray; T.sway = sway;
      for (let i = 0; i < 4; i++) T.rect[i] = rect[i];
      if (Math.abs(show - vis) > 0.002) { vis = show; wrap.style.setProperty("--stage", vis.toFixed(3)); }
      stage.active = ready && vis > 0.01;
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
      for (const li of tagSets.apart) {
        const a = isK && A[li.dataset.a];
        const o = a ? tagA * (li.dataset.a === "body" ? smooth(0.45, 0.7, st.state.explode) : smooth(0.45, 0.8, a.open)) : 0;
        place(li, a, o, box.cx);
      }
      wrap.style.setProperty("--gx", box.cx.toFixed(0) + "px"); wrap.style.setProperty("--gy", box.cy.toFixed(0) + "px");
      /* the shadow on the floor: under the model while it is in one piece, gone as it comes apart or changes */
      const b = st.bounds;
      if (b) {
        wrap.style.setProperty("--fy", b[3].toFixed(0) + "px"); wrap.style.setProperty("--fw", ((b[2] - b[0]) * 1.12).toFixed(0) + "px");
        wrap.style.setProperty("--fo", (clamp(1 - st.state.explode * 3, 0, 1) * clamp(1 - st.state.xray * 2, 0, 1) * clamp((st.size - 0.7) / 0.3, 0, 1) * (st.state.pitch < 4 ? 1 : 0.35)).toFixed(2));
      }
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
        const on = !held && zone === "hero" && window.scrollY < window.innerHeight * 0.3 && free(ev.target) && inRect(ev.clientX, ev.clientY);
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
