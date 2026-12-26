#pragma once
#include "face.h"
namespace atelier::tokuda {
// Transparent watercolour over the brow, with a clear aperture around each eye.
// Both VRM and GLB can drive this with a position morph alone.
int washTexture(const string &name) {
    bool blue = name == "Chill wash";
    bool glint = name == "Gold wash";
    png_image im{};
    im.version = PNG_IMAGE_VERSION;
    im.width = 512;
    im.height = 512;
    im.format = PNG_FORMAT_RGBA;
    vector<uint8_t> data;
    for (int j = 0; j < 512; j++)
        for (int i = 0; i < 512; i++) {
            double y = 160 + (j + .5) * 160 / 512., x = (i + .5 - 256) * 176 / 512., a = abs(x);
            V c = blue ? rgb(0x5c70ac) : rgb(0x2a1a20);
            double opacity = smooth(blue ? 315 : 295, 211, y) * .72 * smooth(86, 72, a);
            if (blue)
                opacity *= smooth(.76, 1.39, oval(a, y, 41, 263, 18, 15));
            if (glint) {
                double r = hypot(i - 255.5, j - 255.5) / 256.;
                c = rgb(0xffbb20);
                opacity = .84 * bell(r, 0, .47) * smooth(1, .86, r);
            }
            for (double v : {c.x, c.y, c.z, opacity * 255})
                data.push_back(round(v));
        }
    size_t size = 0;
    png_image_write_to_memory(&im, nullptr, &size, 0, data.data(), 0, nullptr);
    vector<uint8_t> png(size);
    if (!png_image_write_to_memory(&im, png.data(), &size, 0, data.data(), 0, nullptr))
        throw runtime_error(im.message);
    imgs.emplace_back(name, move(png));
    materials.push_back({name, int(imgs.size()) - 1, false});
    return materials.size() - 1;
}
void effects() {
    for (bool blue : {false, true}) {
        part(blue ? "26 / Shock tint" : "27 / Conspiracy shadow");
        string key = blue ? "pale" : "scheme";
        poseGrid(washTexture(blue ? "Chill wash" : "Brow wash"), 72, 44,
                 [&](double u, double v, const string &k) {
                     double y = 160 + 160 * v, x = (2 * u - 1) * skull.w(y) * .966;
                     return Pt(facePoint(x, y) + Z * (k == key ? 3.16 : -4), white, .5 + x / 176, v);
                 },
                 1, {key});
    }
    part("28 / Glints");
    int halo = washTexture("Gold wash");
    for (int s : {-1, 1}) {
        poseGrid(halo, 20, 16,
                 [&](double u, double v, const string &k) {
                     double x = 38.5 * s + (u - .5) * 48, y = 267 + (v - .5) * 44;
                     return Pt(facePoint(x, y) + Z * (k.empty() ? -6 : 4.2), white, u, v);
                 },
                 1, {"scheme_glint"});
        for (int ray : {0, 1})
            poseGrid(detail, 6, 36,
                     [&](double u, double v, const string &k) {
                         double t = 2 * v - 1,
                                rad = (.22 + 1.14 * (1 - abs(t)) + 7 * pow(1 - abs(t), 7)) * (2 * u - 1);
                         double x = 38.5 * s + (ray ? t * 30 : rad), y = 267 + (ray ? rad : t * 34);
                         return Pt(facePoint(x, y) + Z * (k.empty() ? -5 : 5),
                                   mix(rgb(0xffce41), white, smooth(1., .42, abs(2 * u - 1))));
                     },
                     ray ? -1 : 1, {"scheme_glint"});
    }
    part("29 / Sweat and stress lines");
    for (int i = -11; i <= 11; i++) {
        double x = i * 6.32;
        poseGrid(detail, 2, 18,
                 [&](double u, double v, const string &k) {
                     double y =
                         mix(174. + abs(x) * .61, 285 + 19 * rnd(i + 11) - 51 * bell(abs(x), 41, 18), v);
                     return Pt(facePoint(x + (u - .5) * .85 * pow(sin(pi * v), .62), y) +
                                   Z * (k.empty() ? -5 : 3.52),
                               rgb(0x566085));
                 },
                 1, {"pale_marks"});
    }
    for (int s : {-1, 1})
        for (auto drop : vector<V>{{71, 289, 3.6}, {63, 311, 3.1}, {52, 335, 2.5}}) {
            poseGrid(detail, 20, 24,
                     [&](double u, double v, const string &k) {
                         double a = u * tau, r = drop.z * pow(sin(pi * pow(v, 2.4)), .56);
                         double x = drop.x * s + r * sin(a), y = drop.y + (v - .62) * drop.z * 5.3 + 2 * s;
                         V col = mix(rgb(0xa69aa0), rgb(0xd9e2f5), smooth(.04, .56, cos(a)));
                         col = mix(col, white,
                                   smooth(.78, .94, cos(a + .4)) * bell(v, .72, .21) + smooth(.82, 1, v));
                         return Pt(facePoint(x, y) + Z * ((k.empty() ? -6 : 3.91) + r * .7 * cos(a)), col);
                     },
                     1, {"pale_marks"});
        }
}
} // namespace atelier::tokuda
