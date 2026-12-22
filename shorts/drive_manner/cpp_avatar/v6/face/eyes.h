#pragma once
#include "sculpt.h"

namespace atelier::face {
int eyeAtlas() {
    Bitmap tex(384,384);
    for(int j=0;j<tex.h;j++)for(int i=0;i<tex.w;i++){
        double x=2*(i+.5)/tex.w-1.,y=2*(j+.5)/tex.h-1.;
        double r=hypot(x,y),a=atan2(y,x);
        // Brightness rises continuously to the lower rim. The pupil is
        // round in projected space, with a diffuse transition in the shadow.
        double light=y+.13*x*x;
        V c=mix(rgb(0x1d182a),rgb(0x544761),smooth(-.72,.05,light));
        c=mix(c,rgb(0xad9db2),smooth(-.144,.68,light));
        c=mix(c,rgb(0xd4b6b6),.56*smooth(.37,.91,y));
        double fibre=.52*sin(47*a)+.29*sin(97*a+.6)+.38*cos(18*a+.4);
        c+=V{6,5,8}*(bell(r,.654,.23)*fibre*smooth(-.45,.46,light));
        c+=V{13,11,16}*bell(r,.731,.13)*smooth(-.14,-.4,y);
        c*=1.-.19*smooth(.021,-.24,y-.24*x*x);
        double pupil=hypot(x,(y-.008)*.988);
        c=mix(c,mix(rgb(0x181422),rgb(0x3a2c40),smooth(-.03,.32,y)),smooth(.257,.164,pupil));
        c+=V{13,11,16}*bell(pupil,.27,.031)*smooth(.03,.29,y);
        double limbus=smooth(.81,.989,r);
        c=mix(c,mix(rgb(0x241c2d),rgb(0x635064),smooth(.24,.94,y)),limbus);
        c+=V{21,16,20}*bell(r,.935,.032)*smooth(.26,.8,y);
        // Two restrained reflections from the same side on both eyes.
        double key=hypot((x+.232)/.112,(y+.217)/.112);
        double fill=hypot((x-.425)/.083,(y+.171-.42*(x-.425))/.057);
        c+=V{70,64,81}*(bell(key,0.,1.89)+.41*bell(fill,0.,1.76));
        c=mix(c,rgb(0xfffefd),smooth(1.16,.72,key));
        c=mix(c,rgb(0xcfc5d2),smooth(1.13,.46,fill));
        c+=V{34,28,36}*bell(abs(x),.705,.081)*bell(y,.411,.11);
        tex.set(i,j,c);
    }
    return paint("Minase | violet slate iris",tex);
}
int shadeAtlas() {
    constexpr int w=64,h=64;
    vector<uint8_t> bytes(w*h*4);
    for(int j=0;j<h;j++)for(int i=0;i<w;i++){
        double u=(i+.5)/w,v=(j+.5)/h;
        size_t p=(j*w+i)*4;
        bytes[p]=57;bytes[p+1]=30;bytes[p+2]=53;
        bytes[p+3]=lround(75*pow(sin(pi*u),.36)*smooth(1.,.04,v));
    }
    png_image png{};png.version=PNG_IMAGE_VERSION;png.width=w;png.height=h;png.format=PNG_FORMAT_RGBA;
    size_t n=0;
    png_image_write_to_memory(&png,nullptr,&n,0,bytes.data(),0,nullptr);
    vector<uint8_t> data(n);
    if(!png_image_write_to_memory(&png,data.data(),&n,0,bytes.data(),0,nullptr))
        throw runtime_error("Writing eyelid shadow");
    data.resize(n);
    int material=paint("Minase | lid shadow");
    materials.at(material).texture=imgs.size();
    imgs.emplace_back(materials[material].name,move(data));
    return material;
}
struct Eye {
    int s;
    vector<string> keys;
    explicit Eye(int side):s(side),keys{s==1?"blinkLeft":"blinkRight","happy","angry","sad","surprised","relaxed",
            "notice","delight","smilingEyes","smile","grin","closedSmile","openSmile","worried","scream"}{}
    double x(double t)const{return mix(inEye,outEye,t);}
    bool shut(const string &k)const{
        return k==keys.front()||k=="smilingEyes"||k=="closedSmile"||k=="happy";
    }
    // v grows towards the outer orbital rim on either side of the slit.
    // Both canthi share a fixed sample with the cheek. The lower lid can
    // move up into the lash during a blink without exposing the eyeball.
    double edge(double t,bool top,const string &k)const{
        // The canthi meet the same points in every pose. Independently
        // shaped arcs keep the upper lid level across the iris and give
        // the lower lid a soft, almost straight central segment.
        static const Curve upper{{0.,108.18},{.07,106.56},{.18,104.75},
            {.29,103.57},{.41,102.87},{.52,102.61},{.64,102.73},
            {.753,103.24},{.87,104.37},{.94,105.49},{1.,106.6}};
        static const Curve lower{{0.,108.18},{.081,109.96},{.178,111.59},
            {.31,112.99},{.452,113.49},{.553,113.54},{.676,113.31},
            {.79,112.43},{.89,110.7},{.96,108.51},{1.,106.6}};
        double line=mix(108.18,106.6,t);
        double arch=pow(max(0.,4*t*(1-t)),.84);
        if(shut(k)){
            double arc=k==keys.front()?3.49:k=="closedSmile"?-3.05:-3.77;
            return line+arch*(arc+1.33*(t-.5)+(top?.16:-.16));
        }
        double f=0.;
        if(k=="surprised"||k=="scream")f+=top?-3.3:1.91;
        if(k=="scream")f+=top?-.73:.61;
        if(k=="relaxed")f+=top?2.16:-.29;
        if(k=="smile")f+=top?.14:-.48;
        if(k=="grin")f+=top?1.09:-2.1;
        if(k=="openSmile")f+=top?.26:-1.13;
        if(k=="delight")f+=top?.82:-1.99;
        if(k=="worried")f+=top?1.27+3.45*(t-.5):-.86+2.65*(t-.5);
        if(k=="notice")f+=top?.93+4.61*(.5-t)+.15*s:-.67+1.7*(.5-t);
        if(k=="angry")f+=top?1.91+8.43*(.5-t):-.53+3.47*(.5-t);
        if(k=="sad")f+=top?1.06+4.76*(t-.5): -1.48+3.02*(t-.5);
        return (top?upper(t):lower(t))+arch*f;
    }
    V onEye(double a,double y,double depth)const{
        return {s*a,y,globe(a,y)+depth};
    }
    void sclera()const{
        grid(detail,36,16,[&](double t,double v){
            double y=mix(95.7,118.,v);
            // A short fade into the inner and outer tear ducts.
            V c=mix(rgb(0xf8ebe8),rgb(0xdca9a3),.74*pow(abs(2*t-1.),3.5));
            c=mix(c,rgb(0x927d8f),.35*smooth(106.,99.,y));
            c=mix(c,rgb(0xeecac8),.32*smooth(110.5,115.5,y));
            return Pt(onEye(x(t),y,0.),c);
        },s);
    }
    void iris(int mat)const{
        vector<string> gaze{"lookLeft","lookRight","lookDown","lookUp","surprised",keys.front(),
            "smilingEyes","scream","worried","closedSmile","angry"};
        poseGrid(mat,48,10,[&](double u,double v,const string &k){
            double r=.00055+.99945*v,b=cos(tau*u)*r,h=sin(tau*u)*r;
            double dx=k=="lookLeft"?3.83:k=="lookRight"?-3.83:0.;
            double dy=k=="lookUp"?-2.44:k=="lookDown"?2.21:0.;
            // The DM-006 raw mesh mixer sends up to 2.82 for surprised.
            double size=k=="surprised"?.891:k=="scream"?.548:1.;
            if(k=="surprised"||k=="scream")dy+=.365;
            if(k=="worried")dy+=.88;
            if(k=="angry")dy+=.49;
            double a=23.62+7.11*b*size+s*dx;
            double y=107.12+7.02*h*size+dy;
            double depth=.218+.035*(1.-r*r);
            if(shut(k))depth-=.069;
            return Pt(onEye(a,y,depth),white,.5+.5*s*b,.5+.5*h);
        },-s,gaze);
    }
    Pt skin(double i,double v,bool top,const string &k)const{
        double t=sat((i-inner)/eyeN);
        double margin=edge(t,top,k),duration=.38*v+.62*v*v;
        double corner=mix(106.6,margin,smooth(3.4,double(inner),i));
        double y=mix(corner,top?browY:orbitalFloor,duration);
        double a=eyeColumn(i,y);
        V p=faceSurface(s*a,y);
        double pad=pow(max(0.,4.*t*(1.-t)),.67);
        // Smoothly turn the upper roll inwards at the margin, then gently
        // flatten into the eyebrow. The lower shelf has a shallower return.
        double d=abs(y-margin);
        p.z+=pad*((top?.386:.224)*bell(d,.45,.95)+(top?.19:.15)*bell(d,1.6,2.4)
                -(top?.21:.07)*bell(d,3.44,1.2))*smooth(.88,.54,v);
        return dermis(p);
    }
    void socket()const{
        for(bool top:{true,false}){
            int winding=top?-s:s,rows=top?upperRows:lowerRows;
            grid(complexion,inner,rows,[&](double u,double v){return skin(u*inner,v,top,"");},winding);
            poseGrid(complexion,eyeN,rows,[&](double u,double v,const string &k){
                return skin(inner+eyeN*u,v,top,k);
            },winding,keys);
            grid(complexion,outside,rows,[&](double u,double v){
                return skin(inner+eyeN+u*outside,v,top,"");
            },winding);
            // The wet, warm edge physically joins the lid and the inset globe.
            poseGrid(detail,eyeN,3,[&](double t,double v,const string &k){
                V p=skin(inner+t*eyeN,0.,top,k).p;
                double z=globe(x(t),p.y);
                p.z=mix(p.z,z-.06,v);
                double fold=pow(max(0.,sin(pi*t)),.55);
                p.y+=(top?1.:-1.)*(shut(k)?.018:.14)*fold*v;
                V c=top?mix(rgb(0x6b3032),rgb(0x975154),v):
                    mix(rgb(0xf1b7ac),rgb(0xeaa497),.37+.51*pow(t,3));
                return Pt(p,c);
            },-winding,keys);
        }
    }
    void lashes(int shade)const{
        poseGrid(shade,32,3,[&](double t,double v,const string &k){
            double h=pow(max(0.,sin(pi*t)),.55);
            double y=edge(t,true,k)+v*(shut(k)?.045:2.96)*h;
            return Pt(onEye(x(t),y,.427),white,t,v);
        },s,keys);
        // One continuous line with a long taper at the inner corner and
        // a very small upsweep at the tail. Unlike a tube it has a soft,
        // warm edge and no repeating cylinders above the iris.
        poseGrid(detail,52,6,[&](double u,double v,const string &k){
            double t=min(1.,u*52./48.);
            double wing=sat((u*52.-48.)/4.);
            double w=.034+2.36*pow(sin(.824*pi*t),.82)*(.59+.63*t)+.47*bell(t,.883,.158);
            w*=(shut(k)?.84:1.)*pow(1.-.999*wing,.79);
            double y=edge(t,true,k)+w*(v-.784);
            y-=wing*(shut(k)?.06:.128)+.92*wing*wing;
            double h=pow(max(0.,sin(pi*t)),.53);
            double curl=shut(k)?.12:.34;
            V p=onEye(x(t),y,1.32+h*(.22+curl*pow(v,2))+.32*smooth(.74,1.,t));
            p.x+=s*2.68*wing;
            p.z-=2.9*wing+.44*wing*wing;
            V c=mix(rgb(0x25121f),rgb(0x673334),.8*bell(v,.062,.249));
            c+=V{28,17,19}*bell(v,.31,.226)*bell(t,.645,.21);
            return Pt(p,c);
        },s,keys);
        // The two shorter lashes grow from within the liner and share the
        // root tangent. Their tips turn outwards rather than standing up.
        struct Flick {double root,length,rise,weight,curl;};
        for(Flick f:vector<Flick>{{.92,3.06,-.88,.928,2.01},
                                   {.818,2.79,-1.23,.81,1.78},{.713,2.24,-1.44,.643,1.87}}){
            poseGrid(detail,12,2,[&](double u,double v,const string &k){
                double dx=f.length,dy=f.rise+(shut(k)?1.56:0.);
                double t=f.root;
                double width=f.weight*(v-.5)*pow(1.-.999*u,.94)/hypot(dx,dy);
                double a=x(t)+dx*u-dy*width;
                double y=edge(t,true,k)-.91+dy*u+.473*sin(pi*u)+dx*width;
                V p=onEye(a,y,1.87+f.curl*u);
                p.z=max(p.z,globe(x(t),y)+1.51-3.71*u);
                return Pt(p,mix(rgb(0x2a1521),rgb(0x613339),.56*u));
            },s,keys);
        }
        // The lid crease lies on the upper roll. Move less than the lash
        // so that its arc broadens during a half blink.
        poseGrid(detail,34,2,[&](double u,double v,const string &k){
            double t=.032+.872*u;
            double h=sin(pi*u);
            double y=mix(edge(t,true,""),edge(t,true,k),shut(k)?.68:.91)
                     -1.72-1.87*sqrt(h)+.353*(v-.5)*h;
            V p=faceSurface(s*x(t),y);
            p.z+=.325;
            V c=mix(rgb(0xe9a495),rgb(0x9b554d),.83*h);
            return Pt(p,c);
        },s,keys);
        poseGrid(detail,40,3,[&](double t,double v,const string &k){
            double w=(.127+.23*t+.53*smooth(.72,1.,t))*pow(t,.32);
            double y=edge(t,false,k)+(v-.48)*w;
            V c=mix(rgb(0xe3a195),rgb(0x82423f),.08+.78*smooth(.57,.949,t));
            return Pt(onEye(x(t),y,shut(k)?.06:1.21),c);
        },s,keys);
        for(double t:{.626,.736,.826,.886}){
            poseGrid(detail,6,1,[&](double u,double v,const string &k){
                double dx=.462+2.18*(t-.66),dy=.79+.16*sin(34*t);
                double w=(v-.5)*.337*(1.-.99*u)/hypot(dx,dy);
                double y=edge(t,false,k)-.18+u*dy+dx*w;
                double a=x(t)+u*dx-dy*w;
                return Pt(onEye(a,y,shut(k)?.21:1.302),mix(rgb(0x9c5252),rgb(0xedac9f),u));
            },s,keys);
        }
        poseGrid(detail,15,2,[&](double u,double v,const string &k){
            double t=.378+.22*u;
            double y=edge(t,false,k)+.135+(v-.5)*.268*sin(pi*u);
            return Pt(onEye(x(t),y,shut(k)?.18:1.26),mix(rgb(0xe7ac9d),rgb(0xffebde),sin(pi*u)));
        },s,keys);
    }
    void tears()const{
        poseGrid(detail,24,4,[&](double u,double v,const string &k){
            double t=.26+.599*u;
            double y=edge(t,false,k)-(.05+1.26*(1.-v))*sin(pi*u);
            double z=k=="sad"?1.38:-1.93;
            V c=mix(rgb(0x9e9fb6),rgb(0xfffdf8),smooth(.1,.86,v));
            return Pt(onEye(x(t),y,z),c);
        },s,keys);
        poseGrid(detail,5,24,[&](double u,double v,const string &k){
            double y=mix(111.27,s==1?137.4:141.4,v);
            double a=32.1+.85*sin(v*pi)-6.96*smooth(.29,.99,v);
            a+=(u-.5)*(1.06+.95*bell(v,.915,.071))*smooth(1.,.94,v);
            V p=faceSurface(s*a,y);
            p.z+=k=="sad"?1.42:-4.72;
            V c=mix(rgb(0xe6a5a0),rgb(0xfffdff),.18+.82*bell(u,.395,.281));
            c=mix(c,rgb(0xabc4d8),bell(u,.743,.28)*bell(v,.926,.064));
            return Pt(p,c);
        },s,keys);
        poseGrid(detail,18,5,[&](double u,double v,const string &k){
            double dx=cos(tau*u)*v,dy=sin(tau*u)*v;
            V p=faceSurface(s*(34.1+dx*2.43),112.7+1.58*dy);
            p.z+=k=="scream"?1.58:-2.25;
            V c=mix(rgb(0xd49c97),rgb(0xfffdf6),.18+.35*bell(v,.8,.12)+.5*bell(dx,-.3,.26)*bell(dy,-.28,.22));
            return Pt(p,c);
        },-s,keys);
    }
    void eyebrow()const{
        poseGrid(detail,36,5,[&](double t,double v,const string &k){
            double a=mix(8.84,38.59,t);
            double arch=sin(pi*pow(t,.86));
            double y=89.43-2.26*arch+3.18*t+.23*s;
            if(k=="notice"){a-=1.06*(1.-t);y+=7.47-11.8*t+.57*s;}
            if(k=="delight")y+=.64-2.43*arch;
            if(k=="angry")y+=13.24-16.37*t+.54*arch;
            if(k=="worried"||k=="scream")y+=(k=="worried"?-4.36:-7.42)+9.21*t+3.1*arch;
            if(k=="smile")y-=.42*arch;
            if(k=="openSmile"||k=="grin"||k=="closedSmile")y-=1.42*arch+.55;
            if(k=="happy")y-=2.13*arch+.24;
            if(k=="surprised")y-=3.79+2.28*arch;
            if(k=="sad")y+=-5.96+10.16*t+1.97*arch;
            if(k=="relaxed")y+=1.68*t+.24;
            if(k==keys.front())y+=.435*arch;
            double h=pow(sin(pi*t),.53);
            double w=.045+1.79*h*(1.47-1.11*t);
            if(k=="angry"||k=="notice")w*=1.14;
            y+=w*(v-.5);
            V p=faceSurface(s*a,y);
            p.z+=.62+.15*sin(pi*v);
            V c=mix(rgb(0x452c30),rgb(0x835c53),.13+.32*sin(pi*v)+.49*(1.-h));
            return Pt(p,c);
        },s,keys);
    }
};
void makeEyes(){
    int iris=eyeAtlas(),shadow=shadeAtlas();
    part("20 / Sclera");
    for(int s:{1,-1}) Eye(s).sclera();
    part("21 / Irises");
    for(int s:{1,-1}) Eye(s).iris(iris);
    for(int s:{1,-1}){
        part(s==1?"22 / Left eyelids":"23 / Right eyelids");
        Eye e(s);e.socket();e.lashes(shadow);e.tears();
    }
    part("24 / Brows");
    for(int s:{1,-1}) Eye(s).eyebrow();
}
} // namespace atelier::face
