#pragma once
namespace atelier {
// Drawing coordinates are in 1/680 m, y increases downwards. Deform every
// expression at its destination too, so teeth and eyelids stay registered.
V sculpt(V p, int id) {
    if (id == 3) {
        double h = p.y - 157.6;
        p.x = sgn(p.x) * (58.6 + .94 * (abs(p.x) - 52.45) - .068 * h);
        p.y = 116.2 + 1.12 * h;
        p.z = 10.2 + 1.06 * (p.z - 9.7) - .255 * h;
        return p;
    }
    double y = p.y, x = abs(p.x), j = smooth(148, 200, y);
    p.x *= 1.115 - .063 * j;
    p.z = p.z * .95 + 2.1;
    p.z -= 5 * smooth(54, -20, p.z);
    p.z += 1.8*bell(y, 139, 7) * bell(x, 0, 9);
    p.z += 3.8 * bell(y, 106, 17) * bell(x,0,14) - 2.2 * bell(y, 163, 12)*bell(x,0,20);
    p.x *= 1-.084*bell(y,130,24)*smooth(41,12,p.z);
    p.z += 1.65*bell(y,156,4)*bell(x,0,14);
    p.z -= 5.5 * j * bell(x, 0, 22);
    p.y = 26.1 + .852 * (y - 26) + 5.3 * j - 2.1 * j * bell(x, 0, 22);
    p.y += 4*j*smooth(74,34,p.z)*smooth(22,0,x);
    p.y -= 8.5 * bell(p.y, 103, 34) * smooth(33, 60, p.z) * smooth(64, 101, p.y);
    return p;
}
void shapeHead() {
    for (auto &part : parts) {
        int id = stoi(part.name);
        for (auto &[mat, m] : part.primitives) {
            for (auto &key : expressions[id])
                for (auto &[i, d] : key.offsets[mat]) {
                    V p = m.pts.at(i).p;
                    d = sculpt(p + d, id) - sculpt(p, id);
                }
            for (auto &v : m.pts) {
                v.p = sculpt(v.p, id);
                v.n = unit(mul(v.n, {.90, 1.146, 1.05}));
            }
        }
    }
}
constexpr double topY=26.1;
double strandV(double y) {
    double t = sat((y - topY) / 157.);
    return .04+.92*(.55*t+.45*sqrt(t));
}
double strandY(double v) {
    return topY+157*sq((sqrt(.45*.45+2.2*sat((v-.04)/.92))-.45)/1.1);
}
// Signed distance to the outline in the unrolled temple and nape.
double roots(double a, double y) {
    a=abs(a);
    double edge=60.3-3.8*smooth(0,.81,a);
    double temple=.804+.052*smooth(52,73,y)+.221*smooth(73,84,y)+.055*smooth(84,115,y);
    double side=min((a-temple)*57,117-31*(a-1.16)-y);
    static const Curve nape{{1.35,106},{1.59,114},{1.82,127},{2.43,154},{2.52,156},{pi,155}};
    double back=min((a-1.26)*57,nape(a)-y);
    return max({edge-y,side,back});
}
double stripe(double a, double y) {
    static const Curve upper{{.8,62.1},{1.03,62.5},{1.45,65.2},{1.85,73},{2.22,84},{2.56,97}};
    double t=sat((a-.9)/1.66), line=upper(a), gap=11.5-1.8*t;
    double width=(1.94+.23*t)*smooth(2.57,2.19,a);
    double dist=min(abs(y-line),abs(y-line-gap));
    return smooth(width+.22,width-.22,dist)*smooth(2.55,2.5,a)*smooth(.72,.78,a);
}
int stubble() {
    Bitmap map(2048,1024);
    // Each mark is a separate tapered stroke. The root direction turns
    // around a whorl just behind the crown. Wrap stroke tips across the UV seam.
    vector<float> strokes(map.w*map.h);
    for(int k=0;k<65000;k++) {
        auto random=[&](int n){return rnd(11*k+n);};
        double a=tau*(random(0)-.5), y=topY+134*random(1);
        double r=sqrt((y-topY)*115), dx=r+41*cos(a), dz=-41*sin(a);
        double theta=atan2(dz,dx)+.36+1.35*(random(2)-.5);
        double L=(3.4+2.*random(3))*(.35+.4*random(4))*mix(1.,.31,smooth(70,120,y));
        double x0=map.w*(.5+a/tau), y0=map.h*strandV(y);
        double mx=map.w/(tau*clamp(r,12.,62.)), my=map.h*(strandV(y+.1)-strandV(y))/.1*min(1.,r/54);
        double tone=2*random(5)-1;
        for(int j=0;j<=24;j++){
            double t=j/24., d=(t-.5)*L, bend=.21*sin(t*pi)*(random(6)-.5);
            double x=x0+mx*(d*sin(theta)+bend*cos(theta));
            double v=y0+my*(d*cos(theta)-bend*sin(theta));
            double w=(.11+.215*random(7))*sqrt(1.-.92*t);
            for(int b=max(0,int(v-3));b<=min(map.h-1,int(v+3));b++)
                for(int i=int(x-4);i<=int(x+4);i++) {
                    double dist=hypot((i+.5-x)/mx,(b+.5-v)/max(.5,my));
                    double value=tone*smooth(w+.13,w-.12,dist);
                    auto &s=strokes[b*map.w+((i+map.w)%map.w)];
                    if(abs(value)>abs(s))s=value;
                }
        }
    }
    for(int j=0;j<map.h;j++){
        double y=strandY((j+.5)/map.h);
        for(int i=0;i<map.w;i++){
            double a=tau*abs((i+.5)/map.w-.5), s=strokes[i+j*map.w];
            double d=roots(a,y), grain=rnd(i+map.w*j)-.5;
            double fade=smooth(70+30*smooth(1.3,2.65,a),123+41*smooth(1.3,2.7,a),y);
            double val=22*grain+22*s+3*cos(a);
            V hair=rgb(0x3a3638)+V{val,val,val};
            double trans=sat(.97*fade+fade*(.25*s+.34*grain));
            V color=mix(hair,beige,trans);
            color=mix(color,beige,stripe(a,y));
            double cover=smooth(-.43,1.14,d+1.3*s+.74*grain);
            map.set(i,j,mix(beige,color,cover));
        }
    }
    return paint("Sorikomi | dark taper fade",map);
}
// Build one continuous surface, including the temples and back. The only
// inverted hull is the silhouette of the entire head. No rim at the hairline.
void crop() {
    int mat=stubble();
    auto &face=parts.front().primitives;
    auto original=move(face.at(complexion));
    constexpr int cap=39, N=96, W=2*N, H=cap+84;
    auto level=[&](int j){
        return j<cap ? 26+66*sq(double(j)/cap) : original.pts.at((12+j-cap)*97).bind.y;
    };
    auto angle=[](int i,double y){
        if(abs(i)>=48)return sgn(i)*pi*abs(i)/96;
        double w=head.w(max(y,92.)), b=min(.831*w,34.), q=abs(i);
        double x=q<=32 ? b*q/32 : mix(b,w,sin((q-32)*pi/32));
        return sgn(i)*asin(x/w);
    };
    auto point=[&](int i,int j){
        double y=level(j), a=angle(i,y), h=topY+.852*(y-26), s=sin(a), c=cos(a);
        static const Curve rear{{26.1,12},{27,1},{31,-12},{39,-28},{49,-41},{63,-52},
            {78,-59},{91,-61},{106,-59.5},{124,-54},{141,-49.5},{150,-50},{159,-52},{170,-44}};
        V p;
        if(j<=cap) {
            double d=sqrt(max(0.,1-sq((h-83)/56.9)));
            p={s*61.8*d,h,12-7*d+c*(c>0?69:66)*d};
            if(c<0)p.z=12-7*d+(12-7*d-rear(h))*c;
            double f=smooth(49,82.33,h);
            if(f>0 && c>=0) p=mix(p,sculpt(v2::surface(head.w(y)*s,y),1),f);
            if(f>0 && c<0) {
                p.x=mix(p.x,1.115*head.w(y)*s,f);
                p.z+=f*(1+c)*(sculpt(v2::surface(head.w(y),y),1).z-(12-7*d));
            }
        } else if(abs(i)<=48) {
            p=original.pts.at((12+j-cap)*97+48+i).p;
        } else {
            V side=sculpt(v2::surface(head.w(y),y),1);
            V back=sculpt({head.w(y)*s,y,skullCenter(y)+(skullCenter(y)-head.b(y))*c},1);
            p={side.x*s,side.y,side.z+(side.z-rear(h))*c};
            double nape=smooth(0,-.59,c)*smooth(118,150,h);
            p=mix(p,V{46.2*s,h,4+(4-rear(h))*c},nape);
            p=mix(p,back,smooth(178,190,y));
            p.y+=5.2*bell(y,197,6.5)*smooth(47,10,abs(p.x))*smooth(0,-.66,c)*smooth(207,202,y);
        }
        double distance=roots(a,h);
        V normal=unit({s, -max(0.,80-h)/max(1.,hypot(p.x,p.z-12)), c});
        p+=normal*(.82*smooth(-.4,5.,distance)*smooth(155,110,h));
        double jaw=smooth(49,53,abs(i))*smooth(147,160,y)*smooth(-4,14,p.z);
        V col=mix(white,rgb(0xb58878),max(jaw,smooth(184,191,y)));
        return Pt(p,col,.5+a/tau,strandV(h));
    };
    // Keep the original vertex positions along the 64 x 24 mouth opening.
    // Partition triangles by UV map, independent of the painted haircut.
    part("04 / Buzz cut and double razor lines");
    grid(mat,W,H,[&](double u,double v){return point(lround(u*W)-N,lround(v*H));},
         1,{.73,0x251c21},true);
    auto &m=parts.back().primitives.at(mat);
    auto &line=parts.back().primitives.at(ink);
    auto &front=parts.front().primitives;
    Mesh skinFace=move(original);
    front.erase(skin);
    front.erase(ink);
    skinFace.idx.clear();
    vector<unsigned> cut, contour;
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){
        int row=j-cap+12, col=i-N+48;
        if(row>=52 && row<76 && col>=16 && col<80)continue;
        int start=(j*W+i)*6;
        bool bare=row>=12 && col>=0 && col<96 && (row>=52 || (col>=13 && col<83));
        for(int k=start;k<start+6;k++){
            int ix=m.idx[k];
            if(bare)skinFace.idx.push_back((ix/(W+1)-cap+12)*97+ix%(W+1)-N+48);
            else cut.push_back(ix);
            contour.push_back(line.idx[k]);
        }
    }
    // The mandibular edge runs down from the lobe and turns toward
    // the chin. Read the triangles directly to keep the stroke on the skin.
    for(int side:{-1,1}){
        wire([&](double t){
            static const vector<V> edge={{49,48},{50.2,56},{51.6,64},{51,70},{48,76},{44,81},{34,86},{19,90},{0,92}};
            V q=spline(edge,t);
            double u=N+side*q.x,v=q.y+cap-12;
            int i=floor(u),j=floor(v);
            double x=u-i,y=v-j;
            auto at=[&](int a,int b){return m.pts[(j+b)*(W+1)+i+a].p;};
            return x+y<1?at(0,0)*(1-x-y)+at(1,0)*x+at(0,1)*y:
                         at(1,1)*(x+y-1)+at(1,0)*(1-y)+at(0,1)*(1-x);
        },rgb(0x633a32),.485,94,.53);
    }
    m.idx=move(cut);
    line.idx=move(contour);
    front[complexion]=move(skinFace);
    for(auto &v:line.pts){
        double nose=bell(v.bind.x,0,12)*bell(v.bind.y,116,12);
        // Inside the eye sockets the ink hull otherwise cuts across the cheek.
        double socket=smooth(6,12,abs(v.bind.x))*smooth(54,42,abs(v.bind.x))*smooth(68,84,v.bind.y)*smooth(133,119,v.bind.y)*smooth(21,38,v.bind.z);
        v.p=mix(v.p,v.bind-Z*.19,socket);
        v.p=mix(v.p,v.bind,.52*nose);
        v.c=mix(v.c,rgb(0x955c46),.72*nose);
    }
}
void effects() {
    part("27 / Dread");
    poseGrid(detail, 72, 36,
             [&](double u, double t, const string &key) {
                 double y = 70 + t * 43, x = (2 * u - 1) * (30 + 12 * t);
                 double v = smooth(0, .13, min(u, 1 - u)) * smooth(113, 89, y);
                 V c = mix(complexionAt(x, y), rgb(0x5777b1),
                           v * (.79 + .06 * sin(3 * x) * smooth(111, 82, y)));
                 return Pt(v2::surface(x, y) + Z * (key == "pale" ? .30 - 2.0 * smooth(74, 70, y) -
                                                                        1.2 * smooth(.06, 0, min(u, 1 - u))
                                                                  : -3.7),
                           c);
             },
             1, {"pale"});
    part("28 / Perspiration");
    for (int s : {-1, 1})
        for (int j : {0, 1}) {
            poseGrid(detail, 20, 18,
                     [&](double u, double v, const string &key) {
                         double a = u * tau, t = .002 + .996 * v, h = j ? 4.3 : 7.;
                         double w = (j ? 1.56 : 2.37) * pow(sin(pi * t), .69) * (.24 + 1.37 * t);
                         double x = s * ((j ? 19. : 39.) + .9 * t) + w * sin(a),
                                y = (j ? 82. : 132.) + s * 3 + h * 2 * t;
                         V p = v2::surface(x, y) + Z * ((key == "sweat" ? .35 : -7) + w * cos(a));
                         V c = mix(rgb(0x7397ba), rgb(0xe3f7ff), smooth(-.15, .55, cos(a)));
                         c = mix(c, white, bell(a, 5.68, .38) * bell(t, .56, .3));
                         return Pt(p, c);
                     },
                     1, {"sweat"});
        }
}
} // namespace atelier
