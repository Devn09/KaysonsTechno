/* Kaysons — About page. Needs kaysons.js and stage.js.
   The figures count up once, and the process section turns the live enclosure through its four steps:
   seen through as a drawing, taken apart as castings, turned as a finished unit, squared up for test.
   Without WebGL 2, or with reduced motion, the steps read as a plain list beside a still picture. */
(() => {
  "use strict";
  const K = window.KAYSONS;
  if (!K) return;
  const { $, $$, clamp, lerp, reduce, onFrame, safe } = K;
  const root = document.documentElement;
  const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const progressOf = (el, vh) => { const r = el.getBoundingClientRect(), span = r.height - vh; return span > 1 ? clamp(-r.top / span, 0, 1) : 0; };

  safe("figures", () => {
    const now = new Date();
    $$("[data-years]").forEach((el) => {
      const from = parseInt(el.dataset.years, 10);
      const y = now.getFullYear() - from - (now.getMonth() < 1 || (now.getMonth() === 1 && now.getDate() < 13) ? 1 : 0);
      if (y > 0) { el.dataset.count = y; el.textContent = y; }
    });
    if (reduce || !("IntersectionObserver" in window)) return;
    const io = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (!en.isIntersecting) return;
      io.unobserve(en.target);
      const el = en.target, to = parseInt(el.dataset.count, 10), from = parseInt(el.dataset.from || "0", 10), t0 = performance.now();
      const tick = (t) => {
        const k = clamp((t - t0) / 1300, 0, 1), e = 1 - Math.pow(1 - k, 3);
        el.textContent = Math.round(from + (to - from) * e);
        if (k < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }), { threshold: 0.6 });
    $$("[data-count]").forEach((el) => io.observe(el));
  });

  safe("stage", () => {
    const canvas = $("#stage"), S = window.KStage, ch = $(".ch-process");
    if (!canvas || !S || !ch || reduce || !S.supported()) return;
    const stage = S.create(canvas, { ver: canvas.dataset.ver });
    if (!stage) return;
    root.classList.add("stage-on");
    window.KAYSONS_STAGE = stage;
    const wrap = $(".stage-wrap"), steps = $$(".proc-steps li"), T = stage.target;
    let wide = true, R = [0.5, 0.14, 0.975, 0.92], vis = -1, shown = -2, ready = false;
    const layout = () => {
      const vh = window.innerHeight;
      wide = window.innerWidth >= 900;
      if (wide) { R = [0.5, 0.14, 0.975, 0.92]; return; }
      const h = $(".ch-process h2");
      R = [0.08, clamp(h ? (h.offsetTop + h.offsetHeight) / vh + 0.02 : 0.3, 0.2, 0.5), 0.92, 0.7];
    };
    layout();
    window.addEventListener("resize", layout);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);

    const compute = ({ vh }) => {
      const r = ch.getBoundingClientRect(), p = progressOf(ch, vh);
      const show = (1 - smooth(0.3, 0.85, r.top / vh)) * smooth(0.3, 0.75, r.bottom / vh);
      let i = Math.min(3, Math.floor(p * 4)), q = p * 4 - i;
      if (r.top > 0) { i = 0; q = 0; }
      let yaw, pitch, explode = 0, xray = 0, sway = 0.5;
      if (i === 0) { xray = 1 - smooth(0.84, 1, q); yaw = lerp(-32, -14, q); pitch = -7; }                       /* design: the drawing */
      else if (i === 1) { explode = smooth(0.02, 0.5, q) * 0.7 * (1 - smooth(0.88, 1, q)); yaw = wide ? -54 : -34; pitch = wide ? -12 : -57; sway = 0.2; }   /* cast and machine: the castings apart */
      else if (i === 2) { yaw = lerp(8, 62, q); pitch = -9; sway = 0.2; }                                         /* finish: turned to show the coating */
      else { yaw = lerp(-14, -4, smooth(0, 0.6, q)); pitch = -3; }                                              /* test: squared up, closed */
      T.object = "kjc"; T.yaw = yaw; T.pitch = pitch; T.explode = explode; T.xray = xray; T.sway = sway;
      for (let k = 0; k < 4; k++) T.rect[k] = R[k];
      if (Math.abs(show - vis) > 0.002) { vis = show; wrap.style.setProperty("--stage", vis.toFixed(3)); }
      stage.active = ready && vis > 0.01;
      const co = Math.round((1 - smooth(0.03, 0.24, r.top / vh)) * smooth(0.6, 0.9, r.bottom / vh) * 100) / 100;
      if (ch._co !== co) { ch._co = co; ch.style.setProperty("--co", co); }
      const on = r.top < vh * 0.5 ? i : -1;
      if (on !== shown) { shown = on; steps.forEach((li, k) => li.classList.toggle("is-on", k === on)); }
    };
    onFrame(compute, true);
    stage.onframe = (st) => { const b = st.box; if (b) { wrap.style.setProperty("--gx", b.cx.toFixed(0) + "px"); wrap.style.setProperty("--gy", b.cy.toFixed(0) + "px"); } };

    const free = (el) => !(el && el.closest && el.closest("a, button, input, select, textarea, h1, h2, h3, p, ol, .hdr, .menu"));
    let held = null;
    window.addEventListener("pointerdown", (ev) => {
      if (!ready || vis < 0.5 || ev.button > 0 || !free(ev.target) || !ev.target.closest(".ch")) return;
      held = { id: ev.pointerId, x: ev.clientX, y: ev.clientY, touch: ev.pointerType !== "mouse" };
      stage.drag.held = true; stage.drag.vyaw = 0;
      if (!held.touch) root.classList.add("grabbing");
    });
    window.addEventListener("pointermove", (ev) => {
      if (!held || ev.pointerId !== held.id) return;
      const dx = ev.clientX - held.x, dy = ev.clientY - held.y;
      held.x = ev.clientX; held.y = ev.clientY;
      stage.grab(dx * 0.32, held.touch ? 0 : dy * 0.16);
    }, { passive: true });
    const release = (ev) => { if (held && (!ev || ev.pointerId === held.id)) { held = null; stage.drag.held = false; stage.drag.idle = 0; root.classList.remove("grabbing"); } };
    window.addEventListener("pointerup", release); window.addEventListener("pointercancel", release); window.addEventListener("blur", () => release());

    let slowFor = 0, quality = 1;
    onFrame((st) => {
      if (!st.slow || !stage.active) { slowFor = 0; return; }
      slowFor += st.dt;
      if (slowFor > 1.4 && quality > 0.5) { quality = Math.max(0.5, quality - 0.2); stage.quality = quality; slowFor = 0; }
    }, true);
    stage.onlost = () => { root.classList.remove("stage-on", "stage-ready"); stage.active = false; };
    window.KAYSONS_HOME_STEP = (ms, snap) => { compute({ vh: window.innerHeight }); if (snap) stage.jump(); stage.render(ms); };

    stage.show("kjc").then(() => {
      ready = true;
      compute({ vh: window.innerHeight });
      stage.render(performance.now());
      root.classList.add("stage-ready");
      stage.start();
    }).catch(() => { root.classList.remove("stage-on"); });
  });
})();
