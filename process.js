/* Kaysons — the five process scenes of the About page. Needs stage.js.
   Each scene is a short loop: frame(t) places the parts for the second t, back() and front() draw what is not solid
   (the grid of the drawing screen, dimensions, light on hot metal, chips, powder) on a flat canvas behind or before the model. */
(function () {
  "use strict";
  const S = window.KStage;
  if (!S) return;
  const { ident, mul, trans, rotAxis } = S.mat, smooth = S.smooth;
  const DEG = Math.PI / 180, X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1];
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t;
  const scaleY = (h) => { const m = ident(); m[5] = h; return m; };
  const LAY = rotAxis(X, -90 * DEG);                 /* the enclosure on its back, opening upwards */
  const at = (x, y, z, ax, a) => (ax ? mul(trans(x, y, z), rotAxis(ax, a * DEG)) : trans(x, y, z));
  /* a repeatable random number for particle n */
  const rnd = (n) => { const v = Math.sin(n * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
  const SHELL = { body: true, cover: true, bolt: true, devices: true, entries: true };
  const FONT = '500 13px Barlow, "Segoe UI", Arial, sans-serif';

  function glow(g, p, r, colour, a) {
    if (a <= 0.003) return;
    const k = r * p[2], q = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], k);
    q.addColorStop(0, `rgba(${colour},${a})`); q.addColorStop(0.35, `rgba(${colour},${a * 0.38})`); q.addColorStop(1, `rgba(${colour},0)`);
    g.fillStyle = q; g.beginPath(); g.arc(p[0], p[1], k, 0, 7); g.fill();
  }
  function line(g, pts, colour, w, dash) {
    g.strokeStyle = colour; g.lineWidth = w || 1; g.setLineDash(dash || []); g.beginPath();
    pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke(); g.setLineDash([]);
  }

  /* ---- design: the enclosure on the design screen, cut open by a moving section plane, with its overall dimensions ---- */
  const design = {
    dur: 9, hour: "night", yaw: -34, pitch: 14, sway: 0.25, box: [[-215, -262, -190], [190, 212, 80]], models: ["kjc"],
    plane(t) { return mix(170, -52, smooth(1.0, 3.6, t)) + mix(0, 222, smooth(6.2, 8.4, t)); },
    frame(t) { const x = this.plane(t); return { sets: [{ model: "kjc", groups: SHELL, lit: 0.15, clip: x < 168 ? [1, 0, 0, x] : null }, { model: "kjc", groups: { plate: true }, lit: 0.6 }] }; },
    back(g, P) {
      const y = -262, c = "rgba(150,190,214,";
      for (let i = -8; i <= 8; i++) {
        const a = i % 4 === 0 ? 0.30 : 0.13, k = i * 45;
        line(g, [P(k, y, -360), P(k, y, 360)], c + a + ")", 1); line(g, [P(-360, y, k), P(360, y, k)], c + a + ")", 1);
      }
    },
    front(g, P, t, w, h) {
      const x = this.plane(t), on = smooth(170, 150, x);
      if (on > 0.01) {
        const q = [[x, -250, -188], [x, 205, -188], [x, 205, 62], [x, -250, 62]].map((v) => P(v[0], v[1], v[2]));
        g.beginPath(); q.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath();
        g.fillStyle = `rgba(120,190,225,${0.10 * on})`; g.fill(); line(g, q.concat([q[0]]), `rgba(150,212,240,${0.75 * on})`, 1.25);
      }
      const k = smooth(0.15, 1.1, t) * (1 - smooth(8.4, 9, t)), c = `rgba(226,236,241,${0.85 * k})`, thin = `rgba(226,236,241,${0.4 * k})`;
      const dim = (a, b, off, text) => {
        const A = P(a[0], a[1], a[2]), B = P(b[0], b[1], b[2]), A2 = P(a[0] + off[0], a[1] + off[1], a[2]), B2 = P(b[0] + off[0], b[1] + off[1], b[2]);
        line(g, [A, [mix(A[0], A2[0], 1.1), mix(A[1], A2[1], 1.1)]], thin, 1); line(g, [B, [mix(B[0], B2[0], 1.1), mix(B[1], B2[1], 1.1)]], thin, 1); line(g, [A2, B2], c, 1.1);
        const an = Math.atan2(B2[1] - A2[1], B2[0] - A2[0]);
        [[A2, an], [B2, an + Math.PI]].forEach(([p, r]) => { g.fillStyle = c; g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(p[0] + Math.cos(r - 0.17) * 10, p[1] + Math.sin(r - 0.17) * 10); g.lineTo(p[0] + Math.cos(r + 0.17) * 10, p[1] + Math.sin(r + 0.17) * 10); g.fill(); });
        const m = [(A2[0] + B2[0]) / 2, (A2[1] + B2[1]) / 2]; let r = an; if (r > Math.PI / 2 + 0.01) r -= Math.PI; if (r < -Math.PI / 2 - 0.01) r += Math.PI;
        g.save(); g.translate(m[0], m[1]); g.rotate(r); g.font = FONT; g.textAlign = "center"; const tw = g.measureText(text).width;
        g.fillStyle = `rgba(22,31,38,${k})`; g.fillRect(-tw / 2 - 5, -9, tw + 10, 18); g.fillStyle = c; g.textBaseline = "middle"; g.fillText(text, 0, 0.5); g.restore();
      };
      dim([-140.5, 188, 20], [140.5, 188, 20], [0, 34], "281"); dim([-140.5, -188, 20], [-140.5, 188, 20], [-46, 0], "376");
      /* the axes of the drawing screen */
      const o = [w * 0.07 + 8, h * 0.93 - 8], V = P(0, 0, 0);
      [[X, "224,86,78", "X"], [Y, "112,190,120", "Y"], [Z, "104,150,226", "Z"]].forEach(([d, col, n]) => {
        const q = P(d[0] * 60, d[1] * 60, d[2] * 60), dx = q[0] - V[0], dy = q[1] - V[1], l = 34 / (60 * V[2]);
        line(g, [o, [o[0] + dx * l, o[1] + dy * l]], `rgb(${col})`, 1.75); g.fillStyle = `rgb(${col})`; g.font = '600 11px Barlow, Arial, sans-serif'; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(n, o[0] + dx * l * 1.32, o[1] + dy * l * 1.32);
      });
    }
  };

  /* ---- cast: the ladle pours, the upper flask lifts, the raw casting comes out ---- */
  const CUP = [-96, 40];                              /* pouring cup: x, and the height of its rim (world) */
  const cast = {
    dur: 11, hour: "dusk", yaw: 30, pitch: 21, sway: 0.2, box: [[-250, -228, -262], [262, 262, 262]], models: ["kjc", "tools"],
    pour(t) { return smooth(0.9, 1.7, t) * (1 - smooth(4.3, 4.9, t)); },
    frame(t) {
      const tilt = 10 + 46 * smooth(0.2, 1.6, t) - 46 * smooth(4.3, 5.2, t), away = smooth(4.9, 6.6, t), lipX = CUP[0] + 10 + 820 * away * away, lipY = CUP[1] + 92 + 420 * away;
      const lad = at(lipX, lipY, 0, Z, tilt), tr = mul(lad, trans(86, -38, 0)), flow = this.pour(t), top = lipY - 4, foot = CUP[1] - 9;
      const lift = smooth(5.7, 7.4, t), rise = smooth(6.7, 8.9, t);
      const g = { drag: trans(0, -222, 0), ladle: lad, "ladle melt": mul(lad, mul(at(86, -22, 0, Z, -tilt * 0.3), trans(-86, 14, 0))), bail: trans(tr[12], tr[13], 0) };
      if (lift < 0.995) { g.cope = trans(0, -92 + 640 * lift, 0); if (t > 1.2) { const f = smooth(1.2, 1.9, t); g["cup melt"] = trans(0, -92 + 640 * lift + mix(126.6, 134, f), 0); } if (t > 3.4) g["riser melt"] = trans(0, -92 + 640 * lift + mix(126, 130.6, smooth(3.4, 4.3, t)), 0); }
      if (flow > 0.02) { const u = smooth(0.9, 1.35, t), v = smooth(4.4, 4.95, t), a = mix(top, foot, v), b = mix(top, foot, u), m = trans(lipX - 6, b, 0); if (a - b > 1) { m[5] = a - b; m[0] = m[10] = 0.55 + 0.45 * flow; m[13] = b + (a - b); g.stream = m; } }
      const sets = [{ model: "tools", groups: g }];
      if (rise > 0.001) sets.push({ model: "kjc", m: mul(trans(0, -92 + 196 * rise, 0), LAY), groups: { body: true }, raw: 1, hot: 0.42 * (1 - smooth(7.2, 10.4, t)), lit: 1 });
      return { sets, flow, lipX, top, foot, lift, rise };
    },
    front(g, P, t, w, h, f) {
      g.globalCompositeOperation = "lighter";
      const flick = 0.92 + 0.08 * Math.sin(t * 23) * Math.sin(t * 9.1);
      glow(g, P(f.lipX + 66, f.top - 4, 0), 120, "255,140,50", 0.22 * flick * (1 - 0.6 * smooth(6, 6.4, t)));
      if (f.flow > 0.02) { glow(g, P(f.lipX - 6, (f.top + f.foot) / 2, 0), 95, "255,140,50", 0.26 * f.flow * flick); }
      const cup = smooth(1.2, 1.9, t) * (1 - 0.55 * smooth(5.2, 8, t)) * (1 - f.lift);
      glow(g, P(CUP[0], CUP[1], 0), 78, "255,130,45", 0.42 * cup * flick);
      if (f.flow > 0.1) for (let i = 0; i < 9; i++) {           /* a few drops where the metal lands */
        const life = 0.55, n = Math.floor(t / life + i / 9), a = (t / life + i / 9) % 1, r = rnd(n * 9 + i), q = rnd(n * 5 + i * 3 + 1);
        const p = P(CUP[0] + (r - 0.5) * 130 * a, CUP[1] + 4 + (70 + 60 * q) * a - 150 * a * a, (q - 0.5) * 130 * a);
        g.fillStyle = `rgba(255,${170 - 70 * a},70,${(1 - a) * 0.9 * f.flow})`; g.beginPath(); g.arc(p[0], p[1], Math.max(0.7, 1.7 * p[2]), 0, 7); g.fill();
      }
      g.globalCompositeOperation = "source-over";
    }
  };

  /* ---- machine: a face mill runs round the joint face ---- */
  const path = (p) => {                               /* the centre of the flange at share p of the round, in the enclosure's own x and y */
    const a = (p - 0.125) * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a), n = 5, r = Math.pow(Math.pow(Math.abs(c) / 119, n) + Math.pow(Math.abs(s) / 167, n), -1 / n);
    return [c * r, s * r];
  };
  const machine = {
    dur: 11, hour: "morning", yaw: -32, pitch: 27, sway: 0.15, box: [[-300, -225, -236], [300, 190, 236]], models: ["kjc", "tools"],
    share(t) { return clamp((t - 1.1) / 8.2, 0, 1) * 1.02; },
    frame(t) {
      const p = this.share(t), [x, y] = path(p), up = 120 * (1 - smooth(0.2, 1.1, t)) + 150 * smooth(9.5, 10.5, t), T = trans(x, up, -y);
      const g = { table: trans(0, -173, 0), cutter: mul(T, rotAxis(Y, -t * 1150 * DEG)), spindle: T, clamp: null };
      const sets = [{ model: "tools", groups: g }];
      for (const [sx, sy] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) sets.push({ model: "tools", m: at(sx * 116, -167, sy * LUG_Y, Y, sx > 0 ? 0 : 180), groups: { clamp: true } });
      sets.push({ model: "kjc", m: LAY, groups: { body: true }, raw: 1, cut: p > 0 ? p : 0, cutZ: 0, lit: 1 });
      return { sets, x, y, on: t > 1.1 && t < 9.4 };
    },
    front(g, P, t, w, h, f) {
      if (!f.on) return;
      for (let i = 0; i < 26; i++) {                 /* chips */
        const life = 0.5, n = Math.floor(t / life + i / 26), a = (t / life + i / 26) % 1, th = rnd(n * 26 + i) * 6.283, v = 70 + 130 * rnd(n * 13 + i * 7);
        const q = (b) => P(f.x + Math.cos(th) * (31 + v * b), 4 + 110 * b * rnd(i + 3) - 190 * b * b, -f.y + Math.sin(th) * (31 + v * b)), p0 = q(a), p1 = q(Math.max(0, a - 0.07));
        line(g, [p0, p1], `rgba(240,244,246,${(1 - a) * 0.85})`, Math.max(0.8, 1.6 * p0[2]));
      }
    }
  };
  const LUG_Y = 105;

  /* ---- finish: a powder gun coats the bare metal from the top down ---- */
  const finish = {
    dur: 10, hour: "noon", yaw: -34, pitch: 6, sway: 0.2, box: [[-190, -262, -180], [310, 262, 215]], models: ["kjc", "tools"],
    raw(t) { return 1 - smooth(1.0, 8.2, t) * 1.0; },
    frame(t) {
      const raw = this.raw(t);
      const row = 185 * (1 - 2 * smooth(1.0, 8.2, t)), sw = Math.sin((t - 1) * 2.6) * 82 * smooth(0.6, 1.4, t) * (1 - smooth(8.2, 9, t)), out = 1 - smooth(0.2, 1.0, t) + smooth(8.6, 9.6, t);
      const gx = 62 + sw + 170 * out, gy = row, gz = 215 + 90 * out;
      return { sets: [{ model: "kjc", groups: { body: true, cover: true }, raw, lit: 1 }, { model: "tools", groups: { rail: trans(0, 109, -176), gun: mul(at(gx, gy, gz, Y, 24), rotAxis(X, 4 * DEG)) } }], gx, gy, gz, on: smooth(0.9, 1.3, t) * (1 - smooth(8.2, 8.6, t)) };
    },
    front(g, P, t, w, h, f) {
      if (f.on < 0.02) return;
      const tx = f.gx - 78, ty = f.gy - 10, tz = 46;
      for (let i = 0; i < 90; i++) {
        const life = 0.62, k = t / life + i / 90, n = Math.floor(k), a = k % 1, r1 = rnd(n * 90 + i) - 0.5, r2 = rnd(n * 31 + i * 5) - 0.5, spread = 14 + 150 * a;
        const p = P(mix(f.gx, tx, a) + r1 * spread, mix(f.gy, ty, a) + r2 * spread * 0.95, mix(f.gz, tz, Math.min(1, a * 1.12)));
        const s = (5 + 30 * a) * p[2], q = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], s), al = 0.15 * f.on * Math.sin(Math.PI * Math.min(1, a * 1.02));
        q.addColorStop(0, `rgba(236,240,242,${al})`); q.addColorStop(1, "rgba(236,240,242,0)"); g.fillStyle = q; g.beginPath(); g.arc(p[0], p[1], s, 0, 7); g.fill();
      }
    }
  };

  /* ---- test: the tester is connected, its reading builds up, then the cover closes ---- */
  const T0 = [318, -232, 40];
  const test = {
    dur: 11, hour: "morning", yaw: -20, pitch: 9, sway: 0.2, box: [[-160, -252, -175], [430, 200, 190]], models: ["kjc", "tools"],
    frame(t) {
      const n = Math.floor(10 * smooth(0.8, 4.0, t) + 0.001), shut = smooth(6.4, 8.8, t), g = { tester: trans(T0[0], T0[1], T0[2]) };
      const lead = 1 - smooth(5.4, 6.4, t);
      if (lead > 0.02) g.leads = lead < 0.999 ? mul(trans(60 * (1 - lead), -40 * (1 - lead), 240 * (1 - lead)), ident()) : true;
      if (lead <= 0.02) delete g.leads;
      for (let i = 0; i < n; i++) if (t < 10.4) g["seg" + i] = trans(T0[0], T0[1], T0[2]);
      const c = trans(0, 0, 330 * (1 - shut)), h = { body: true, plate: true, entries: true };
      if (shut > 0.002) { h.cover = c; h.devices = c; }
      if (t > 8.3) h.bolt = trans(0, 0, 150 * (1 - smooth(8.3, 9.4, t)));
      return { sets: [{ model: "kjc", groups: h, lit: 1 - shut }, { model: "tools", groups: g }], n };
    }
  };

  /* plays one scene at a time on a viewer; back and front are the two flat canvases */
  function player(v, back, front) {
    const st = v.stage, scenes = { design, cast, machine, finish, test }, dpr = Math.min(window.devicePixelRatio || 1, 2);
    let key = null, t0 = 0, held = null, fade = 1;
    const size = (c) => { const w = Math.round(v.canvas.clientWidth * dpr), h = Math.round(v.canvas.clientHeight * dpr); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } const g = c.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h); return g; };
    const clock = () => (held !== null ? held : ((performance.now() - t0) / 1000) % scenes[key].dur);
    const p = {
      scenes,
      load: () => Promise.all([st.load("kjc"), st.load("tools")]),
      set(name, now) {
        key = name; t0 = performance.now(); held = now === undefined ? null : now;
        const s = scenes[name], T = st.target, C = st.state;
        st.scene = { box: s.box, t: 0, frame: (t) => s.frame(t) };
        T.yaw = C.yaw = s.yaw; T.pitch = C.pitch = s.pitch; T.sway = C.sway = s.sway; T.xray = C.xray = 0; T.explode = C.explode = 0;
        st.hour(s.hour, true);
      },
      tick() { if (key) st.scene.t = clock(); },
      paint() {                                       /* after the model has been drawn */
        if (!key || !st.project) return;
        const s = scenes[key], t = st.scene.t, w = v.canvas.clientWidth, h = v.canvas.clientHeight, gb = size(back), gf = size(front);
        fade = held !== null ? 1 : Math.min(1, t / 0.45, Math.max(0, (s.dur - t) / 0.45));
        v.canvas.style.opacity = back.style.opacity = front.style.opacity = fade.toFixed(3);
        if (s.back) s.back(gb, st.project, t, w, h, st.scene.now);
        if (s.front) s.front(gf, st.project, t, w, h, st.scene.now);
      },
      get key() { return key; }, get time() { return key ? st.scene.t : 0; }
    };
    return p;
  }
  window.KProcess = { player, scenes: { design, cast, machine, finish, test } };
})();
