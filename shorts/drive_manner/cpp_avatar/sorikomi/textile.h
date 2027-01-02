#pragma once

// U runs around each half of the jacket and then around a trouser leg.
// The grayscale weave and angular fold shadows share these pattern coordinates.
int fabricMap(bool pants) {
    Bitmap map(1024, 1024);
    for (int j = 0; j < map.h; j++) {
        double v = (j + .5) / 1024., y = pants ? 560 + 595 * v : 174 + 408 * v;
        for (int i = 0; i < map.w; i++) {
            double u = (i + .5) / 1024., a = pi * u;
            double weave = sin(i * pi / 2 + .57 * sin(j * pi / 2)) + cos(j * pi / 2) * .87 +
                           1.2 * (rnd(1024 * j + i) - .5);
            double light = 249 + 3.5 * weave;
            auto fold = [&](double x, double x0, double y0, double x1, double y1, double width,
                            double strength, double bend = 0.) {
                double t = (x - x0) / (x1 - x0);
                if (t < 0 || t > 1)
                    return;
                double w = width * min(1., min(t * 2.3, (1 - t) * 1.7));
                double d = y - mix(y0, y1, t) - bend * sin(t * pi);
                double alpha = smooth(.7, -.76, abs(d) - w);
                light = min(light, 249 + weave * 3 - alpha * strength);
                light += 5 * bell(d, w + .66, .9) * sin(t * pi);
            };
            auto stitch = [&](double d) {
                light -= 39 * bell(d, 0, .75) + 17 * bell(d, 2.6, .51) * smooth(.22, .6, sin(y * 1.75));
                light += 8 * bell(d, 1.52, .6);
            };
            if (!pants) {
                double x = jersey.w(y) * spow(sin(a), .92);
                if (a < pi / 2) {
                    fold(x, 33, 340, 126, 340, 22, 57, 15);
                    fold(x, 43, 399, 122, 444, 19, 51, 7);
                    fold(x, 0, 457, 68, 480, 13, 51, -2);
                    fold(x, 12, 522, 122, 502, 10, 49, -5);
                    fold(x, 25, 520, 110, 511, 2, 74, -3);
                    fold(x, 2, 544, 89, 536, 5, 31);
                } else {
                    fold(x, 50, 317, 139, 349, 23, 53, 16);
                    fold(x, 0, 423, 106, 468, 15, 56, -5);
                    fold(x, 0, 504, 116, 518, 11, 47, -12);
                }
                if (y > 232 && y < 547)
                    stitch((.68 + .24 * smooth(240, 335, y) + .045 * sin(.05 * y) - min(a, pi - a)) * 107);
                if (y > 546)
                    light -= 18 * pow(cos(63 * a), 6);
            } else {
                double x = 100 * u;
                fold(x, 1, 645, 26, 695, 13, 85, -5);
                fold(x, 3, 664, 31, 750, 19, 105, -3);
                fold(x, 23, 574, 31, 628, 10, 90);
                fold(x, 7, 810, 14, 866, 12, 92, 10);
                fold(x, 5, 932, 29, 858, 26, 80, 16);
                fold(x, 35, 959, 16, 1052, 19, 97, 10);
                fold(x, 7, 1109, 34, 1099, 21, 88, -18);
                fold(x, 26, 1067, 38, 1115, 8, 64);
                fold(x, 69, 699, 91, 660, 13, 80);
                fold(x, 70, 880, 95, 856, 10, 73, -9);
                fold(x, 84, 1081, 63, 1120, 16, 84);
                stitch((.123 - abs(u - .5)) * 360);
            }
            map.set(i, j, {light, light, light});
        }
    }
    return paint(pants ? "Twill joggers" : "Knit jacket", map);
}
