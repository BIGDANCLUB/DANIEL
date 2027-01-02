namespace atelier {
const V beige = rgb(0xffceaa), shade = rgb(0xce8662);

double cheekPlane(double a, double y) {
    // A short wedge that opens into the side plane beyond the cheekbone.
    double edge = head.w(y) * mix(.97, .72, smooth(134, 181, y));
    return smooth(133, 148, y) * smooth(edge - 1.8, edge + 2.2, a) *
           mix(.42, .65, smooth(0, 11, a - edge)) * smooth(196, 185, y);
}

// Paint the same two tones on the face, moving lids and lip sheets. Take
// the union of the shadows so overlapping features never darken twice.
V complexionAt(double x, double y) {
    double a = abs(x);
    double hairline = 71.4 + 2.2 * smooth(14., 31., a) + 14 * smooth(32., 44., a);
    double shadow = .69 * smooth(hairline + .95, hairline - 2.1, y);
    auto cast = [&](double depth) { shadow = max(shadow, depth); };
    double brow = 116 - .36 * (a - 13);
    cast(.46 * bell(a, 19, 15) * bell(y, brow, 6.8));
    cast(.44 * bell(a, 7.8, 4) * bell(y, 117, 10));
    // Taper the bridge into the wing and sharpen the nostril edge.
    double bridge = x - 4.1 - .20 * (y - 130);
    cast(.71 * smooth(-1., .32, bridge) * smooth(5., .4, bridge) * bell(y, 133, 11));
    cast(.96 * smooth(1.4, .58, sq(x / 7.5) + sq((y - 144.9 + .095 * a) / 1.77)));
    double hollow = y - 151 + .84 * (a - 38);
    cast(.11 * bell(a, 41, 10.2) * smooth(-4, 1, hollow) * smooth(22, 2, hollow));
    cast(.42*cheekPlane(a, y));
    cast(.73*smooth(1.12,.84,sq(x/9.)+sq((y-141)/5.6)));
    double under=y+.0097*x*x;
    cast(.72*smooth(203,204,under));
    cast(.85*smooth(1.0,.63,sq(x/11.8)+sq((y-173.1+.015*x*x)/2.1)));

    V c = mix(beige, shade, shadow);
    c = mix(c, rgb(0xff704f), .21 * bell(x, 0, 8.4) * bell(y, 141, 3.85));
    double nose = sq((x + 1.68 + .15 * (y - 136)) / 1.04) + sq((y - 136) / 3.24);
    double cheek = sq((a - 32) / 2.98) + sq((y - 138.3 + .076 * (a - 32)) / .61);
    double lip = sq((x + 2.1) / 3.6) + sq((y - 170.2 + .19 * x) / .59);
    c = mix(c, rgb(0xfff3db), smooth(1.35, .33, min({nose, cheek, lip})));

    return c;
}
void portrait() {
    part("05 / Jaw and ear accents");
    for(int s:{-1,1}){
        wire([&](double t){
            double x=t*44,y=203.6-.0097*x*x;
            x=min(x,head.w(y)-.15);
            return v2::surface(s*x,y)+Z*.52;
        },rgb(0x855341),.41,64,.8,Y);
    }
    Bitmap skinMap(1024, 1024);
    for (int j = 0; j < skinMap.h; j++)
        for (int i = 0; i < skinMap.w; i++)
            skinMap.set(i, j,
                        complexionAt((i + .5) * 120 / skinMap.w - 60, 41 + (j + .5) * 172 / skinMap.h));
    imgs[materials[complexion].texture].second = skinMap.png();
    for (auto &part : parts) {
        int id = stoi(part.name);
        for (auto &[mat, m] : part.primitives)
            for (auto &pt : m.pts) {
                auto p = pt.p;
                if (mat == complexion) {
                    pt.n = unit(mix(Z, v2::transferred(p), .19));
                    pt.c = white;
                }
                if (mat == skin && id == 1) {
                    V side = mix(beige, shade, cheekPlane(abs(p.x), p.y));
                    pt.c = mix(side, shade, smooth(171, 195, p.y));
                }
                // Use the same palette for the helix and lobe, keeping the fine outlines.
                if(id==3 && mat==ink) pt.c=rgb(0x341e22);
                if (mat == skin && id == 3 && pt.c.x > 170 && pt.c.y < 231)
                    pt.c = mix(shade, beige, smooth(96, 201, pt.c.y) +
                                                 .23 * bell(p.y, 164, 6) * smooth(200, 112, pt.c.y));
                if (mat == skin && id == 8) {
                    double edge = 225 - .54 * abs(p.x) - .36 * (54 - p.z);
                    pt.c = mix(beige, shade, smooth(edge + 6, edge - 6, p.y));
                }
                
            }
    }
}
} // namespace atelier
