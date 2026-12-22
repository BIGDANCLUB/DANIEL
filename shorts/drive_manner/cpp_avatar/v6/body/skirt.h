#pragma once
#include "tailoring.h"
namespace atelier::body {
struct Drape {
    // Ease measured against the seat and hips. The first and last bands
    // are narrower than a cone with the same hip circumference.
    Profile silhouette{
        {371,49.9,62.6,-25.2},{376,53.4,65.5,-27.9},{390,60.9,68.8,-36.8},
        {410,68.4,72.9,-49.1},{432,74.1,77.3,-60.1},{460,79.7,81.3,-67.5},
        {502,87.5,87.6,-73.8},{560,97.8,96.9,-82.7},{635,111.3,106.1,-95.3},
        {711,126.8,116.2,-109.4},{775,138.3,126.5,-123.1}};
    // Stations along the warp. At the lap, front and back move past
    // the thigh at different speeds. Below the knees both turn down.
    Curve frontY{{0,371},{.05,384},{.103,395},{.168,397.4},{.25,394.7},
        {.409,389.6},{.539,385.2},{.61,389.8},{.667,401.7},{.738,429.8},
        {.817,472.1},{.923,527.5},{1,562.4}};
    Curve frontZ{{0,62.6},{.043,66.8},{.096,79.3},{.162,109.7},{.27,164.3},
        {.454,243},{.54,275},{.61,301},{.674,319},{.764,339.4},{.876,363.3},{1,393.8}};
    Curve backY{{0,371},{.085,399},{.167,431},{.233,467},{.298,483.1},
        {.372,486.24},{.437,484.6},{.532,486.12},{.596,498.4},{.66,524.4},{.75,552.7},{.86,575.6},{1,602.}};
    Curve backZ{{0,-25.2},{.092,-50.9},{.164,-65.1},{.222,-66.8},{.314,-50.2},
        {.414,4.3},{.55,96.6},{.625,129.5},{.70,145.9},{.84,170.6},{1,185.2}};
    Curve half{{0,49.9},{.07,62.1},{.145,77.6},{.213,88.8},{.34,95.3},{.455,96.8},
        {.552,97.4},{.665,99.8},{.801,104.8},{.92,109.6},{1,116.8}};
    // Horizontal projection of the forward edge of the existing car's
    // webbing at the driver hip, in drawing units. Contact is unilateral.
    static double press(double x,double y,double z){
        static const Curve reach{{-109,87.3},{-86.5,97.1},{-61,104.1},{-35,109.9},
            {-7,112.2},{20.3,108.6},{46.6,100.9},{71,90.6},{92,79.2},{109,68.}};
        static const Curve height{{-109,419.1},{-86.5,408.6},{-61,401.7},{-35,397.5},
            {-7,396.1},{20,397.7},{46.6,401.6},{71,407.4},{92,414.4},{109,421.}};
        double d=z-reach(x),ease=smooth(43.,1.,d)*smooth(-28.,-9.,d);
        double bound=height(x)+4.2+min(0.,d+2.1)*1.25;
        double gap=bound-y;
        return y+.5*(gap+sqrt(gap*gap+3.7))*ease;
    }
    static double phase(double a,double t){
        return 13*a/tau+.39+.078*sin(3*a+.8)+.044*sin(5*a-2*t)
            +.103*sin(a*2.+1.4*t-.7)*t+.045*sin(17*t+a*4)*bell(t,.33,.23)
            +.072*sin(9*t-a*2.48+.04)*pow(abs(sin(a)),4.)*bell(t,.48,.293);
    }
    struct Fold { double r,shade; };
    Fold fold(double a,double t)const{
        double h=phase(a,t);
        double u=h-floor(h+.5);
        double v=sin(u*pi),f=sin(tau*u);
        double pinch=bell(v,0,.34+.08*sin(3*a));
        double ridge=bell(u,.217,.152);
        double ease=.7+.225*sin(5*a+1.06)+.075*cos(2*a+7*t);
        double deep=smooth(.01,.67,t)*ease;
        double r=(2.8-11.3*pinch-2.45*cos(tau*u)+2.64*f+1.52*ridge)*deep;
        r-=2.15*bell(v,0,.235)*bell(t,.23,.16);
        r+=1.98*sin(5*a+.36+1.72*t)*smooth(.14,1,t);
        double printed=1.-.55*pow(abs(sin(a)),2.)*bell(t,.43,.254);
        double shade=1.-printed*(.314*pinch*(.17+deep)+.115*bell(u,-.121,.105)*deep-.097*ridge*deep);
        return {r,shade};
    }
    // Work in material space. Each panel has a short return at the fold
    // and a much longer convex face. Unequal spacing over the hip is
    // interpolated down to each scallop so the ridges do not wobble.
    static constexpr int panels=13;
    static double groove(double a){
        double turns=panels*a/tau;
        return turns-round(turns);
    }
    V hang(double a,double v)const{
        const double d=groove(a),k=tau*d;
        const double fullness=smooth(.0,.158,v);
        const double spread=fullness*(.212+.788*pow(v,.814));
        const double depth=.96+.075*sin(5*a+.15)+.065*cos(3*a+.68);
        const double cut=bell(d,0,.108+.064*v);
        const double returnEdge=bell(d,-.047,.197);
        const double crest=bell(d,.235,.155);
        double radius=spread*depth*(3.25-14.68*cut-6.25*returnEdge+1.35*crest-.96*cos(k));
        double ang=a+.011*sin(2*a+1.3)+.009*sin(5*a+.31)+.014*sin(3*a+v*1.4)
                      +.012*v*cos(6*a+1.65)+.021*v*sin(2*a-.37);
        // The free edges of the valley open at the hem.
        ang-=(.029-.016*v)*sin(k)*fullness;
        double hem=779.4+1.83*cos(2*ang)+1.2*cos(4*ang)+.79*cos(3*ang-.27)+1.41*sin(6*ang+.87)
                  -3.84*bell(d,0.,.196)-1.57*cos(k)-5.74*sq(sin(ang))-4.97*smooth(.44,1.,-cos(ang));
        // Concentrate the bottom two stations at the turned seam.
        double band=smooth(.937,1.,v);
        double y=mix(371.,hem,v+.866*(1.-v)*band);
        V p=silhouette.point(ang,y);
        p+=V{sin(ang),0,cos(ang)}*(radius-2.67*pow(v,91));
        // Give the resting fingers room along the side panel.
        p.x-=sgn(p.x)*6.13*bell(y,545.,76.)*bell(p.z,11.,29.)*smooth(72.,88.,abs(p.x));
        return p;
    }
    V lap(double angle,double v,bool cafe)const{
        // Material lines fan diagonally from the hip to the knee, then
        // turn down on the unsupported panel. Ease is largest at the rear.
        // The length taken up at the outer hip releases diagonally
        // over the lap. Carry the whole surface through the warp.
        double sweepAngle=sin(angle);
        angle+=.175*sweepAngle*bell(cos(angle),.525,.565)*bell(v,.228,.208)*smooth(.013,.126,v);
        double side=sin(angle);
        double a=angle+side*abs(side)*(
            .578*bell(v,.377,.249)-.327*bell(v,.691,.183)+.023*sin(4*angle+4*v)*sin(pi*v));
        double c=cos(a),s=sin(a);
        double hip=smooth(.035,.269,v),lower=smooth(.56,.879,v);
        double mid=hip*(1.-lower);
        double t=.5+.5*c/pow(.043+.957*c*c,.244*mid+.142*lower);
        double x=half(v)*s/pow(.109+.891*s*s,.065*mid);
        double fy=frontY(v),fz=frontZ(v);
        double by=backY(v),bz=backZ(v);
        if(cafe){
            // The cafe pose has near-vertical tibiae, feet on the floor
            // and knees closer together than at the wheel.
            fy+=5.2*smooth(.03,.19,v)+20.7*smooth(.16,.67,v)+18.*lower;
            fz-=66.5*smooth(.594,1.,v);
            by+=14.2*smooth(.68,1.,v);
            bz-=23.*smooth(.616,1.,v);
            x*=1.-.11*smooth(.253,.734,v)+.024*lower;
        }
        double y=mix(by,fy,t),z=mix(bz,fz,t);
        double kneecap=bell(abs(x),cafe?28.8:46.2,cafe?20.2:23.6);
        double hollow=bell(x,0.,cafe?16.5:22.7);
        double fore=smooth(-.21,.57,c),flank=pow(abs(s),4);
        auto f=fold(angle,v);
        double pinch=bell(v,.183+.094*abs(s),.109);
        double tilt=v-.061*abs(s)-.016*sin(2*a);
        double pleat=.53*sin(53*tilt+.27)*bell(tilt,.178,.096)
                +.72*sin(46*tilt-.72)*bell(tilt,.559,.095);
        double knee=bell(v,.575,.18);
        double ease=.138+.03*flank+.023*sin(4*a+2.);
        double flute=3.01-12.65*bell(groove(angle),0.,.16)+1.84*bell(groove(angle),.23,.18);
        double ripple=f.r*ease*(1.-lower)+flute*lower+.86*mid*sin(12*angle+7*v);
        double sideFold=sin(3.2*a+29.1*v-.5)*1.61*bell(v,.37,.225);
        double drop=bell(v,.48,.21)*flank;
        double sweep=y+.226*z+.00067*sq(z-75.);
        double diagonal=bell(sweep,472.,13.2)-.9*bell(sweep,487.,9.8)
                         +.64*bell(sweep,503.,15.)-.58*bell(sweep,459.,7.);
        double fullness=drop*smooth(-.76,-.34,c)*(4.1*diagonal+.59*sin(5*a+v*11));
        // Slack across the side of the thigh. The fabric hangs in a
        // shallow catenary between the waist seam and the bent knee.
        double bow=y+.00282*sq(z-45.)+.043*z+2.4*s;
        double valley=bell(bow,462.,10.2)+.58*bell(bow,432.,7.9);
        double crest=bell(bow,447.,11.6)+.64*bell(bow,477.,10.5);
        double pull=smooth(-.71,-.32,c)*smooth(.89,.32,c)*bell(z,63.,146.);
        x+=s*pull*(6.2*crest-9.8*valley+2.1*bell(bow,416.,6.9));
        // Allow the drapery to fall beside the seat instead of
        // following the two individual thighs. Use a wider, round fold
        // low on the hip and shallow folds at the knee.
        double facing=smooth(.09,.86,s*s)*mid*smooth(-.72,-.38,c);
        double cut=bell(v,.445,.22);
        double flounce=sin(.063*z+.031*y+.74)*bell(v,.514,.211);
        x+=s*(fullness*.66+facing*(1.65*flounce-3.08*cut));
        x+=s*facing*bell(v,.615,.132)*1.35;
        x-=s*facing*2.26*bell(v,.575,.097);
        x-=s*bell(v,.412,.192)*flank*4.05;
        // Folds gather on the seat. Avoid ballooning at the two sides.
        x-=s*flank*pull*(3.6+.67*abs(crest));
        y+=facing*(2.05*flounce+1.28*diagonal)*bell(v,.48,.22)*smooth(-.53,.1,c);
        x+=s*(ripple+flank*sideFold+.52*pinch*pleat);
        y+=fore*(mid*((cafe?3.1:4.3)*hollow-6.7*kneecap-.14*f.r)+pleat-1.65*pinch);
        y+=flank*(8.94*bell(v,.349,.178)+21.3*bell(v,.691,.207)
                  +2.17*sin(7*a+4.33*v)*lower+.89*sideFold);
        y+=flank*1.8*bell(v,.42,.24)*sin(4*a-.8);
        // A padded edge over the kneecap gives way to loose folds below.
        y+=fore*bell(v,.576,.063)*(1.4*abs(s)+.41);
        z-=fore*3.12*bell(v,.581,.072);
        z+=smooth(.628,.994,v)*fore*12.1;
        z-=smooth(.665,.978,v)*smooth(-.19,-.926,c)*10.2;
        // At the bend, make the outer cloth drop a little sooner than
        // the centre panel so the thigh does not project a straight shelf.
        double overhang=smooth(.2,.9,c)*bell(z,267.,65.)*smooth(.523,.632,v);
        y+=overhang*(cafe?3.5:2.7);
        z-=overhang*3.65;
        y+=smooth(.79,1.,v)*(7.2*fore-2.81*smooth(-.28,-1.,c));
        x+=s*.86*flank*bell(v,.71,.104);
        z+=fore*(2.94*kneecap*bell(v,.677,.094)-2.22*hollow*mid+.29*pleat);
        z+=c*(ripple+lower*1.33*sin(23*v+6*a));
        z+=flank*(-11.6*bell(v,.47,.2)+1.08*knee-13.32*bell(v,.79,.183));
        // Bias cut hem: the back hangs a little lower than the front.
        y+=smooth(.798,1.,v)*(3.72*cos(3*a+.55)+2.31*cos(5*a+1.65)+1.57*sin(8*a+.17));
        // The chair carries the centre, while the free cloth near the
        // knee turns down past the front edge of the seat.
        double droop=bell(z,136.,85.)*bell(y,459.,43.)*smooth(.94,.15,c);
        y+=droop*(9.3*flank*smooth(484.,451.,y)+7.6*smooth(97.,158.,z));
        if(y>479.&&z<117.){
            double u=smooth(117.,97.,z);
            y-=u*.5*(y-486.34+sqrt(sq(y-486.34)+.18));
        }
        // Let the loose panel settle after the last point of support.
        // Work in the local space of the draped cloth, so neighbouring
        // pleats receive the same displacement along the knee bend.
        double fall=smooth(91.,139.,z)*smooth(277.,163.,z);
        double freeEdge=smooth(451.,534.,y)*smooth(286.,164.,z);
        z-=freeEdge*(12.6+7.1*smooth(535.,601.,y));
        y+=fall*6.9*bell(y,485.,51.)+freeEdge*14.2*smooth(523.,601.,y);
        double arc=y+.00265*sq(z-37.)+.031*z;
        double extent=smooth(51.,82.,abs(x))*bell(z,78.,87.);
        x+=sgn(x)*extent*(3.31*bell(arc,449.,14.7)-5.4*bell(arc,467.,8.62)
                    +3.01*bell(arc,477.,7.2)-2.96*bell(arc,426.,7.1));
        if(!cafe){
            // Take up the tension of the lap belt over a broad zone.
            double top=396.8+.00191*sq(x)+5.03*bell(z,116.,43.)-.139*max(0.,z-132.);
            double support=fore*smooth(74.,111.,z)*smooth(189.,142.,z)*smooth(80.,51.,abs(x));
            y=mix(y,top,support*.91);
            y=press(x,y,z);
        }
        return mix(hang(angle,v),V{x,y,z},smooth(.0,.069,v));
    }
    Pt point(double u,double t,int seated,double inward=0)const{
        double a=u*tau;
        V p=seated?lap(a,t,seated==2):hang(a,t);
        double tilt=seated?1.41*smooth(.028,.224,t)*smooth(.834,.579,t):0;
        V out{sin(a),-sin(tilt)*cos(a),cos(tilt)*cos(a)};
        if(seated&&inward>0){
            V tangent=lap(a+.002,t,seated==2)-lap(a-.002,t,seated==2);
            V fall=lap(a,min(1.,t+.002),seated==2)-lap(a,max(0.,t-.002),seated==2);
            V geometric=unit(cross(tangent,fall));
            out=unit(mix(out,geometric,.75));
        }
        p=p-out*inward-Y*(.28*inward);
        double light=.984-.128*bell(t,.0,.046)-.074*bell(t,1.,.005);
        return Pt(p,white*light,u,t);
    }
};
template<typename F>
void drapedPanel(int mat,int n,int rows,F sample,int sign){
    auto begin=parts.back().primitives[mat].pts.size();
    grid(mat,n,rows,[&](double u,double v){return sample(u,v,0);},sign,{},true);
    for(int j=0;j<=rows;j++)for(int i=0;i<=n;i++){
        double u=double(i)/n,v=double(j)/rows;
        int index=begin+i+j*(n+1);
        V p=parts.back().primitives[mat].pts[index].p;
        V driving=sample(u,v,1).p,dining=sample(u,v,2).p;
        appendMorph(16,mat,"seatDrape",index,driving-p);
        appendMorph(16,mat,"spoonHold",index,dining-driving);
    }
}
void makeSkirt(){
    part("16 / Pleated skirt");
    Drape shape;
    Bitmap fabric(2048,384);
    for(int j=0;j<fabric.h;j++)for(int i=0;i<fabric.w;i++){
        double u=(i+.5)/fabric.w,t=(j+.5)/fabric.h,a=tau*u;
        double d=Drape::groove(a);
        double relax=smooth(.004,.116,t);
        double hollow=bell(d,-.007,.042+.131*pow(t,.78));
        double core=bell(d,.0,.011+.004*t);
        double lip=bell(d,-.076-.048*t,.011+.02*t);
        double crest=bell(d,.227,.156);
        double shade=relax*(.62+.38*smooth(.1,.51,t));
        double seatEase=1.-.727*pow(abs(sin(a)),2.08)*bell(t,.401,.222);
        shade*=seatEase;
        V base=mix(rgb(0x39395a),rgb(0x43436b),.49+.077*sin(3*a+.27)+.051*cos(7*a-.12));
        V color=mix(base,rgb(0x171828),.866*shade*hollow);
        color=mix(color,rgb(0x0e1020),.348*core*smooth(.005,.076,t)*(.32+.68*seatEase)+.26*lip*shade);
        double twill=.007*sin(tau*(151*u+51*t))+.005*cos(tau*(269*u-77*t));
        color*=.996+.022*relax*crest+twill-.122*bell(t,0.,.054)-.334*bell(t,.998,.0032);
        fabric.set(i,j,color);
    }
    wool=paint("Minase | midnight twill",fabric);
    constexpr int n=24*Drape::panels,rows=52;
    // Relax only the compressed length beside the hip and around the
    // seat. Keep both boundaries, the hem and the contact patch fixed.
    vector<V> posed[2];
    for(int k=0;k<2;k++){
        vector<V>& p=posed[k];
        for(int j=0;j<=rows;j++)for(int i=0;i<n;i++)
            p.push_back(shape.lap(double(i)*tau/n,double(j)/rows,k==1));
        for(int pass=0;pass<5;pass++){
            auto q=p;
            for(int j=1;j<rows;j++)for(int i=0;i<n;i++){
                int id=i+j*n,l=(i+n-1)%n+j*n,r=(i+1)%n+j*n;
                auto [x,y,z]=q[id];
                double w=smooth(39.,79.,abs(x))*smooth(397.,439.,y)*smooth(553.,501.,y)
                       *smooth(217.,121.,z)*smooth(.702,.597,double(j)/rows);
                V lane=(q[l]+q[r])*.5, along=(q[id+n]+q[id-n])*.5;
                p[id]=mix(q[id],mix(lane,along,.427),.858*w);
            }
        }
    }
    drapedPanel(wool,n,rows,[&](double u,double v,int sit){
        auto p=shape.point(u,v,0);
        if(sit)p.p=posed[sit-1][(int)round(v*rows)*n+(int)round(u*n)%n];
        return p;
    },1);
    drapedPanel(ends,n,12,[&](double u,double v,int sit){
        auto p=shape.point(u,.75+.25*v,sit,1.11+1.6*sq(1.-v));p.c=rgb(0x15182a)*(.76+.23*v);return p;
    },-1);
    drapedPanel(cloth,n,4,[&](double u,double v,int sit){
        auto p=shape.point(u,1,sit,1.11*v);p.p.y+=.25*sin(pi*v);p.c=rgb(0x1a1b30);return p;
    },1);
}
} // namespace atelier::body
