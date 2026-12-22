#pragma once
#include "fringe.h"
#include "roots.h"
#include "wisps.h"

namespace atelier::face {
int fineAtlas(const Bitmap &atlas) {
    png_image im{};
    im.version = PNG_IMAGE_VERSION;
    im.width = 1280;
    im.height = 672;
    im.format = PNG_FORMAT_RGBA;
    vector<uint8_t> rgba(PNG_IMAGE_SIZE(im));
    for (unsigned j = 0; j < im.height; j++)
        for (unsigned i = 0; i < im.width; i++) {
            double y = 120. * (j + .5) / im.height;
            double u = ((i % 80) + .5) / 80., k = i / 80;
            double wave = .58 * sin(17. * u + k) + .27 * cos(53. * u - k) + .15 * cos(102. * u);
            double fade = smooth(60. + 4. * wave, 104., y);
            double edge = bell(min(u, 1. - u), .023, .044);
            double alpha = 1. - fade * (.46 + .106 * wave - .21 * edge);
            alpha *= 1. - .61 * smooth(105., 119., y);
            V c = atlas.sample((i + .5) * atlas.w / im.width - .5, hairV(y) * atlas.h - .5);
            // Both layers receive the same light. Only the tips over
            // the brows pick up a slight tint from the forehead.
            c += V{6, 4, 3} * fade;
            c *= 1. - .28 * edge;
            // The first ten rows in drawing coordinates are reserved
            // for a gradual transition from the roots to the side locks.
            if(y<10.9) {
                double f=sat((y-1.1)/8.5);
                double clump=pow(sin(u*pi),.6);
                double fleck=.45*sin(41.53*u+k)+.34*cos(16.*u+2.3*k)+.21*cos(93.*u-k);
                c=rgb(0x1a1824)+V{1.,.908,1.14}*(3.3*clump+1.39*fleck-5.55*edge);
                c+=V{9.,7.1,10.2}*(bell(u,.21,.119)+.41*bell(u,.37,.073))*(.77+.34*sin(1.83*k));
                c+=V{5.3,4.3,6.4}*bell(u,.142,.022);
                alpha=(.868+.112*clump)*pow(1.-f,1.31);
            }
            auto p = rgba.data() + 4 * (j * im.width + i);
            for (double channel : {c.x, c.y, c.z, 255. * alpha})
                *p++ = uint8_t(round(clamp(channel, 0., 255.)));
        }
    size_t n = 0;
    png_image_write_to_memory(&im, nullptr, &n, 0, rgba.data(), 0, nullptr);
    vector<uint8_t> png(n);
    if (!png_image_write_to_memory(&im, png.data(), &n, 0, rgba.data(), 0, nullptr))
        throw runtime_error(im.message);
    png.resize(n);
    const string name = "Minase | fine fringe";
    imgs.emplace_back(name, move(png));
    materials.push_back({name, int(imgs.size()) - 1, true});
    return int(materials.size() - 1);
}

// Sixteen brush samples share a pigment but not a specular stroke. V is
// remapped by angle around the head, then broken into small groups at
// different phases, so the glint never forms a horizontal band.
int silkMap(){
    Bitmap tex(variants*96,832);
    for(int j=0;j<tex.h;j++)for(int i=0;i<tex.w;i++){
        double v=(j+.5)/tex.h, y=v<.58?v/.0058:100.+(v-.58)/.00121;
        int k=i/96;
        double u=sat(((i%96+.5)/96.-.013)/.974);
        double ridge=sin(pi*u),e=min(u,1.-u);
        double a=u+ridge*(.033*sin(.033*y+1.63*k)+.012*sin(.072*y+k));
        double z=a+1.739*k;
        double grain=.92*sin(9.9*z)+.65*cos(32*z)+.63*cos(92*z)+.34*sin(148*z);
        double dark=1.53*bell(y,64.,38.)+.7*bell(y,193.,112.)-3.4*smooth(309.,425.,y);
        V c=rgb(0x1b1923)+V{1.,1.,1.16}*(grain+dark+4.4*ridge-4.3*sq(1.-ridge));
        c=mix(c,rgb(0x110f17),.76*bell(e,0.,.028+.047*smooth(42.,7.,y)));
        double split=.44+.23*sin(k*2.73+.012*y);
        double relief=bell(a,split,.186+.044*cos(3.8*k));
        c+=V{9,8,11}*relief*(.87+.37*sin(.041*y+k))*smooth(48.,96.,y);
        double t=.88*u+1.37*k;
        double h=zig(t*2.66+.13)+.49*zig(t*5.23)+.28*zig(t*12.87);
        double mid=48.6+1.38*sin(t*3.74)+1.39*h+.97*sin(k*3.21);
        double w=2.58+1.68*zig(t*2.09)+1.36*zig(t*4.13)+1.39*zig(t*8.2)+.57*zig(16.5*t);
        double power=(.57+.24*cos(k*3.37)+.18*zig(6.31*t))*(.54+.46*smooth(.02,.47,ridge));
        double satin=bell(y,mid,8.35)*(.72+.27*zig(t*4.42));
        double shine=smooth(w+1.27,w-.74,abs(y-mid))*smooth(.008,.41,ridge);
        double glimmer=bell(y,mid-2.,6.4)*pow(sat(.51+.49*zig(12.1*t)),4.);
        c+=V{40,34,60}*((.65*shine+.62*satin+.41*glimmer)*power);
        c+=V{14,12,21}*bell(y,mid-19.+1.8*h,2.2)*ridge*(.43+.23*zig(t*4.));
        c+=V{14,12,17}*bell(y,13.+3.3*zig(t*.69),6.4)*(.56+.38*sin(2.47*k)+.21*zig(t*7.7));
        c+=V{11,10,16}*bell(a,.205+.14*sin(k*1.63),.012)*bell(y,75.,52.);
        c+=V{8,7,12}*bell(u,.134,.035)*bell(y,94.,86.);
        c+=V{8,8,11}*bell(y,92.,17.)*ridge*(.68+.47*cos(k*1.21));
        c+=V{12,10,16}*bell(a,.43+.23*cos(1.49*k),.044)*bell(y,191.,65.);
        c+=V{19,17,24}*bell(y,276.+14.5*sin(4.45*t)+6.2*h,29.)*(.48+.31*zig(t*3.3))*ridge;
        c*=1.-.22*bell(a,.731-.11*sin(k*1.93),.011)*bell(y,291.,113.);
        c*=1.-.19*bell(a,.21+.09*cos(k*2.384),.009)*bell(y,91.,64.);
        c+=V{27,25,41}*smooth(339.+13*sin(3*t),425.,y)*bell(e,.083,.036)*(.69+.31*sin(k*2));
        tex.set(i,j,c);
    }
    locks=paint("Minase | raven satin",tex);
    return fineAtlas(tex);
}
void framing(){
    for(int s:{-1,1}){
        double sign=s;
        // The temple is swept out above the helix. The lighter lock below
        // the tuck bows away from the cheek, curling in again at the collar.
        lock(s>0?10:3,{
            {.4,15.,22.,.12},{12.,17.7,33.,5.8},{27.,27.3,45.,9.7},{39.,42.6,50.,10.8},
            {44.3,64.,43.7,10.3},{45.1,84.,34.7,8.12},{45.4,98.,23.6,5.84},
            {44.9,109.,17.39,4.54},{43.62,127.,14.3,3.2},{40.28,151.,19.53,2.93},
            {38.2,176.,29.,2.72},{38.1+sign,200.,39.4,2.5},{41.+2.2*sign,221.,51.21,1.94},
            {37.+2.2*sign,234.+3*sign,59.8,.76},{30.,238.+3.6*sign,63.46,.02}
        },1.04,s,.35,-.31);
        lock(s>0?7:12,{
            {25.,28.,43.,.2},{35.,40.,51.8,3.97},{41.6,62.,50.8,5.4},{44.04,85.,40.73,4.83},
            {45.11,103.,29.63,3.61},{44.25,119.,23.24,2.93},{43.5,137.,21.16,1.89},
            {41.63,156.,25.3,1.56},{43.41,186.3,33.46,1.19},{43.87+sign,207.,42.61,1.},
            {43.72,222.5+sign,51.1,.53},{39.2,228.5+sign,55.6,.014}
        },1.07,s,.312,-.38);
        lock(8,{
            {46.,67.,36.,.02},{48.57,84.,24.5,1.84},{49.98,100.,15.1,2.13},
            {48.64,113.,12.61,1.75},{45.09,135.,12.4,.91},{44.7,162.,16.4,.53},{46.7,183.,31.,.32},
            {48.8,195.1,38.4,.18},{48.4,203.+3.*sign,39.1,.02}
        },.95,s,.26,-.29);
        // Follow the crease behind the helix without hiding the lobe.
        lock(12,{
            {52.1,73.7,-6.42,.31},{54.7,89.31,-11.4,5.67},{54.7,100.63,-15.46,6.3},
            {53.42,111.14,-17.2,5.33},{51.4,125.71,-16.32,5.2},{48.4,145.33,-16.2,5.59},
            {48.3,178.61,-24.7,4.64},{45.3,211.12,-46.5,1.84},{43.,228.,-47.,.02}
        },1.14,s,.341);
        lock(11,{
            {44.4,86.,33.,.05},{45.3,101.,28.,.66},{44.8,120.,23.61,.72},
            {41.9,143.,23.,.572},{39.,164.,28.36,.4},{35.1,184.,36.17,.26},{30.81,195.,41.6,.02}
        },1.06,s,.3,-.23);
    }
}
// Blend the upper cap out just wide enough to meet the roots, with volume
// in the occiput. The seating correction below the shoulder remains v5's.
V shapeHair(V q,int id,bool transparent){
    V p=v5::grooming(q);
    double y=p.y,x=abs(p.x),s=sgn(p.x);
    double lift=smooth(28.,61.,y)*smooth(153.,115.,y);
    p.x*=1.+.0461*bell(y,72.,75.)+.009*lift+.008*bell(y,107.,26.);
    p.z-=4.24*bell(y,79.,36.9)*smooth(-8.,-57.,p.z);
    p.z+=3.4*bell(y,148.,38.1)*smooth(-34.,-66.,p.z);
    // Carry the tips past the outside corner so the cheek outline reads
    // cleanly. Any fine strands from the hairline end beside the ear.
    double frame=smooth(26.,40.,x)*smooth(69.,109.,y)*smooth(150.,119.,y)*smooth(8.,29.,p.z);
    if(id>=6){
        p.x+=s*frame*(id==7?.472:1.23);
        p.z-=frame*(id==7?2.25:1.62);
    }
    if(transparent){
        double move=smooth(96.,121.,y)*smooth(30.,37.,x);
        p.x=mix(p.x,s*(44.3+.29*(x-34.)),move);
        p.z=mix(p.z,18.1+.63*(p.z-26.),move);
        p.y-=move*2.36;
    }
    if(id>=4&&id<=6){
        double open=bell(y,116.5,17.8)*smooth(44.,53.,x)*smooth(6.,-2.,p.z)*smooth(-36.,-19.,p.z);
        p.z-=open*5.98;
        p.y-=2.38*bell(y,103.,10.3)*smooth(42.,51.,x)*bell(p.z,1.,17.);
    }
    return p;
}
void haircut(){
    int sheer=silkMap();
    v5::lining();
    v5::lengths();
    looseLengths();
    temples();
    framing();
    wisps();
    partedFringe(sheer);
    part("07.5 / Hair detail");
    double top=100.;
    for(auto &p:parts){
        int id=stoi(p.name);
        if(id<4||id>7)continue;
        for(auto &[mat,m]:p.primitives)for(auto &a:m.pts){
            auto shape=[&](V point){return shapeHair(point,id,mat==sheer);};
            if(mat==ink){
                double outer=max({smooth(41.,60.,abs(a.p.x)),smooth(30.,11.,a.p.y),smooth(-37.,-71.,a.p.z)});
                double width=mix(.149,.364,outer)*(1.-.46*smooth(307.,403.,a.p.y));
                width=mix(width,.269,smooth(21.,11.,a.bind.y));
                width*=1.-.93*smooth(32.,19.,a.bind.y)*smooth(17.,1.,abs(a.bind.x));
                a.p=a.bind-a.n*width;
                double rim=(.68*smooth(51.,61.,abs(a.p.x))+.48*smooth(42.,14.,a.p.y))*smooth(213.,81.,a.p.y);
                a.c=mix(rgb(0x18131f),rgb(0xcc9f8e),.84*sat(rim));
            }
            V r=shape(a.p);
            V t=unit(cross(a.n,abs(a.n.z)>.68?Y:Z)),b=cross(a.n,t);
            a.n=unit(cross(shape(a.p+t*.002)-r,shape(a.p+b*.002)-r));
            if(mat==locks||mat==sheer){
                V cap=unit({r.x,min(0.,r.y-88.)*.74,(r.z+7.)*.84});
                double ray=(.65-.17*smooth(13.,45.,r.z))*smooth(126.,55.,r.y);
                if(dot(a.n,cap)>-.31)a.n=unit(mix(a.n,cap,ray));
                double phi=atan2(r.x,r.z+7.);
                double wave=3.47*cos(3.*phi+.31)+2.21*sin(5.*phi-.36)+2.8*cos(2*phi)-3.21;
                double rear=smooth(4.,-51.,r.z);
                wave+=rear*(4.63*sin(4.12*phi-1.)-3.68*cos(8.*phi+.43)
                        +1.87*cos(12.*phi+.73));
                double light=.5+.5*sin(7.*phi+.62)*cos(2.*phi-.69);
                a.c*=1.-(.39*rear+.13*(1.-rear))*light*bell(r.y,49.,13.);
                a.v+=(mat==sheer?1./120.:.0058)*wave*bell(r.y,48.,23.);
            }
            if(mat==hair||mat==ends)a.c=mul(a.c,V{.84,.86,.98});
            a.p=r;
            a.bind=shape(a.bind);
            top=min(top,r.y);
        }
    }
    rootFlow(sheer);
    for(const auto &[mat,m]:parts.back().primitives)
        for(const auto &a:m.pts)top=min(top,a.p.y);
    for(auto &p:parts){
        int id=stoi(p.name);
        if(id<4||id>7)continue;
        for(auto &[mat,m]:p.primitives)for(auto &a:m.pts){
            double dy=(8.7375-top)*smooth(29.,14.,a.p.y);
            a.p.y+=dy;a.bind.y+=dy;
        }
        if(id<7)v5::seatedLocks(p);
    }
}
} // namespace atelier::face
