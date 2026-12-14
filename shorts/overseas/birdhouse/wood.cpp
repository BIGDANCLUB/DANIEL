// Included after the shared rasterizer. Reuse its z-buffer without its
// lighting or stroke pass. Face.mat here encodes a board ID, zero elsewhere.
extern "C" void wood_mask(Vertex *v, int nv, Face *f, int nf, Cam *cam,
                          int w, int h, uint8_t *mask) {
  Buffer screen{w, h, *cam, v, f, nullptr};
  screen.draw(nv, nf, false);
  const Pixel *buf = screen.image.data();
  // Keep a three-pixel margin around silhouettes, joints, holes and props.
  for (int y = 3; y < h - 3; ++y)
    for (int x = 3; x < w - 3; ++x) {
      int i = y * w + x;
      const auto &a = buf[i];
      if (!a.mat) continue;
      bool inside = true;
      for (int d : {-1, 1, -w, w, -3, 3, -3*w, 3*w,
                    -2*w-2, -2*w+2, 2*w-2, 2*w+2}) {
        const auto &b = buf[i+d];
        if (a.mat != b.mat || a.norm.dot(b.norm) < .9999f) {
          inside = false;
          break;
        }
      }
      mask[i] = inside;
    }
}


// Count raw dark pixels, then exclude isolated ink flecks at fine grain,
// screws and junctions. Connectivity also finds long, one-pixel-wide strips.
extern "C" int black_pixels(const uint8_t *mask, const uint8_t *rgb,
                            int w, int h, int *filled) {
  vector<uint8_t> dark(w*h);
  vector<int> points, island;
  for (int i = 0; i < w*h; ++i) {
    if (mask[i] && max({rgb[i*3], rgb[i*3+1], rgb[i*3+2]}) <= 55) {
      dark[i] = 1;
      points.push_back(i);
    }
  }
  *filled = 0;
  // The mask has a 3 px empty border.
  for (int i : points) {
    if (!dark[i]) continue;
    island.clear();
    island.push_back(i);
    dark[i] = 0;
    for (size_t j = 0; j < island.size(); ++j) {
      for (int d : {-w-1,-w,-w+1,-1,1,w-1,w,w+1}) {
        int k = island[j]+d;
        if (dark[k]) {
          dark[k] = 0;
          island.push_back(k);
        }
      }
    }
    if (island.size() >= 32) *filled += island.size();
  }
  return points.size();
}
