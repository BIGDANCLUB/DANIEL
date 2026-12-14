#pragma once
#include "face.h"
namespace atelier {
double oval(double x,double y,double x0,double y0,double w,double h){
    return sqrt(sq((x-x0)/w)+sq((y-y0)/h));
}
int irisPaint(){
    // The catchlights are kept at the same screen-side in both eyes, as in
    // the turnaround. The source iris supplies the iris/pupil value transitions.
    Bitmap map(512,512),ref("../art/minase3d/face.png");
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double x=2*(i+.5)/map.w-1,y=2*(j+.5)/map.h-1;
        double r=hypot(x,y),a=atan2(y,x);
        V src=ref.sample(367+80*x,574+88*y);
        double v=smooth(-.1,.94,y+.255*x*x);
        V c=mix(rgb(0x211c2b),rgb(0x7a7e9c),v);
        c=mix(c,rgb(0x353343),.71*bell(y,-.06,.33)*bell(x,0,.77));
        c=mix(c,V{175,187,216},.82*bell(y,.72-.24*x*x,.28)*bell(x,0,.835));
        c=mix(c,src,.27*smooth(.22,.42,y)*smooth(.95,.73,r));
        double striae=(.46*sin(52*a+1)+.37*sin(27*a+1.4)+.21*sin(114*a+.52));
        c+=V{20,21,19}*(striae*bell(r,.68,.22)*smooth(.07,.61,y));
        double p=oval(x,y,0.,-.076,.346,.495);
        c=mix(c,mix(rgb(0x201d31),rgb(0x363449),smooth(-.18,.42,y)),smooth(1.06,.9,p));
        c+=V{19,18,21}*bell(p,1.02,.075)*smooth(.15,.39,y);
        c=mix(c,rgb(0x171522),smooth(.827,.946,r)*(.98-.25*smooth(.23,.84,y)));
        c+=V{30,31,41}*bell(r,.946,.027)*smooth(.05,.65,y);
        c=mix(c,rgb(0xffe4e2),.39*bell(y,.792,.101)*bell(x,.04,.5));
        double glaze=oval(x,y,-.11,-.523+.16*x*x,.73,.14);
        c+=V{29,25,34}*smooth(1.2,.3,glaze);
        double pool=oval(x,y,.022,.65,.31,.19);
        c=mix(c,V{208,225,251},.41*smooth(1.26,.78,pool));
        for(double f:{-.87,-.58,-.28,.07,.42,.69,.94}){
            double line=bell(x-y*f,0,.014)*bell(y,.494+.047*sin(f*21),.073+.023*cos(7*f));
            c+=V{63,61,69}*line;
        }
        double gl=oval(x,y,-.427,-.33,.147,.146);
        double sm=oval(x,y,.375,-.365+.16*x,.183,.106);
        c+=V{74,71,85}*(bell(gl,0,1.68)+.71*bell(sm,0,1.6));
        c=mix(c,rgb(0xfffcff),smooth(1.12,.81,gl));
        c=mix(c,rgb(0xfff4ef),.85*smooth(1.17,.76,sm));
        c=mix(c,rgb(0xfafaff),smooth(1.21,.73,oval(x,y,-.187,-.174,.054,.047)));
        c+=V{56,47,42}*bell(x,-.217,.058)*bell(y,.74,.04);
        map.set(i,j,c);
    }
    return paint("Minase | violet slate iris",map);
}
struct Eye {
    int sign;
    vector<string> keys;
    Eye(int s):sign(s),keys{s==1?"blinkLeft":"blinkRight","happy","angry","sad","surprised","relaxed","notice","delight","smilingEyes"}{}
    double ax(double u)const{return mix(11.81,36.15,u);}
    double smile(double t)const{return 108.14-1.64*t-3.34*sin(pi*t)+.11*sin(tau*t);}
    double close(double t)const{return 108.14-1.64*t+4.02*sin(pi*t);}
    double top(double t,const string& key)const{
        static Curve shape{{0,108.14},{.055,106.36},{.16,104.41},{.32,103.07},{.51,102.28},
          {.66,102.18},{.8,102.69},{.918,103.98},{1,106.5}};
        double y=shape(t);
        if(key.find("blink")==0)return close(t)+.045;
        if(key=="smilingEyes")return smile(t)+.097;
        if(key=="notice")y+=(4.24-6.59*t+.25*sign)*pow(sin(pi*t),.78);
        if(key=="delight")y+=1.09*sin(pi*t);
        if(key=="happy")y+=.57*sin(pi*t);
        if(key=="angry")y+=2.38*(1.1-t)*sin(pi*t);
        if(key=="sad")y+=2.18*t*sin(pi*t);
        if(key=="surprised")y-=2.44*sin(pi*t);
        if(key=="relaxed")y+=2.85*sin(pi*t);
        return y;
    }
    double bottom(double t,const string& key)const{
        static Curve shape{{0,108.16},{.08,111.27},{.19,112.97},{.33,114.57},{.53,115.09},
          {.67,114.72},{.81,113.44},{.9,111.13},{.94,109.63},{1,106.51}};
        double y=shape(t);
        if(key.find("blink")==0)return close(t)-.045;
        if(key=="smilingEyes")return smile(t)-.099;
        if(key=="notice")y-=1.28*sin(pi*t);
        if(key=="delight")y-=4.17*sin(pi*t);
        if(key=="happy")y-=2.18*sin(pi*t);
        if(key=="angry")y-=1.13*sin(pi*t);
        if(key=="surprised")y+=1.15*sin(pi*t);
        if(key=="relaxed")y-=.56*sin(pi*t);
        return y;
    }
    V p(double a,double y,double d)const{
        double z=mix(facePoint(a,y).z,eyeField(a,y),smooth(44.,37.1,a)*smooth(92.,97.,y)*smooth(124.,118.,y));
        return {a*sign,y,z+d};
    }
    void sclera(){
        grid(detail,40,16,[&](double u,double v){
            double t=.001+.998*u;
            double y=mix(top(t,"surprised"),bottom(t,"surprised"),v);
            double shadow=.21*bell(v,.23,.21)+.75*smooth(.44,.27,v);
            V c=mix(rgb(0xfffdfb),rgb(0xb6a8b0),shadow*.71);
            c=mix(c,rgb(0xe9bfb7),.52*pow(abs(t*2-1),5));
            return Pt(p(ax(t),y,.218),c);
        },sign);
    }
    void iris(int material){
        vector<string> gaze={"lookLeft","lookRight","lookDown","lookUp","surprised",keys.front(),"smilingEyes"};
        poseGrid(material,56,14,[&](double u,double v,const string& key){
            double angle=tau*u,r=.00035+.99965*v;
            double x=cos(angle)*r,y=sin(angle)*r;
            double dx=key=="lookLeft"?2.87:key=="lookRight"?-2.87:0;
            double dy=key=="lookDown"?1.76:key=="lookUp"?-1.86:0;
            double size=key=="surprised"?.839:1.;
            double local=23.53+6.7*x*size+sign*dx;
            double py=108.1+8.94*y*size+dy;
            V pt=p(local,py,.382+.163*(1-r*r));
            if(key=="smilingEyes"||key==keys.front())pt.z-=.365;
            return Pt(pt,white,.5+.5*sign*x,.5+.5*y);
        },-sign,gaze);
    }
    void lids(){
        for(bool upper:{true,false}){
            poseGrid(complexion,40,9,[&](double u,double v,const string& key){
                double t=.0001+.9998*u;
                double l=upper?top(t,key):bottom(t,key);
                double boundary=upper?92.95:123.3;
                double y=mix(boundary,l,v);
                double offset=.721*(.33+.67*smooth(0,.229,v));
                offset*=.39+.61*smooth(0.,.064,min(t,1.-t));
                V pos=p(ax(t),y,offset);
                Pt a=faceUV(pos);
                a.c=white-(upper?V{5,14,17}*pow(v,3.5):V{0,6,6}*pow(v,7));
                return a;
            },upper?sign:-sign,keys);
        }
        // Main lash ribbon with a varying thickness.
        poseGrid(detail,46,4,[&](double t,double v,const string& key){
            double y=top(t,key);
            double w=.062+3.38*pow(sin(pi*t*.866),.54)+.74*bell(t,.79,.19);
            if(key.find("blink")==0)w*=.75;
            if(key=="smilingEyes")w*=.776;
            y+=w*(v-.747);
            V c=mix(rgb(0x1b161d),rgb(0x38242a),.78*bell(v,.15,.31));
            c+=V{22,18,14}*bell(t,.8,.12)*bell(v,.26,.17);
            return Pt(p(ax(t),y,.912),c);
        },sign,keys);
        // Fine upper lid fold. Its endpoint follows the turn of the lid.
        poseGrid(detail,30,2,[&](double u,double v,const string& key){
            double t=.044+.799*u;
            double y=top(t,key)-(2.32+2.56*sqrt(sin(pi*u)))+.76*(v-.5)*sin(pi*u);
            V c=mix(rgb(0xedbba4),rgb(0x925b47),.22+.75*sin(pi*u));
            return Pt(p(ax(t),y,.87),c);
        },sign,keys);
        // Lower lashes taper into the skin at both corners.
        poseGrid(detail,38,2,[&](double t,double v,const string& key){
            double w=.34*pow(t,.7)+1.95*smooth(.806,.998,t);
            V c=mix(rgb(0xefa996),rgb(0x563034),.22+.34*smooth(.32,.81,t)+.44*smooth(.825,.94,t));
            return Pt(p(ax(t),bottom(t,key)+w*(v-.36),.816),c);
        },sign,keys);
        for(auto l:vector<array<double,4>>{{.95,4.68,-2.95,2.27},{.81,5.06,-3.08,1.62},{.925,4.63,-.74,1.47},{.73,3.72,-2.84,.80}}){
            poseGrid(detail,10,2,[&](double u,double v,const string& key){
                bool blink=key.find("blink")==0;
                double x=ax(l[0])+l[1]*u;
                double y=top(l[0],key)-.39+(l[2]+(blink?3.45:0))*u+.75*sin(pi*u);
                y+=l[3]*(v-.5)*pow(1.-.997*u,.82);
                return Pt(p(x,y,.931),mix(rgb(0x20171d),rgb(0x35232a),u*.75));
            },sign,keys);
        }
        for(double t:{.73,.81}){
            poseGrid(detail,6,1,[&](double u,double v,const string& key){
                double x=ax(t)+1.43*u;
                return Pt(p(x,bottom(t,key)+.86*u+(v-.5)*.39*(1-.998*u),.91),rgb(0x895949));
            },sign,keys);
        }
    }
    void brow(){
        poseGrid(detail,34,3,[&](double t,double v,const string& key){
            double x=mix(9.9,39.34,t);
            double y=90.12-2.22*sin(pi*pow(t,.87))-.32*t;
            if(key=="notice"){x-=1.15*(1-t);y+=7.50-12.63*t+.47*sign;}
            if(key=="delight")y+=1.13-3.27*sin(pi*t)+.23*t;
            if(key=="angry")y+=5.1-8.1*t;
            if(key=="happy")y-=1.48*sin(pi*t);
            if(key=="surprised")y-=4.07+1.8*sin(pi*t);
            if(key=="sad")y+=-4.06+8.21*t;
            if(key=="relaxed")y+=1.22*t;
            double width=.031+1.55*pow(sin(pi*t),.43)*(1.52-.91*t);
            if(key=="notice")width*=1.23;
            y+=width*(v-.5);
            return Pt(facePoint(x*sign,y)+Z*.546,mix(rgb(0x2b1c1b),rgb(0x55322d),.61*sin(v*pi)));
        },sign,keys);
    }
};
void makeEyes(){
    int material=irisPaint();
    part("20 / Sclera");
    for(int s:{1,-1})Eye(s).sclera();
    part("21 / Irises");
    for(int s:{1,-1})Eye(s).iris(material);
    for(int s:{1,-1}){
        part(s==1?"22 / Left eyelids":"23 / Right eyelids");
        Eye(s).lids();
    }
    part("24 / Brows");
    for(int s:{1,-1})Eye(s).brow();
}
} // namespace atelier
