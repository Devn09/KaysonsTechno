/* Kaysons — About page. Needs kaysons.js, stage.js and process.js.
   The figures count up once. The process section is worked by clicking, not by scrolling: each of the five stages plays a short
   scene of that work (process.js): the design screen, the pour, the milling, the coating, the test. It goes through the stages by
   itself until the visitor takes over; then the chosen scene repeats. Without WebGL 2, or with reduced motion, each stage shows a
   still picture instead and nothing moves by itself. */
(() => {
  "use strict";
  const K = window.KAYSONS;
  if (!K) return;
  const { $, $$, clamp, reduce, safe } = K;

  /* ---- Kaysons in figures ---- */
  safe("figures", () => {
    const years = $("[data-years]");
    if (years) { const n = new Date().getFullYear() - Number(years.dataset.years); if (n > 0) { years.textContent = n; years.dataset.count = n; } }
    const nums = $$("[data-count]");
    if (reduce || !("IntersectionObserver" in window) || !nums.length) return;
    const run = (el) => {
      const to = Number(el.dataset.count), from = Number(el.dataset.from || 0), t0 = performance.now(), ms = 1400;
      const tick = (now) => {
        const k = clamp((now - t0) / ms, 0, 1), e = 1 - Math.pow(1 - k, 4);
        el.textContent = Math.round(from + (to - from) * e);
        if (k < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    };
    const io = new IntersectionObserver((entries) => entries.forEach((en) => { if (en.isIntersecting) { io.unobserve(en.target); run(en.target); } }), { threshold: 0.6 });
    nums.forEach((el) => io.observe(el));
  });

  /* ---- From drawing to final test ---- */
  safe("process", () => {
    const wrap = $("[data-process]");
    if (!wrap) return;
    const items = $$(".proc-item", wrap), buttons = items.map((li) => $(".proc-btn", li));
    const box = $('[data-viewer="process"]', wrap), still = $("[data-proc-still]", wrap);
    const nav = $("[data-proc-nav]", wrap), prev = $("[data-proc-prev]", wrap), next = $("[data-proc-next]", wrap), play = $("[data-proc-play]", wrap), count = $("[data-proc-count]", wrap);
    const S = window.KStage, P = window.KProcess, sky = $("[data-proc-sky]", wrap);
    const flat = () => { const c = document.createElement("canvas"); c.setAttribute("aria-hidden", "true"); return c; };
    const can = S && P && !reduce && S.supported() && box, back = can ? box.appendChild(flat()) : null;
    const v = can ? S.viewer(box, { ver: box.dataset.ver, rect: [0.05, 0.05, 0.95, 0.95] }) : null;
    const front = v ? box.appendChild(flat()) : null, film = v ? P.player(v, back, front) : null;
    const HOURS = { design: "night", cast: "dusk", machine: "morning", finish: "noon", test: "morning" };
    const HOLD = () => (P ? P.scenes[items[index].dataset.step].dur : 6) * 1000;
    const two = (n) => (n < 10 ? "0" : "") + n;
    let index = 0, playing = false, timer = 0, seen = false;
    const select = (i) => {
      index = (i + items.length) % items.length;
      const li = items[index];
      items.forEach((el, k) => {
        el.classList.remove("is-timed");
        el.classList.toggle("is-on", k === index);
        buttons[k].setAttribute("aria-expanded", String(k === index));
      });
      wrap.style.setProperty("--proc-time", HOLD() + "ms");
      if (playing) { void li.offsetWidth; li.classList.add("is-timed"); }
      if (still && !(v && v.live) && still.getAttribute("src") !== li.dataset.still) { still.src = li.dataset.still; still.alt = li.dataset.alt || ""; }
      if (sky) sky.dataset.hour = HOURS[li.dataset.step];
      if (film) film.set(li.dataset.step);
      if (count) count.textContent = two(index + 1) + " / " + two(items.length);
    };
    const stop = () => {
      playing = false; clearTimeout(timer);
      items.forEach((el) => el.classList.remove("is-timed"));
      if (play) { play.textContent = "Play"; play.setAttribute("aria-pressed", "false"); }
    };
    const tick = () => { clearTimeout(timer); timer = setTimeout(() => { if (!playing) return; select(index + 1); tick(); }, HOLD()); };
    const start = () => {
      if (reduce) return;
      playing = true;
      if (play) { play.textContent = "Pause"; play.setAttribute("aria-pressed", "true"); }
      select(index); tick();
    };
    buttons.forEach((b, k) => {
      b.addEventListener("click", () => { stop(); select(k); });
      b.addEventListener("keydown", (ev) => {
        const d = ev.key === "ArrowDown" ? 1 : ev.key === "ArrowUp" ? -1 : 0;
        if (!d) return;
        ev.preventDefault(); stop();
        select(clamp(index + d, 0, items.length - 1)); buttons[index].focus();
      });
    });
    if (prev) prev.addEventListener("click", () => { stop(); select(index - 1); });
    if (next) next.addEventListener("click", () => { stop(); select(index + 1); });
    if (play) { play.addEventListener("click", () => (playing ? stop() : start())); if (reduce) play.hidden = true; }
    if (box) box.addEventListener("pointerdown", stop);
    if (nav) nav.hidden = false;
    stop(); select(0);
    if (v) {
      v.onframe = () => { film.paint(); film.tick(); };
      v.onlost = () => { [back, front].forEach((c) => c.remove()); select(index); };
      film.load().then(() => v.show("kjc")).then(() => { film.set(items[index].dataset.step); }).catch(() => {});
    }
    /* it starts to play when the section first comes into view, and holds while the page is in the background */
    if (!reduce && "IntersectionObserver" in window && !window.KAYSONS_NO_INTRO) {
      const io = new IntersectionObserver((entries) => entries.forEach((en) => { if (en.isIntersecting && !seen) { seen = true; io.disconnect(); start(); } }), { threshold: 0.45 });
      io.observe(wrap);
      document.addEventListener("visibilitychange", () => { if (document.hidden) clearTimeout(timer); else if (playing) tick(); });
    }
    window.KAYSONS_FILM = film;
    window.KAYSONS_ABOUT = { select: (i) => { stop(); select(i); }, start, stop, state: () => ({ index, playing }) };
  });

  /* for the test run: stop the clock and step it by hand */
  window.KAYSONS_HOME_STEP = (ms, snap) => {
    (window.KAYSONS_VIEWERS || []).forEach((v) => { if (snap) v.stage.jump(); v.stage.active = true; v.stage.render(ms); });
  };
})();
