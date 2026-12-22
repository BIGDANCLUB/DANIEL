// Pixel-centre barycentric rasterization shared by UV baking and turntables.
#include <algorithm>
#include <cmath>
using namespace std;
extern "C" void raster(int w,int h,int n,float *verts,int *faces,int *id,float *uv,float *depth){
 for(int i=0;i<n;i++){
  const float *a=verts+3*faces[3*i], *b=verts+3*faces[3*i+1],*c=verts+3*faces[3*i+2];
  float x=b[0]-a[0],y=b[1]-a[1],z=c[0]-a[0],t=c[1]-a[1],d=x*t-y*z;
  if(abs(d)<1e-9f)continue;
  int xmin=max(0,(int)ceil(min({a[0],b[0],c[0]}))),xmax=min(w-1,(int)floor(max({a[0],b[0],c[0]})));
  int ymin=max(0,(int)ceil(min({a[1],b[1],c[1]}))),ymax=min(h-1,(int)floor(max({a[1],b[1],c[1]})));
  for(int j=ymin;j<=ymax;j++) for(int k=xmin;k<=xmax;k++){
   float u=((k-a[0])*t-(j-a[1])*z)/d,v=(x*(j-a[1])-y*(k-a[0]))/d;
   if(u<-.00001f||v<-.00001f||u+v>1.00001f)continue;
   float l=a[2]+(b[2]-a[2])*u+(c[2]-a[2])*v;
   int q=j*w+k;
   if(l>=depth[q])continue;
   depth[q]=l;
   if(id){id[q]=i;uv[q*2]=u;uv[q*2+1]=v;}
  }
 }
}
