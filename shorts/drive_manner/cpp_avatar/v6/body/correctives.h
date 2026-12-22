#pragma once
#include "handset.h"
#include "elbow.h"
namespace atelier::body {
struct Contact {
    int sign;
    V v;
    int digit=-1;
    double fingerWeight=0;
    Contact(V p,const Binding &b):sign(p.x<0?-1:1),v(mirror(p-pivot(side(sign).hand),sign)){
        auto &chain=side(sign).fingers;
        for(int i=0;i<5;i++){
            int total=0;
            for(int k=0;k<4;k++)for(int j:chain[i])if(b.joint[k]==j)total+=b.weight[k];
            if(total>fingerWeight*65535){
                digit=i;fingerWeight=total/65535.;
            }
        }
    }
    static V section(const vector<V>&path,double t,double lateral,double depth,int sign,V guide){
        V d=unit(spline(path,t+.0003)-spline(path,t-.0003));
        V outward=unit(cross(d,guide))*sign;
        return spline(path,t)-outward*depth+unit(cross(outward,d))*sign*lateral;
    }
    V wheel(const Pose& pose,V p,const Binding&b)const{
        Wheel w{sign};
        double l=v.x;
        V base=pose.deform(p,b);
        if(l< -27.)return base;
        double f=l-46.4;
        double h=v.z*(1.+.061*smooth(12,32,l))+2.1*smooth(17,38,l);
        double r=18.4-.81*v.y-1.35*smooth(11,45,l)+.004*sq(h);
        r=max(r,10.23-.023*sq(f));
        V target=w.point(r,f,h-26.3*(1-smooth(-4.,47.,l)));
        if(digit>=0&&digit<4){
            double end=array<double,4>{92.,99.,95.4,85.6}[digit];
            double t=sat(.155+.845*(l-50.)/(end-50.));
            t*=array<double,4>{.978,1.,.973,.942}[digit];
            double y0=array<double,4>{6.1,4.6,4.17,5.6}[digit];
            y0=mix(y0,array<double,4>{5.41,2.77,.7,1.9}[digit],smooth(47.,69.,l));
            y0=mix(y0,array<double,4>{3.05,-.41,-1.86,.01}[digit],smooth(69.,end,l));
            double z0=array<double,4>{10.8,1.2,-7.88,-15.7}[digit];
            z0+=(1.4-digit)*.029*max(0.,l-50.);
            V dir=unit(w.path(digit,t+.0005)-w.path(digit,t-.0005));
            V out=unit(cross(dir,w.across()))*sign;
            double slope=array<double,4>{1.72,.56,.24,-.94}[digit]*smooth(.53,1.,t);
            V at=w.path(digit,t)-out*((v.y-y0)*.981)+w.across()*((v.z-z0)*1.002-slope);
            target=mix(target,at,smooth(39.,55.,l)*min(1.,fingerWeight*1.3));
        }else if(digit==4){
            double t=sat((.89*l+.42*v.y-13.)/44.);
            V axis=mix(V{15,6,9},V{50,26,28},t);
            // Let the thumb ride up the inside of the rim. Keep the
            // cross-section continuous as its axis approaches the tangent.
            static const vector<V> grip{{17.7,-33.6,-17.3},{10.2,-29.1,-3.8},{1.5,-21.5,7.6},
                {-7.8,-13.9,16.6},{-11.5,-9.4,26.4},{-11.8,-6.5,36.2}};
            auto path=[&](double a){
                V q=spline(grip,a);
                return w.point(q.x,q.y,q.z);
            };
            V dir=unit(path(t+.0005)-path(t-.0005));
            V toward=unit(cross(w.across()-w.forward*.68,dir))*sign;
            V up=unit(cross(dir,toward))*sign;
            V x=unit(V{38.,21,21}),y=unit(cross(Z,x)),z=cross(x,y);
            double roll=1.08*smooth(.27,.88,t);
            V side=toward*cos(roll)-up*sin(roll),n=up*cos(roll)+toward*sin(roll);
            V at=path(t)+(side*dot(v-axis,y)+n*dot(v-axis,z))*(1.144+.16*bell(t,.65,.237));
            target=mix(target,at,smooth(.01,.7,fingerWeight)*smooth(.03,.38,t));
        }
        // Keep the inner side of each phalanx in contact. Work in the
        // torus normal plane to distribute the force over the finger pad.
        V p0=target-w.center;
        V center=w.center+unit(p0-w.forward*dot(w.forward,p0))*w.radius;
        V n=target-center;
        double d=len(n);
        double pressure=smooth(43.,67.,l)*(digit==3?1.37:.79);
        if(digit==4)pressure=3.26*smooth(26.,43.,l);
        double gap=d-w.tube-.38-pressure;
        double adjusted=w.tube+.38+.5*(gap+sqrt(gap*gap+.15));
        target=center+unit(n)*adjusted;
        return mix(base,target,smooth(-27.,16.,l));
    }
    V spoon(const Pose&pose,V p,const Binding&b)const{
        V base=pose.deform(p,b);
        if(digit!=4||sign>0)return base;
        static const vector<V> path{{-87,313,198},{-79.3,303.4,205.1},{-72.8,296.1,208.4},
            {-65.72,293.45,211.38},{-57.45,295.69,216.04},{-51.78,300.76,219.93}};
        double t=sat((.89*v.x+.42*v.y-13.)/44.);
        V axis=mix(V{15,6,9},V{50,26,28},t);
        V at=section(path,t,v.z-axis.z,dot(v-axis,unit({-.45,1,0})),sign,Z);
        return mix(base,at,smooth(.02,.81,fingerWeight)*smooth(.06,.43,t));
    }
};
void corrections(GLB& writer,int id,int mat,Mesh& mesh){
    static const Handset phone;
    int i=0;
    for(auto &a:mesh.pts){
        auto b=bindingOf(id,a);
        if(id==8 && abs(a.p.x)>300){
            Contact contact(a.p,b);
            // A seated non-driving left hand cradles the phone in DM-006.
            // Cancel this offset in both other seated clips. The right
            // hand remains free for the central locking switch.
            V d=a.p.x>0?phone.delta(a.p,b,contact.digit,contact.fingerWeight):V{};
            auto fix=[&](Pose &pose,string name,V desired){
                appendMorph(id,mat,name,i,pose.corrective(a.p,desired,b)-d);
            };
            fix(writer.driver,"wheelGrip",contact.wheel(writer.driver,a.p,b));
            fix(writer.eating,"spoonHold",contact.spoon(writer.eating,a.p,b));
            appendMorph(id,mat,"seatDrape",i,d);
        }else if(id==8&&abs(abs(a.p.x)-pivot(side(1).elbow).x)<41){
            auto bend=[&](Pose&pose,string name){
                V goal=flexion(pose,a.p,b);
                appendMorph(id,mat,name,i,pose.corrective(a.p,goal,b));
            };
            bend(writer.driver,"wheelGrip");
            bend(writer.eating,"spoonHold");
        }else if(id==17){
            kneeKey(writer.driver,mat,i,a,a.p,b);
            if(a.p.y<=779.&&a.p.y>=658.){
                V original=expressions[17].front().offsets[mat][i];
                kneeKey(writer.eating,mat,i,a,a.p,b);
                V difference=expressions[17].front().offsets[mat][i]-original;
                expressions[17].front().offsets[mat][i]=original;
                appendMorph(17,mat,"spoonHold",i,difference);
            }
        }
        i++;
    }
}
}
