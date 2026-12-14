#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>
#include <png.h>

// Design coordinates are centred at the sagittal plane with Y pointing down.
// Conversion to Y-up metres happens on export.
namespace atelier {
using namespace std;
constexpr double pi=3.14159265358979323846, tau=2*pi;
double zig(double f){return 1-4*abs(f-floor(f)-.5);}
double sat(double t){return clamp(t,0.,1.);}
double sq(double a){return a*a;}
double sgn(double a){return a<0?-1:1;}
double smooth(double a,double b,double t){t=sat((t-a)/(b-a));return t*t*(3-2*t);}
double bell(double t,double center,double width){return exp(-sq((t-center)/width));}
double spow(double x,double a){return sgn(x)*pow(abs(x),a);}
struct V {
    double x=0,y=0,z=0;
    V operator+(V p) const {return {x+p.x,y+p.y,z+p.z};}
    V operator-(V p) const {return {x-p.x,y-p.y,z-p.z};}
    V operator-()const{return {-x,-y,-z};}
    V operator*(double a)const{return {x*a,y*a,z*a};}
    V operator/(double a)const{return *this*(1./a);}
    V &operator+=(V a){return *this=*this+a;}
    V &operator-=(V a){return *this=*this-a;}
    V &operator*=(double a){return *this=*this*a;}
};
using Color=V;
constexpr V X{1,0,0},Y{0,1,0},Z{0,0,1},white{255,255,255};
double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-b.y*a.z,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
double len(V a){return sqrt(dot(a,a));}
V unit(V a){return len(a)<1e-12?V{}:a/len(a);}
V rgb(unsigned c){return {double(c>>16),double(c>>8&255),double(c&255)};}
V mul(V a,V b){return {a.x*b.x,a.y*b.y,a.z*b.z};}
template<class T>T mix(T a,T b,double t){return a+(b-a)*t;}
template<class T>T hermite(T a,T b,T s,T t,double u){
    return mix(a,b,u*u*(3-2*u))+(s*(1-u)-t*u)*(u*(1-u));
}
template<class T>T spline(const vector<T>& p,double t){
    int n=p.size()-1;
    double f=sat(t)*n;
    int i=min(n-1,int(f));
    return hermite(p[i],p[i+1],(p[i+1]-p[max(i-1,0)])*.5,(p[min(i+2,n)]-p[i])*.5,f-i);
}
// Slope-limited cubic interpolation keeps the silhouette inside the drawn extrema.
struct Curve {
    vector<double> x,y,m;
    Curve()=default;
    Curve(initializer_list<pair<double,double>> data){
        for(auto [t,v]:data) {x.push_back(t);y.push_back(v);}
        init();
    }
    void init(){
        m.resize(x.size());
        for(int i=0,n=x.size()-1;i<=n;i++){
            auto d=[&](int j){return (y[j+1]-y[j])/(x[j+1]-x[j]);};
            double a=d(max(0,i-1)),b=d(min(i,n-1));
            m[i]=a*b>0?2*a*b/(a+b):0;
        }
    }
    double operator()(double t)const{
        if(t<=x.front())return y.front();
        if(t>=x.back())return y.back();
        int i=upper_bound(x.begin(),x.end(),t)-x.begin()-1;
        double h=x[i+1]-x[i];
        return hermite(y[i],y[i+1],h*m[i],h*m[i+1],(t-x[i])/h);
    }
};
struct Profile { // height on sheet, half-width, front, back, optional X centre
    Curve w,f,b,c;
    Profile(initializer_list<array<double,5>> keys){
        for(auto k:keys){
            int i=1;
            for(Curve* v:{&w,&f,&b,&c}){v->x.push_back(k[0]);v->y.push_back(k[i++]);}
        }
        for(Curve* v:{&w,&f,&b,&c})v->init();
    }
    V point(double a,double y,double exponent=1)const{
        return {c(y)+w(y)*spow(sin(a),exponent),y,mix(b(y),f(y),.5+.5*spow(cos(a),exponent))};
    }
};
struct Bitmap {
    int w,h;vector<uint8_t> px;
    Bitmap(int w,int h):w(w),h(h),px(3*w*h){}
    Bitmap(string file){
        png_image im{};im.version=PNG_IMAGE_VERSION;
        if(!png_image_begin_read_from_file(&im,file.c_str()))throw runtime_error("PNG read: "+file);
        w=im.width;h=im.height;im.format=PNG_FORMAT_RGB;px.resize(PNG_IMAGE_SIZE(im));
        if(!png_image_finish_read(&im,nullptr,px.data(),0,nullptr))throw runtime_error(im.message);
        png_image_free(&im);
    }
    V at(int x,int y)const{
        auto p=px.data()+3*(clamp(x,0,w-1)+clamp(y,0,h-1)*w);return V{double(*p),double(p[1]),double(p[2])};
    }
    V sample(double x,double y)const{
        int i=floor(x),j=floor(y);
        return mix(mix(at(i,j),at(i+1,j),x-i),mix(at(i,j+1),at(i+1,j+1),x-i),y-j);
    }
    void set(int x,int y,V c){
        auto p=px.data()+3*(x+y*w);
        for(double a:{c.x,c.y,c.z})*p++=uint8_t(round(clamp(a,0.,255.)));
    }
    vector<uint8_t> png()const{
        png_image im{};im.version=PNG_IMAGE_VERSION;im.format=PNG_FORMAT_RGB;im.width=w;im.height=h;
        size_t n=0;
        png_image_write_to_memory(&im,nullptr,&n,0,px.data(),0,nullptr);
        vector<uint8_t> out(n);
        if(!png_image_write_to_memory(&im,out.data(),&n,0,px.data(),0,nullptr)) throw runtime_error(im.message);
        out.resize(n);
        return out;
    }
};
int activeDigit=-1;
struct Pt {
    V p,c;
    double u=0,v=0;
    V n{},bind;
    int digit;
    Pt(V p={},V c=white,double u=0,double v=0):p(p),c(c),u(u),v(v),bind(p),digit(activeDigit){}
};
struct Mesh {vector<Pt> pts;vector<unsigned> idx;};
struct Part {
    string name;
    map<int,Mesh> primitives;
};
struct Style {
    string name;
    int texture=-1;
    bool both=false;
    double opacity=1;
};
vector<Style> materials;
vector<pair<string,vector<uint8_t>>> imgs;
vector<Part> parts;
int paint(string n,bool two=false){materials.push_back({n,-1,two});return materials.size()-1;}
int paint(string n,const Bitmap &map,bool two=false){
    imgs.emplace_back(n,map.png());
    materials.push_back({n,int(imgs.size())-1,two});
    return materials.size()-1;
}
int ink=paint("Contour"),skin=paint("Sunlit skin"),cloth=paint("Tailoring"),metal=paint("Brass and buttons"),
    ends=paint("Two sided fabric",true),leather=paint("Calfskin"),hair=paint("Black silk"),detail=paint("Fine lines");
void part(string n){parts.push_back({n,{}});}
struct Line {double r;Color c;Line(double r=0,unsigned c=0x271f28):r(r),c(rgb(c)){}};
using Sheet=function<Pt(double,double)>;
// u goes clockwise about the vertical from +Z. +v goes down.
// A negative winding reverses a reflected part. Optional backface ink shell.
void grid(int mat,int nu,int nv,Sheet fn,int winding=1,Line line={},bool wrap=false){
    int row=nu+1;
    vector<Pt> pts(row*(nv+1));
    auto at=[&](int i,int j)->Pt&{return pts[i+row*j];};
    for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++) at(i,j)=fn(double(i)/nu,double(j)/nv);
    for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++){
        auto& a=at(i,j);a.bind=a.p;
        V u=at(i==nu?(wrap?1:nu):i+1,j).p-at(i==0?(wrap?nu-1:0):i-1,j).p;
        V v=at(i,min(j+1,nv)).p-at(i,max(j-1,0)).p;
        if(len(a.n)<1e-9)a.n=unit(cross(u,v))*winding;
        if(len(a.n)<.1)a.n=unit(a.p-at(i,j==0?1:j-1).p);
        if(len(a.n)<.1)a.n=Z;
    }
    auto append=[&](int material,bool back){
        auto &m=parts.back().primitives[material];unsigned base=m.pts.size();
        for(auto a:pts){
            if(back){a.p+=a.n*line.r;a.n=-a.n;a.c=line.c;}
            m.pts.push_back(a);
        }
        auto tri=[&](int a,int b,int c){
            if((winding>0)==back)swap(b,c);
            m.idx.insert(m.idx.end(),{base+a,base+b,base+c});
        };
        for(int j=0;j<nv;j++)for(int i=0;i<nu;i++){
            int k=i+j*row;
            tri(k,k+1,k+row);tri(k+1,k+row+1,k+row);
        }
    };
    append(mat,false);
    if(line.r>0)append(ink,true);
}
using Path=function<V(double)>;
using Radius=function<double(double)>;
using Shade=function<V(V,double)>;
void sweep(int mat,int sides,int steps,Path path,Radius radius,Shade shade,V guide=Z,double aspect=1,Line line={}){
    grid(mat,sides,steps,[&](double u,double t){
        V p=path(t),tangent=unit(path(min(t+.0002,1.))-path(max(t-.0002,0.)));
        V a=unit(cross(tangent,guide));
        if(len(a)<.01)a=unit(cross(tangent,X));
        V b=cross(a,tangent),n=a*sin(tau*u)+b*cos(tau*u);
        return Pt(p+(a*sin(tau*u)+b*(aspect*cos(tau*u)))*max(.012,radius(t)),shade(n,t));
    },1,line,true);
}
void stroke(vector<V> points,V color,double r,int steps=12,double falloff=0,V guide=Z,int mat=detail){
    sweep(mat,6,steps,[&](double t){return spline(points,t);},[&](double t){return r*(1-falloff*sq(2*t-1));},
          [&](V,double){return color;},guide);
}
void ell(int mat,V center,V size,V color,int nu=12,int nv=8,Line l={},double angle=0){
    grid(mat,nu,nv,[&](double u,double v){
        double a=tau*u,t=.002+(pi-.004)*v;
        V n{sin(t)*sin(a),-cos(t),sin(t)*cos(a)},p=mul(n,size);
        V light=unit({-.45,-.9,.72});
        V c=color*(.94+.08*dot(n,light));
        return Pt(center+V{p.x*cos(angle)+p.z*sin(angle),p.y,-p.x*sin(angle)+p.z*cos(angle)},c);
    },1,l,true);
}
void triMesh(int mat,vector<Pt> pts,vector<unsigned> ids){
    auto& m=parts.back().primitives[mat];int base=m.pts.size();
    for(size_t i=0;i<ids.size();i+=3){
        Pt &a=pts[ids[i]],&b=pts[ids[i+1]],&c=pts[ids[i+2]];V n=cross(b.p-a.p,c.p-a.p);
        a.n+=n;b.n+=n;c.n+=n;
    }
    for(auto &p:pts){p.n=len(p.n)>0?unit(p.n):Z;m.pts.push_back(p);}
    for(auto i:ids)m.idx.push_back(base+i);
}
} // namespace atelier
