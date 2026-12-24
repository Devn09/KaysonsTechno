/* Kaysons — home page. Needs kaysons.js and stage.js.
   One live model carries the page. It begins as molten metal and cools into the enclosure; it melts into each of the
   five product groups in turn; at the end it is poured, machined, coated and fitted once more, step by step.
   The scroll position decides what is shown, the stage draws it. Without WebGL 2, or with reduced motion, the page
   reads as plain sections with still pictures. */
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
    const canvas = $("#stage"), S = window.KStage;
    if (!canvas || !S || reduce || !S.supported()) return;
    const stage = S.create(canvas, { ver: canvas.dataset.ver });
    if (!stage) return;
    root.classList.add("stage-on");
    window.KAYSONS_STAGE = stage;
    const wrap = $(".stage-wrap"), hero = $(".ch-hero"), yard = $(".yard"), rg = $(".ch-range"), fg = $(".ch-forge");
    const heroFoot = $(".hero-foot"), rgPin = $(".ch-pin", rg), fgCopy = $(".forge-copy", fg);
    const grps = $$(".grp"), objects = grps.map((li) => li.dataset.object), words = $$(".word-group"), ticks = $$(".ticks li"), tickBar = ticks.map((li) => $("button", li));
    const forge = $$(".forge li"), tags = $$('[data-tags="apart"] li');
    const hint = $("[data-hint]");
    if (hint) hint.textContent = fine ? hint.dataset.fine : hint.dataset.touch;
    const T = stage.target;
    const VIEW = { kjc: [-26, -8], gland: [-24, 13], operators: [-34, -9], plug: [-46, -8], head: [-28, 12] };
    const R = {};          /* the rectangle the model must fit in, per chapter, as fractions of the window */
    let wide = true, tagY = 0, vis = 1, item = -1, step = -1, tagA = 0, zone = "hero", ready = false;

    const layout = () => {
      const vw = window.innerWidth, vh = window.innerHeight;
      wide = vw >= 900;
      const head = parseFloat(getComputedStyle(root).getPropertyValue("--header")) * parseFloat(getComputedStyle(root).fontSize) || 70;
      if (wide) {
        R.hero = [0.56, 0.1, 0.985, 0.85]; R.range = [0.25, 0.265, 0.79, 0.865]; R.forge = [0.43, 0.13, 0.985, 0.93];
      } else {
        const word = Math.min((vw - 36) / 2.5, vh * 0.27) * 1.6;
        const foot = heroFoot.offsetTop / vh, grp = Math.max(...grps.map((g) => g.offsetHeight));
        const copyH = (grp + 76) / vh;
        R.hero = [0.045, clamp((head + word * 0.8) / vh, 0.2, 0.47), 0.925, clamp(foot - 0.015, 0.5, 0.8)];
        R.range = [0.08, clamp((head + 92) / vh, 0.15, 0.3), 0.92, clamp(1 - copyH - 0.03, 0.45, 0.75)];
        const list = $(".forge");
        R.forge = [0.08, clamp((head + 112) / vh, 0.18, 0.36), 0.92, clamp(list.offsetTop / vh - 0.02, 0.45, 0.7)];
      }
    };
    layout();
    window.addEventListener("resize", layout);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);

    const setVar = (el, k, v) => { if (el["_" + k] !== v) { el["_" + k] = v; el.style.setProperty(k, v); } };
    const two = (x) => Math.round(x * 100) / 100;

    /* where the model should stand for the present scroll position, and how hot it is */
    const compute = ({ vh }) => {
      const ry = yard.getBoundingClientRect(), rr = rg.getBoundingClientRect(), rf = fg.getBoundingClientRect();
      let object = "kjc", yaw, pitch, explode = 0, rect, sway = 1, show = 1, now = -1, q = 0, st = -1, sq = 0, heat = 0, raw = 0, word = 0;
      tagA = 0; tagY = 0;
      if (ry.top > 0) {
        /* first screen; the works slide over it */
        zone = "hero";
        const k = clamp(1 - ry.top / vh, 0, 1);
        yaw = lerp(-26, -2, k); pitch = -8; rect = R.hero; word = 1;
      } else if (rr.bottom > vh * 0.55) {
        zone = ry.bottom > vh ? "covered" : "range";
        const p = progressOf(rr, vh), f = p * objects.length;
        now = Math.min(objects.length - 1, Math.floor(f)); q = clamp(f - now, 0, 1);
        object = objects[now];
        yaw = VIEW[object][0] + (q - 0.5) * 16; pitch = VIEW[object][1]; rect = R.range; sway = 0.7;
        explode = object === "kjc" ? 0 : smooth(0.34, 0.8, q) * 0.94;
        if (!wide) { const n = { plug: -0.062, head: -0.022 }[object] || 0; if (n) rect = [rect[0] + n, rect[1], rect[2] + n, rect[3]]; }
        if (rr.bottom < vh) { const k = clamp((vh - rr.bottom) / vh, 0, 1); rect = [rect[0], rect[1] - k, rect[2], rect[3] - k]; stage.state.rect[1] = rect[1]; stage.state.rect[3] = rect[3]; }
      } else {
        zone = rf.bottom > vh ? "forge" : "after";
        const p = progressOf(rf, vh), pa = wide ? -13 : -57, ya = wide ? -56 : -34, turn = smooth(0.6, 0.78, p);
        /* pour, machine, coat, fit */
        const cuts = [0, 0.2, 0.4, 0.6, 1];
        st = p < cuts[1] ? 0 : p < cuts[2] ? 1 : p < cuts[3] ? 2 : 3;
        sq = clamp((p - cuts[st]) / (cuts[st + 1] - cuts[st]), 0, 1);
        heat = 1 - smooth(0.06, 0.25, p); raw = 1 - smooth(0.42, 0.58, p);
        yaw = lerp(lerp(-24, 30, smooth(0.12, 0.58, p)), ya, turn); pitch = lerp(-7, pa, turn); rect = R.forge; sway = 0.3;
        explode = smooth(0.62, 0.9, p); tagA = 1;
        if (zone === "after") {
          /* the parts leave with the section, at the speed of the page */
          const k = clamp((vh - rf.bottom) / vh, 0, 1.2);
          rect = [rect[0], rect[1] - k, rect[2], rect[3] - k]; stage.state.rect[1] = rect[1]; stage.state.rect[3] = rect[3];
          tagA = 1 - smooth(0.1, 0.4, k); tagY = k * vh;      /* the names ride on the section, which has moved by the same amount */
          show = 1 - smooth(0.7, 1, k);
        }
      }
      setVar(heroFoot, "--co", two(smooth(0.86, 0.985, ry.top / vh)));
      setVar(rgPin, "--co", two(smooth(0.62, 0.9, rr.bottom / vh)));
      setVar(fgCopy, "--co", two((1 - smooth(0.05, 0.4, rf.top / vh)) * smooth(0.2, 0.6, rf.bottom / vh)));
      setVar(wrap, "--wo", word);
      T.object = object; T.yaw = yaw; T.pitch = pitch; T.explode = explode; T.sway = sway; T.heat = heat; T.raw = raw;
      for (let i = 0; i < 4; i++) T.rect[i] = rect[i];
      if (Math.abs(show - vis) > 0.002) { vis = show; wrap.style.setProperty("--stage", vis.toFixed(3)); }
      stage.active = ready && vis > 0.01 && !(ry.top <= 0 && ry.bottom >= vh && stage.heat === 0 && zone === "covered" && stage.current === object);
      const w = zone === "range" || zone === "covered" ? (rr.bottom > vh * 0.8 ? now : -1) : -1;
      if (w !== item) {
        item = w;
        [grps, words, ticks].forEach((set) => set.forEach((el, i) => el.classList.toggle("is-on", i === w)));
        tickBar.forEach((b, i) => { if (i === w) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
      }
      ticks.forEach((li, i) => setVar(li, "--q", now < 0 ? 0 : i < now ? 1 : i === now ? two(q) : 0));
      if (st !== step) { step = st; forge.forEach((li, i) => li.classList.toggle("is-on", i === st)); }
      forge.forEach((li, i) => setVar(li, "--q", st < 0 ? 0 : i < st ? 1 : i === st ? two(sq) : 0));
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

    /* ---- light and sparks: a small blurred copy of the glowing metal laid over it, and sparks while it is hot ---- */
    const bloom = $(".bloom", wrap), sparks = $(".sparks", wrap), bc = bloom.getContext("2d"), sc = sparks.getContext("2d");
    const P = [];
    let lastT = 0, seed = 7, owed = 0;
    const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    const light = (st) => {
      const h = st.heat, on = h > 0.01 && vis > 0.01;
      if (on !== bloom._on) { bloom._on = on; bloom.classList.toggle("on", on); }
      if (on) {
        const w = Math.max(2, Math.round(canvas.clientWidth / 14)), hh = Math.max(2, Math.round(canvas.clientHeight / 14));
        if (bloom.width !== w || bloom.height !== hh) { bloom.width = w; bloom.height = hh; }
        bc.clearRect(0, 0, w, hh);
        if ("filter" in bc) bc.filter = "blur(2.2px)";
        bc.drawImage(canvas, 0, 0, w, hh);
      }
      const now = performance.now() / 1000, dt = clamp(now - lastT, 0, 0.05); lastT = now;
      const b = st.bounds, cw = canvas.clientWidth, ch = canvas.clientHeight;
      if (on && b && !window.KAYSONS_NO_INTRO) {
        owed = Math.min(owed + dt * 130 * h * h * (0.35 + 0.65 * st.melt), 12);
        const cx = (b[0] + b[2]) / 2, cy = (b[1] + b[3]) / 2, rw = (b[2] - b[0]) * (st.melt > 0.5 ? 0.24 : 0.42), rh = (b[3] - b[1]) * (st.melt > 0.5 ? 0.24 : 0.4);
        while (owed >= 1 && P.length < 260) {
          owed--;
          const a = rnd() * Math.PI * 2, s = 140 + rnd() * rnd() * 760;
          P.push({ x: cx + Math.cos(a) * rw, y: cy + Math.sin(a) * rh, vx: Math.cos(a) * s * 0.9, vy: Math.sin(a) * s * 0.55 - 160 - rnd() * 320, t: 0, l: 0.5 + rnd() * 0.9, w: 0.8 + rnd() * 1.4 });
        }
      }
      const live = P.length > 0;
      if (live !== sparks._on) { sparks._on = live; sparks.classList.toggle("on", live); if (!live) sc.clearRect(0, 0, sparks.width, sparks.height); }
      if (!live) return;
      if (sparks.width !== cw || sparks.height !== ch) { sparks.width = cw; sparks.height = ch; }
      sc.globalCompositeOperation = "source-over"; sc.clearRect(0, 0, cw, ch); sc.globalCompositeOperation = "lighter"; sc.lineCap = "round";
      for (let i = P.length - 1; i >= 0; i--) {
        const p = P[i]; p.t += dt;
        if (p.t > p.l || p.y > ch + 20) { P.splice(i, 1); continue; }
        p.vy += 980 * dt; p.vx *= 1 - 0.9 * dt; p.x += p.vx * dt; p.y += p.vy * dt;
        const k = 1 - p.t / p.l;
        sc.strokeStyle = `rgba(255,${Math.round(90 + 140 * k)},${Math.round(20 + 120 * k * k)},${(k * 0.95).toFixed(3)})`;
        sc.lineWidth = p.w * (0.5 + k); sc.beginPath(); sc.moveTo(p.x, p.y); sc.lineTo(p.x - p.vx * 0.022, p.y - p.vy * 0.022); sc.stroke();
      }
    };

    stage.onframe = (st) => {
      const A = st.anchors, box = st.box || { cx: 0, cy: 0 }, isK = st.current === "kjc";
      for (const li of tags) {
        const a = isK && A[li.dataset.a];
        place(li, a, a ? tagA * (li.dataset.a === "body" ? smooth(0.45, 0.7, st.state.explode) : smooth(0.45, 0.8, a.open)) : 0, box.cx);
      }
      setVar(wrap, "--gx", box.cx.toFixed(0) + "px"); setVar(wrap, "--gy", box.cy.toFixed(0) + "px"); setVar(wrap, "--heat", two(st.heat));
      const b = st.bounds;
      if (b) {
        setVar(wrap, "--fy", b[3].toFixed(0) + "px"); setVar(wrap, "--fw", ((b[2] - b[0]) * 1.12).toFixed(0) + "px");
        setVar(wrap, "--fo", two(clamp(1 - st.state.explode * 3, 0, 1) * (1 - st.melt) * (1 - st.heat) * (st.state.pitch < 4 ? 1 : 0.35)));
      }
      light(st);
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
        const on = !held && zone === "hero" && stage.heat < 0.05 && window.scrollY < window.innerHeight * 0.3 && free(ev.target) && ev.target.closest(".ch-hero") && inRect(ev.clientX, ev.clientY);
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
    stage.onlost = () => { root.classList.remove("stage-on", "stage-ready", "forging"); stage.active = false; };

    /* for the test run: stop the clock and step it by hand */
    window.KAYSONS_HOME_STEP = (ms, snap) => { compute({ vh: window.innerHeight }); if (snap) stage.jump(); stage.render(ms); };

    /* ---- the opening: a drop of molten metal takes the shape of the enclosure and cools ---- */
    const open = () => {
      const f = stage.forge, t0 = performance.now(), yaw0 = T.yaw - 95;
      f.heat = 1; f.melt = 1; stage.state.yaw = yaw0; stage.speed = 1.7;
      root.classList.add("forging");
      const run = (now) => {
        const t = (now - t0) / 1000;
        f.melt = 1 - smooth(0.45, 1.5, t); f.heat = 1 - smooth(1.5, 4.0, t);
        if (t > 1.15) root.classList.remove("forging");
        if (t > 2.6) stage.speed = 9;
        if (t < 4.05) requestAnimationFrame(run); else { f.heat = f.melt = 0; stage.speed = 9; }
      };
      requestAnimationFrame(run);
    };
    const opening = window.scrollY < 40 && !window.KAYSONS_NO_INTRO && !document.hidden;
    if (opening) { root.classList.add("forging"); setTimeout(() => root.classList.remove("forging"), 5000); }
    stage.show("kjc").then(() => {
      ready = true;
      compute({ vh: window.innerHeight });
      stage.jump(); if (opening) { stage.forge.heat = 1; stage.forge.melt = 1; }
      stage.render(performance.now());
      root.classList.add("stage-ready");
      if (opening) open();
      stage.start();
      let i = 0;
      const next = () => { const n = objects.filter((o) => o !== "kjc")[i++]; if (n) stage.load(n).then(next, next); };
      setTimeout(next, 1200);
    }).catch(() => { root.classList.remove("stage-on", "forging"); });
  });
})();
