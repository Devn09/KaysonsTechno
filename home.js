/* Kaysons — home page. Needs kaysons.js and stage.js.
   Two viewers. The one on the first screen shows a KJC enclosure and is worked by its buttons:
   assembled, seen through, taken apart. The one beside the product groups steps through the five
   groups as the page scrolls. Without WebGL 2, or with reduced motion, both show still pictures
   and the list of groups is an ordinary list. */
(() => {
  "use strict";
  const K = window.KAYSONS;
  if (!K) return;
  window.KAYSONS_HOME = true;
  const { $, $$, clamp, reduce, onFrame, safe, headerHeight } = K;
  const root = document.documentElement;
  const S = window.KStage;
  const live = !!(S && !reduce && S.supported());
  const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const steps = [];        /* for the test run: everything that follows the scroll */

  /* ================= First screen: the enclosure, worked by three buttons ================= */
  let afterHero = () => {};
  safe("hero viewer", () => {
    const box = $('[data-viewer="hero"]');
    if (!live || !box) return;
    const v = S.viewer(box, { ver: box.dataset.ver, rect: [0.1, 0.15, 0.9, 0.89] });
    if (!v) return;
    const stage = v.stage, T = stage.target;
    const modes = $("[data-modes]", box);
    const buttons = modes ? $$("button[data-mode]", modes) : [];
    const pose = (mode) => {
      if (mode === "inside") return { yaw: -24, pitch: -8, explode: 0, xray: 1 };
      /* the parts are laid out sideways in a wide window and upwards in a tall one */
      if (mode === "apart") return box.clientWidth > box.clientHeight * 1.05 ? { yaw: -56, pitch: -13, explode: 1, xray: 0 } : { yaw: -34, pitch: -57, explode: 1, xray: 0 };
      return { yaw: -30, pitch: -8, explode: 0, xray: 0 };
    };
    const set = (mode) => {
      Object.assign(T, pose(mode));
      v.lens = mode === "closed";
      if (!v.lens) stage.lens.on = 0;
      box.dataset.mode = mode;
      buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.mode === mode)));
    };
    if (modes) modes.addEventListener("click", (ev) => { const b = ev.target.closest("button[data-mode]"); if (b) set(b.dataset.mode); });
    window.addEventListener("resize", () => set(box.dataset.mode || "closed"));
    set("closed");
    stage.speed = 4.5;
    v.show("kjc").then(() => {
      if (modes) modes.hidden = false;
      if (window.scrollY < 40 && !window.KAYSONS_NO_INTRO) {
        /* the one movement on opening the page: the enclosure comes together */
        const s = stage.state;
        s.explode = 0.9; s.yaw = T.yaw - 60; s.pitch = T.pitch + 8;
        stage.speed = 2.4;
        setTimeout(() => { stage.speed = 4.5; }, 1900);
      }
      setTimeout(afterHero, 700);
    }).catch(() => afterHero());
  });

  /* ================= Product groups: one model per group, stepped by the scroll ================= */
  safe("range viewer", () => {
    const section = $(".ch-range"), box = $('[data-viewer="range"]');
    if (!section || !box) return;
    const items = $$(".range-list li"), objects = items.map((li) => li.dataset.object);
    const note = $("[data-note]"), still = $(".viewer-still", box);
    const mark = (i) => {
      items.forEach((li, k) => li.classList.toggle("is-on", k === i));
      if (note && i >= 0) note.textContent = /^(kjc|head)$/.test(objects[i]) ? note.dataset.cad : note.dataset.ill;
    };
    /* still pictures: pointing at a group, or tabbing to it, shows that group */
    const plain = () => items.forEach((li, i) => {
      const show = () => { if (still && li.dataset.still && still.getAttribute("src") !== li.dataset.still) still.src = li.dataset.still; mark(i); };
      li.addEventListener("pointerenter", show); li.addEventListener("focusin", show);
    });
    const v = live ? S.viewer(box, { ver: box.dataset.ver, rect: [0.09, 0.08, 0.91, 0.9] }) : null;
    if (!v) { plain(); return; }
    root.classList.add("stage-on");
    const stage = v.stage, T = stage.target;
    const VIEW = { kjc: [24, -8], gland: [-24, 13], operators: [-34, -9], plug: [-46, -8], head: [-28, 12] };
    let shown = -1;
    const compute = () => {
      const r = section.getBoundingClientRect(), top = headerHeight();
      const span = r.height - (window.innerHeight - top);
      const p = span > 1 ? clamp((top - r.top) / span, 0, 1) : 0;
      const f = p * objects.length, item = Math.min(objects.length - 1, Math.floor(f)), q = f - item;
      const object = objects[item];
      T.object = object; T.yaw = VIEW[object][0] + (q - 0.5) * 14; T.pitch = VIEW[object][1];
      T.explode = object === "kjc" ? 0 : smooth(0.16, 0.74, q) * 0.94;
      if (item !== shown) { shown = item; mark(item); }
    };
    steps.push(compute);
    onFrame(compute);
    window.addEventListener("resize", compute);
    v.onlost = () => { root.classList.remove("stage-on"); plain(); };
    compute();
    /* the first screen has first call on the network; the other models follow one after another */
    afterHero = () => {
      v.show("kjc").then(() => {
        let i = 0;
        const next = () => { const n = objects.filter((o) => o !== "kjc")[i++]; if (n) stage.load(n).then(next, next); };
        next();
      }).catch(() => { root.classList.remove("stage-on"); plain(); });
    };
    if (!$('[data-viewer="hero"].has-stage')) afterHero();
  });

  /* for the test run: stop the clocks and step them by hand */
  window.KAYSONS_HOME_STEP = (ms, snap) => {
    steps.forEach((fn) => fn());
    (window.KAYSONS_VIEWERS || []).forEach((v) => { if (snap) v.stage.jump(); v.stage.active = true; v.stage.render(ms); });
  };
})();
