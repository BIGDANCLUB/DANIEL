// Orthographic, two-sided CPU rasterizer for the moving dolls in chapter 6.
// Matrices map Blender coordinates to camera space (X right, Y away, Z up).
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
using Byte = unsigned char;
struct Vertex {
  float x, y, z, nx, ny, nz, u, v;
};
struct Pixel {
  Byte r, g, b, a;
};

inline Byte channel(float x) { return min(max(x, 0.f), 255.f); }

extern "C" void draw(int W, int H, float scale, Pixel *out, float *depth,
                     const Vertex *in, int count, const int *faces, int n,
                     const float *m, const Byte *tex, const float *color,
                     const float *light) {
  vector<Vertex> v(count);
  for (int i = 0; i < count; ++i) {
    auto p = in[i];
    auto dot = [&](int j) {
      return m[j] * p.x + m[j + 1] * p.y + m[j + 2] * p.z + m[j + 3];
    };
    auto normal = [&](int j) {
      return m[j] * p.nx + m[j + 1] * p.ny + m[j + 2] * p.nz;
    };
    v[i] = {W * .5f + scale * dot(0),
            dot(4),
            H * .5f - scale * dot(8),
            normal(12),
            normal(15),
            normal(18),
            p.u,
            p.v};
  }
  for (int j = 0; j < 3 * n; j += 3) {
    auto a = v[faces[j]], b = v[faces[j + 1]], c = v[faces[j + 2]];
    int l = max(0, int(ceil(min({a.x, b.x, c.x})))),
        r = min(W - 1, int(floor(max({a.x, b.x, c.x}))));
    int t = max(0, int(ceil(min({a.z, b.z, c.z})))),
        d = min(H - 1, int(floor(max({a.z, b.z, c.z}))));
    if (l > r || t > d)
      continue;
    float bx = b.x - a.x, by = b.z - a.z, cx = c.x - a.x, cy = c.z - a.z;
    float det = bx * cy - by * cx;
    if (abs(det) < 1e-8f)
      continue;
    bx /= det;
    by /= det;
    cx /= det;
    cy /= det;
    for (int y = t; y <= d; ++y)
      for (int x = l; x <= r; ++x) {
        float B = (x - a.x) * cy - (y - a.z) * cx,
              C = bx * (y - a.z) - by * (x - a.x), A = 1 - B - C;
        if (min({A, B, C}) < -.0001f)
          continue;
        int i = y * W + x;
        float z = A * a.y + B * b.y + C * c.y;
        if (z >= depth[i])
          continue;
        depth[i] = z;
        float X = A * a.nx + B * b.nx + C * c.nx,
              Y = A * a.ny + B * b.ny + C * c.ny,
              Z = A * a.nz + B * b.nz + C * c.nz;
        float h = 1 / sqrtf(X * X + Y * Y + Z * Z + 1e-9f);
        X *= h;
        Y = abs(Y) * h;
        Z *= h;
        float red = color[0], green = color[1], blue = color[2];
        if (tex) {
          int u = clamp(int(A * a.u + B * b.u + C * c.u), 0, 1599);
          int v = clamp(int(A * a.v + B * b.v + C * c.v), 0, 1599);
          auto rgb = tex + (v * 1600 + u) * 3;
          red = rgb[0];
          green = rgb[1];
          blue = rgb[2];
        }
        float diffuse = .77f + .26f * Y + .16f * Z - .036f * X;
        float rim =
            max(0.f, 1 - Y * 1.25f) * max(0.f, .68f + .52f * Z - .25f * X);
        float key = max(0.f, .73f * Z - .61f * X + .30f * Y);
        float shine = key * key * key * key;
        float edge = (rim * 114 + shine * 39) * light[3];
        out[i] = {channel(red * diffuse * light[0] + edge + 5),
                  channel(green * diffuse * light[1] + edge * light[4] + 2),
                  channel(blue * diffuse * light[2] + edge * light[5] + 6),
                  255};
      }
  }
}

// Short-range contact shadows, biased upward toward the window.
extern "C" void finish(int W, int H, float scale, Pixel *out, const float *z) {
  int r = max(1, int(.012f * scale));
  int offsets[] = {-1,         1,          -W, -W - 1, -W + 1, -2 * W,
                   -3 * W - 2, -4 * W + 2, W,  2,      -2,     -6 * W};
  for (int y = 0; y < H; ++y)
    for (int x = 0; x < W; ++x) {
      int i = y * W + x;
      if (!out[i].a)
        continue;
      float occ = 0;
      for (int off : offsets) {
        int k = i + r * off;
        if (k < 0 || k >= W * H || abs(k % W - x) > 3 * r)
          continue;
        float dz = z[i] - z[k];
        if (dz > .013f && dz < .34f)
          occ += min(1.f, dz * 26) * (1 - dz * 2.7f);
      }
      auto &p = out[i];
      p.r *= 1 - .025f * occ;
      p.g *= 1 - .03f * occ;
      p.b *= 1 - .028f * occ;
    }
}
