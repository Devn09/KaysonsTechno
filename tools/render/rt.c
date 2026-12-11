/* Small BVH ray tracer for the Kaysons hero renders.
   gcc -O3 -march=native -ffast-math -fopenmp rt.c -o rt -lm
   usage: rt scene.bin config.txt out.raw
   Output: W*H*4 float32 (premultiplied RGB + alpha), linear light. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <omp.h>

typedef struct { float x, y, z; } v3;
static inline v3 V(float x, float y, float z) { v3 r = { x, y, z }; return r; }
static inline v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline v3 sub(v3 a, v3 b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline v3 mul(v3 a, float s) { return V(a.x * s, a.y * s, a.z * s); }
static inline v3 mulv(v3 a, v3 b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline v3 cross(v3 a, v3 b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline float len(v3 a) { return sqrtf(dot(a, a)); }
static inline v3 norm(v3 a) { float l = len(a); return l > 0 ? mul(a, 1.0f / l) : a; }
static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }

typedef struct { v3 p0, e1, e2, n0, n1, n2; int mat; } Tri;
typedef struct { v3 albedo; float rough, metal; v3 emit; float bump; int flags; } Mat;   /* flags: 1 = shell */
typedef struct { v3 lo, hi; int left, right, start, count; } Node;
typedef struct { v3 c, u, v, n, L; float area; } Light;

static Tri *tris; static int ntri;
static Mat *mats; static int nmat;
static Node *nodes; static int nnodes;
static Light lights[8]; static int nlights = 0;
static int xray = 0;
static float amb[3] = { 0.03f, 0.03f, 0.035f };
static float ao_dist = 60.0f;
static float ghost_k0 = 0.02f, ghost_k1 = 0.5f, ghost_p = 2.6f;
static v3 ghost_col = { 0.85f, 0.9f, 1.0f };

/* ---------- random ---------- */
typedef struct { uint32_t s; } Rng;
static inline float rnd(Rng *r) { r->s ^= r->s << 13; r->s ^= r->s >> 17; r->s ^= r->s << 5; return (r->s >> 8) * (1.0f / 16777216.0f); }

/* ---------- BVH ---------- */
static v3 *cent;
static void bounds(int s, int c, v3 *lo, v3 *hi) {
  *lo = V(1e30f, 1e30f, 1e30f); *hi = V(-1e30f, -1e30f, -1e30f);
  for (int i = s; i < s + c; i++) {
    v3 p[3] = { tris[i].p0, add(tris[i].p0, tris[i].e1), add(tris[i].p0, tris[i].e2) };
    for (int k = 0; k < 3; k++) {
      if (p[k].x < lo->x) lo->x = p[k].x; if (p[k].y < lo->y) lo->y = p[k].y; if (p[k].z < lo->z) lo->z = p[k].z;
      if (p[k].x > hi->x) hi->x = p[k].x; if (p[k].y > hi->y) hi->y = p[k].y; if (p[k].z > hi->z) hi->z = p[k].z;
    }
  }
}
static int build(int s, int c) {
  int id = nnodes++;
  Node *n = &nodes[id];
  bounds(s, c, &n->lo, &n->hi);
  n->start = s; n->count = c; n->left = n->right = -1;
  if (c <= 4) return id;
  v3 e = sub(n->hi, n->lo);
  int ax = e.x > e.y ? (e.x > e.z ? 0 : 2) : (e.y > e.z ? 1 : 2);
  /* median split on centroids along the longest axis */
  float lo = 1e30f, hi = -1e30f;
  for (int i = s; i < s + c; i++) { float v = ((float *)&cent[i])[ax]; if (v < lo) lo = v; if (v > hi) hi = v; }
  if (hi - lo < 1e-9f) return id;
  float mid = 0.5f * (lo + hi);
  int i = s, j = s + c - 1;
  while (i <= j) {
    if (((float *)&cent[i])[ax] < mid) i++;
    else { Tri t = tris[i]; tris[i] = tris[j]; tris[j] = t; v3 cc = cent[i]; cent[i] = cent[j]; cent[j] = cc; j--; }
  }
  int lc = i - s;
  if (lc == 0 || lc == c) lc = c / 2;
  n->count = 0;
  int l = build(s, lc);
  int r = build(s + lc, c - lc);
  nodes[id].left = l; nodes[id].right = r;
  return id;
}
static inline int hitbox(const Node *n, v3 o, v3 inv, float tmax, float *tn) {
  float t1 = (n->lo.x - o.x) * inv.x, t2 = (n->hi.x - o.x) * inv.x;
  float a = fminf(t1, t2), b = fmaxf(t1, t2);
  t1 = (n->lo.y - o.y) * inv.y; t2 = (n->hi.y - o.y) * inv.y;
  a = fmaxf(a, fminf(t1, t2)); b = fminf(b, fmaxf(t1, t2));
  t1 = (n->lo.z - o.z) * inv.z; t2 = (n->hi.z - o.z) * inv.z;
  a = fmaxf(a, fminf(t1, t2)); b = fminf(b, fmaxf(t1, t2));
  *tn = a;
  return b >= fmaxf(a, 0.0f) && a < tmax;
}
typedef struct { float t, u, v; int tri; } Hit;
/* closest hit; skip_shell: ignore triangles whose material is a shell; any: stop at the first hit */
static int trace(v3 o, v3 d, float tmin, float tmax, int skip_shell, int any, Hit *h) {
  v3 inv = V(1.0f / d.x, 1.0f / d.y, 1.0f / d.z);
  int stack[64], sp = 0, found = 0;
  stack[sp++] = 0;
  h->t = tmax;
  while (sp) {
    const Node *n = &nodes[stack[--sp]];
    float tn;
    if (!hitbox(n, o, inv, h->t, &tn)) continue;
    if (n->count) {
      for (int i = n->start; i < n->start + n->count; i++) {
        const Tri *t = &tris[i];
        if (skip_shell && (mats[t->mat].flags & 1)) continue;
        v3 p = cross(d, t->e2);
        float det = dot(t->e1, p);
        if (fabsf(det) < 1e-12f) continue;
        float id = 1.0f / det;
        v3 s = sub(o, t->p0);
        float u = dot(s, p) * id;
        if (u < -1e-5f || u > 1.00001f) continue;
        v3 q = cross(s, t->e1);
        float v = dot(d, q) * id;
        if (v < -1e-5f || u + v > 1.00001f) continue;
        float tt = dot(t->e2, q) * id;
        if (tt > tmin && tt < h->t) { h->t = tt; h->u = u; h->v = v; h->tri = i; found = 1; if (any) return 1; }
      }
    } else {
      float ta, tb;
      int ha = hitbox(&nodes[n->left], o, inv, h->t, &ta), hb = hitbox(&nodes[n->right], o, inv, h->t, &tb);
      if (ha && hb) { if (ta < tb) { stack[sp++] = n->right; stack[sp++] = n->left; } else { stack[sp++] = n->left; stack[sp++] = n->right; } }
      else if (ha) stack[sp++] = n->left;
      else if (hb) stack[sp++] = n->right;
    }
  }
  return found;
}

/* ---------- shading ---------- */
static inline float hashf(int x, int y, int z) {
  uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u + (uint32_t)z * 2147483647u;
  h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16;
  return (h & 0xffffff) * (1.0f / 16777216.0f);
}
static float noise3(v3 p) {
  int ix = (int)floorf(p.x), iy = (int)floorf(p.y), iz = (int)floorf(p.z);
  float fx = p.x - ix, fy = p.y - iy, fz = p.z - iz;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); fz = fz * fz * (3 - 2 * fz);
  float c[2][2][2];
  for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) for (int k = 0; k < 2; k++) c[a][b][k] = hashf(ix + a, iy + b, iz + k);
  float x00 = c[0][0][0] + (c[1][0][0] - c[0][0][0]) * fx, x10 = c[0][1][0] + (c[1][1][0] - c[0][1][0]) * fx;
  float x01 = c[0][0][1] + (c[1][0][1] - c[0][0][1]) * fx, x11 = c[0][1][1] + (c[1][1][1] - c[0][1][1]) * fx;
  float y0 = x00 + (x10 - x00) * fy, y1 = x01 + (x11 - x01) * fy;
  return y0 + (y1 - y0) * fz;
}
static v3 bumped(v3 n, v3 p, float amt) {
  if (amt <= 0) return n;
  float s = 0.9f, e = 0.35f;
  v3 q = mul(p, s);
  float c = noise3(q);
  v3 g = V(noise3(add(q, V(e, 0, 0))) - c, noise3(add(q, V(0, e, 0))) - c, noise3(add(q, V(0, 0, e))) - c);
  g = sub(g, mul(n, dot(g, n)));
  return norm(sub(n, mul(g, amt)));
}
static void basis(v3 n, v3 *t, v3 *b) {
  v3 a = fabsf(n.x) > 0.9f ? V(0, 1, 0) : V(1, 0, 0);
  *t = norm(cross(a, n)); *b = cross(n, *t);
}
/* soft studio surround for reflections: dark, a broad overhead panel and a strip to one side */
static v3 env_dir[4]; static v3 env_col[4]; static float env_w[4]; static int nenv = 0;
static v3 env(v3 d) {
  float up = 0.5f + 0.5f * d.y;
  v3 c = V(amb[0] * (0.4f + 1.2f * up), amb[1] * (0.4f + 1.2f * up), amb[2] * (0.4f + 1.2f * up));
  for (int i = 0; i < nenv; i++) {
    float k = dot(d, env_dir[i]);
    if (k > 0) { float w = powf(k, env_w[i]); c = add(c, mul(env_col[i], w)); }
  }
  return c;
}
static inline float ggx(float nh, float a) { float a2 = a * a, d = nh * nh * (a2 - 1) + 1; return a2 / (3.14159265f * d * d + 1e-9f); }
static inline float smith(float nv, float nl, float a) { float k = (a + 1) * (a + 1) / 8; return (nv / (nv * (1 - k) + k)) * (nl / (nl * (1 - k) + k)); }

static v3 direct(v3 x, v3 n, v3 v, const Mat *m, Rng *r, int nsamp, int skip_shell, int spec) {
  v3 kd = mul(m->albedo, 1.0f - m->metal);
  v3 F0 = V(0.04f + (m->albedo.x - 0.04f) * m->metal, 0.04f + (m->albedo.y - 0.04f) * m->metal, 0.04f + (m->albedo.z - 0.04f) * m->metal);
  float a = fmaxf(m->rough * m->rough, 0.02f);
  float nv = fmaxf(dot(n, v), 1e-3f);
  v3 out = V(0, 0, 0);
  for (int li = 0; li < nlights; li++) {
    const Light *L = &lights[li];
    for (int s = 0; s < nsamp; s++) {
      float ru = (s + rnd(r)) / nsamp * 2 - 1, rv = rnd(r) * 2 - 1;
      v3 y = add(L->c, add(mul(L->u, ru), mul(L->v, rv)));
      v3 w = sub(y, x);
      float d2 = dot(w, w), d = sqrtf(d2);
      w = mul(w, 1.0f / d);
      float nl = dot(n, w), cl = -dot(L->n, w);
      if (nl <= 0 || cl <= 0) continue;
      Hit h;
      if (trace(add(x, mul(n, 0.02f)), w, 0.01f, d - 0.05f, skip_shell, 1, &h)) continue;
      float G = nl * cl / d2 * L->area / nsamp;
      v3 f = mul(kd, 1.0f / 3.14159265f);
      if (spec) {
        v3 hv = norm(add(v, w));
        float nh = fmaxf(dot(n, hv), 0), vh = fmaxf(dot(v, hv), 0);
        float D = ggx(nh, a), Gs = smith(nv, nl, m->rough);
        float fr = powf(1 - vh, 5);
        v3 F = V(F0.x + (1 - F0.x) * fr, F0.y + (1 - F0.y) * fr, F0.z + (1 - F0.z) * fr);
        float sp = fminf(D * Gs / (4 * nv * nl + 1e-4f), 40.0f);
        f = add(f, mul(F, sp));
      }
      out = add(out, mul(mulv(f, L->L), G));
    }
  }
  return out;
}
static inline v3 shnormal(const Tri *t, float u, float v) {
  return norm(add(mul(t->n0, 1 - u - v), add(mul(t->n1, u), mul(t->n2, v))));
}
static v3 shade(v3 o, v3 d, const Hit *h, Rng *r, int skip_shell) {
  const Tri *t = &tris[h->tri];
  const Mat *m = &mats[t->mat];
  v3 x = add(o, mul(d, h->t));
  v3 n = shnormal(t, h->u, h->v);
  v3 gn = norm(cross(t->e1, t->e2));
  if (dot(n, gn) < 0) gn = mul(gn, -1);
  if (dot(n, d) > 0) { n = mul(n, -1); gn = mul(gn, -1); }
  n = bumped(n, x, m->bump);
  v3 v = mul(d, -1);
  v3 col = m->emit;
  col = add(col, direct(x, n, v, m, r, 2, skip_shell, 1));
  /* ambient with occlusion */
  v3 tb, bb; basis(n, &tb, &bb);
  float occ = 0; int na = 4;
  for (int i = 0; i < na; i++) {
    float u1 = (i + rnd(r)) / na, u2 = rnd(r);
    float rr = sqrtf(u1), ph = 6.2831853f * u2;
    v3 w = add(add(mul(tb, rr * cosf(ph)), mul(bb, rr * sinf(ph))), mul(n, sqrtf(1 - u1)));
    Hit hh;
    if (trace(add(x, mul(gn, 0.03f)), w, 0.01f, ao_dist, skip_shell, 1, &hh)) occ += 1.0f - hh.t / ao_dist * 0.0f;
  }
  float ao = 1.0f - occ / na;
  v3 kd = mul(m->albedo, 1.0f - m->metal);
  float up = 0.6f + 0.4f * n.y;
  col = add(col, mul(mulv(kd, V(amb[0], amb[1], amb[2])), ao * up * 3.14159265f));
  /* one glossy reflection */
  {
    v3 R = sub(d, mul(n, 2 * dot(d, n)));
    float a = m->rough * m->rough;
    v3 j = V(rnd(r) * 2 - 1, rnd(r) * 2 - 1, rnd(r) * 2 - 1);
    R = norm(add(R, mul(j, a * 0.9f)));
    if (dot(R, gn) < 0.02f) R = norm(add(R, mul(gn, 0.05f - dot(R, gn))));
    float nv = fmaxf(dot(n, v), 0.0f), fr = powf(1 - nv, 5);
    float f0x = 0.04f + (m->albedo.x - 0.04f) * m->metal, f0y = 0.04f + (m->albedo.y - 0.04f) * m->metal, f0z = 0.04f + (m->albedo.z - 0.04f) * m->metal;
    float gl = 1.0f - m->rough;
    v3 F = V(f0x + (fmaxf(gl, f0x) - f0x) * fr, f0y + (fmaxf(gl, f0y) - f0y) * fr, f0z + (fmaxf(gl, f0z) - f0z) * fr);
    Hit hh; v3 Lr;
    if (trace(add(x, mul(gn, 0.03f)), R, 0.01f, 1e9f, skip_shell, 0, &hh)) {
      const Tri *t2 = &tris[hh.tri]; const Mat *m2 = &mats[t2->mat];
      v3 x2 = add(x, mul(R, hh.t)); v3 n2 = shnormal(t2, hh.u, hh.v);
      if (dot(n2, R) > 0) n2 = mul(n2, -1);
      Lr = add(m2->emit, add(direct(x2, n2, mul(R, -1), m2, r, 1, skip_shell, 0), mul(mulv(m2->albedo, V(amb[0], amb[1], amb[2])), 1.5f)));
    } else Lr = env(R);
    col = add(col, mulv(F, mul(Lr, ao * 0.5f + 0.5f)));
  }
  return col;
}

static int geti(FILE *f) { int v; if (fread(&v, 4, 1, f) != 1) exit(2); return v; }
int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: rt scene.bin config.txt out.raw\n"); return 1; }
  FILE *f = fopen(argv[1], "rb"); if (!f) return 1;
  ntri = geti(f); nmat = geti(f);
  mats = malloc(sizeof(Mat) * nmat);
  for (int i = 0; i < nmat; i++) { float b[9]; if (fread(b, 4, 9, f) != 9) return 2; mats[i].albedo = V(b[0], b[1], b[2]); mats[i].rough = b[3]; mats[i].metal = b[4]; mats[i].emit = V(b[5], b[6], b[7]); mats[i].bump = b[8]; mats[i].flags = geti(f); }
  tris = malloc(sizeof(Tri) * ntri); cent = malloc(sizeof(v3) * ntri);
  for (int i = 0; i < ntri; i++) {
    float b[18]; if (fread(b, 4, 18, f) != 18) return 2;
    v3 p0 = V(b[0], b[1], b[2]), p1 = V(b[3], b[4], b[5]), p2 = V(b[6], b[7], b[8]);
    tris[i].p0 = p0; tris[i].e1 = sub(p1, p0); tris[i].e2 = sub(p2, p0);
    tris[i].n0 = V(b[9], b[10], b[11]); tris[i].n1 = V(b[12], b[13], b[14]); tris[i].n2 = V(b[15], b[16], b[17]);
    tris[i].mat = geti(f);
    cent[i] = mul(add(p0, add(p1, p2)), 1.0f / 3);
  }
  fclose(f);
  nodes = malloc(sizeof(Node) * (2 * ntri + 2));
  build(0, ntri);
  /* config */
  int W = 800, H = 600, x0 = 0, y0 = 0, x1 = 0, y1 = 0, spp = 3;
  v3 eye = V(0, 0, 1000), tgt = V(0, 0, 0), up = V(0, 1, 0); float fov = 30;
  f = fopen(argv[2], "r"); if (!f) return 1;
  char key[64];
  while (fscanf(f, "%63s", key) == 1) {
    if (!strcmp(key, "size")) { if (fscanf(f, "%d %d", &W, &H) != 2) return 3; x1 = W; y1 = H; }
    else if (!strcmp(key, "crop")) { if (fscanf(f, "%d %d %d %d", &x0, &y0, &x1, &y1) != 4) return 3; }
    else if (!strcmp(key, "eye")) { if (fscanf(f, "%f %f %f", &eye.x, &eye.y, &eye.z) != 3) return 3; }
    else if (!strcmp(key, "target")) { if (fscanf(f, "%f %f %f", &tgt.x, &tgt.y, &tgt.z) != 3) return 3; }
    else if (!strcmp(key, "up")) { if (fscanf(f, "%f %f %f", &up.x, &up.y, &up.z) != 3) return 3; }
    else if (!strcmp(key, "fov")) { if (fscanf(f, "%f", &fov) != 1) return 3; }
    else if (!strcmp(key, "spp")) { if (fscanf(f, "%d", &spp) != 1) return 3; }
    else if (!strcmp(key, "xray")) { if (fscanf(f, "%d", &xray) != 1) return 3; }
    else if (!strcmp(key, "ambient")) { if (fscanf(f, "%f %f %f", &amb[0], &amb[1], &amb[2]) != 3) return 3; }
    else if (!strcmp(key, "ao")) { if (fscanf(f, "%f", &ao_dist) != 1) return 3; }
    else if (!strcmp(key, "ghost")) { if (fscanf(f, "%f %f %f %f %f %f", &ghost_k0, &ghost_k1, &ghost_p, &ghost_col.x, &ghost_col.y, &ghost_col.z) != 6) return 3; }
    else if (!strcmp(key, "light")) {
      Light *L = &lights[nlights++];
      if (fscanf(f, "%f %f %f %f %f %f %f %f %f %f %f %f", &L->c.x, &L->c.y, &L->c.z, &L->u.x, &L->u.y, &L->u.z, &L->v.x, &L->v.y, &L->v.z, &L->L.x, &L->L.y, &L->L.z) != 12) return 3;
      L->n = norm(cross(L->u, L->v)); L->area = 4 * len(L->u) * len(L->v);
    }
    else if (!strcmp(key, "env")) {
      if (fscanf(f, "%f %f %f %f %f %f %f", &env_dir[nenv].x, &env_dir[nenv].y, &env_dir[nenv].z, &env_w[nenv], &env_col[nenv].x, &env_col[nenv].y, &env_col[nenv].z) != 7) return 3;
      env_dir[nenv] = norm(env_dir[nenv]); nenv++;
    }
  }
  fclose(f);
  int w = x1 - x0, hgt = y1 - y0;
  float *img = calloc((size_t)w * hgt * 4, sizeof(float));
  v3 fw = norm(sub(tgt, eye)), rt = norm(cross(fw, up)), upv = cross(rt, fw);
  float th = tanf(fov * 0.5f * 3.14159265f / 180.0f);
  #pragma omp parallel for schedule(dynamic, 4)
  for (int py = 0; py < hgt; py++) {
    Rng r; r.s = 0x9e3779b9u ^ (uint32_t)((py + y0) * 7919 + 17);
    for (int px = 0; px < w; px++) {
      float acc[4] = { 0, 0, 0, 0 };
      for (int sy = 0; sy < spp; sy++) for (int sx = 0; sx < spp; sx++) {
        float fx = (px + x0 + (sx + rnd(&r)) / spp) / W * 2 - 1, fy = 1 - (py + y0 + (sy + rnd(&r)) / spp) / H * 2;
        v3 d = norm(add(fw, add(mul(rt, fx * th * W / H), mul(upv, fy * th))));
        v3 o = eye; Hit h; v3 col = V(0, 0, 0); float alpha = 0;
        if (!xray) {
          if (trace(o, d, 0.01f, 1e9f, 0, 0, &h)) { col = shade(o, d, &h, &r, 0); alpha = 1; }
        } else {
          float T = 1; float tmin = 0.01f; int solid = 0;
          for (int layer = 0; layer < 48; layer++) {
            if (!trace(o, d, tmin, 1e9f, 0, 0, &h)) break;
            const Tri *t = &tris[h.tri];
            if (mats[t->mat].flags & 1) {
              v3 n = shnormal(t, h.u, h.v);
              float e = 1 - fabsf(dot(n, d));
              float a = clampf(ghost_k0 + ghost_k1 * powf(e, ghost_p), 0, 0.95f);
              T *= 1 - a; tmin = h.t + 0.02f;
            } else { col = shade(o, d, &h, &r, 1); solid = 1; break; }
          }
          float g = 1 - T;
          col = add(mul(col, T), mul(ghost_col, g));
          alpha = solid ? 1 : g;
          if (!solid) col = mul(ghost_col, g);
        }
        acc[0] += col.x; acc[1] += col.y; acc[2] += col.z; acc[3] += alpha;
      }
      float k = 1.0f / (spp * spp);
      float *p = &img[((size_t)py * w + px) * 4];
      p[0] = acc[0] * k; p[1] = acc[1] * k; p[2] = acc[2] * k; p[3] = acc[3] * k;
    }
  }
  f = fopen(argv[3], "wb"); fwrite(img, sizeof(float), (size_t)w * hgt * 4, f); fclose(f);
  fprintf(stderr, "rendered %dx%d, %d triangles, %d nodes\n", w, hgt, ntri, nnodes);
  return 0;
}
