/* Kaysons — home page scenes. Needs kaysons.js. Without it, or with reduced motion, the page reads as plain sections. */
(() => {
  "use strict";
  const K = window.KAYSONS;
  if (!K) return;
  window.KAYSONS_HOME = true;
  const { $, $$, clamp, lerp, reduce, fine, onFrame, safe, state } = K;
  const root = document.documentElement;
  const rand = Math.random;
  const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const pin = !reduce;
  root.classList.toggle("pin-on", pin);
  /* 0 at the moment a pinned section sticks, 1 when it lets go */
  const progressOf = (el, vh) => {
    const r = el.getBoundingClientRect();
    const span = r.height - vh;
    return span > 1 ? clamp(-r.top / span, 0, 1) : 0;
  };
  const headerHeight = () => parseFloat(getComputedStyle(root).getPropertyValue("--header")) || 84;

  /* ================= The enclosure ================= */
  safe("hero", () => {
    const hero = $(".hero");
    const stick = $(".hero-stick");
    const canvas = $(".hero-canvas");
    const ctx = canvas && canvas.getContext && canvas.getContext("2d");
    if (!hero || !ctx) return;
    root.classList.add("scene-on");
    const touch = !fine;
    const hint = $(".hud-hint");
    const counter = $("[data-ignitions]");
    const heroB = $(".hero-b");
    const say = (text) => { if (hint) hint.textContent = text; };
    say(touch ? "Tap to ignite" : "Click to ignite");

    let W = 0, H = 0, dpr = 1, top = 84;
    const box = { x: 0, y: 0, w: 1, h: 1, r: 22, k: 1 };
    let fw = 1, fh = 1;
    const fullBox = () => { const m = W < 900 ? 12 : 16; return { x: m, y: top, w: W - 2 * m, h: H - top - m, r: 22 }; };
    const smallBox = () => { const w = clamp(W * 0.24, 190, 360); const h = w * 0.66; return { x: (W - w) / 2, y: Math.max(top + 14, H * (W < 900 ? 0.15 : 0.17)), w, h, r: 12 }; };
    const setBox = (e) => {
      const a = fullBox(), b = smallBox();
      box.x = lerp(a.x, b.x, e); box.y = lerp(a.y, b.y, e); box.w = lerp(a.w, b.w, e); box.h = lerp(a.h, b.h, e); box.r = lerp(a.r, b.r, e);
      fw = a.w; fh = a.h; box.k = box.w / a.w;
    };
    const resize = () => {
      dpr = Math.min(window.devicePixelRatio || 1, touch ? 1.5 : 1.75);
      W = stick.clientWidth; H = stick.clientHeight; top = headerHeight();
      canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    };

    /* particles live in box coordinates (0..1); speeds are pixels per second at full size */
    const MAXP = touch ? 640 : 1500;
    const AMBIENT = touch ? 46 : 110;
    const P = [];
    const heat = [new Float32Array(40), new Float32Array(40), new Float32Array(40), new Float32Array(40)];
    const rings = [];
    let flash = 0, flashX = 0.5, flashY = 0.5, shake = 0, count = 0, nextAuto = 0, e = 0;
    let pointerX = -1, pointerY = -1, clientX = -1, clientY = -1, lastEmit = 0;

    const add = (x, y, vx, vy, life, size, amb) => {
      if (P.length >= MAXP) { const i = P.findIndex((p) => !p.amb); if (i < 0) return; P[i] = P[P.length - 1]; P.pop(); }
      P.push({ x, y, px: x, py: y, vx, vy, life, max: life, size, amb: !!amb, seed: rand() * 6.28 });
    };
    const addAmbient = () => add(rand(), rand(), (rand() - 0.5) * 30, (rand() - 0.5) * 30, 4 + rand() * 6, 1.2 + rand() * 1.8, true);
    const crackles = [];
    const LINES = { 5: "Keep trying.", 10: "Still contained.", 20: "It was built for this.", 40: "Nothing gets out." };
    const ignite = (nx, ny, power) => {
      const n = Math.round((touch ? 250 : 600) * power);
      for (let i = 0; i < n; i += 1) {
        const a = rand() * 6.2832;
        const sp = (80 + Math.pow(rand(), 2.3) * 1650) * (0.55 + 0.45 * power);
        add(nx, ny, Math.cos(a) * sp, Math.sin(a) * sp, 0.6 + rand() * 1.8, 1 + rand() * 2);
      }
      flash = Math.min(1.5, flash + power); flashX = nx; flashY = ny;
      shake = Math.min(1.2, shake + power);
      rings.push({ x: nx, y: ny, t: 0 });
      count += 1;
      if (counter) counter.textContent = String(count).padStart(3, "0");
      if (LINES[count]) say(LINES[count]);
      if (power >= 0.9) {
        for (let i = 0; i < 4; i += 1) crackles.push({ at: state.t + 0.12 + rand() * 0.8, x: clamp(nx + (rand() - 0.5) * 0.5, 0.06, 0.94), y: clamp(ny + (rand() - 0.5) * 0.5, 0.08, 0.92) });
        stick.classList.remove("bang"); void stick.offsetWidth; stick.classList.add("bang");
      }
    };
    const crackle = (x, y) => {
      for (let i = 0; i < (touch ? 22 : 44); i += 1) {
        const a = rand() * 6.2832, sp = 60 + Math.pow(rand(), 2) * 700;
        add(x, y, Math.cos(a) * sp, Math.sin(a) * sp, 0.3 + rand() * 0.9, 1 + rand() * 1.4);
      }
      flash = Math.min(1.5, flash + 0.16); flashX = x; flashY = y;
    };
    const hit = (side, pos, p) => {
      const speed = Math.hypot(p.vx, p.vy);
      const energy = clamp(speed / 900, 0, 1) * (p.life / p.max);
      if (!p.amb && energy > 0.04) {
        const cells = heat[side];
        const i = clamp(Math.floor(pos * cells.length), 0, cells.length - 1);
        cells[i] = Math.min(1.7, cells[i] + energy * 0.6);
        if (i > 0) cells[i - 1] = Math.min(1.7, cells[i - 1] + energy * 0.22);
        if (i < cells.length - 1) cells[i + 1] = Math.min(1.7, cells[i + 1] + energy * 0.22);
      }
      p.life *= 0.84;
    };

    const update = (dt) => {
      const drag = Math.exp(-dt * 1.45);
      for (let i = P.length - 1; i >= 0; i -= 1) {
        const p = P[i];
        p.px = p.x; p.py = p.y;
        if (p.amb) {
          p.vx += (rand() - 0.5) * 70 * dt; p.vy += (rand() - 0.5) * 70 * dt - 6 * dt;
          p.vx *= 0.992; p.vy *= 0.992;
        } else {
          p.vx *= drag; p.vy = p.vy * drag + 240 * dt;
        }
        p.x += (p.vx * dt) / fw; p.y += (p.vy * dt) / fh;
        if (p.x < 0) { p.x = -p.x; p.vx = -p.vx * 0.42; hit(3, p.y, p); }
        else if (p.x > 1) { p.x = 2 - p.x; p.vx = -p.vx * 0.42; hit(1, p.y, p); }
        if (p.y < 0) { p.y = -p.y; p.vy = -p.vy * 0.42; hit(0, p.x, p); }
        else if (p.y > 1) { p.y = 2 - p.y; p.vy = -p.vy * 0.36; hit(2, p.x, p); }
        p.x = clamp(p.x, 0, 1); p.y = clamp(p.y, 0, 1);
        p.life -= dt;
        if (p.life <= 0) {
          if (p.amb) { p.x = p.px = rand(); p.y = p.py = rand(); p.life = p.max = 4 + rand() * 6; }
          else { P[i] = P[P.length - 1]; P.pop(); }
        }
      }
      const cool = Math.exp(-dt * 2.3);
      for (const cells of heat) for (let i = 0; i < cells.length; i += 1) cells[i] *= cool;
      flash *= Math.exp(-dt * 4.6);
      shake *= Math.exp(-dt * 7);
      for (let i = rings.length - 1; i >= 0; i -= 1) { rings[i].t += dt / 0.7; if (rings[i].t >= 1) rings.splice(i, 1); }
    };

    const boxPath = () => {
      const { x, y, w, h } = box;
      const r = Math.min(box.r, w / 2, h / 2);
      ctx.beginPath();
      ctx.moveTo(x + r, y);
      ctx.arcTo(x + w, y, x + w, y + h, r);
      ctx.arcTo(x + w, y + h, x, y + h, r);
      ctx.arcTo(x, y + h, x, y, r);
      ctx.arcTo(x, y, x + w, y, r);
      ctx.closePath();
    };
    const BUCKETS = [
      { min: 0.7, color: "255,246,222", width: 2.9, alpha: 1 },
      { min: 0.44, color: "255,196,96", width: 2.5, alpha: 0.95 },
      { min: 0.2, color: "255,106,31", width: 2.1, alpha: 0.88 },
      { min: -1, color: "214,26,26", width: 1.7, alpha: 0.62 },
    ];
    const draw = (t) => {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      const amp = shake * 9 * (1 - e);
      if (amp > 0.2) ctx.translate((rand() - 0.5) * amp, (rand() - 0.5) * amp);
      const scale = clamp(box.k * 1.15, 0.42, 1);

      ctx.save();
      boxPath();
      ctx.clip();
      /* a little standing warmth at the floor of the box */
      const warm = ctx.createLinearGradient(0, box.y + box.h * 0.45, 0, box.y + box.h);
      warm.addColorStop(0, "rgba(225,6,19,0)");
      warm.addColorStop(1, "rgba(225,6,19,0.11)");
      ctx.fillStyle = warm;
      ctx.fillRect(box.x, box.y, box.w, box.h);
      if (flash > 0.01) {
        const fx = box.x + flashX * box.w, fy = box.y + flashY * box.h;
        const g = ctx.createRadialGradient(fx, fy, 0, fx, fy, Math.max(box.w, box.h) * 0.85);
        g.addColorStop(0, `rgba(255,224,170,${Math.min(0.75, 0.55 * flash)})`);
        g.addColorStop(0.3, `rgba(255,120,40,${Math.min(0.4, 0.24 * flash)})`);
        g.addColorStop(1, "rgba(225,6,19,0)");
        ctx.fillStyle = g;
        ctx.fillRect(box.x, box.y, box.w, box.h);
      }
      ctx.globalCompositeOperation = "lighter";
      for (const ring of rings) {
        const radius = ease(ring.t) * Math.max(box.w, box.h) * 1.05;
        ctx.beginPath();
        ctx.arc(box.x + ring.x * box.w, box.y + ring.y * box.h, radius, 0, 6.2832);
        ctx.strokeStyle = `rgba(255,190,120,${(1 - ring.t) * 0.55})`;
        ctx.lineWidth = (1 - ring.t) * 10 * scale + 1;
        ctx.stroke();
      }
      ctx.lineCap = "round";
      for (let b = 0; b < BUCKETS.length; b += 1) {
        const bucket = BUCKETS[b];
        const upper = b === 0 ? 2 : BUCKETS[b - 1].min;
        ctx.beginPath();
        let any = false;
        for (const p of P) {
          if (p.amb) continue;
          const temp = p.life / p.max;
          if (temp < bucket.min || temp >= upper) continue;
          ctx.moveTo(box.x + p.px * box.w, box.y + p.py * box.h);
          ctx.lineTo(box.x + p.x * box.w + 0.01, box.y + p.y * box.h);
          any = true;
        }
        if (!any) continue;
        ctx.strokeStyle = `rgba(${bucket.color},${bucket.alpha * 0.2})`;
        ctx.lineWidth = bucket.width * 4 * scale;
        ctx.stroke();
        ctx.strokeStyle = `rgba(${bucket.color},${bucket.alpha})`;
        ctx.lineWidth = bucket.width * scale;
        ctx.stroke();
      }
      /* slow embers */
      for (const p of P) {
        if (!p.amb) continue;
        const life = p.life / p.max;
        const a = Math.sin(life * 3.1416) * (0.55 + 0.4 * Math.sin(t * 5 + p.seed));
        if (a <= 0.02) continue;
        const s = p.size * scale, ex = box.x + p.x * box.w, ey = box.y + p.y * box.h;
        ctx.fillStyle = `rgba(255,${110 + Math.round(70 * life)},40,${(a * 0.16).toFixed(3)})`;
        ctx.fillRect(ex - s * 2.5, ey - s * 2.5, s * 5, s * 5);
        ctx.fillStyle = `rgba(255,${150 + Math.round(70 * life)},70,${Math.min(1, a).toFixed(3)})`;
        ctx.fillRect(ex - s / 2, ey - s / 2, s, s);
      }
      ctx.restore();

      /* the wall glows where it is struck, and holds */
      ctx.globalCompositeOperation = "lighter";
      ctx.lineCap = "round";
      const inset = Math.min(box.r, box.w / 2, box.h / 2);
      let total = 0;
      for (let side = 0; side < 4; side += 1) {
        const cells = heat[side];
        const horizontal = side === 0 || side === 2;
        const length = (horizontal ? box.w : box.h) - inset * 2;
        for (let i = 0; i < cells.length; i += 1) {
          const h = cells[i];
          total += h;
          if (h < 0.03) continue;
          const a0 = inset + (i / cells.length) * length, a1 = inset + ((i + 1) / cells.length) * length;
          let x0, y0, x1, y1;
          if (side === 0) { x0 = box.x + a0; x1 = box.x + a1; y0 = y1 = box.y; }
          else if (side === 2) { x0 = box.x + a0; x1 = box.x + a1; y0 = y1 = box.y + box.h; }
          else if (side === 1) { y0 = box.y + a0; y1 = box.y + a1; x0 = x1 = box.x + box.w; }
          else { y0 = box.y + a0; y1 = box.y + a1; x0 = x1 = box.x; }
          const hh = Math.min(1, h);
          ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1);
          ctx.strokeStyle = `rgba(255,${110 + Math.round(100 * hh)},${30 + Math.round(60 * hh)},${0.14 * hh})`;
          ctx.lineWidth = (10 + 20 * hh) * scale;
          ctx.stroke();
          ctx.strokeStyle = `rgba(255,${150 + Math.round(90 * hh)},${70 + Math.round(110 * hh)},${hh})`;
          ctx.lineWidth = 1.5 + 3 * hh * scale;
          ctx.stroke();
        }
      }
      ctx.globalCompositeOperation = "source-over";
      const glow = clamp(flash * 0.8 + total / 60, 0, 1);
      if (e > 0.35 && glow > 0.02) { ctx.shadowColor = `rgba(255,106,31,${0.75 * glow})`; ctx.shadowBlur = 34 * glow; }
      boxPath();
      ctx.strokeStyle = `rgba(255,255,255,${Math.min(1, 0.46 + 0.5 * flash)})`;
      ctx.lineWidth = 1.5 + e * 0.7;
      ctx.stroke();
      ctx.shadowBlur = 0;
    };

    resize();
    setBox(0);
    for (let i = 0; i < AMBIENT; i += 1) addAmbient();

    if (reduce) {
      for (let i = 0; i < 90; i += 1) add(rand(), 0.2 + rand() * 0.8, 0, 0, 1, 1 + rand() * 2);
      P.forEach((p) => { p.life = p.max * rand(); p.px = p.x - 0.004; p.py = p.y + 0.006; });
      draw(0);
      window.addEventListener("resize", () => { resize(); setBox(0); draw(0); });
      return;
    }

    window.addEventListener("resize", resize);
    stick.addEventListener("click", (event) => {
      if (event.target.closest("a, button")) return;
      const r = canvas.getBoundingClientRect();
      const nx = (event.clientX - r.left - box.x) / box.w, ny = (event.clientY - r.top - box.y) / box.h;
      if (nx < 0 || nx > 1 || ny < 0 || ny > 1) return;
      ignite(nx, ny, 1.1);
      nextAuto = state.t + 7;
    });
    if (fine) stick.addEventListener("pointermove", (event) => {
      const r = canvas.getBoundingClientRect();
      clientX = event.clientX; clientY = event.clientY;
      pointerX = (clientX - r.left - box.x) / box.w; pointerY = (clientY - r.top - box.y) / box.h;
      const inside = pointerX > 0 && pointerX < 1 && pointerY > 0 && pointerY < 1;
      if (inside && box.k > 0.45 && state.t - lastEmit > 0.018) {
        lastEmit = state.t;
        for (let i = 0; i < 2; i += 1) add(pointerX, pointerY, (rand() - 0.5) * 220, (rand() - 0.6) * 220, 0.35 + rand() * 0.6, 1 + rand());
      }
    }, { passive: true });

    nextAuto = performance.now() / 1000 + K.readyDelay / 1000 + 0.25;
    onFrame(({ vh, dt, t }) => {
      const rect = hero.getBoundingClientRect();
      if (rect.bottom < -40 || document.hidden) return;
      if (stick.clientWidth !== W || stick.clientHeight !== H) resize();
      const p = pin ? progressOf(hero, vh) : 0;
      e = ease(clamp(p / 0.62, 0, 1));
      setBox(e);
      const pa = 1 - clamp(p / 0.2, 0, 1), pb = clamp((p - 0.5) / 0.22, 0, 1);
      stick.style.setProperty("--pa", pa.toFixed(3));
      stick.style.setProperty("--pb", pb.toFixed(3));
      stick.style.setProperty("--pc", (1 - clamp(p / 0.06, 0, 1)).toFixed(3));
      if (heroB) heroB.classList.toggle("is-live", pb > 0.6);
      if (fine && clientX >= 0) {
        const cr = canvas.getBoundingClientRect();
        const ix = (clientX - cr.left - box.x) / box.w, iy = (clientY - cr.top - box.y) / box.h;
        const label = ix > 0 && ix < 1 && iy > 0 && iy < 1 ? "Ignite" : "";
        if (stick.getAttribute("data-cursor") !== label) stick.setAttribute("data-cursor", label);
      }
      const small = e > 0.5;
      if (t > nextAuto) {
        ignite(0.26 + rand() * 0.48, 0.3 + rand() * 0.36, small ? 0.7 : 1);
        nextAuto = t + (small ? 1.5 + rand() * 1.4 : 4 + rand() * 2.6);
      }
      for (let i = crackles.length - 1; i >= 0; i -= 1) { if (t >= crackles[i].at) { crackle(crackles[i].x, crackles[i].y); crackles.splice(i, 1); } }
      /* seen from outside, the box never goes quiet */
      if (small) {
        let n = 60 * dt * e;
        while (n > 0) { if (n >= 1 || rand() < n) { const a = rand() * 6.2832, sp = 150 + rand() * 800; add(0.15 + rand() * 0.7, 0.2 + rand() * 0.6, Math.cos(a) * sp, Math.sin(a) * sp, 0.3 + rand() * 0.7, 1 + rand() * 1.5); } n -= 1; }
      }
      update(dt);
      draw(t);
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
    onFrame(({ vh }) => {
      const r = section.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      const approach = clamp((vh - r.top) / vh, 0, 1) * 0.18;
      const lit = Math.round(clamp(approach + progressOf(section, vh) * 1.05, 0, 1) * spans.length);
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
    let dist = 0, stepSize = 1, shown = 0;
    const measure = () => {
      const last = track.lastElementChild;
      const pad = parseFloat(getComputedStyle(track).paddingLeft) || 0;
      const total = last.offsetLeft + last.offsetWidth + pad;
      dist = Math.max(0, total - track.clientWidth);
      const first = track.firstElementChild;
      stepSize = first.offsetWidth + (parseFloat(getComputedStyle(track).columnGap) || 0);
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
      const index = clamp(Math.round(-x / stepSize) + 1, 1, groups);
      if (countEl && index !== shown) { shown = index; countEl.textContent = String(index).padStart(2, "0"); }
    });
  });

  /* ================= Nameplate: one part of the marking at a time ================= */
  safe("nameplate", () => {
    const section = $(".dec");
    if (!section) return;
    const mark = $(".dec-mark");
    const tokens = $$(".dec-mark span");
    const items = $$(".dec-list li");
    let current = -1;
    const place = () => {
      const token = tokens[Math.max(0, current)];
      if (!token) return;
      mark.style.setProperty("--lx", token.offsetLeft + "px");
      mark.style.setProperty("--lw", (token.offsetWidth / 100).toFixed(3));
    };
    const show = (index) => {
      if (index === current) return;
      current = index;
      tokens.forEach((el, i) => el.classList.toggle("on", i === index));
      items.forEach((el, i) => el.classList.toggle("on", i === index));
      place();
    };
    show(0);
    window.addEventListener("resize", place);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(place);
    onFrame(({ vh }) => {
      const r = section.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      show(clamp(Math.floor(progressOf(section, vh) * tokens.length * 0.999), 0, tokens.length - 1));
    });
  });

  /* ================= The works: a frame that opens to fill the screen ================= */
  safe("works", () => {
    const section = $(".works");
    const stick = $(".works-stick");
    if (!section || !stick) return;
    onFrame(({ vh, vw }) => {
      const r = section.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      const p = progressOf(section, vh);
      const open = ease(clamp(p / 0.58, 0, 1));
      const narrow = vw < 900;
      stick.style.setProperty("--wy", lerp(narrow ? 30 : 24, 0, open).toFixed(2) + "%");
      stick.style.setProperty("--wx", lerp(narrow ? 12 : 31, 0, open).toFixed(2) + "%");
      stick.style.setProperty("--wr", lerp(18, 0, open).toFixed(1) + "px");
      stick.style.setProperty("--wo", clamp((p - 0.52) / 0.24, 0, 1).toFixed(3));
      section.classList.toggle("is-open", open > 0.97);
    });
  });
})();
