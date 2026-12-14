#pragma once
#include "shirt.h"
namespace atelier::apron {
const Line piping(.68,0x15261f);
const V pine=rgb(0x2c503e),deep=rgb(0x183529),seam=rgb(0x182f26),light=rgb(0x456851),thread=rgb(0x618061);
int canvas,stitch;
void weave(){
    Bitmap map(1024,1024);
    for(int j=0;j<map.h;j++)for(int i=0;i<map.w;i++){
        double x=(i+j)*pi*.92,y=(i-j)*pi*.88;
        double grain=5.23*sin(x)+5.13*sin(y)+2.38*sin(x*2+.39*y)+4*noise(i+84*j);
        map.set(i,j,white*((241.+grain)/255.));
    }
    canvas=paint("Forest green | twill",map);
    Bitmap floss(1024,8);
    for(int i=0;i<1024;i++)for(int j=0;j<8;j++){
        auto c=mix(rgb(0x15281d),rgb(0x799573),.76*smooth(.68,.57,abs(zig(i/16.)))*sin(pi*(j+.5)/8.));
        floss.set(i,j,c);
    }
    stitch=paint("Running stitch",floss,true);
}
Pt cotton(V p,V c){return Pt(p,c,.5+p.x/314.,(p.y-193.)/674.);}
void sew(Path path,V n,double width=.59,int steps=48,double d=.71){
    double length=0;
    for(int i=0;i<steps;i++)length+=len(path((i+1.)/steps)-path(i/double(steps)));
    grid(stitch,steps,1,[&](double t,double v){
        V along=unit(path(min(1.,t+.001))-path(max(0.,t-.001)));
        V p=path(t)+unit(cross(along,n))*((v-.5)*width)+n*d;
        return Pt(p,white,t*min(1.,length/177.),v);
    });
}
// Shoulder tape and back braces share the shirt's surface and skin weights.
V brace(int s,int side,double u,double v){
    double y=211.6+(side>0?88.4:248.4)*v;
    double w=(u-.5)*20.7;
    double x=side>0?63.4+7.1*smooth(210,287,y)+w:63.4-.511*(y-211.6)+1.1*w;
    // The lower brace passes behind the opposite one.
    double depth=2.55+.51*sin(pi*u)+(s<0&&side<0?3.34*bell(y,336,36):0.);
    V p=tailor::shirtPoint(s*x,y,side);
    p.z+=depth*side;
    if(side>0 && y>249) p.z+=7.86*smooth(249,285,y);
    if(side<0 && y>414) p.z-=3.68*smooth(416,448,y);
    p.y-=(3.34+1.08*(1.-u))*sq(smooth(231,211.6,y));
    return p;
}
void braces(){
    for(int s:{-1,1}){
        for(int side:{1,-1}){
            auto tape=[&](double u,double v){return brace(s,side,u,v);};
            grid(canvas,9,44,[&](double u,double v){
                V p=tape(u,v);
                double dark=(s>0&&side<0?.46*bell(p.y,335+21*(u-.5),14):0.);
                auto c=mix(pine,deep,dark+.38*pow(abs(2*u-1),5)+.16*v);
                c+=V{11,14,9}*bell(p.y,214,14);
                return cotton(p,c);
            },s*side,piping);
            for(double q:{0.,1.}){
                wire([&](double v){return tape(q,v);},seam,.52,43);
                sew([&](double v){return tape(q==0?.11:.89,v);},Z*side,.61,57);
            }
        }
        auto across=[&](double u,double v){
            auto a=brace(s,1,u,0),b=brace(s,-1,u,0);
            return mix(a,b,v)-Y*((3.38-1.02*u)*sin(pi*v));
        };
        grid(canvas,12,15,[&](double u,double v){
            return cotton(across(u,v),mix(pine,light,.37+.18*sin(pi*v)));
        },-s,piping);
        for(double q:{0.,1.}){
            wire([&](double v){return across(q,v);},seam,.55,16,0,X);
            sew([&](double v){return across(q==0?.11:.89,v);},-Y);
        }
    }
}
const Profile bib{
    {283,127,76,-77},{311,124.15,81.4,-78},{333,119.1,82.3,-77},{370,109,81.4,-71},
    {401,99,79,-68},{420,99,79,-66},{436,97,77,-65},{445,93,72,-64},{461,93,73,-68}
};
const Curve bibArc{{283,.649},{309,.705},{342,.829},{377,1.031},{397,1.236},{419,1.56},{437,1.95},{446,2.41},{456,2.72},{461,2.88}};
V bibAngle(double a,double y){
    V p=bib.point(a,y,.85);
    double x=abs(p.x),t=sin(a);
    double crease=2.68*bell(y,426+11*t,8)*smooth(27,76,x)-1.41*bell(y,437+10*t,6);
    crease+=1.92*bell(y,413+15*t,8)*smooth(22,79,x);
    crease+=1.2*bell(a,.285,.63)*bell(y,323,53);
    p+=V{sin(a),0,cos(a)}*crease;
    return p;
}
V bibAt(double x,double y,double offset=0){
    double a=asin(spow(clamp(x/bib.w(y),-.9999,.9999),1/.85));
    return bibAngle(a,y)+Z*offset;
}
V bibEdge(double u,double y){return bibAngle((2*u-1)*bibArc(y),y);}
V green(V p,double a){
    double x=abs(p.x),y=p.y;
    double k=.41+.22*cos(a)+.139*sin(3*a+.017*y)-.21*sq(sin(2.1*a+.004*y));
    V c=mix(rgb(0x1c3c2e),rgb(0x3b5c45),k);
    c=mix(c,deep,.65*bell(y,435-.14*p.x,6.87)*smooth(0,72,x));
    c=mix(c,deep,.6*bell(x,106.-.068*(y-250),5)*bell(y,398,49));
    c+=V{7,7,5}*bell(y,411-.27*p.x,8)*smooth(0,76,x);
    c*=1.-.17*bell(y,308,4);
    return c;
}
void chest(){
    grid(canvas,56,48,[](double u,double v){
        double y=284+177*v;
        V p=bibEdge(u,y);
        return cotton(p,green(p,(2*u-1)*bibArc(y)));
    },1,piping);
    for(double q:{0.,1.}){
        wire([&](double t){return bibEdge(q,284+176*t);},seam,.72,48);
        sew([&](double t){return bibEdge(q==0?.017:.983,284+125*t);},Z,.72);
    }
    auto band=[](double u,double v){
        double y=284+22.7*v;
        V p=bibEdge(u,y);
        return p+Z*(2.32+.56*sin(pi*v));
    };
    grid(canvas,54,8,[&](double u,double v){
        V p=band(u,v);
        return cotton(p,mix(pine,deep,.07+.36*pow(abs(2*u-1),6)+.23*v));
    },1,piping);
    for(double q:{0.,1.}){
        wire([&](double t){return band(t,q);},seam,.61,52);
        sew([&](double t){return band(t,q==0?.098:.902);},Z);
        wire([&](double t){return band(q,t);},seam,.71);
    }
    for(int s:{1,-1}){
        auto point=[&](double u,double v){return band(.5+s*(.342+.151*u),v)+Z*.38;};
        wire([&](double t){return point(0,t);},seam,.55);
        for(int j:{0,1}){
            sew([&](double t){return point(.063+.91*t,j==0?.08+.84*t:.92-.84*t);},Z,.8,14);
            sew([&](double t){return point(j?.96:.07,t);},Z,.59,14);
        }
    }
    // A small embroidered leaf, without type or backing.
    auto logo=[](double u,double v,double d){
        double w=6.18*pow(sin(pi*u),.85)*(1.25-.51*u);
        double bow=.98*sin(tau*u);
        double x=46.7+20.4*u+.737*(v*w+bow);
        double y=334.9-21.4*u+.668*(v*w+bow);
        return bibAt(x,y,d+.64*(1.-v*v)*sin(pi*u));
    };
    grid(ends,28,10,[&](double u,double v){
        double t=v*2-1;
        return Pt(logo(u,t,1.13),mix(rgb(0x97bb50),rgb(0xe5e98b),.56-.24*t+.18*sin(pi*u)));
    });
    for(int s:{-1,1}){
        wire([&](double t){return logo(t,s,1.3);},rgb(0xd5df79),.336,24,.69);
        for(int k=0;k<11;k++)wire([&](double t){
            return logo(.032+.071*k+(.143+.058*sin(.42*k))*t,s*.86*t,1.55);
        },rgb(k%2?0x91a744:0xfeee92),.154,7,.94);
    }
    wire([&](double t){return logo(t,0,1.94);},rgb(0x6f903e),.48,28,.86);
    wire([&](double t){return bibAt(41.7+6.7*t,341.2-7.56*t,1.36);},rgb(0xdbdf74),.71,13,.19);
    for(int s:{1,-1})for(int j:{0,1}){
        grid(ends,22,3,[&](double t,double v){
            double x=j?18+66*t:72+11*t;
            double y=j?441.-16*t:428.-61*t;
            double w=(v-.5)*sin(pi*t);
            return Pt(bibAt((x+(j?0:6)*w)*s,y+(j?11:0)*w,1.25),rgb(j?0x223d30:0x224031));
        });
    }
}
const Profile skirt{
    {441,95,75,-65},{461,94,76,-67},{479,98,78,-72},{516,108.8,81,-78},
    {566,116,84,-85},{627,124,85,-83},{739,134,88,-80},{811,140,90,-82},{846,141.6,91,-82}
};
double opening(double y){return 2.66-.095*smooth(469,838,y);}
V panel(double a,double y,double lift=0){
    V p=skirt.point(a,y,.807);
    double x=abs(p.x);
    double wave=1.15*sin(8*a+.002*y)+1.17*sin(13*a+.001*y)+.74*sin(a*21);
    double fold=wave*smooth(520,770,y)+1.82*bell(y,476-.32*p.x,7)*smooth(13,83,x);
    p+=V{sin(a),0,cos(a)}*(fold+lift);
    p.y-=smooth(650,843,y)*(15.6*sq(sin(a))+6.55*smooth(.5,-1.,cos(a)));
    return p;
}
V panelAt(double x,double y,double lift=0){
    return panel(asin(spow(x/skirt.w(y),1/.807)),y,lift);
}
V lower(double u,double v,double lift=0){
    double y=452+391*v;
    return panel((2*u-1)*opening(y),y,lift);
}
void apronSkirt(){
    part("14 / Apron hem and pocket");
    for(bool lining:{false,true})grid(canvas,80,53,[&](double u,double v){
        V p=lower(u,v,lining?-1.45:0.);
        double a=(2*u-1)*opening(p.y),x=abs(p.x);
        double edge=cos(a);
        double light=.45+.14*edge-.265*sin(3.24*a+1.49)+.095*sin(a*9+p.y*.005)+.043*sin(a*27.+p.y*.002);
        V c=mix(rgb(0x1f3d30),rgb(0x395c45),sat(light));
        c=mix(c,deep,.65*bell(p.y,471+22*(1-x/99.),6));
        c*=1.-.23*bell(x,81.,7)*smooth(500,533,p.y)*smooth(644,625,p.y)*smooth(0,71,p.z)
             -.215*bell(p.y,640,7)*smooth(80,65,x)*smooth(0,58,p.z);
        c=mix(c,rgb(0x10261d),.4*bell(p.x,0,26)*bell(p.y,548,71)*smooth(-36,-76,p.z));
        if(lining)c*=.617;
        return cotton(p,c);
    },lining?-1:1,lining?Line{}:Line(.46,0x10231b));
    wire([](double t){return lower(t,1);},seam,.82,108,0,Y);
    wire([](double t){return lower(t,.978,.84);},rgb(0x203d30),.48,108,0,Y);
    for(double q:{0.,1.}){
        wire([&](double t){return lower(q,t);},seam,.84,52,0);
        wire([&](double t){return lower(q==0?.009:.991,t,.78);},rgb(0x243f30),.54,55);
    }
    auto pocket=[](double u,double v){
        double x=(u*2-1)*(81.+3.2*v),y=507+133*v;
        double a=abs(x),corner=max(0.,(a-65)/(16.+v*3.)),b=max(0.,(y-621)/19);
        // Map the two lower quadrants into quarter circles.
        x=sgn(x)*(min(a,65.)+max(0.,a-65.)*sqrt(1-.5*b*b));
        y=min(y,621.)+max(0.,y-621.)*sqrt(1-.5*corner*corner);
        return panelAt(x,y,4.41+1.54*sin(pi*u)*sin(pi*v));
    };
    grid(canvas,52,32,[&](double u,double v){
        V p=pocket(u,v);
        double f=.63+.114*sin(u*4.7+v*6.1)-.27*pow(2*u-1,6)-.204*bell(v,.128,.013);
        return cotton(p,mix(rgb(0x1c3c2d),rgb(0x395841),f));
    },1,piping);
    for(double q:{0.,1.}){
        wire([&](double t){return pocket(t,q);},seam,.86,54);
        wire([&](double t){return pocket(q,t);},seam,.69,33);
        sew([&](double t){return pocket(q==0?.024:.976,.033+.93*t);},Z);
        sew([&](double t){return pocket(.028+.944*t,q==0?.026:.969);},Z);
    }
    wire([&](double t){return pocket(t,.125)+Z*.35;},seam,.58,57);
    sew([&](double t){return pocket(t,.111);},Z);
    part("16 / Waistband");
    auto waist=[](double u,double v){
        double a=(u-.5)*tau;
        double y=441.5+22.6*v+(6.62+4.65*v)*pow(abs(cos(a)),3)-4.45*sin(a)*cos(a);
        return panel(a,y,3.33+1.57*sin(pi*v));
    };
    grid(canvas,80,9,[&](double u,double v){
        return cotton(waist(u,v),mix(pine,deep,.29+.148*cos(3*u*tau)+.36*pow(abs(v*2-1),5)));
    },1,piping,true);
    for(double q:{0.,1.})wire([&](double t){return waist(t,q);},seam,.66,103,0,Y);
}
void ribbon(){
    part("15 / Apron bow");
    for(int s:{1,-1}){
        auto loop=[&](double u,double t){
            double a=pi*t;
            double x=4+51*pow(sin(a),.68)+u*8.47;
            double y=471+(17+2*s)*pow(sin(a),1.52)+12.36*t-u*20.75;
            double z=-83.-(9.+3.*s)*sin(tau*t)-18*sin(pi*t)+3*sin(pi*u);
            return V{s*x,y,z};
        };
        grid(ends,10,35,[&](double u,double t){
            return Pt(loop(u-.5,t),mix(deep,light,.41+.182*cos(pi*t)+.16*sin(tau*u)));
        });
        for(double u:{-.5,.5})wire([&](double t){return loop(u,t);},seam,.61,32,0,Y);
        auto tail=[&](double u,double t){
            double x=8+u*21.01+(s>0?19.:23.)*t+3.32*sin(t*pi);
            double y=474+(s>0?104.:109.)*t-u*6.*t;
            double z=-83.-6.*t-3.13*sin(pi*t)-2.61*cos(pi*u)+u*6;
            return V{x*s,y,z};
        };
        grid(ends,7,20,[&](double u,double t){
            return Pt(tail(u-.5,t),mix(deep,light,.25+.38*sin(t*pi)+.1*cos(5*u)));
        });
        for(double u:{-.5,.5})wire([&](double t){return tail(u,t);},seam,.7,24);
        wire([&](double u){return tail(u-.5,1.);},seam,.74,12);
    }
    ell(cloth,{0,483.65,-86},{8.65,1.18,19.98},deep,22,6);
    ell(cloth,{0,464.05,-86},{8.47,1.22,19.87},pine,22,6);
    grid(canvas,24,10,[&](double u,double v){
        double a=tau*u;
        V p{(9.75-1.86*sin(v*pi))*spow(sin(a),.62),464.+19.82*v,-86+20.36*spow(cos(a),.54)};
        return cotton(p,mix(deep,light,.31+.18*cos(3*a)+.14*sin(pi*v)));
    },1,piping,true);
}
void make(){
    weave();
    part("13 / Bib with leaf embroidery and crossed straps");
    braces();chest();apronSkirt();ribbon();
}
} // namespace atelier::apron
