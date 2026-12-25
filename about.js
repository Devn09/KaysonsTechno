/* Kaysons — About page. Needs kaysons.js and film.js.
   The figures count up once. The process section is worked by clicking, not by scrolling: each of the five stages plays a short film
   of that work. It goes through the stages by itself until the visitor takes over. With reduced motion each stage shows a still. */
(() => {
  "use strict";
  const K = window.KAYSONS, F = window.KFilm;
  if (!K) return;
  const { $, $$, clamp, reduce, safe } = K;

  safe("figures", () => {
    const years = $("[data-years]");
    if (years) { const n = new Date().getFullYear() - Number(years.dataset.years); if (n > 0) { years.textContent = n; years.dataset.count = n; } }
    const nums = $$("[data-count]");
    if (reduce || !("IntersectionObserver" in window) || !nums.length) return;
    const run = (el) => {
      const to = Number(el.dataset.count), from = Number(el.dataset.from || 0), t0 = performance.now(), ms = 1400;
      const tick = (now) => { const k = clamp((now - t0) / ms, 0, 1), e = 1 - Math.pow(1 - k, 4); el.textContent = Math.round(from + (to - from) * e); if (k < 1) requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    };
    const io = new IntersectionObserver((entries) => entries.forEach((en) => { if (en.isIntersecting) { io.unobserve(en.target); run(en.target); } }), { threshold: 0.6 });
    nums.forEach((el) => io.observe(el));
  });

  safe("process", () => {
    const wrap = $("[data-process]");
    if (!wrap) return;
    const items = $$(".proc-item", wrap), buttons = items.map((li) => $(".proc-btn", li)), box = $("[data-viewer]", wrap), still = $("[data-proc-still]", wrap);
    const nav = $("[data-proc-nav]", wrap), prev = $("[data-proc-prev]", wrap), next = $("[data-proc-next]", wrap), play = $("[data-proc-play]", wrap), count = $("[data-proc-count]", wrap);
    const HOLD = 6800, two = (n) => (n < 10 ? "0" : "") + n;
    let index = 0, playing = false, timer = 0, seen = false, visible = !("IntersectionObserver" in window), t0 = performance.now(), last = 0;
    const films = !reduce && F ? items.map((li) => {
      const c = document.createElement("canvas"); c.setAttribute("aria-hidden", "true"); c.style.opacity = 0; box.append(c);
      const f = F.film(c, { base: "assets/film/", name: li.dataset.film, count: +li.dataset.frames, once: li.dataset.mode !== "loop" }); f.c = c; f.mode = li.dataset.mode; f.sec = +li.dataset.sec; return f;
    }) : [];
    const time = (f, t) => {                    /* where in the film: round and round, there and back, or once and hold */
      const u = t / f.sec;
      if (f.mode === "loop") return u % 1;
      if (f.mode === "swing") { const m = u % 2; return m < 1 ? m : 2 - m; }
      return Math.min(u % 1.6, 1);
    };
    const paint = (now) => {
      requestAnimationFrame(paint);
      const f = films[index];
      if (!f || !visible || document.hidden || !f.ready || now - last < 30) return;
      last = now; f.size(); f.blend(Math.min(time(f, (now - t0) / 1000), 0.9999));
      if (f.c.style.opacity !== "1") f.c.style.opacity = 1;
      films.forEach((o, i) => { if (i !== index && o.c.style.opacity !== "0") o.c.style.opacity = 0; });
    };
    if (films.length) { box.classList.add("is-live"); requestAnimationFrame(paint); }
    const select = (i) => {
      index = (i + items.length) % items.length; t0 = performance.now();
      const li = items[index];
      items.forEach((el, k) => { el.classList.remove("is-timed"); el.classList.toggle("is-on", k === index); buttons[k].setAttribute("aria-expanded", String(k === index)); });
      if (playing) { void li.offsetWidth; li.classList.add("is-timed"); }
      if (still && still.getAttribute("src") !== li.dataset.still) { still.src = li.dataset.still; still.alt = li.dataset.alt || ""; }
      if (visible && films[index]) { films[index].start(); const n = films[(index + 1) % films.length]; setTimeout(() => n.start(), 1200); }
      if (count) count.textContent = two(index + 1) + " / " + two(items.length);
    };
    const stop = () => { playing = false; clearTimeout(timer); items.forEach((el) => el.classList.remove("is-timed")); if (play) { play.textContent = "Play"; play.setAttribute("aria-pressed", "false"); } };
    const tick = () => { clearTimeout(timer); timer = setTimeout(() => { if (!playing) return; select(index + 1); tick(); }, HOLD); };
    const start = () => { if (reduce) return; playing = true; if (play) { play.textContent = "Pause"; play.setAttribute("aria-pressed", "true"); } select(index); tick(); };
    wrap.style.setProperty("--proc-time", HOLD + "ms");
    buttons.forEach((b, k) => {
      b.addEventListener("click", () => { stop(); select(k); });
      b.addEventListener("keydown", (ev) => { const d = ev.key === "ArrowDown" ? 1 : ev.key === "ArrowUp" ? -1 : 0; if (!d) return; ev.preventDefault(); stop(); select(clamp(index + d, 0, items.length - 1)); buttons[index].focus(); });
    });
    if (prev) prev.addEventListener("click", () => { stop(); select(index - 1); });
    if (next) next.addEventListener("click", () => { stop(); select(index + 1); });
    if (play) { play.addEventListener("click", () => (playing ? stop() : start())); if (reduce) play.hidden = true; }
    if (nav) nav.hidden = false;
    stop(); select(0);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver((es) => es.forEach((e) => { visible = e.isIntersecting; if (visible && films[index]) films[index].start(); }), { rootMargin: "50% 0px" }).observe(box);
      if (!reduce && !window.KAYSONS_NO_INTRO) {
        const io = new IntersectionObserver((es) => es.forEach((en) => { if (en.isIntersecting && !seen) { seen = true; io.disconnect(); start(); } }), { threshold: 0.45 });
        io.observe(wrap);
        document.addEventListener("visibilitychange", () => { if (document.hidden) clearTimeout(timer); else if (playing) tick(); });
      }
    }
    window.KAYSONS_ABOUT = { select: (i) => { stop(); select(i); }, start, stop, state: () => ({ index, playing }), films };
  });
})();
