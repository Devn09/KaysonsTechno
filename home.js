/* Kaysons — home page. Needs kaysons.js and stage.js.
   The page is a day. It opens at night with the enclosure on duty; each of the five product groups then stands in the light
   of a later hour, one product quietly changing into the next; at night again the enclosure opens to show how it is built.
   The scroll position decides what is shown, the stage draws it, the sky (kaysons.css) passes from hour to hour.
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
  /* 0 at the moment a pinned section sticks, 1 when it lets go */
  const progressOf = (r, vh) => { const span = r.height - vh; return span > 1 ? clamp(-r.top / span, 0, 1) : 0; };

  safe("stage", () => {
    const canvas = $("#stage"), S = window.KStage, sky = $("[data-sky]");
    if (!canvas || !S || reduce || !S.supported()) return;
    const stage = S.create(canvas, { ver: canvas.dataset.ver });
    if (!stage) return;
    root.classList.add("stage-on");
    window.KAYSONS_STAGE = stage;
    const wrap = $(".stage-wrap"), hero = $(".ch-hero"), rg = $(".ch-range"), op = $(".ch-open");
    const heroFoot = $(".hero-foot"), hud = $(".hud-hint"), rgPin = $(".ch-pin", rg), opCopy = $(".open-copy", op);
    const grps = $$(".grp"), objects = grps.map((li) => li.dataset.object), hours = grps.map((li) => li.dataset.at), ticks = $$(".ticks li"), tickBar = ticks.map((li) => $("button", li));
    const tags = $$('[data-tags="apart"] li');
    const hint = $("[data-hint]");
    if (hint) hint.textContent = fine ? hint.dataset.fine : hint.dataset.touch;
    const T = stage.target, DAY = { morning: 1, noon: 1, afternoon: 1 };
    const VIEW = { kjc: [-26, -8], gland: [-28, 15], operators: [-34, -9], plug: [-46, -8], head: [-28, 12] };
    const R = {};          /* the rectangle the model must fit in, per chapter, as fractions of the window */
    let wide = true, tagY = 0, vis = 1, item = -1, tagA = 0, zone = "hero", ready = false, hour = "night";

    const layout = () => {
      const vw = window.innerWidth, vh = window.innerHeight;
      wide = vw >= 900;
      const head = parseFloat(getComputedStyle(root).getPropertyValue("--header")) * parseFloat(getComputedStyle(root).fontSize) || 70;
      if (wide) {
        const s = vw / vh > 2 ? 0.02 : 0;
        R.hero = [0.5 + s, 0.09, 0.965, 0.9]; R.range = [0.43, 0.13, 0.955, 0.83]; R.open = [0.38, 0.1, 0.975, 0.92];
      } else {
        const foot = heroFoot.offsetTop / vh, grp = Math.max(...grps.map((g) => g.offsetHeight));
        R.hero = [0.07, (head + 6) / vh, 0.9, clamp(foot - 0.02, 0.4, 0.8)];
        R.range = [0.08, (head + 44) / vh, 0.92, clamp(1 - (grp + 60) / vh - 0.045, 0.4, 0.75)];
        const h = opCopy.firstElementChild;
        R.open = [0.06, (head + 24) / vh, 0.94, clamp(h.offsetTop / vh - 0.04, 0.4, 0.7)];
      }
    };
    layout();
    window.addEventListener("resize", layout);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);

    const setVar = (el, k, v) => { if (el["_" + k] !== v) { el["_" + k] = v; el.style.setProperty(k, v); } };
    const two = (x) => Math.round(x * 100) / 100;
    const setHour = (h) => {
      if (h === hour) return;
      hour = h; sky.dataset.hour = h; stage.hour(h); root.classList.toggle("day", !!DAY[h]); root.classList.toggle("half", h === "dawn" || h === "dusk");
    };

    /* where the model should stand for the present scroll position */
    const compute = ({ vh }) => {
      const rr = rg.getBoundingClientRect(), ro = op.getBoundingClientRect();
      let object = "kjc", yaw, pitch, explode = 0, rect, sway = 0.8, show = 1, now = -1, q = 0, h = "night";
      tagA = 0; tagY = 0;
      if (rr.top > 0) {
        /* first screen: the enclosure moves over to its place among the products */
        zone = "hero";
        const k = clamp(1 - rr.top / vh, 0, 1), m = smooth(0.1, 1, k);
        yaw = lerp(-26, -34, m); pitch = -8; rect = mix4(R.hero, R.range, m);
        if (k > 0.5) h = hours[0];
      } else if (rr.bottom > vh * 0.5) {
        zone = "range";
        const p = progressOf(rr, vh), f = p * objects.length;
        now = Math.min(objects.length - 1, Math.floor(f)); q = clamp(f - now, 0, 1);
        object = objects[now]; h = hours[now];
        yaw = VIEW[object][0] + (now === 0 ? -8 : 0) + (q - (now === 0 ? 0 : 0.5)) * 16; pitch = VIEW[object][1]; rect = R.range;
        /* what comes apart does so slowly, and only a little */
        explode = object === "kjc" || object === "operators" ? 0 : smooth(0.4, 0.95, q) * (object === "gland" ? 0.62 : 0.7);
        if (!wide) { const n = { plug: -0.062, head: -0.022 }[object] || 0; if (n) rect = [rect[0] + n, rect[1], rect[2] + n, rect[3]]; }
      } else {
        zone = ro.bottom > vh ? "open" : "after";
        const p = progressOf(ro, vh), came = clamp(1 - ro.top / vh, 0, 1);
        yaw = lerp(wide ? -24 : -26, wide ? -54 : -34, smooth(0.05, 0.7, p)); pitch = lerp(-7, wide ? -13 : -57, smooth(0.05, 0.7, p)); rect = R.open; sway = 0.3;
        explode = smooth(0.08, 0.86, p); tagA = smooth(0.8, 1, came);
        if (zone === "after") {
          /* the parts leave with the section, at the speed of the page */
          const k = clamp((vh - ro.bottom) / vh, 0, 1.2);
          rect = [rect[0], rect[1] - k, rect[2], rect[3] - k]; stage.state.rect[1] = rect[1]; stage.state.rect[3] = rect[3];
          tagA = 1 - smooth(0.1, 0.4, k); tagY = k * vh;      /* the names ride on the section, which has moved by the same amount */
          show = 1 - smooth(0.35, 0.8, k);
        }
      }
      setHour(h);
      const gone = two(smooth(0.5, 0.92, rr.top / vh));
      setVar(heroFoot, "--co", gone); if (hud) setVar(hud, "opacity", gone);
      setVar(rgPin, "--co", two(Math.min(smooth(0.62, 0.92, rr.bottom / vh), 1 - smooth(0.05, 0.45, rr.top / vh))));
      setVar(opCopy, "--co", two((1 - smooth(0.05, 0.4, ro.top / vh)) * smooth(0.25, 0.7, ro.bottom / vh)));
      T.object = object; T.yaw = yaw; T.pitch = pitch; T.explode = explode; T.sway = sway;
      for (let i = 0; i < 4; i++) T.rect[i] = rect[i];
      if (Math.abs(show - vis) > 0.002) { vis = show; wrap.style.setProperty("--stage", vis.toFixed(3)); }
      stage.active = ready && vis > 0.01;
      const w = zone === "range" ? (rr.bottom > vh * 0.8 ? now : -1) : zone === "hero" && rr.top < vh * 0.3 ? 0 : -1;
      if (w !== item) {
        item = w;
        [grps, ticks].forEach((set) => set.forEach((el, i) => el.classList.toggle("is-on", i === w)));
        tickBar.forEach((b, i) => { if (i === w) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
      }
      ticks.forEach((li, i) => setVar(li, "--q", now < 0 ? 0 : i < now ? 1 : i === now ? two(q) : 0));
    };
    onFrame(compute, true);

    /* the bar of five: go straight to a group */
    ticks.forEach((li, i) => $("button", li).addEventListener("click", () => {
      const top = rg.getBoundingClientRect().top + window.scrollY, span = rg.offsetHeight - window.innerHeight;
      window.scrollTo({ top: top + span * (i + 0.36) / objects.length, behavior: "smooth" });
    }));

    /* part names follow the model */
    const widths = new Map();
    const place = (li, a, o, cx) => {
      if (!a || o < 0.01) { if (li._o !== 0) { li._o = 0; li.style.setProperty("--o", 0); } return; }
      if (!widths.has(li)) widths.set(li, li.offsetWidth);
      const w = widths.get(li), vw = document.documentElement.clientWidth;
      let flip = a.x < cx;
      if (!flip && a.x + w > vw - 6) flip = true;
      if (flip && a.x - w < 6) flip = false;
      if (flip !== li._f) { li._f = flip; li.classList.toggle("flip", flip); }
      li.style.setProperty("--x", a.x.toFixed(1) + "px"); li.style.setProperty("--y", (a.y + tagY).toFixed(1) + "px");
      li._o = o; li.style.setProperty("--o", o.toFixed(3));
    };

    stage.onframe = (st) => {
      const A = st.anchors, box = st.box || { cx: 0, cy: 0 }, isK = st.current === "kjc";
      for (const li of tags) {
        const a = isK && A[li.dataset.a];
        place(li, a, a ? tagA * (li.dataset.a === "body" ? smooth(0.45, 0.7, st.state.explode) : smooth(0.45, 0.8, a.open)) : 0, box.cx);
      }
      setVar(wrap, "--gx", box.cx.toFixed(0) + "px"); setVar(wrap, "--gy", box.cy.toFixed(0) + "px");
      const b = st.bounds;
      if (b) {
        setVar(wrap, "--fy", b[3].toFixed(0) + "px"); setVar(wrap, "--fw", ((b[2] - b[0]) * 1.12).toFixed(0) + "px");
        setVar(wrap, "--fo", two(clamp(1 - st.state.explode * 3, 0, 1) * (1 - st.melt) * st.dim * (st.state.pitch < 4 ? 1 : 0.35)));
      }
    };

    /* dragging turns the model; with a mouse, hovering over it on the first screen looks inside */
    const free = (el) => !(el && el.closest && el.closest("a, button, input, select, textarea, h1, h2, h3, p, .hdr, .menu"));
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
        const on = !held && zone === "hero" && window.scrollY < window.innerHeight * 0.3 && free(ev.target) && ev.target.closest(".ch-hero") && inRect(ev.clientX, ev.clientY);
        stage.lens.x = ev.clientX; stage.lens.y = ev.clientY; stage.lens.on = on ? 1 : 0;
        stage.lens.size = Math.min(window.innerWidth, window.innerHeight) * 0.17;
      }
    }, { passive: true });
    const release = (ev) => { if (held && (!ev || ev.pointerId === held.id)) { held = null; stage.drag.held = false; stage.drag.idle = 0; root.classList.remove("grabbing"); } };
    window.addEventListener("pointerup", release); window.addEventListener("pointercancel", release); window.addEventListener("blur", () => release());
    document.addEventListener("mouseleave", () => { stage.lens.on = 0; });
    window.addEventListener("scroll", () => { if (window.scrollY > window.innerHeight * 0.3) stage.lens.on = 0; }, { passive: true });

    /* a slow graphics chip gets a smaller picture instead of a stuttering one */
    let slowFor = 0, quality = 1;
    onFrame((st) => {
      if (!st.slow || !stage.active) { slowFor = 0; return; }
      slowFor += st.dt;
      if (slowFor > 1.2 && quality > 0.5) { quality = Math.max(0.5, quality - 0.2); stage.quality = quality; slowFor = 0; }
    }, true);
    stage.onlost = () => { root.classList.remove("stage-on", "stage-ready", "day", "half"); stage.active = false; };

    /* for the test run: stop the clock and step it by hand */
    window.KAYSONS_HOME_STEP = (ms, snap) => { compute({ vh: window.innerHeight }); if (snap) stage.jump(); stage.render(ms); };

    /* ---- the opening: the light comes up on the enclosure ---- */
    const open = () => {
      const t0 = performance.now(), turn = 16;
      stage.speed = 1.6; stage.state.yaw = T.yaw - turn;
      const run = (now) => {
        const t = (now - t0) / 1000;
        stage.dim = smooth(0.1, 2.3, t);
        if (t < 2.8) requestAnimationFrame(run); else { stage.dim = 1; stage.speed = 9; }
      };
      requestAnimationFrame(run);
    };
    const opening = window.scrollY < 40 && !window.KAYSONS_NO_INTRO && !document.hidden;
    if (opening) stage.dim = 0;
    stage.show("kjc").then(() => {
      ready = true;
      compute({ vh: window.innerHeight });
      stage.jump(); stage.hour(hour, true);
      stage.render(performance.now());
      root.classList.add("stage-ready");
      if (opening) open();
      stage.start();
      let i = 0;
      const next = () => { const n = objects.filter((o) => o !== "kjc")[i++]; if (n) stage.load(n).then(next, next); };
      setTimeout(next, 1200);
    }).catch(() => { root.classList.remove("stage-on", "day"); });
  });
})();
