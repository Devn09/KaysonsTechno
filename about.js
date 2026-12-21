/* Kaysons — About page. Needs kaysons.js and stage.js.
   Nothing on this page follows the scroll. The process section is worked by clicking: each of the four
   stages shows the enclosure differently (seen through, taken apart, finished, squared up for test).
   Without WebGL 2, or with reduced motion, each stage shows a still picture instead. */
(() => {
  "use strict";
  const K = window.KAYSONS;
  if (!K) return;
  const { $, $$, clamp, reduce, safe } = K;

  safe("years", () => {
    const el = $("[data-years]");
    const years = el ? new Date().getFullYear() - Number(el.dataset.years) : 0;
    if (years > 0) el.textContent = years;
  });

  safe("process", () => {
    const wrap = $("[data-process]");
    if (!wrap) return;
    const items = $$(".proc-item", wrap), buttons = items.map((li) => $(".proc-btn", li));
    const box = $('[data-viewer="process"]', wrap), still = $("[data-proc-still]", wrap);
    const nav = $("[data-proc-nav]", wrap), prev = $("[data-proc-prev]", wrap), next = $("[data-proc-next]", wrap), count = $("[data-proc-count]", wrap);
    const S = window.KStage;
    const v = S && !reduce && S.supported() && box ? S.viewer(box, { ver: box.dataset.ver, rect: [0.08, 0.14, 0.92, 0.89] }) : null;
    const pose = (key) => {
      const wide = box && box.clientWidth > box.clientHeight * 1.05;
      if (key === "design") return { yaw: -28, pitch: -8, explode: 0, xray: 1 };
      if (key === "cast") return wide ? { yaw: -56, pitch: -13, explode: 1, xray: 0 } : { yaw: -34, pitch: -57, explode: 1, xray: 0 };
      if (key === "finish") return { yaw: 38, pitch: -6, explode: 0, xray: 0 };
      return { yaw: -8, pitch: -4, explode: 0, xray: 0 };
    };
    let index = 0;
    const select = (i) => {
      index = clamp(i, 0, items.length - 1);
      const li = items[index];
      items.forEach((el, k) => { el.classList.toggle("is-on", k === index); buttons[k].setAttribute("aria-expanded", String(k === index)); });
      if (still && !(v && v.live) && still.getAttribute("src") !== li.dataset.still) { still.src = li.dataset.still; still.alt = li.dataset.alt || ""; }
      if (v) Object.assign(v.stage.target, pose(li.dataset.step));
      if (count) count.textContent = "Stage " + (index + 1) + " of " + items.length;
      if (prev) prev.disabled = index === 0;
      if (next) next.textContent = index === items.length - 1 ? "Start again" : "Next stage";
    };
    buttons.forEach((b, k) => {
      b.addEventListener("click", () => select(k));
      b.addEventListener("keydown", (ev) => {
        const d = ev.key === "ArrowDown" ? 1 : ev.key === "ArrowUp" ? -1 : 0;
        if (!d) return;
        ev.preventDefault();
        select(index + d); buttons[index].focus();
      });
    });
    if (prev) prev.addEventListener("click", () => select(index - 1));
    if (next) next.addEventListener("click", () => select(index === items.length - 1 ? 0 : index + 1));
    if (nav) nav.hidden = false;
    window.addEventListener("resize", () => select(index));
    select(0);
    if (v) {
      v.stage.speed = 4;
      v.onlost = () => select(index);
      v.show("kjc").catch(() => {});
    }
    window.KAYSONS_ABOUT_SELECT = select;
  });

  /* for the test run: stop the clock and step it by hand */
  window.KAYSONS_HOME_STEP = (ms, snap) => {
    (window.KAYSONS_VIEWERS || []).forEach((v) => { if (snap) v.stage.jump(); v.stage.active = true; v.stage.render(ms); });
  };
})();
