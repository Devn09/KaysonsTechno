/* Kaysons — home page. Needs kaysons.js and film.js. The scroll plays the films; the lines of text come and go with them. */
(() => {
  "use strict";
  const K = window.KAYSONS, F = window.KFilm;
  if (!K || !F) return;
  const { $, $$, clamp, reduce, fine, onFrame, safe } = K, root = document.documentElement;
  const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  safe("films", () => {
    const secs = $$(".film[data-film]");
    if (reduce || !secs.length || !document.createElement("canvas").getContext("2d")) return;
    root.classList.add("film-on");
    const films = secs.map((el) => {
      const d = el.dataset, pin = $(".film-pin", el), canvas = document.createElement("canvas");
      canvas.setAttribute("aria-hidden", "true"); pin.insertBefore(canvas, $(".film-still", pin).nextSibling);
      const f = F.film(canvas, { base: "assets/film/", name: d.film, count: +d.frames, tall: d.tall, tallCount: +d.tallCount, low: +(d.low || 0), lowTall: +(d.lowTall || 0), ends: (d.ends || "").split(",").map((x) => x.trim()) });
      f.onready = () => { f.draw(f.at); el.classList.add("is-live"); };
      const texts = $$(".t[data-in], .shade, .hint", pin).map((t) => ({ t, w: (t.dataset.at || "0,0,1,1").split(",").map(Number), o: null }));
      return { el, f, texts, from: +(d.from || 0), to: +(d.to || 1) };
    });
    const place = (s, vh, dt, snap) => {
      const r = s.el.getBoundingClientRect(), near = r.top < vh * 2.2 && r.bottom > -vh * 1.2;
      if (near) s.f.start();
      const p = clamp(-r.top / Math.max(1, r.height - vh), 0, 1), want = clamp((p - s.from) / (s.to - s.from), 0, 1);
      s.f.at = snap ? want : s.f.at + (want - s.f.at) * (1 - Math.exp(-dt * 11)); if (Math.abs(want - s.f.at) < 0.0008) s.f.at = want;
      if (r.top < vh && r.bottom > 0) { s.f.size(); s.f.draw(s.f.at); }
      for (const x of s.texts) {
        const o = Math.round(Math.min(smooth(x.w[0], x.w[1], p), 1 - smooth(x.w[2], x.w[3], p)) * 100) / 100;
        const v = x.w[1] <= 0 ? Math.round((1 - smooth(x.w[2], x.w[3], p)) * 100) / 100 : o;
        if (v !== x.o) { x.o = v; x.t.style.setProperty("--o", v); x.t.classList.toggle("is-off", v < 0.02); }
      }
      s.p = p;
    };
    films.forEach((s) => place(s, window.innerHeight, 0.02, true));
    onFrame(({ vh, dt }) => films.forEach((s) => place(s, vh, dt)), true);
    window.KAYSONS_FILMS = films;
    window.KAYSONS_FILM_SNAP = () => films.forEach((s) => place(s, window.innerHeight, 0.02, true));

    /* with a mouse, moving over the enclosure on the first screen looks inside it */
    const lens = $(".lens");
    if (lens && fine) {
      const img = $("img", lens), hero = lens.closest(".film-pin"), s0 = films[0]; let r = 0, want = 0, x = 0, y = 0;
      img.src = img.dataset.src;
      const hit = () => { const w = hero.clientWidth, h = hero.clientHeight, k = Math.max(w / 1600, h / 900), ix = (x - w / 2) / k + 800, iy = (y - h / 2) / k + 450; return ix > 500 && ix < 1110 && iy > 340; };
      hero.addEventListener("pointermove", (ev) => {
        if (ev.pointerType !== "mouse") return;
        const b = hero.getBoundingClientRect(); x = ev.clientX - b.left; y = ev.clientY - b.top;
        want = s0.p < 0.02 && hit() && !ev.target.closest("a") ? 1 : 0;
        lens.style.setProperty("--lx", x + "px"); lens.style.setProperty("--ly", y + "px");
      }, { passive: true });
      hero.addEventListener("pointerleave", () => { want = 0; });
      onFrame(({ dt, vh }) => {
        if (s0.p > 0.02) want = 0;
        r += (want - r) * (1 - Math.exp(-dt * 11)); if (r < 0.004) r = 0;
        const on = r > 0 && img.complete && img.naturalWidth > 0;
        if (on !== lens._on) { lens._on = on; lens.classList.toggle("on", on); }
        if (on) lens.style.setProperty("--lr", (r * vh * 0.165).toFixed(1) + "px");
      }, true);
    }
  });
})();
