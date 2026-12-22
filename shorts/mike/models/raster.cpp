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

// In an orthographic orbit, each point retains its image row. Test it against
// the actual depth buffer of each Cycles camera before accepting radiance.
extern "C" void shade(int w,int h,int W,int H,float* depth,unsigned char* rgba,
                     float* keydepth,unsigned char* colors,float* transforms,int keys) {
 for (int y=0;y<h;y++) for (int x=0;x<w;x++) {
    int idx=y*w+x;
    float d=depth[idx];
    if(d>1e5f) continue;
    float a=(x+.5f-w*.5f)*H/h,z=d*H/h;
    float b=(y+.5f)*H/h-.5f;
    int row=int(b);
    if(row<0 || row>=H-1) continue;
    float sum=0, color[3]={}, backup[3]={}, confidence=-1;
    for(int j=0;j<keys;j++){
      float *tr=transforms+3*j;
      float u=a*tr[0]-z*tr[1]+W*.5f-.5f;
      float dep=a*tr[1]+z*tr[0];
      int k=int(u);
      if(k<1||k>=W-1)continue;
      float total=0,c[3]={};
      for(int i=0;i<4;i++){
        int id=((j*H+row+(i>>1))*W+k+(i&1));
        unsigned char *p=colors+4*id;
        if(p[3]==0)continue;
        float weight=(i&1?u-k:k+1-u)*(i&2?b-row:row+1-b)*float(p[3])/255;
        float dz=abs(dep-keydepth[id]);
        float trust=weight*tr[2]/(1.f+.01f*dz*dz);
        if(trust>confidence){
          confidence=trust;
          for(int t=0;t<3;t++)backup[t]=p[t];
        }
        if(dz>12)continue;
        float s=weight/(1.f+.048f*dz*dz);
        total+=s;
        for(int t=0;t<3;t++) c[t]+=s*p[t];
      }
      float wt=tr[2]*total;
      sum+=wt;
      for(int t=0;t<3;t++)color[t]+=tr[2]*c[t];
    }
    if(confidence>=0) {
      for(int t=0;t<3;t++)
          rgba[idx*4+t]=(unsigned char)min(255.f,sum>.0001f?color[t]/sum:backup[t]);
      rgba[idx*4+3]=255;
    }
 }
}
