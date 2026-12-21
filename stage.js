/* Kaysons Techno Equipments Pvt. Ltd. — live stage, version 8.
   Draws the product models in assets/models with WebGL 2. No libraries.
   The page sets stage.target; the stage eases towards it and fits the model inside target.rect. */
(function () {
  "use strict";
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const ease = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const smooth = (a, b, x) => ease((x - a) / (b - a || 1e-9));
  const DEG = Math.PI / 180;

  /* 4 x 4 matrices, column major */
  const ident = () => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  function mul(a, b) {
    const o = new Float32Array(16);
    for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
    return o;
  }
  function trans(x, y, z) { const m = ident(); m[12] = x; m[13] = y; m[14] = z; return m; }
  function scaleM(s) { const m = ident(); m[0] = m[5] = m[10] = s; return m; }
  function rotAxis(ax, ang) {
    const [x, y, z] = ax, c = Math.cos(ang), s = Math.sin(ang), t = 1 - c, m = ident();
    m[0] = t * x * x + c; m[1] = t * x * y + s * z; m[2] = t * x * z - s * y;
    m[4] = t * x * y - s * z; m[5] = t * y * y + c; m[6] = t * y * z + s * x;
    m[8] = t * x * z + s * y; m[9] = t * y * z - s * x; m[10] = t * z * z + c;
    return m;
  }
  function persp(tanY, aspect, near, far) {
    const m = new Float32Array(16);
    m[0] = 1 / (tanY * aspect); m[5] = 1 / tanY; m[10] = -(far + near) / (far - near); m[11] = -1; m[14] = -2 * far * near / (far - near);
    return m;
  }
  function apply(m, x, y, z) {
    return [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14], m[3] * x + m[7] * y + m[11] * z + m[15]];
  }

  const VS = `#version 300 es
precision highp float;
layout(location=0) in vec3 aPos;
layout(location=1) in vec2 aAo;
layout(location=2) in vec2 aNrm;
uniform vec3 uCenter; uniform float uScale, uAoMix;
uniform mat4 uModel, uView, uProj; uniform vec2 uShift;
out vec3 vN; out vec3 vP; out vec3 vO; out float vAo;
vec3 oct(vec2 e) { vec3 v = vec3(e, 1.0 - abs(e.x) - abs(e.y)); float t = max(-v.z, 0.0); v.x += v.x >= 0.0 ? -t : t; v.y += v.y >= 0.0 ? -t : t; return normalize(v); }
void main() {
  vec3 p = aPos * uScale + uCenter;
  vec4 v = uView * (uModel * vec4(p, 1.0));
  vP = v.xyz; vO = p;
  vN = mat3(uView) * (mat3(uModel) * oct(aNrm));
  vAo = mix(aAo.x, aAo.y, uAoMix);
  gl_Position = uProj * v;
  gl_Position.xy += uShift * gl_Position.w;
}`;

  const FS = `#version 300 es
precision highp float;
in vec3 vN; in vec3 vP; in vec3 vO; in float vAo;
uniform vec3 uAlbedo, uEmit, uLens;
uniform float uRough, uMetal, uBump, uShell, uXray;
out vec4 o;
float hash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise(vec3 x) {
  vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float lamp(vec3 r, vec3 d, float a, float w) { return smoothstep(cos(min(a + w, 3.1)), cos(max(a - w, 0.0)), dot(r, d)); }
/* the studio: a key light upper left, a cool fill on the right, a rim behind and one red edge light */
vec3 studio(vec3 r, float w, float red) {
  vec3 c = mix(vec3(0.012, 0.013, 0.016), vec3(0.060, 0.064, 0.074), smoothstep(-0.4, 0.9, r.y));
  c += vec3(1.00, 0.98, 0.95) * 5.2 * lamp(r, normalize(vec3(-0.58, 0.60, 0.55)), 0.34, w);
  c += vec3(0.78, 0.86, 1.00) * 0.9 * lamp(r, normalize(vec3(0.92, 0.10, 0.38)), 0.44, w);
  c += vec3(1.00, 1.00, 1.00) * 3.6 * lamp(r, normalize(vec3(0.30, 0.52, -0.80)), 0.30, w);
  c += vec3(1.00, 0.09, 0.06) * 1.5 * red * lamp(r, normalize(vec3(-0.86, -0.16, -0.48)), 0.30, w);
  c += vec3(0.9) * smoothstep(0.84 - w * 0.5, 0.98, r.y);
  return c;
}
void main() {
  vec3 N = normalize(vN), V = normalize(-vP);
  if (uBump > 0.0) {
    vec3 q = vO * 0.62; float n0 = noise(q), e = 0.4;
    vec3 g = vec3(noise(q + vec3(e, 0, 0)) - n0, noise(q + vec3(0, e, 0)) - n0, noise(q + vec3(0, 0, e)) - n0);
    float fade = clamp(1.0 - length(fwidth(q)) * 0.9, 0.0, 1.0);
    N = normalize(N + g * uBump * 9.0 * fade);
  }
  float nv = max(dot(N, V), 0.0);
  vec3 R = reflect(-V, N);
  float w = 0.03 + uRough * uRough * 1.25;
  vec3 F0 = mix(vec3(0.04), uAlbedo, uMetal);
  vec3 F = F0 + (max(vec3(1.0 - uRough), F0) - F0) * pow(1.0 - nv, 5.0);
  vec3 spec = studio(R, w, 1.0) * F / (1.0 + 3.0 * uRough * uRough);
  vec3 diff = studio(N, 1.05, 0.10) * 0.17;
  float ao = vAo;
  vec3 col = uAlbedo * (1.0 - uMetal) * diff * ao + spec * mix(1.0, ao, 0.75) + uEmit * (0.55 + 0.9 * nv);
  col *= 1.12;
  col = clamp(col * (2.51 * col + 0.03) / (col * (2.43 * col + 0.59) + 0.14), 0.0, 1.0);
  col = pow(col, vec3(1.0 / 2.2));
  float x = uXray;
  if (uLens.z > 0.5) x = max(x, 1.0 - smoothstep(uLens.z - 14.0, uLens.z, distance(gl_FragCoord.xy, uLens.xy)));
  x *= uShell;
  float fres = pow(1.0 - nv, 2.2);
  float ga = 0.045 + 0.66 * fres;
  vec3 gc = vec3(0.80, 0.88, 1.00) * (0.30 + 0.95 * fres);
  float alpha = mix(1.0, ga, x);
  o = vec4(mix(col, gc, x) * alpha, alpha);
}`;

  /* ---------- model files: assets/models/<name>.js calls window.__k3d(name, base64) ---------- */
  const store = {}, waiting = {};
  function parse(buf) {
    const dv = new DataView(buf);
    if (dv.getUint32(0, true) !== 0x3144334b) throw new Error("not a model file");
    const n = dv.getUint32(4, true);
    const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n)));
    const vo = 8 + n;
    return { head, vb: new Uint8Array(buf, vo, head.verts * 12), ib: new Uint16Array(buf, vo + head.verts * 12, head.indices) };
  }
  window.__k3d = function (name, b64) {
    try {
      const bin = atob(b64), u = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
      store[name] = parse(u.buffer);
    } catch (err) { store[name] = null; }
    (waiting[name] || []).forEach((f) => f(store[name]));
    waiting[name] = [];
  };
  function fetchModel(base, name, ver) {
    return new Promise((resolve, reject) => {
      if (store[name]) return resolve(store[name]);
      const first = !waiting[name];
      (waiting[name] = waiting[name] || []).push((d) => (d ? resolve(d) : reject(new Error("model " + name))));
      if (!first) return;
      const s = document.createElement("script");
      s.src = base + name + ".js" + (ver ? "?v=" + ver : ""); s.async = true;
      s.onerror = () => { (waiting[name] || []).forEach((f) => f(null)); waiting[name] = null; };
      document.head.appendChild(s);
    });
  }

  function create(canvas, opts) {
    opts = opts || {};
    let gl = null;
    try { gl = canvas.getContext("webgl2", { antialias: true, alpha: true, premultipliedAlpha: true, powerPreference: "high-performance", preserveDrawingBuffer: !!opts.preserve }); } catch (err) { gl = null; }
    if (!gl) return null;

    function shader(type, src) { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; }
    let prog;
    try {
      prog = gl.createProgram();
      gl.attachShader(prog, shader(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FS));
      gl.linkProgram(prog);
      if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
    } catch (err) { if (window.console) console.warn("stage:", err.message); return null; }
    const U = {};
    ["uCenter", "uScale", "uAoMix", "uModel", "uView", "uProj", "uShift", "uAlbedo", "uEmit", "uLens", "uRough", "uMetal", "uBump", "uShell", "uXray"].forEach((n) => { U[n] = gl.getUniformLocation(prog, n); });

    const models = {};
    function upload(name, data) {
      const head = data.head;
      const vbo = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferData(gl.ARRAY_BUFFER, data.vb, gl.STATIC_DRAW);
      const ibo = gl.createBuffer();
      const ranges = head.ranges.map((r) => {
        const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
        gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
        const off = r[2] * 12;
        gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.SHORT, true, 12, off);
        gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.UNSIGNED_BYTE, true, 12, off + 6);
        gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 2, gl.SHORT, true, 12, off + 8);
        return { vao, group: r[0], mat: head.mats[String(r[1])], first: r[4], count: r[5] };
      });
      gl.bindVertexArray(ranges[0].vao); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, data.ib, gl.STATIC_DRAW);
      gl.bindVertexArray(null);
      const corners = head.groups.map((g) => { const c = []; for (let i = 0; i < 8; i++) c.push([i & 1 ? g.hi[0] : g.lo[0], i & 2 ? g.hi[1] : g.lo[1], i & 4 ? g.hi[2] : g.lo[2]]); return c; });
      models[name] = { name, head, ranges, corners, shell: ranges.some((r) => r.mat.s), tris: head.indices / 3 };
      return models[name];
    }
    const loading = {};
    function load(name) {
      if (models[name]) return Promise.resolve(models[name]);
      if (!loading[name]) loading[name] = fetchModel(opts.base || "assets/models/", name, opts.ver).then((d) => upload(name, d));
      return loading[name];
    }

    const S = { yaw: -30, pitch: -8, explode: 0, xray: 0, zoom: 1, sway: 1, rect: [0.1, 0.1, 0.9, 0.9] };
    const T = { object: null, yaw: -30, pitch: -8, explode: 0, xray: 0, zoom: 1, sway: 1, rect: [0.1, 0.1, 0.9, 0.9] };
    const drag = { yaw: 0, pitch: 0, vyaw: 0, vpitch: 0, held: false, idle: 0 };
    const lens = { x: 0, y: 0, r: 0, on: 0, size: 150 };
    const stage = { target: T, state: S, drag, lens, anchors: {}, bounds: null, active: true, current: null, ready: false, onframe: null, load, models, speed: 9, quality: 0, morphTime: 0.62 };
    let cur = null, nxt = null, morph = 1, last = 0, first = true, raf = 0, auto = true, lost = false;

    function resize() {
      const w = canvas.clientWidth || 2, h = canvas.clientHeight || 2;
      let s = Math.min(window.devicePixelRatio || 1, 2) * (stage.quality || 1);
      const cap = opts.maxPixels || 2.3e6;
      if (w * h * s * s > cap) s = Math.sqrt(cap / (w * h));
      const W = Math.max(2, Math.round(w * s)), H = Math.max(2, Math.round(h * s));
      if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
      return s;
    }

    function setMat(m, aoMix, xray) {
      gl.uniform3fv(U.uAlbedo, m.a); gl.uniform3fv(U.uEmit, m.e);
      gl.uniform1f(U.uRough, m.r); gl.uniform1f(U.uMetal, m.m); gl.uniform1f(U.uBump, m.b); gl.uniform1f(U.uShell, m.s);
      gl.uniform1f(U.uAoMix, aoMix); gl.uniform1f(U.uXray, xray);
    }

    function drawObject(m, size, yawExtra, t, px, isCurrent) {
      const head = m.head, e = S.explode, cw = canvas.clientWidth || 2, ch = canvas.clientHeight || 2;
      const G = [], open = [];
      for (let i = 0; i < head.groups.length; i++) {
        const g = head.groups[i], u = smooth(g.t0, g.t1, e);
        let M = trans(g.dir[0] * g.travel * u, g.dir[1] * g.travel * u, g.dir[2] * g.travel * u);
        if (g.spin) M = mul(M, mul(trans(g.pivot[0], g.pivot[1], g.pivot[2]), mul(rotAxis(g.dir, g.spin * u), trans(-g.pivot[0], -g.pivot[1], -g.pivot[2]))));
        G.push(M); open.push(u);
      }
      /* how far apart things are decides which baked light is used */
      const apart = smooth(0.02, 0.5, e);
      /* centre of everything as it stands */
      const pts = []; let lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
      for (let i = 0; i < G.length; i++) for (const c of m.corners[i]) {
        const p = apply(G[i], c[0], c[1], c[2]); pts.push(p);
        for (let k = 0; k < 3; k++) { if (p[k] < lo[k]) lo[k] = p[k]; if (p[k] > hi[k]) hi[k] = p[k]; }
      }
      const c = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2];
      /* fit inside the rectangle, using the planned view so that swaying and dragging do not change the size */
      const iw = opts.local ? cw : window.innerWidth, ih = opts.local ? ch : window.innerHeight, r = S.rect;   /* local: the rectangle is a fraction of the canvas, not of the window */
      const ncx = ((r[0] + r[2]) / 2 * iw) / cw * 2 - 1, ncy = 1 - ((r[1] + r[3]) / 2 * ih) / ch * 2;
      const hw = Math.max(0.02, (r[2] - r[0]) * iw / cw), hh = Math.max(0.02, (r[3] - r[1]) * ih / ch);
      const tanY = Math.tan(11 * DEG), tanX = tanY * cw / ch;
      const Rf = mul(rotAxis([1, 0, 0], S.pitch * DEG), rotAxis([0, 1, 0], S.yaw * DEG));
      let d = 0, rad = 0; const vp = [];
      for (const p of pts) {
        const q = apply(Rf, p[0] - c[0], p[1] - c[1], p[2] - c[2]); vp.push(q);
        d = Math.max(d, q[2] + Math.max(Math.abs(q[0]) / (hw * tanX), Math.abs(q[1]) / (hh * tanY)));
        rad = Math.max(rad, Math.hypot(q[0], q[1], q[2]));
      }
      const ext = (dd) => {
        let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
        for (const q of vp) { const nx = q[0] / ((dd - q[2]) * tanX), ny = q[1] / ((dd - q[2]) * tanY); if (nx < x0) x0 = nx; if (nx > x1) x1 = nx; if (ny < y0) y0 = ny; if (ny > y1) y1 = ny; }
        return [x0, x1, y0, y1];
      };
      let dLo = rad * 1.08, dHi = Math.max(d, rad * 1.1);
      for (let i = 0; i < 14; i++) {
        const mid = (dLo + dHi) / 2, q = ext(mid);
        if ((q[1] - q[0]) / 2 <= hw && (q[3] - q[2]) / 2 <= hh) dHi = mid; else dLo = mid;
      }
      d = dHi;
      const fin = ext(d * 1.04), sx = -(fin[0] + fin[1]) / 2, sy = -(fin[2] + fin[3]) / 2;
      d = d * 1.04 / (S.zoom * Math.max(size, 0.0001));
      const sway = S.sway;
      const yaw = (S.yaw + drag.yaw + yawExtra + Math.sin(t * 0.52) * 3.5 * sway) * DEG;
      const pitch = (S.pitch + drag.pitch + Math.sin(t * 0.39 + 1.1) * 1.3 * sway) * DEG;
      const bob = Math.sin(t * 0.8) * rad * 0.006 * sway;
      const view = mul(trans(0, bob, -d), mul(rotAxis([1, 0, 0], pitch), mul(rotAxis([0, 1, 0], yaw), trans(-c[0], -c[1], -c[2]))));
      const near = Math.max(d - rad * 1.25, d * 0.02), far = d + rad * 1.25;
      const proj = persp(tanY, cw / ch, near, far);
      const shiftX = ncx + sx * size * S.zoom, shiftY = ncy + sy * size * S.zoom;
      gl.uniformMatrix4fv(U.uView, false, view); gl.uniformMatrix4fv(U.uProj, false, proj);
      gl.uniform2f(U.uShift, shiftX, shiftY);
      gl.uniform3fv(U.uCenter, head.center); gl.uniform1f(U.uScale, head.scale);
      gl.uniform3f(U.uLens, lens.x * px, (ch - lens.y) * px, lens.r * px);

      const ghost = m.shell && (S.xray > 0.004 || lens.r > 1);
      const pass = (want, xray) => {
        let g = -1;
        for (const rg of m.ranges) {
          if (want !== 2 && (rg.mat.s ? 1 : 0) !== want) continue;
          if (rg.group !== g) { g = rg.group; gl.uniformMatrix4fv(U.uModel, false, G[g]); }
          setMat(rg.mat, Math.max(apart, rg.mat.s ? 0 : S.xray), xray);
          gl.bindVertexArray(rg.vao); gl.drawElements(gl.TRIANGLES, rg.count, gl.UNSIGNED_SHORT, rg.first * 2);
        }
      };
      gl.disable(gl.BLEND); gl.depthMask(true); gl.depthFunc(gl.LESS); gl.colorMask(true, true, true, true);
      if (!ghost) pass(2, 0);
      else {
        pass(0, 0);
        gl.colorMask(false, false, false, false); pass(1, 0);
        gl.colorMask(true, true, true, true); gl.depthMask(false); gl.depthFunc(gl.LEQUAL);
        gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
        pass(1, S.xray);
        gl.disable(gl.BLEND); gl.depthMask(true); gl.depthFunc(gl.LESS);
      }
      gl.bindVertexArray(null);
      if (isCurrent) {
        const A = {};
        for (const k in head.anchors) {
          const a = head.anchors[k], w = apply(G[a[3]], a[0], a[1], a[2]), v = apply(view, w[0], w[1], w[2]), q = apply(proj, v[0], v[1], v[2]);
          A[k] = { x: ((q[0] / q[3] + shiftX) * 0.5 + 0.5) * cw, y: (1 - ((q[1] / q[3] + shiftY) * 0.5 + 0.5)) * ch, open: open[a[3]] };
        }
        stage.anchors = A;
        stage.box = { cx: (ncx * 0.5 + 0.5) * cw, cy: (1 - (ncy * 0.5 + 0.5)) * ch };
        /* where the drawn model ends on the screen, in CSS pixels (used by the test run) */
        const vr = mul(rotAxis([1, 0, 0], pitch), rotAxis([0, 1, 0], yaw));
        let bx0 = 1e9, bx1 = -1e9, by0 = 1e9, by1 = -1e9;
        for (const p of pts) {
          const q = apply(vr, p[0] - c[0], p[1] - c[1], p[2] - c[2]);
          const nx = q[0] / ((d - q[2]) * tanX) + shiftX, ny = (q[1] + bob) / ((d - q[2]) * tanY) + shiftY;
          const X = (nx * 0.5 + 0.5) * cw, Y = (1 - (ny * 0.5 + 0.5)) * ch;
          if (X < bx0) bx0 = X; if (X > bx1) bx1 = X; if (Y < by0) by0 = Y; if (Y > by1) by1 = Y;
        }
        stage.bounds = [bx0, by0, bx1, by1];
      }
    }

    let drawn = null, drawnAt = 0;
    function render(now, lazy) {
      if (lost) return;
      const t = now / 1000;
      let dt = first ? 1 : clamp(t - last, 0, 0.05); last = t;
      const k = first ? 1 : 1 - Math.exp(-dt * stage.speed);
      first = false;
      S.yaw += (T.yaw - S.yaw) * k; S.pitch += (T.pitch - S.pitch) * k; S.explode += (T.explode - S.explode) * k;
      S.xray += (T.xray - S.xray) * k; S.zoom += (T.zoom - S.zoom) * k; S.sway += (T.sway - S.sway) * k;
      for (let i = 0; i < 4; i++) S.rect[i] += (T.rect[i] - S.rect[i]) * k;
      /* dragging: keep turning a little after release, then settle back */
      if (!drag.held) {
        drag.yaw += drag.vyaw * dt; drag.pitch += drag.vpitch * dt;
        const f = Math.exp(-dt * 4); drag.vyaw *= f; drag.vpitch *= f;
        drag.idle += dt;
        if (drag.idle > 1.1) { const b = 1 - Math.exp(-dt * 2.2); drag.yaw -= drag.yaw * b; drag.pitch -= drag.pitch * b; }
      }
      lens.r += (lens.on * lens.size - lens.r) * (1 - Math.exp(-dt * 10));
      /* changing object: the old one turns away and shrinks, the new one turns in */
      if (T.object && T.object !== (nxt || cur) && models[T.object]) {
        if (!nxt) { nxt = T.object; morph = cur ? 0 : 0.5; } else if (morph < 0.5) nxt = T.object;
      }
      if (nxt) {
        morph += dt / (stage.morphTime || 0.62);
        if (morph >= 0.5 && cur !== nxt) cur = nxt;
        if (morph >= 1) { morph = 1; nxt = null; }
      }
      stage.current = cur;
      /* nothing moved since the last picture: keep it (and redraw twice a second in case the browser dropped it) */
      const sig = [S.yaw + drag.yaw, S.pitch + drag.pitch, S.explode, S.xray, S.zoom, S.sway > 0.001 ? t : 0, S.rect[0], S.rect[1], S.rect[2], S.rect[3],
        lens.x * (lens.r > 0.5 ? 1 : 0), lens.y * (lens.r > 0.5 ? 1 : 0), lens.r, morph, canvas.clientWidth, canvas.clientHeight, stage.quality, cur ? 1 : 0];
      if (lazy && drawn && now - drawnAt < 500 && cur === drawn.cur && sig.every((x, i) => Math.abs(x - drawn.sig[i]) < 0.002)) { if (stage.onframe) stage.onframe(stage); return; }
      drawn = { sig, cur }; drawnAt = now;
      const px = resize();
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      if (!cur || !models[cur]) return;
      gl.useProgram(prog); gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.cullFace(gl.BACK);
      let size = 1, turn = 0;
      if (nxt || morph < 1) {
        if (morph < 0.5) { const a = ease(morph / 0.5); size = 1 - a; turn = a * 80; }
        else { const a = ease((morph - 0.5) / 0.5); size = a; turn = (a - 1) * 80; }
      }
      stage.size = size;
      if (size > 0.002) drawObject(models[cur], size, turn, t, px, true);
      if (stage.onframe) stage.onframe(stage);
    }

    function loop(now) { raf = requestAnimationFrame(loop); if (stage.active && auto && !document.hidden) render(now, true); }
    stage.render = render;
    stage.start = function () { if (!raf) raf = requestAnimationFrame(loop); };
    stage.manual = function () { auto = false; };          /* for tests: the caller steps the clock with stage.render(ms) */
    stage.jump = function () { first = true; };            /* take the target at once on the next frame */
    stage.show = function (name) { T.object = name; return load(name).then((m) => { stage.ready = true; return m; }); };
    stage.grab = function (dx, dy) { drag.yaw += dx; drag.pitch = clamp(drag.pitch + dy, -28, 28); drag.vyaw = dx * 60 * 0.5; drag.vpitch = 0; drag.idle = 0; };
    canvas.addEventListener("webglcontextlost", (ev) => { ev.preventDefault(); lost = true; if (stage.onlost) stage.onlost(); });
    return stage;
  }

  /* A viewer: a dark box in the page with its own canvas. The model is fitted inside the box, dragging turns it,
     and it is drawn only while the box is on screen. Returns null where WebGL 2 is missing. */
  function viewer(el, opts) {
    opts = opts || {};
    if (!el) return null;
    const canvas = document.createElement("canvas");
    canvas.className = "stage"; canvas.setAttribute("aria-hidden", "true");
    const stage = create(canvas, { ver: opts.ver, base: opts.base, local: true, maxPixels: opts.maxPixels || 1.8e6 });
    if (!stage) return null;
    el.appendChild(canvas);
    el.classList.add("has-stage");
    const T = stage.target, S = stage.state;
    T.sway = S.sway = 0;
    const v = { el, canvas, stage, live: false, visible: !("IntersectionObserver" in window), lens: false, onframe: null, onlost: null };
    v.setRect = (r) => { for (let i = 0; i < 4; i++) T.rect[i] = S.rect[i] = r[i]; };
    v.setRect(opts.rect || [0.08, 0.13, 0.92, 0.9]);
    stage.active = false;
    if ("IntersectionObserver" in window) {
      new IntersectionObserver((entries) => { for (const e of entries) v.visible = e.isIntersecting; stage.active = v.live && v.visible; }, { rootMargin: "60px" }).observe(el);
    }
    const fine = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
    const free = (t) => !(t && t.closest && t.closest("a, button, input, select, textarea, label"));
    let held = null;
    el.addEventListener("pointerdown", (ev) => {
      if (!v.live || ev.button > 0 || !free(ev.target)) return;
      held = { id: ev.pointerId, x: ev.clientX, y: ev.clientY, touch: ev.pointerType !== "mouse" };
      stage.drag.held = true; stage.drag.vyaw = 0;
      el.classList.add("is-grabbing");
    });
    window.addEventListener("pointermove", (ev) => {
      if (held && ev.pointerId === held.id) {
        const dx = ev.clientX - held.x, dy = ev.clientY - held.y;
        held.x = ev.clientX; held.y = ev.clientY;
        stage.grab(dx * 0.32, held.touch ? 0 : dy * 0.16);
      }
      if (fine && ev.pointerType === "mouse" && v.live && v.visible) {
        const r = canvas.getBoundingClientRect(), x = ev.clientX - r.left, y = ev.clientY - r.top;
        stage.lens.x = x; stage.lens.y = y;
        stage.lens.on = v.lens && !held && x > 0 && y > 0 && x < r.width && y < r.height && free(ev.target) ? 1 : 0;
        stage.lens.size = Math.min(r.width, r.height) * 0.2;
      }
    }, { passive: true });
    const release = (ev) => { if (held && (!ev || ev.pointerId === held.id)) { held = null; stage.drag.held = false; stage.drag.idle = 0; el.classList.remove("is-grabbing"); } };
    window.addEventListener("pointerup", release); window.addEventListener("pointercancel", release); window.addEventListener("blur", () => release());
    el.addEventListener("mouseleave", () => { stage.lens.on = 0; });
    /* a slow graphics chip gets a smaller picture instead of a stuttering one */
    let lastT = 0, avg = 16.7, slowFor = 0, quality = 1;
    stage.onframe = (st) => {
      const now = performance.now(), gap = now - lastT; lastT = now;
      if (gap > 0 && gap < 250) {
        avg += (gap - avg) * 0.06;
        slowFor = avg > 31 ? slowFor + gap : 0;
        if (slowFor > 1400 && quality > 0.5) { quality = Math.max(0.5, quality - 0.2); stage.quality = quality; slowFor = 0; }
      }
      if (v.onframe) v.onframe(st);
    };
    stage.onlost = () => { v.live = false; stage.active = false; el.classList.remove("has-stage", "is-live"); if (v.onlost) v.onlost(); };
    v.show = (name) => stage.show(name).then((m) => {
      if (!v.live) {
        v.live = true; stage.active = true; stage.render(performance.now()); stage.active = v.visible; el.classList.add("is-live"); stage.start();
        const hint = el.querySelector("[data-hint]");
        if (hint) hint.textContent = (fine ? hint.dataset.fine : hint.dataset.touch) || hint.textContent;
      }
      return m;
    });
    (window.KAYSONS_VIEWERS = window.KAYSONS_VIEWERS || []).push(v);
    return v;
  }

  window.KStage = { create, viewer, supported: function () { try { return !!document.createElement("canvas").getContext("webgl2"); } catch (err) { return false; } } };
})();
