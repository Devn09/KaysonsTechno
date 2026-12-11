/* Kaysons — home page scenes. Needs kaysons.js. Without it, or with reduced motion, the page reads as plain sections. */
(() => {
  "use strict";
  const K = window.KAYSONS;
  if (!K) return;
  window.KAYSONS_HOME = true;
  const { $, $$, clamp, lerp, reduce, fine, onFrame, safe } = K;
  const root = document.documentElement;
  const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const pin = !reduce;
  root.classList.toggle("pin-on", pin);
  /* 0 at the moment a pinned section sticks, 1 when it lets go */
  const progressOf = (el, vh) => {
    const r = el.getBoundingClientRect();
    const span = r.height - vh;
    return span > 1 ? clamp(-r.top / span, 0, 1) : 0;
  };

  /* ================= The enclosure: a lens that shows the inside =================
     Two pictures of the same view lie on top of each other. The inner one is clipped to a circle
     that follows the pointer; scrolling opens the circle until the whole enclosure is seen through. */
  safe("lens", () => {
    const hero = $(".hero");
    const stick = $(".hero-stick");
    const box = $(".xr-box");
    if (!hero || !stick || !box) return;
    const hint = $("[data-hint]");
    if (hint) hint.textContent = fine ? hint.dataset.fine : hint.dataset.touch;
    let W = 0, H = 0;
    const measure = () => { W = box.offsetWidth; H = box.offsetHeight; };
    measure();
    window.addEventListener("resize", measure);
    window.addEventListener("load", measure);
    /* write a style value only when it has changed */
    const last = {};
    const setVar = (name, value) => { if (last[name] !== value) { last[name] = value; box.style.setProperty(name, value); } };
    let x = W * (reduce ? 0.56 : 0.5), y = H * 0.42, px = x, py = y, hover = false;
    if (fine) {
      stick.addEventListener("pointermove", (event) => {
        const b = box.getBoundingClientRect();
        px = event.clientX - b.left; py = event.clientY - b.top; hover = true;
      }, { passive: true });
      stick.addEventListener("pointerleave", () => { hover = false; });
    }
    const start = performance.now() + K.readyDelay + 500;
    onFrame(({ vh, t, dt }) => {
      if (document.hidden || hero.getBoundingClientRect().bottom < 0) return;
      if (box.offsetWidth !== W) measure();
      const p = pin ? progressOf(hero, vh) : 0;
      const grow = ease(clamp((p - 0.08) / 0.62, 0, 1));
      const arrive = ease(clamp((t * 1000 - start) / 900, 0, 1));
      /* at rest the lens drifts slowly over the cover; with reduced motion it stays in one place */
      const restX = reduce ? W * 0.56 : W * (0.5 + 0.12 * Math.sin(t * 0.45));
      const restY = reduce ? H * 0.42 : H * (0.42 + 0.16 * Math.sin(t * 0.33 + 1.2));
      const k = reduce && !hover ? 1 : 1 - Math.exp(-dt * (hover ? 14 : 2.6));
      x += ((hover ? px : restX) - x) * k;
      y += ((hover ? py : restY) - y) * k;
      const base = W * (fine ? 0.15 : 0.2) * arrive;
      const full = Math.hypot(Math.max(x, W - x), Math.max(y, H - y)) + 2;
      setVar("--lx", x.toFixed(1) + "px");
      setVar("--ly", y.toFixed(1) + "px");
      setVar("--lr", lerp(base, full, grow).toFixed(1) + "px");
      setVar("--lo", (clamp(1 - grow * 2.4, 0, 1) * arrive).toFixed(3));
      setVar("--ln", clamp((p - 0.7) / 0.16, 0, 1).toFixed(3));
    }, true);
  });

  if (!pin) return;

  /* ================= Statement: the sentence fills in while it is held ================= */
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

  /* ================= Product groups: vertical scroll becomes sideways travel ================= */
  safe("groups", () => {
    const section = $(".hz");
    const track = $("[data-hz]");
    if (!section || !track) return;
    const bar = $(".hz-bar i");
    const countEl = $(".hz-count b");
    const groups = track.children.length - 1;
    let dist = 0, shown = 0;
    const measure = () => {
      const last = track.lastElementChild;
      const pad = parseFloat(getComputedStyle(track).paddingLeft) || 0;
      const total = last.offsetLeft + last.offsetWidth + pad;
      dist = Math.max(0, total - track.clientWidth);
      section.style.setProperty("--hz-dist", dist.toFixed(0) + "px");
    };
    measure();
    window.addEventListener("resize", measure);
    window.addEventListener("load", measure);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure);
    onFrame(({ vh }) => {
      const r = section.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      const p = progressOf(section, vh);
      const x = -p * dist;
      track.style.transform = `translate3d(${x.toFixed(1)}px, 0, 0)`;
      if (bar) bar.style.setProperty("--hp", p.toFixed(4));
      const index = clamp(Math.round(p * (groups - 1)) + 1, 1, groups);
      if (countEl && index !== shown) { shown = index; countEl.textContent = String(index).padStart(2, "0"); }
    });
  });
})();
