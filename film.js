/* Kaysons — film player. Needs kaysons.js. A film is a folder of numbered frames (assets/film/<name>/000.webp ...), drawn on a canvas.
   scrub(): the scroll moves the film; loop(): it plays by itself while it is on screen. The first and last frame of a scrubbed film
   are replaced by sharper stills while it rests there. Plain images are used, so it also works when the page is opened from a folder. */
(() => {
  "use strict";
  const K = window.KAYSONS;
  if (!K) return;
  const { clamp } = K;
  const tall = () => window.matchMedia("(max-aspect-ratio: 4/5)").matches;
  function film(canvas, o) {
    const g = canvas.getContext("2d", { alpha: false });
    const f = { frames: [], loaded: 0, ready: false, at: 0, want: 0, drawn: null, name: "", n: 0, started: false, ends: [null, null], onready: null };
    const pad = (i) => String(i).padStart(3, "0");
    const load = (src, done) => { const im = new Image(); im.decoding = "async"; im.onload = () => done(im); im.onerror = () => done(null); im.src = src; };
    const cover = (im) => {
      const W = canvas.width, H = canvas.height;
      const low = f.name === o.tall ? o.lowTall : o.low;
      if (low) {      /* seated on the foot of the screen, smaller, on the same black: room for text above */
        const h = Math.min(H * low, W * 0.98 / im.naturalWidth * im.naturalHeight), w = h * im.naturalWidth / im.naturalHeight;
        g.fillStyle = "#000"; g.fillRect(0, 0, W, H); g.drawImage(im, (W - w) / 2, H - h, w, h); return;
      }
      const k = Math.max(W / im.naturalWidth, H / im.naturalHeight), w = im.naturalWidth * k, h = im.naturalHeight * k;
      g.drawImage(im, (W - w) / 2, (H - h) / 2, w, h);
    };
    f.size = () => {
      const d = Math.min(window.devicePixelRatio || 1, 2), w = Math.round(canvas.clientWidth * d), h = Math.round(canvas.clientHeight * d), k = Math.min(1, 2200 / Math.max(w, h, 1));
      const W = Math.max(2, Math.round(w * k)), H = Math.max(2, Math.round(h * k));
      if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; f.drawn = null; }
    };
    const nearest = (i) => { for (let d = 0; d < f.n; d++) { if (f.frames[i - d]) return i - d; if (f.frames[i + d]) return i + d; } return -1; };
    f.draw = (x) => {
      if (!f.ready) return;
      const e = clamp(x, 0, 1), i = nearest(Math.round(e * (f.n - 1)));
      if (i < 0) return;
      const end = e < 0.004 ? f.ends[0] : e > 0.996 ? f.ends[1] : null, im = end || f.frames[i], key = end ? "e" + (e < 0.5 ? 0 : 1) : i;
      if (key === f.drawn) return;
      g.imageSmoothingQuality = "high"; cover(im); f.drawn = key;
    };
    /* a loop is slow footage: neighbouring frames are blended, and the seam is a short dissolve */
    f.blend = (x) => {
      if (!f.ready) return;
      const p = x * f.n, i = Math.floor(p) % f.n, a = f.frames[nearest(i)], b = f.frames[nearest(o.once ? Math.min(i + 1, f.n - 1) : (i + 1) % f.n)], t = p - Math.floor(p);
      if (!a || !b) return;
      g.globalAlpha = 1; cover(a); if (b !== a) { g.globalAlpha = t; cover(b); g.globalAlpha = 1; } f.drawn = null;
    };
    f.start = () => {
      if (f.started) return;
      f.started = true;
      const p = tall() && o.tall, dir = o.base + (p ? o.tall : o.name) + "/"; f.name = p ? o.tall : o.name; f.n = p ? o.tallCount : o.count;
      /* first the first frame, then a coarse pass over the whole film, then everything between */
      const order = [0]; for (const s of [8, 4, 2, 1]) for (let i = 0; i < f.n; i += s) if (!order.includes(i)) order.push(i);
      if (!order.includes(f.n - 1)) order.splice(1, 0, f.n - 1);
      let q = 0;
      const next = () => { const i = order[q++]; if (i === undefined) return; load(dir + pad(i) + ".webp", (im) => { if (im) { f.frames[i] = im; f.loaded++; if (!f.ready) { f.ready = true; f.size(); if (f.onready) f.onready(); } f.drawn = null; } next(); }); };
      for (let k = 0; k < 4; k++) next();
      const ends = p ? [] : o.ends || [];
      ends.forEach((src, i) => { if (src) load(src, (im) => { f.ends[i] = im; f.drawn = null; }); });
    };
    return f;
  }
  window.KFilm = { film, tall };
})();
