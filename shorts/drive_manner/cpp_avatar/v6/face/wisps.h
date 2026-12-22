#pragma once
#include "../../v3/hair.h"
namespace atelier::face {
// Use a lenticular bundle for weight, a narrower division for partial
// silhouettes, and a round taper for isolated flyaways. Both ends of the
// latter disappear into adjacent locks. The loose ends below the shoulder
// use the same skinning and seatDrape as the lock they follow.
void filament(const vector<Fibre> &path,int side,double radius,unsigned color=0x332938){
    auto strand=[&](double v){
        Fibre a=spline(path,v);
        return V{side*a.p.x,a.p.y,a.p.z};
    };
    sweep(ends,5,5*(int(path.size())-1),strand,[&](double v){
        return radius*(.07+.93*pow(sin(pi*v),.63))*(1.26-.49*v);
    },[&](V n,double v){
        double gleam=bell(v,.37,.24)*(.54+.46*max(-.36,dot(n,unit({.6*side,-.52,.52}))));
        return rgb(color)+V{24,19,27}*gleam;
    },Z,.94);
}
void wisps(){
    for(int s:{-1,1}){
        // Soft inner fall behind the ear. It continues into the nape.
        lock(14,{{50.3,88.,-12.4,.32},{49.14,105.,-12.43,4.42},
             {46.11,119.,-11.81,4.1},{42.6,133.18,-11.64,5.73},
             {41.83,153.31,-11.46,6.66},{42.09,181.,-20.52,4.32},
             {41.67,211.12,-41.5,1.65},{42.86,241.,-47.,.014}},.973,s,.46,-.14);
        lock(1,{{51.1,103.2,-14.6,.13},{49.81,119.42,-14.9,1.36},
             {47.27,137.56,-15.76,1.44},{45.71,149.,-14.41,1.17},
             {44.29,164.54,-15.12,.89},{43.7,179.5,-23.1,.24},
             {44.89,196.,-35.,.012}},1.13,s,.32);
        // An irregular sweep on the side, crossing the ear tuck at
        // a grazing angle. It ends inside the rear curtain.
        lock(s==1?12:8,{{31.,26.4,30.1,.01},{43.82,38.14,35.79,.98},
             {51.11,54.54,33.1,1.37},{54.47,74.22,22.41,1.64},
             {56.7,88.41,4.56,1.22},{57.37,96.47,-10.71,1.01},
             {57.43,112.71,-21.34,.67},{56.06,138.,-25.31,.02}},1.14,s,.21);
        // A crescent coming from inside the main lock. The far end
        // turns forward and tapers fully before it reaches the jaw.
        double bias=s*.57;
        const vector<Fibre> guide{{42.2,74.,41.5},{42.07,85.34,41.62},
             {41.94,96.21,37.38},{41.54,105.81,33.2},
             {40.61,112.01,32.87},{38.56,117.72,35.04},
             {35.72,121.81+bias,38.95},{32.34,124.92+2.3*bias,42.94}};
        sweep(ends,6,32,[&](double v){
            V p=spline(guide,v).p;
            p.x*=s;
            return p;
        },[](double v){
            return (.019+.511*smooth(0.,.23,v))*(1.-.978*smooth(.34,1.,v));
        },[](V n,double v){
            V c=mix(rgb(0x201a2a),rgb(0xba8173),.93*smooth(.393,1.,v));
            return c+V{6,4,6}*max(0.,n.z);
        },Z,.84);
        filament({{23.42,19.64,26.31},{36.18,25.25,34.66},{46.3,39.21,39.08},
                  {53.87,55.69,35.71},{55.81,70.32,26.49},{55.91,81.,14.81},{56.6,95.7,-6.41}},
                 s,.112,0x2f2836);
        filament({{55.24,52.32,-5.5},{60.84,67.88,-6.97},{61.46,82.27,-16.46},
                  {60.47,99.27,-23.1},{57.91,119.41,-29.2},{55.97,138.72,-33.9},{52.76,169.6,-38.72}},
                 s,.156,0x201c2d);
        filament({{40.6,43.3,47.7},{45.1,55.62,48.8},{47.51,70.33,43.57},
                  {48.82,82.17,35.17},{49.38,92.7,26.23},{50.24,102.81,9.15}},
                 s,.131,0x2d2331);
        filament({{50.61,100.62,9.61},{49.3,108.21,9.45},{48.11,119.11,10.4},
                  {45.1,132.82,8.34},{43.72,153.27,10.32},{43.4,172.41,19.86},
                  {45.6,192.47,34.21},{46.4,209.,45.66}},s,.137,0x362936);
        filament({{45.33,95.26,29.29},{46.07,109.3,27.24},{44.82,122.42,26.83},
                  {42.91,142.73,26.32},{42.14,156.81,29.34},{40.41,170.76,31.62},
                  {39.13,185.83,35.93}},s,.108,0x241e29);
    }
}
}
namespace atelier::face {
// Follow the underlying occipital arc, then give each section its own
// bend, drift and level of release. Tapered strands start inside the
// larger locks and follow their weights through the seatDrape pose.
void looseLengths() {
    struct Fall { double lane, width, from, to, drift, stand, curl; };
    const Fall curves[]{
        {-.851, 1.41,67., 353., .094, 5.9, 26.7},
        {-.624, 2.41,58., 392.,-.083, 7.1, 16.4},
        {-.369, 1.06,99., 398., .161, 8.5, 15.1},
        {-.151, 1.88,82., 421.,-.13,  6.6, 32.9},
        { .067, 2.39,52., 405., .179, 7.6, -3.3},
        { .355, 1.26,63., 391.,-.186, 7.9, 12.1},
        { .501, 1.79,85., 379., .157, 7.7,-13.2},
        { .673, 1.24,74., 354.,-.105, 6.1,-15.6},
        { .878, 1.63,54., 381., .077, 5.7,-32.4}};
    for(int i=0;i<9;++i){
        auto [lane,width,from,to,drift,stand,curl]=curves[i];
        double phase=i*2.3946+.56;
        for(int j=0;j<2;++j){
            vector<Fibre> strand;
            for(int k=0;k<=11;k++){
                double u=k/11.;
                double y=mix(from+j*19.2,to+j*(sin(phase)*23.5-6.3),u);
                double end=smooth(.57,1.,u);
                double t=lane+drift*smooth(.09,.88,u)
                       +(.036+.052*end)*sin(phase+10.5*u)
                       +j*(.021*cos(phase+6.31*u)+.006);
                V p=v5::fall(t,y);
                V n{sin(1.545*t),0.,-cos(1.545*t)};
                double lift=stand*(.77+.26*sin(phase+13.*u))
                    +j*(2.1-1.6*cos(phase+7.1*u));
                p+=n*mix(-2.,lift,smooth(0.,.34,u));
                p.x+=end*(curl+j*7.8*cos(phase));
                p.z+=end*(7.63+4.94*sin(phase));
                double r=.014+width*pow(sin(pi*u),.54)*(1.-.82*end);
                strand.emplace_back(p.x,p.y,p.z,r);
            }
            if(j)filament(strand,1,.11+.069*sq(cos(phase)),i%3==0?0x221e2d:0x302a3e);
            else {
                // Transport the wide axis across the back instead of
                // using the nearly vertical profile of a temple lock.
                double twist=(lane<0.?1.:-1.)*pi*.5+1.495*lane+.032;
                lock((i*3+5)%16,strand,1.126,1,.387,twist);
            }
        }
    }
}
}
