#include <cstdio>
#include <omp.h>
// CPU orthographic rasterizer. All distances in metres. No temporal sampling.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
using namespace std;
struct V {
  float x, y, z;
  V operator+(V a) const { return {x + a.x, y + a.y, z + a.z}; }
  V operator-(V a) const { return {x - a.x, y - a.y, z - a.z}; }
  V operator*(float k) const { return {x * k, y * k, z * k}; }
  V mul(V a) const { return {x * a.x, y * a.y, z * a.z}; }
  float dot(V a) const { return x * a.x + y * a.y + z * a.z; }
  float len() const { return sqrtf(dot(*this)); }
  V unit() const { return (*this) * (1.f / max(len(), 1e-12f)); }
};
struct Bone {
  V p, q, r;
  V axes[3];
  float blend;
};
inline float smoothmin(float a, float b, float k) {
  float t = max(k - abs(a - b), 0.f);
  return min(a, b) - .25f * t * t / k;
}
// Surface nets. Blend analytic ellipsoids and tapered segments into one skin.
extern "C" int skin(Bone *bones, int count, V *start, int X, int Y, int Z,
                    float h, V *out, int *tris, int *nt) {
  V origin = *start;
  int n = X * Y * Z, sy = X, sz = X * Y;
  vector<float> d(n, 5);
  vector<int> ids(n, -1);
  for (int j = 0; j < count; j++) {
    Bone b = bones[j];
    V v = b.q - b.p, inv = {1 / b.r.x, 1 / b.r.y, 1 / b.r.z};
    float vv = v.dot(v), rad = max({b.r.x, b.r.y, b.r.z}) + 2 * b.blend + 3 * h;
    V a = b.p - origin, c = b.q - origin;
    auto lo = [&](float x, float y) {
      return max(0, int((min(x, y) - rad) / h));
    };
    auto hi = [&](float x, float y, int m) {
      return min(m, int((max(x, y) + rad) / h) + 1);
    };
    int x0 = lo(a.x, c.x), x1 = hi(a.x, c.x, X), y0 = lo(a.y, c.y),
        y1 = hi(a.y, c.y, Y), z0 = lo(a.z, c.z), z1 = hi(a.z, c.z, Z);
#pragma omp parallel for num_threads(                                          \
        4) if ((x1 - x0) * (y1 - y0) * (z1 - z0) > 60000)
    for (int z = z0; z < z1; z++)
      for (int y = y0; y < y1; y++)
        for (int x = x0; x < x1; x++) {
          V p = V{x * h, y * h, z * h} - a;
          float f;
          if (vv > 0) {
            float t = clamp(p.dot(v) / vv, 0.f, 1.f);
            f = (p - v * t).len() - (b.r.x + (b.r.y - b.r.x) * t);
          } else {
            V l = V{p.dot(b.axes[0]), p.dot(b.axes[1]), p.dot(b.axes[2])}.mul(
                inv);
            float k = l.len();
            f = k * (k - 1) / max(l.mul(inv).len(), 1e-7f);
          }
          int i = x + y * sy + z * sz;
          d[i] = smoothmin(d[i], f, b.blend);
        }
  }
  int nv = 0, ni = 0, steps[] = {1, sy, sz};
  for (int z = 1; z < Z - 1; z++)
    for (int y = 1; y < Y - 1; y++)
      for (int x = 1; x < X - 1; x++) {
        int i = x + y * sy + z * sz;
        float s = d[i];
        if (abs(s) > 2.5 * h)
          continue;
        V p{}, g{};
        int crossings = 0;
        for (int k = 0; k < 8; k++) {
          int u = k & 1, v = (k >> 1) & 1, w = k >> 2,
              ii = i + u + sy * v + sz * w;
          V corner = {(float)u, (float)v, (float)w};
          g = g + (corner - V{.5, .5, .5}) * d[ii];
          for (int e = 0; e < 3; e++)
            if (!(k & (1 << e))) {
              float l = d[ii], r = d[ii + steps[e]];
              if ((l < 0) == (r < 0))
                continue;
              V t = corner;
              (&t.x)[e] = l / (l - r);
              p = p + t;
              crossings++;
            }
        }
        if (!crossings)
          continue;
        out[2 * nv] =
            origin +
            (V{float(x), float(y), float(z)} + p * (1.f / crossings)) * h;
        out[2 * nv + 1] = g.unit();
        ids[i] = nv++;
        for (int e = 0; e < 3; e++)
          if ((s < 0) != (d[i + steps[e]] < 0)) {
            int u = steps[(e + 1) % 3], v = steps[(e + 2) % 3];
            if (s > 0)
              swap(u, v);
            int a = ids[i], b = ids[i - u], c = ids[i - u - v], f = ids[i - v];
            if (min({b, c, f}) < 0)
              continue;
            for (int t : {a, b, c, a, c, f})
              tris[ni++] = t;
          }
      }
  *nt = ni / 3;
  return nv;
}
struct Vertex {
  V pos, n;
  float mark;
};
struct Face {
  int i, j, k, mat;
};
struct Mat {
  V light, dark, alt, shade;
  float width, group, lit, cast;
};
struct Cam {
  V o, x, y, z;
  float scale;
  V proj(V p, int w, int h) const {
    p = p - o;
    return {w * .5f + scale * x.dot(p), h * .5f + scale * y.dot(p), z.dot(p)};
  }
};
struct Pixel {
  float depth = -1000;
  int mat = 0;
  V norm;
  float mark;
};
struct Buffer {
  int w, h;
  Cam cam;
  Vertex *verts;
  Face *faces;
  Mat *mats;
  vector<V> uv;
  vector<Pixel> image;
  vector<float> shadow;
  void draw(int nv, int nf, bool light) {
    uv.resize(nv);
    if (light)
      shadow.assign(w * h, -1000);
    else
      image.resize(w * h);
    for (int i = 0; i < nv; i++)
      uv[i] = cam.proj(verts[i].pos, w, h);
    int strips = omp_get_thread_limit() == 1 ? 1 : 16;
#pragma omp parallel for num_threads(4) schedule(dynamic)
    for (int strip = 0; strip < strips; strip++) {
      int first = strip * h / strips, last = (strip + 1) * h / strips;
      for (int j = 0; j < nf; j++) {
        Face f = faces[j];
        if (light && !mats[f.mat].cast)
          continue;
        V a = uv[f.i], b = uv[f.j], c = uv[f.k];
        int y0 = max(first, (int)ceilf(min({a.y, b.y, c.y}))),
            y1 = min(last - 1, (int)floorf(max({a.y, b.y, c.y})));
        if (y1 < y0)
          continue;
        int x0 = max(0, (int)ceilf(min({a.x, b.x, c.x}))),
            x1 = min(w - 1, (int)floorf(max({a.x, b.x, c.x})));
        if (x1 < x0)
          continue;
        b = b - a;
        c = c - a;
        float det = b.x * c.y - c.x * b.y;
        if (abs(det) < 1e-9f)
          continue;
        float ux = c.y / det, uy = -c.x / det, vx = -b.y / det, vy = b.x / det;
        for (int y = y0; y <= y1; y++)
          for (int x = x0; x <= x1; x++) {
            float u = ux * (x - a.x) + uy * (y - a.y),
                  v = vx * (x - a.x) + vy * (y - a.y);
            if (u < -.00001f || v < -.00001f || u + v > 1.00001f)
              continue;
            float depth = a.z + u * b.z + v * c.z;
            int i = y * w + x;
            if (light) {
              shadow[i] = max(shadow[i], depth);
              continue;
            }
            Pixel &q = image[i];
            if (depth <= q.depth + .000006f)
              continue;
            const Vertex &A = verts[f.i], &B = verts[f.j], &C = verts[f.k];
            q = {depth, f.mat, (A.n * (1 - u - v) + B.n * u + C.n * v).unit(),
                 A.mark * (1 - u - v) + B.mark * u + C.mark * v};
          }
      }
    }
  }
  float shadowing(V p, float cosine) {
    V t = cam.proj(p, w, h);
    int x = t.x, y = t.y;
    if (x < 1 || y < 1 || x >= w - 1 || y >= h - 1)
      return 0;
    float dx = t.x - x, dy = t.y - y;
    float b = t.z + (1.45f + 1.42f / max(.10f, cosine)) / cam.scale;
    const float *s = &shadow[y * w + x];
    return ((s[0] > b) * (1 - dx) + (s[1] > b) * dx) * (1 - dy) +
           ((s[w] > b) * (1 - dx) + (s[w + 1] > b) * dx) * dy;
  }
};
extern "C" void paint(Vertex *verts, int nv, Face *faces, int nf, Mat *mats,
                      Cam *cameras, int w, int h, int size, float line,
                      V *colors, uint8_t *out) {
  Cam cam = cameras[0], sun = cameras[1];
  Buffer map{size, size, sun, verts, faces, mats},
      screen{w, h, cam, verts, faces, mats};
  map.draw(nv, nf, true);
  screen.draw(nv, nf, false);
  Pixel *buf = screen.image.data();
  vector<uint8_t> edge(w * h);
#pragma omp parallel for num_threads(4)
  for (int y = 0; y < h; y++)
    for (int x = 0; x < w; x++) {
      int i = y * w + x;
      Pixel q = buf[i];
      Mat m = mats[q.mat];
      V result;
      if (!q.mat)
        result = colors[0] * (1.f - y * 1.f / h) + colors[1] * (y * 1.f / h);
      else {
        V p = cam.o + cam.x * ((x - w * .5f) / cam.scale) +
              cam.y * ((y - h * .5f) / cam.scale) + cam.z * q.depth;
        V n = q.norm;
        if (n.dot(cam.z) < 0)
          n = n * (-1);
        float cos = n.dot(sun.z);
        float dark = cos < .085f ? 1.f : map.shadowing(p, cos);
        V base = q.mark > 0 ? m.alt : m.light,
          shade = q.mark > 0 ? m.shade : m.dark;
        // Contact darkening in the short range only.
        float occlusion = 0;
        if (m.group == 71 || m.group == 1 || m.group == 5 || m.group == 8) {
          dark = n.dot((sun.z + cam.z * .78f + V{0, 0, .15f}).unit()) < .19f;
        }
        if (m.lit < 1 && m.group != 1 && m.group != 71) {
          for (int k : {3, 9, 19}) {
            int r = max(1, (int)(k * line * .32f));
            if (x < r || x >= w - r || y < r || y >= h - r)
              continue;
            for (int step : {-r, r, -r * w, r * w}) {
              float dz = buf[i + step].depth - q.depth;
              if (dz > 0 && dz < .12f) {
                V off = (abs(step) == r ? cam.x : cam.y) *
                            ((step < 0 ? -r : r) / cam.scale) +
                        cam.z * dz;
                occlusion += clamp(n.dot(off.unit()) - .12f, 0.f, 1.f) *
                             (.12f - dz) * .61f;
              }
            }
          }
        }
        result = (base * (1 - dark) + shade * dark) *
                 (1 - clamp(occlusion, 0.f, .26f));
        result = result * (1 - m.lit) + base * m.lit;
        float haze = clamp((-q.depth - colors[3].x) * colors[3].y, 0.f, .66f);
        result = result * (1 - haze) + colors[1] * haze;
        if (x > 0 && y > 0 && x < w - 1 && y < h - 1 && m.width > 0) {
          float strength = 0;
          for (int d : {-1, 1, -w, w}) {
            Pixel r = buf[i + d];
            if (q.depth < r.depth && mats[r.mat].width > 0)
              continue;
            Mat other = mats[r.mat];
            float dist = (q.depth - r.depth) * cam.scale;
            if (m.group == 1 && other.group == 1 && dist < .029f * cam.scale)
              continue;
            if (m.group == 9 && other.group == 9)
              continue;
            if (m.group == 71 && other.group == 71)
              continue;
            if ((m.group == 71 && other.group == 1) ||
                (m.group == 1 && other.group == 71)) {
              if (dist < .024f * cam.scale)
                continue;
            }
            if (m.group != other.group || dist > max(6.f, cam.scale * .008f))
              strength = max(strength, m.width);
            else if (n.dot(r.norm) < .53f && m.group > 1)
              strength = max(strength, m.width * .48f);
          }
          edge[i] = min(255.f, strength * 120 * (1 - haze));
        }
      }
      for (int k = 0; k < 3; k++)
        out[3 * i + k] = clamp((&result.x)[k] + .5f, 0.f, 255.f);
    }
  // Stroke centred on the visible contour with a subpixel coverage ramp.
  vector<float> coverage(w * h);
  for (int y = 0; y < h; y++)
    for (int x = 0; x < w; x++) {
      int strength = edge[y * w + x];
      if (!strength)
        continue;
      float radius = strength * line / 240.f + .5f;
      int rad = int(radius);
      for (int b = max(y - rad, 0); b <= min(h - 1, y + rad); b++)
        for (int a = max(0, x - rad); a <= min(w - 1, x + rad); a++) {
          float dist = sqrtf((a - x) * (a - x) + (b - y) * (b - y));
          float &alpha = coverage[b * w + a];
          alpha = max(alpha, min({strength / 75.f, 1.f, radius - dist}));
        }
    }
#pragma omp parallel for num_threads(4)
  for (int y = 0; y < h; y++)
    for (int x = 0; x < w; x++) {
      float alpha = coverage[y * w + x];
      if (alpha > 0)
        for (int k = 0; k < 3; k++) {
          auto &c = out[3 * (y * w + x) + k];
          c = c * (1 - alpha) + (&colors[2].x)[k] * alpha;
        }
    }
}
