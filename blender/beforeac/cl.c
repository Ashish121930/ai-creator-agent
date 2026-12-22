#include <math.h>
#include <stdlib.h>
#include <string.h>
// PBD cloth over a heightfield. P: (m+1)*(n+1)*3
static float H(const float*h,int gw,int gh,float ox,float oy,float d,float x,float y,float*nx,float*ny){
 float u=(x-ox)/d,v=(y-oy)/d; if(u<1||v<1||u>gw-3||v>gh-3){*nx=*ny=0;return 0;} int i=u,j=v; float a=u-i,b=v-j;
 #define G(I,J) h[(J)*gw+(I)]
 float z=(G(i,j)*(1-a)+G(i+1,j)*a)*(1-b)+(G(i,j+1)*(1-a)+G(i+1,j+1)*a)*b;
 *nx=((G(i+1,j)-G(i,j))*(1-b)+(G(i+1,j+1)-G(i,j+1))*b)/d; *ny=((G(i,j+1)-G(i,j))*(1-a)+(G(i+1,j+1)-G(i+1,j))*a)/d; return z;}
void sim(float*P,int n,int m,const float*h,int gw,int gh,float ox,float oy,float d,int steps,int it,float bend){
 int N=(n+1)*(m+1),W=n+1; float*Q=malloc(N*12),*R0=malloc(N*12); memcpy(Q,P,N*12);
 // rest lengths from flat grid spacing stored by caller in first/last: use uv spacing
 float sx=hypotf(P[3]-P[0],P[4]-P[1]), sy=hypotf(P[3*W]-P[0],P[3*W+1]-P[1]);
 sx*=1.045f; int dv[8][2]={{1,0},{0,1},{1,1},{-1,1},{2,0},{0,2},{3,0},{0,3}};
 for(int s=0;s<steps;s++){ float damp=.985f;
  for(int i=0;i<N;i++) for(int k=0;k<3;k++){float v=(P[3*i+k]-Q[3*i+k])*damp; if(v>.02f)v=.02f; if(v<-.02f)v=-.02f; Q[3*i+k]=P[3*i+k]; P[3*i+k]+=v-(k==2?.00065f:0);}
  for(int t=0;t<it;t++){
   for(int c=0;c<8;c++){int a=dv[c][0],b=dv[c][1]; float L=hypotf(a*sx,b*sy),w=c<2?.5f:c<4?.22f:bend;
    for(int j=0;j+b<=m;j++) for(int i=(a<0?-a:0);i<=n&&i+(a>0?a:0)<=n;i++){ float*p=P+3*(j*W+i),*q=P+3*((j+b)*W+i+a); float x=q[0]-p[0],y=q[1]-p[1],z=q[2]-p[2],l=sqrtf(x*x+y*y+z*z)+1e-9f; if(c>=4&&l>L)continue; float g=w*(l-L)/l; p[0]+=x*g;p[1]+=y*g;p[2]+=z*g;q[0]-=x*g;q[1]-=y*g;q[2]-=z*g; } }
   for(int i=0;i<N;i++){ float*p=P+3*i,nx,ny; float z=H(h,gw,gh,ox,oy,d,p[0],p[1],&nx,&ny)+.014f; if(p[2]<z){ float D=z-p[2],nn=1+nx*nx+ny*ny; float k=D/nn; p[0]-=nx*k;p[1]-=ny*k;p[2]+=k; float fr=.55f; p[0]+=(Q[3*i]-p[0])*fr;p[1]+=(Q[3*i+1]-p[1])*fr; } }
  }}
 for(int i=0;i<N;i++){float nx,ny;float z=H(h,gw,gh,ox,oy,d,P[3*i],P[3*i+1],&nx,&ny)+.009f; if(P[3*i+2]<z)P[3*i+2]=z;}
 free(Q);free(R0);}
void rast(const float*V,const int*F,int nf,float*h,int gw,int gh,float ox,float oy,float d){
 for(int f=0;f<nf;f++){const float*a=V+3*F[3*f],*b=V+3*F[3*f+1],*c=V+3*F[3*f+2]; float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1])); float den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]); if(fabsf(den)<1e-10)continue;
  for(int j=ceilf((y0-oy)/d);j<=(y1-oy)/d;j++)for(int i=ceilf((x0-ox)/d);i<=(x1-ox)/d;i++){ if(i<0||j<0||i>=gw||j>=gh)continue; float x=ox+i*d,y=oy+j*d,u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den,v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den,w=1-u-v; if(u<-1e-4||v<-1e-4||w<-1e-4)continue; float z=u*a[2]+v*b[2]+w*c[2]; if(z>h[j*gw+i])h[j*gw+i]=z;}}}
