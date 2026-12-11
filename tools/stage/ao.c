/* Per-vertex ambient occlusion baker. ao tris.bin pts.bin out.bin dist nsamp
   tris.bin: int32 n, then n x (float p[9], int32 group)
   pts.bin:  int32 m, then m x (float p[3], float n[3], int32 group)
   out.bin:  m x float[2]  (occlusion by everything, occlusion by the point's own group) as visibility 0..1 */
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
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline v3 cross(v3 a, v3 b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline v3 norm(v3 a) { float l = sqrtf(dot(a, a)); return l > 0 ? mul(a, 1.0f / l) : a; }
typedef struct { v3 p0, e1, e2; int g; } Tri;
typedef struct { v3 lo, hi; int left, right, start, count; } Node;
static Tri *tris; static int ntri; static Node *nodes; static int nnodes; static v3 *cent;
static void bounds(int s, int c, v3 *lo, v3 *hi) {
  *lo = V(1e30f, 1e30f, 1e30f); *hi = V(-1e30f, -1e30f, -1e30f);
  for (int i = s; i < s + c; i++) { Tri *t = &tris[i]; v3 p[3] = { t->p0, add(t->p0, t->e1), add(t->p0, t->e2) };
    for (int k = 0; k < 3; k++) { if (p[k].x < lo->x) lo->x = p[k].x; if (p[k].y < lo->y) lo->y = p[k].y; if (p[k].z < lo->z) lo->z = p[k].z;
      if (p[k].x > hi->x) hi->x = p[k].x; if (p[k].y > hi->y) hi->y = p[k].y; if (p[k].z > hi->z) hi->z = p[k].z; } }
}
static int build(int s, int c) {
  int id = nnodes++; Node *n = &nodes[id]; bounds(s, c, &n->lo, &n->hi); n->start = s; n->count = c; n->left = n->right = -1;
  if (c <= 4) return id;
  v3 e = sub(n->hi, n->lo); int ax = e.x > e.y ? (e.x > e.z ? 0 : 2) : (e.y > e.z ? 1 : 2);
  float mid = 0; for (int i = s; i < s + c; i++) mid += ((float *)&cent[i])[ax]; mid /= c;
  int i = s, j = s + c - 1;
  while (i <= j) { if (((float *)&cent[i])[ax] < mid) i++; else { Tri t = tris[i]; tris[i] = tris[j]; tris[j] = t; v3 q = cent[i]; cent[i] = cent[j]; cent[j] = q; j--; } }
  int lc = i - s; if (lc == 0 || lc == c) lc = c / 2;
  int l = build(s, lc), r = build(s + lc, c - lc); nodes[id].left = l; nodes[id].right = r; nodes[id].count = 0; return id;
}
static inline int hitbox(const Node *n, v3 o, v3 inv, float tmax) {
  float t0 = (n->lo.x - o.x) * inv.x, t1 = (n->hi.x - o.x) * inv.x; if (t0 > t1) { float t = t0; t0 = t1; t1 = t; }
  float a = t0, b = t1;
  t0 = (n->lo.y - o.y) * inv.y; t1 = (n->hi.y - o.y) * inv.y; if (t0 > t1) { float t = t0; t0 = t1; t1 = t; } if (t0 > a) a = t0; if (t1 < b) b = t1;
  t0 = (n->lo.z - o.z) * inv.z; t1 = (n->hi.z - o.z) * inv.z; if (t0 > t1) { float t = t0; t0 = t1; t1 = t; } if (t0 > a) a = t0; if (t1 < b) b = t1;
  return b >= a && b > 0 && a < tmax;
}
/* nearest hit distance within tmax, or -1; only = group filter (-1 = all) */
static float trace(v3 o, v3 d, float tmax, int only) {
  v3 inv = V(1.0f / (fabsf(d.x) > 1e-9f ? d.x : 1e-9f), 1.0f / (fabsf(d.y) > 1e-9f ? d.y : 1e-9f), 1.0f / (fabsf(d.z) > 1e-9f ? d.z : 1e-9f));
  int stack[64], sp = 0; stack[sp++] = 0; float best = tmax; int found = 0;
  while (sp) { const Node *n = &nodes[stack[--sp]]; if (!hitbox(n, o, inv, best)) continue;
    if (n->left < 0) { for (int i = n->start; i < n->start + n->count; i++) { const Tri *t = &tris[i]; if (only >= 0 && t->g != only) continue;
        v3 p = cross(d, t->e2); float det = dot(t->e1, p); if (fabsf(det) < 1e-12f) continue; float id = 1.0f / det; v3 s = sub(o, t->p0);
        float u = dot(s, p) * id; if (u < 0 || u > 1) continue; v3 q = cross(s, t->e1); float v = dot(d, q) * id; if (v < 0 || u + v > 1) continue;
        float tt = dot(t->e2, q) * id; if (tt > 0.02f && tt < best) { best = tt; found = 1; } } }
    else { stack[sp++] = n->left; stack[sp++] = n->right; } }
  return found ? best : -1.0f;
}
static inline float radinv(uint32_t b) { b = (b << 16) | (b >> 16); b = ((b & 0x55555555u) << 1) | ((b & 0xAAAAAAAAu) >> 1); b = ((b & 0x33333333u) << 2) | ((b & 0xCCCCCCCCu) >> 2);
  b = ((b & 0x0F0F0F0Fu) << 4) | ((b & 0xF0F0F0F0u) >> 4); b = ((b & 0x00FF00FFu) << 8) | ((b & 0xFF00FF00u) >> 8); return b * 2.3283064365386963e-10f; }
static inline uint32_t hash(uint32_t x) { x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16; return x; }
int main(int argc, char **argv) {
  if (argc < 6) return 1;
  float D = atof(argv[4]); int NS = atoi(argv[5]);
  FILE *f = fopen(argv[1], "rb"); if (!f) return 2; if (fread(&ntri, 4, 1, f) != 1) return 2;
  tris = malloc(sizeof(Tri) * ntri); cent = malloc(sizeof(v3) * ntri); nodes = malloc(sizeof(Node) * (2 * ntri + 2));
  for (int i = 0; i < ntri; i++) { float p[9]; int g; if (fread(p, 4, 9, f) != 9 || fread(&g, 4, 1, f) != 1) return 2;
    tris[i].p0 = V(p[0], p[1], p[2]); tris[i].e1 = V(p[3] - p[0], p[4] - p[1], p[5] - p[2]); tris[i].e2 = V(p[6] - p[0], p[7] - p[1], p[8] - p[2]); tris[i].g = g;
    cent[i] = V((p[0] + p[3] + p[6]) / 3, (p[1] + p[4] + p[7]) / 3, (p[2] + p[5] + p[8]) / 3); }
  fclose(f); build(0, ntri);
  f = fopen(argv[2], "rb"); int m; if (!f || fread(&m, 4, 1, f) != 1) return 3;
  float *pts = malloc(sizeof(float) * 6 * (size_t)m); int *grp = malloc(sizeof(int) * (size_t)m); float *out = malloc(sizeof(float) * 2 * (size_t)m);
  for (int i = 0; i < m; i++) { if (fread(pts + 6 * (size_t)i, 4, 6, f) != 6 || fread(grp + i, 4, 1, f) != 1) return 3; }
  fclose(f);
  #pragma omp parallel for schedule(dynamic, 256)
  for (int i = 0; i < m; i++) {
    v3 p = V(pts[6 * i], pts[6 * i + 1], pts[6 * i + 2]), n = norm(V(pts[6 * i + 3], pts[6 * i + 4], pts[6 * i + 5]));
    v3 a = fabsf(n.x) < 0.9f ? V(1, 0, 0) : V(0, 1, 0); v3 t = norm(cross(a, n)), b = cross(n, t);
    v3 o = add(p, mul(n, 0.06f)); uint32_t h = hash((uint32_t)i * 2654435761u + 12345u); float r0 = (h & 0xFFFF) / 65536.0f, r1 = (h >> 16) / 65536.0f;
    float occ = 0, occs = 0;
    for (int s = 0; s < NS; s++) { float u = (s + 0.5f) / NS + r0; u -= floorf(u); float v = radinv((uint32_t)s) + r1; v -= floorf(v);
      float r = sqrtf(u), ph = 6.2831853f * v; float x = r * cosf(ph), y = r * sinf(ph), z = sqrtf(fmaxf(0.0f, 1 - u));
      v3 d = add(add(mul(t, x), mul(b, y)), mul(n, z));
      float tt = trace(o, d, D, -1); if (tt > 0) { float w = 1 - tt / D; occ += w; }
      float ts = trace(o, d, D, grp[i]); if (ts > 0) { float w = 1 - ts / D; occs += w; } }
    out[2 * i] = 1 - occ / NS; out[2 * i + 1] = 1 - occs / NS;
  }
  f = fopen(argv[3], "wb"); fwrite(out, 4, 2 * (size_t)m, f); fclose(f);
  fprintf(stderr, "ao: %d triangles, %d nodes, %d points\n", ntri, nnodes, m); return 0;
}
