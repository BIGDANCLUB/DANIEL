// Triangle checks on packed skinned meshes. Build one bounding volume
// hierarchy per primitive and refit it for each frame. Exclude tangency
// at sewn seams by requiring both triangles to cross the opposite plane.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdlib>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <utility>
#include <vector>
using namespace std;
ifstream dataIn;
using Index=uint32_t;
template<typename T>void input(T* p,size_t n){
    if(!dataIn.read(reinterpret_cast<char*>(p),n*sizeof(T)))throw runtime_error("scan input");
}
Index integer(){Index i;input(&i,1);return i;}
template<typename T>vector<T> arrayOf(int n){vector<T> a(n);input(a.data(),n);return a;}
struct Point{
    float x,y,z;
    Point operator+(Point v)const{return {x+v.x,y+v.y,z+v.z};}
    Point operator-(Point v)const{return {x-v.x,y-v.y,z-v.z};}
    Point operator*(float s)const{return {x*s,y*s,z*s};}
    float at(int j)const{return !j?x:j==1?y:z;}
    Point drawing()const{
        constexpr float S=1.68f/1006;
        return {x/S,1014.7375f-y/S,z/S};
    }
};
inline float dot(Point a,Point b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline Point cross(Point a,Point b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline Point low(Point a,Point b){return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
inline Point high(Point a,Point b){return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
struct Matrix{
    float a[12];
    Point operator*(Point p)const{return {
        p.x*a[0]+p.y*a[1]+p.z*a[2]+a[3],
        p.x*a[4]+p.y*a[5]+p.z*a[6]+a[7],
        p.x*a[8]+p.y*a[9]+p.z*a[10]+a[11]
    };}
};
struct Box{
    Point lo{1e8f,1e8f,1e8f},hi{-1e8f,-1e8f,-1e8f};
    void expand(Point p){lo=low(lo,p);hi=high(hi,p);}
    void expand(Box b){lo=low(lo,b.lo);hi=high(hi,b.hi);}
    bool touches(const Box& b)const{
        return lo.x<=b.hi.x&&hi.x>=b.lo.x&&lo.y<=b.hi.y&&hi.y>=b.lo.y&&lo.z<=b.hi.z&&hi.z>=b.lo.z;
    }
};
struct Tri{
    Index v[3];
    Point center(const vector<Point>&p)const{return (p[v[0]]+p[v[1]]+p[v[2]])*(1.f/3);}
    void include(Box&b,const vector<Point>&p)const{for(Index i:v)b.expand(p[i]);}
};
struct Node{
    int begin=0,end=0,left=-1,right=-1;
    Box box{};
    int size()const{return end-begin;}
    bool leaf()const{return left<0;}
};
struct Shape{
    Index type;
    vector<Point> delta;
};
struct Skin{
    int part,primitive;
    vector<Point> neutral,points;
    vector<array<uint16_t,4>> joints;
    vector<array<float,4>> weights;
    vector<Shape> shapes;
    vector<Tri> faces;
    vector<Node> bvh;
    vector<Box> areas;
    Skin(){
        part=integer();primitive=integer();
        int n=integer(),nf=integer(),ns=integer();
        neutral=arrayOf<Point>(n);points.resize(n);
        joints=arrayOf<array<uint16_t,4>>(n);
        weights=arrayOf<array<float,4>>(n);
        faces=arrayOf<Tri>(nf);
        for(int i=0;i<ns;i++)shapes.push_back({integer(),arrayOf<Point>(n)});
        areas.resize(nf);bvh.reserve(nf);
        build(0,nf);
    }
    int build(int l,int r){
        int i=int(bvh.size());
        bvh.push_back({l,r});
        if(r-l<=5)return i;
        Box box;
        for(int j=l;j<r;j++)box.expand(faces[j].center(neutral));
        Point d=box.hi-box.lo;int a=d.x>d.y?0:1;
        if(d.z>d.at(a))a=2;
        int mid=(l+r)/2;
        nth_element(faces.begin()+l,faces.begin()+mid,faces.begin()+r,[&](auto&t,auto&u){
            return t.center(neutral).at(a)<u.center(neutral).at(a);});
        int left=build(l,mid),right=build(mid,r);
        bvh[i].left=left;bvh[i].right=right;
        return i;
    }
    void deform(const vector<Matrix>&palette,const float* morph){
        for(unsigned i=0;i<points.size();i++){
            Point v=neutral[i],p{};
            for(auto&s:shapes)if(morph[s.type]!=0)v=v+s.delta[i]*morph[s.type];
            for(int k=0;k<4;k++)if(weights[i][k]>0)p=p+palette[joints[i][k]]*v*weights[i][k];
            points[i]=part==99?v:p;
        }
        for(int i=int(bvh.size())-1;i>=0;i--){
            auto&n=bvh[i];
            if(!n.leaf()){n.box=bvh[n.left].box;n.box.expand(bvh[n.right].box);continue;}
            n.box={};
            for(int f=n.begin;f<n.end;f++){
                Box b;faces[f].include(b,points);n.box.expand(b);areas[f]=b;
            }
        }
    }
};
// Intersect each triangle with the plane of the opposite face. Project
// both resulting line segments onto the common direction and compare.
constexpr float epsilon=.0005f;
struct Face{
    Point p[3];
    Face(const Tri&t,const Skin&m):p{m.points[t.v[0]],m.points[t.v[1]],m.points[t.v[2]]}{}
    Point normal()const{return cross(p[1]-p[0],p[2]-p[0]);}
    bool segment(Point origin,Point n,Point &a,Point &b)const{
        float v[3]={dot(p[0]-origin,n),dot(p[1]-origin,n),dot(p[2]-origin,n)};
        float lim=epsilon*sqrtf(dot(n,n));
        if(min(v[0],min(v[1],v[2]))>=-lim||max(v[0],max(v[1],v[2]))<=lim)return false;
        int i=(v[0]<0)==(v[1]<0)?2:((v[1]<0)==(v[2]<0)?0:1);
        int j=(i+1)%3,k=(i+2)%3;
        a=p[i]+(p[j]-p[i])*(v[i]/(v[i]-v[j]));
        b=p[i]+(p[k]-p[i])*(v[i]/(v[i]-v[k]));
        return true;
    }
};
bool intersects(const Face&a,const Face&b,Point&location){
    Point a0,a1,b0,b1;
    Point nb=b.normal();
    if(!a.segment(b.p[0],nb,a0,a1))return false;
    Point na=a.normal();
    if(!b.segment(a.p[0],na,b0,b1))return false;
    Point d=a1-a0;
    float len2=dot(d,d);
    if(len2<epsilon*epsilon)return false;
    float x=dot(d,b0-a0),y=dot(d,b1-a0);
    float lo=max(0.f,min(x,y)),hi=min(len2,max(x,y));
    if(hi-lo<=epsilon*sqrtf(len2))return false;
    location=a0+d*((lo+hi)*.5f/len2);
    return true;
}
struct Hits{
    const Skin&a;const Skin&b;
    int count=0;
    bool trace=false;
    Box location{},bindA{},bindB{};
    void test(int i=0,int j=0){
        auto &s=a.bvh[i],&t=b.bvh[j];
        if(&a==&b&&s.begin>=t.end)return;
        if(!s.box.touches(t.box))return;
        if(!s.leaf()&&(s.size()>=t.size()||t.leaf())){
            test(s.left,j);test(s.right,j);return;
        }
        if(!t.leaf()){test(i,t.left);test(i,t.right);return;}
        for(int k=s.begin;k<s.end;k++){
            auto&tri=a.faces[k];
            if(!a.areas[k].touches(t.box))continue;
            for(int h=t.begin;h<t.end;h++){
                if(&a==&b&&h<=k)continue;
                if(!a.areas[k].touches(b.areas[h]))continue;
                auto&other=b.faces[h];
                Point where{};
                if(!intersects(Face(tri,a),Face(other,b),where))continue;
                if(trace){
                    cerr<<where.x<<" "<<where.y<<" "<<where.z;
                    for(auto pt:{tri.center(a.neutral).drawing(),other.center(b.neutral).drawing()})
                        cerr<<" "<<pt.x<<" "<<pt.y<<" "<<pt.z;
                    cerr<<"\n";
                }
                location.expand(where);
                for(auto n:tri.v)bindA.expand(a.neutral[n].drawing());
                for(auto n:other.v)bindB.expand(b.neutral[n].drawing());
                count++;
            }
        }
    }
    void emit(int frame,int k,int l){
        if(!count)return;
        cout<<frame<<" "<<k<<" "<<l<<" "<<count;
        for(auto b:{location,bindA,bindB})for(auto v:{b.lo,b.hi})cout<<" "<<v.x<<" "<<v.y<<" "<<v.z;
        cout<<"\n";
    }
};
bool compare(int a,int b){
    if(a>b)swap(a,b);
    if(b==99)return a!=99;
    if(a==2)return b==11;
    if(a==3)return b>=4&&b<=7;
    if(a>=4&&a<=7)return b==8||(b>=11&&b<=16);
    if(a==8)return b>=11&&b<=19;
    if(a==16)return b>=17&&b<=19;
    if(a==17)return b>=18;
    return a==18&&b==19;
}
int main(int argc,char**argv){
    if(argc!=2)return 1;
    dataIn.open(argv[1],ios::binary);
    unsigned count=integer(),joints=integer(),poses=integer();
    vector<Skin> parts(count);
    const int self=getenv("SELF")?atoi(getenv("SELF")):0;
    cout<<fixed<<setprecision(3);
    for(unsigned i=0;i<poses;i++){
        float morph[6];input(morph,6);
        auto matrices=arrayOf<Matrix>(joints);
        for(auto&m:parts)m.deform(matrices,morph+(m.part==8?3:0));
        if(self){
            for(unsigned a=0;a<count;a++)if(parts[a].part==self){
                Hits hits{parts[a],parts[a]};
                hits.trace=getenv("TRACE_HITS")!=nullptr;
                hits.test();hits.emit(i,a,a);
            }
            continue;
        }
        for(unsigned a=0;a<count;a++)for(unsigned b=a+1;b<count;b++)if(compare(parts[a].part,parts[b].part)){
            Hits hits{parts[a],parts[b]};hits.test();hits.emit(i,a,b);
        }
    }
}
