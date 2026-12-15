#pragma once
#include "paint.h"
#include "morph.h"
#include "shadow.h"
namespace atelier {
// Squared jaw, broad chin and high bridge, in the staff drawing coordinates.
const Profile head{{33, .1, 2, 1.7},       {37, 23, 27, -28},     {49, 40, 47, -43},
                   {67, 51, 60, -58},      {85, 54, 65, -63},     {103, 53.6, 64, -60},
                   {116, 51.5, 63.6, -55}, {126, 51.6, 64, -48},  {137, 49, 65, -36},
                   {149, 46.5, 65.2, -19}, {158, 44.2, 65, -5},   {163, 42.4, 63.2, 5},
                   {169, 36, 61.6, 19},    {175, 29.5, 61, 31},   {181, 20.8, 60.6, 42},
                   {186.6, 10, 59, 51},    {187, .04, 55.5, 55.3}};
const Curve bridge{{109, 0},       {118, .73},    {126, 3.43}, {134, 8.29}, {139, 16.46},  {141.1, 17.02},
                   {143.8, 12.22}, {148.2, 6.75}, {151, 4.94}, {157, 3.83}, {159.6, 3.11}, {161.2, 1.37},
                   {163.8, 1.96},  {166.4, 1.13}, {169, .54},  {174, 0}};
double center(double y) {
    return mix(head.b(y), head.f(y), .49);
}
double eyeField(double a, double y) {
    static const Curve depth{{0, 63.8},   {8, 62.3},   {10, 61.3},  {14, 57.25}, {18, 55.86}, {24, 53.94},
                             {30, 51.87}, {34, 49.31}, {38, 44.86}, {41, 39.98}, {45, 33.8},  {49, 22.2}};
    return depth(a) - .0036 * sq(y - 117.) +
           (.031 + .009 * (a - 24)) * smooth(13, 20, a) * smooth(39, 32, a) * (y - 117);
}
V facePoint(double x, double y) {
    double w = head.w(y), a = abs(x), q = clamp(a / w, 0., 1.), c = sqrt(max(0., 1 - q * q));
    double z = mix(center(y), head.f(y), pow(c, .94));
    z += (1.46 * bell(a, 27, 13) * bell(y, 133, 9) + .9 * bell(a, 24, 15) * bell(y, 101, 5)) * c;
    z += bridge(y) * bell(x, 0, 7.52 + 6 * smooth(146, 156, y)) * c;
    z += .9 * bell(a, 4.66, 2.9) * bell(y, 146.8, 3.2) * c;
    double contact = smooth(95, 104, y) * smooth(138, 128, y) * smooth(6, 11, a) * smooth(46, 40, a);
    z = mix(z, eyeField(a, y), contact);
    return {x, y, z};
}
int complexion;
Pt faceUV(V p, V c = white) {
    return Pt(p, c, .5 + p.x / 116., (p.y - 40) / 151.);
}
V shadeFace(double x, double y) {
    double a = abs(x), edge = a / max(1., head.w(y));
    V c = mix(rgb(0xffdec2), rgb(0xefbb9d), .22 + .24 * smooth(-28, 42, x) + .16 * bell(y, 122, 35));
    c = mix(c, rgb(0xc28165), .53 * smooth(.69, 1, edge));
    c = mix(c, rgb(0xf5c8a9), .65 * bell(edge, .975, .023) * smooth(140, 156, y));
    c = mix(c, rgb(0xe99877), .34 * smooth(98, 70, y - 12 * sq(a / 45.)));
    c = mix(c, rgb(0xedb18b), .23 * bell(a, 30, 12) * bell(y, 130, 8));
    c = mix(c, rgb(0xe59276), .32 * bell(a, 23, 12) * bell(y, 109, 5.8));
    c = mix(c, rgb(0xf0a78c), .3 * bell(a, 25, 15) * bell(y, 123, 1.22));
    c = mix(c, rgb(0xb7674f), .22 * bell(x, .71, 1.4) * bell(y, 135, 11));
    c = mix(c, rgb(0xfff4e4), .74 * bell(x, -2.41, 2.56) * bell(y, 138, 6));
    c = mix(c, rgb(0xfff6e6), .98 * bell(x, -.23, 1.17) * bell(y, 141, 1.3));
    c = mix(c, rgb(0xd77557), .31 * bell(x, 1.41, 2.51) * bell(y, 148, 2.38));
    c = mix(c, rgb(0xb4644c), .45 * bell(x, 0, .43) * bell(y, 147.35, 2.76));
    c = mix(c, rgb(0xf99879), .24 * bell(x, 0, 10) * bell(y, 161.21, 2));
    c = mix(c, rgb(0xd48765), .28 * bell(x, .35, 4.4) * bell(y, 166.3, 1.73));
    c = mix(c, rgb(0xfffdf2), .87 * bell(x, -2.04, 2.04) * bell(y, 163.3, .36));
    // Subtle under-eye plane, cheek folds, beard shadow and shade from the peak.
    c = mix(c, rgb(0xbe795c), .32 * bell(y, 126.7 - .031 * sq(a - 27), 2.33) * bell(a, 26, 11));
    c = mix(c, rgb(0x884e3e), .42 * bell(y, 127.4 - .028 * sq(a - 26), .42) * bell(a, 27, 11));
    c = mix(c, rgb(0xb4765b), .26 * bell(a, 11 + .52 * (y - 148), 1.58) * bell(y, 157, 8));
    c = mix(c, rgb(0x917673), .16 * smooth(156., 181., y) * smooth(35., 27., a));
    c = mix(c, rgb(0xc17f65), .44 * smooth(111., 98., y - 6 * sq(a / 42.)));
    return c;
}
void makeHead() {
    part("01 / Face");
    FringeShadow cast;
    Bitmap map(1024, 1024);
    for (int j = 0; j < map.h; j++)
        for (int i = 0; i < map.w; i++) {
            double x = (i + .5) * 116 / map.w - 58, y = 40 + (j + .5) * 151 / map.h;
            V c = shadeFace(x, y);
            if (y < 149 && abs(x) < head.w(y)) {
                double k = cast.sample(facePoint(x, y)) * smooth(149, 120, y);
                c = mul(c, white / 255. - V{.044, .131, .148} * (k * (1 - .56 * bell(y, 117, 10))));
            }
            map.set(i, j, c);
        }
    complexion = paint("Peach | face and fringe shadows", map);
    auto height = [](double t) {
        static Curve ys{{0, 33},    {.13, 76},  {.22, 101}, {.42, 126}, {.57, 142},
                        {.65, 149}, {.78, 163}, {.91, 178}, {1, 187}};
        return ys(t);
    };
    grid(complexion, 96, 84,
         [&](double u, double v) {
             double y = height(v), a = (u - .5) * pi;
             a -= .195 * sin(2 * a);
             return faceUV(facePoint(sin(a) * head.w(y), y));
         },
         1, {.52, 0x67382e});
    grid(skin, 24, 84,
         [&](double u, double v) {
             double a = (u + .5) * pi, y = height(v), cz = center(y);
             V p{head.w(y) * sin(a), y, cz + (cz - head.b(y)) * cos(a)};
             V c = mix(rgb(0xf7c1a8), rgb(0xd78667), smooth(0, -.68, cos(a)));
             return Pt(p, c);
         },
         1, {.52, 0x67382e});
    for (auto [name, amount] : std::map<string, double>{
             {"aa", 3.35}, {"ih", .51}, {"ou", .85}, {"ee", 1.45}, {"oh", 2.44}, {"surprised", 1.97}}) {
        Morph jaw{name, {}};
        for (auto &[mat, m] : parts.back().primitives)
            for (int i = 0; i < int(m.pts.size()); i++) {
                V p = m.pts[i].bind;
                double d = amount * smooth(165., 184., p.y) * smooth(-4., 38., p.z);
                if (d > .00001)
                    jaw.offsets[mat][i] = {0, d, -d * .216};
            }
        expressions[1].push_back(move(jaw));
    }
    part("02 / Nose");
    auto accent = [](vector<V> v, V c, double r) {
        wire(
            [&](double t) {
                auto p = spline(v, t);
                return facePoint(p.x, p.y) + Z * .31;
            },
            c, r, 24, .986);
    };
    accent({{.12, 117}, {-.07, 129}, {-.13, 141}}, rgb(0xe3a27e), .143);
    accent({{0, 143.6}, {.09, 147.3}, {.27, 150.3}}, rgb(0x804937), .18);
    accent({{2.85, 148.5}, {3.65, 147.73}, {4.62, 147.37}}, rgb(0xc58065), .186);
}
} // namespace atelier
