#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#define NX 112
#define NY 112
#define NZ 144
#define N (NX*NY*NZ)
#define I(x,y,z) (((z)*NY+(y))*NX+(x))
static float U[3][N],U0[3][N],Y[N],Y0[N],T[N],T0[N],P[N],Dv[N],W[3][N],Wm[N]; static float S[N]; /*source*/ static float dx=.0112f;
typedef void(*fn)(int,int,void*); typedef struct{fn f;int a,b;void*p;}J; static void*run(void*q){J*j=q;j->f(j->a,j->b,j->p);return 0;}
static void par(fn f,int a,int b,void*p){pthread_t t;int m=(a+b)/2;J j={f,a,m,p};pthread_create(&t,0,run,&j);f(m,b,p);pthread_join(t,0);}
static inline float sm(const float*f,float x,float y,float z){ if(x<0)x=0;if(y<0)y=0;if(z<0)z=0;if(x>NX-1.001f)x=NX-1.001f;if(y>NY-1.001f)y=NY-1.001f;if(z>NZ-1.001f)z=NZ-1.001f; int i=x,j=y,k=z;float a=x-i,b=y-j,c=z-k; const float*g=f+I(i,j,k);
 #define L(o) ((g[o]*(1-a)+g[o+1]*a)*(1-b)+(g[o+NX]*(1-a)+g[o+NX+1]*a)*b)
 return L(0)*(1-c)+L(NX*NY)*c;}
typedef struct{float*d;const float*s;float h;int mc;}A;
static void adv(int z0,int z1,void*p){A*a=p;float h=a->h/dx; for(int z=z0;z<z1;z++)for(int y=0;y<NY;y++)for(int x=0;x<NX;x++){int i=I(x,y,z); float u=U0[0][i],v=U0[1][i],w=U0[2][i]; float mx=x-.5f*h*u,my=y-.5f*h*v,mz=z-.5f*h*w; u=sm(U0[0],mx,my,mz);v=sm(U0[1],mx,my,mz);w=sm(U0[2],mx,my,mz); float bx=x-h*u,by=y-h*v,bz=z-h*w; float q=sm(a->s,bx,by,bz);
  if(a->mc){ float r=sm(a->s,bx+h*sm(U0[0],bx,by,bz),by+h*sm(U0[1],bx,by,bz),bz+h*sm(U0[2],bx,by,bz)); float c=q+.5f*(a->s[i]-r); int ii=bx<0?0:bx>NX-2?NX-2:bx,jj=by<0?0:by>NY-2?NY-2:by,kk=bz<0?0:bz>NZ-2?NZ-2:bz; float lo=1e9,hi=-1e9; for(int e=0;e<8;e++){float g=a->s[I(ii+(e&1),jj+((e>>1)&1),kk+(e>>2))]; if(g<lo)lo=g;if(g>hi)hi=g;} q=(c<lo||c>hi)?q:c; }
  a->d[i]=q;}}
static void vort(int z0,int z1,void*p){ if(z0<1)z0=1;if(z1>NZ-1)z1=NZ-1; for(int z=z0;z<z1;z++)for(int y=1;y<NY-1;y++)for(int x=1;x<NX-1;x++){int i=I(x,y,z); float a=U[2][i+NX]-U[2][i-NX]-U[1][i+NX*NY]+U[1][i-NX*NY],b=U[0][i+NX*NY]-U[0][i-NX*NY]-U[2][i+1]+U[2][i-1],c=U[1][i+1]-U[1][i-1]-U[0][i+NX]+U[0][i-NX]; float k=.5f/dx; W[0][i]=a*k;W[1][i]=b*k;W[2][i]=c*k; Wm[i]=k*sqrtf(a*a+b*b+c*c+1e-12f);} }
typedef struct{float dt,eps,buo;}F;
static void force(int z0,int z1,void*p){F*f=p; if(z0<1)z0=1;if(z1>NZ-1)z1=NZ-1; for(int z=z0;z<z1;z++)for(int y=1;y<NY-1;y++)for(int x=1;x<NX-1;x++){int i=I(x,y,z); float a=Wm[i+1]-Wm[i-1],b=Wm[i+NX]-Wm[i-NX],c=Wm[i+NX*NY]-Wm[i-NX*NY],l=1/sqrtf(a*a+b*b+c*c+1e-3f); a*=l;b*=l;c*=l; float e=f->eps*dx*f->dt; U[0][i]+=e*(b*W[2][i]-c*W[1][i]);U[1][i]+=e*(c*W[0][i]-a*W[2][i]);U[2][i]+=e*(a*W[1][i]-b*W[0][i])+f->dt*f->buo*T[i];}}
static void dvg(int z0,int z1,void*p){float h=.5f*dx/(*(float*)p); (void)h; if(z0<1)z0=1;if(z1>NZ-1)z1=NZ-1; for(int z=z0;z<z1;z++)for(int y=1;y<NY-1;y++)for(int x=1;x<NX-1;x++){int i=I(x,y,z); Dv[i]=.5f*dx*(U[0][i+1]-U[0][i-1]+U[1][i+NX]-U[1][i-NX]+U[2][i+NX*NY]-U[2][i-NX*NY]) - dx*dx*3.2f*(Y[i]>.02f&&Y[i]<.9f);}}
static int col; static void gs(int z0,int z1,void*p){ if(z0<1)z0=1;if(z1>NZ-1)z1=NZ-1; for(int z=z0;z<z1;z++)for(int y=1;y<NY-1;y++)for(int x=1+((y+z+col)&1);x<NX-1;x+=2){int i=I(x,y,z); float q=(P[i-1]+P[i+1]+P[i-NX]+P[i+NX]+(z>1?P[i-NX*NY]:P[i])+P[i+NX*NY]-Dv[i])/6; P[i]+=1.75f*(q-P[i]);}}
static void sub(int z0,int z1,void*p){ if(z0<1)z0=1;if(z1>NZ-1)z1=NZ-1; float k=.5f/dx; for(int z=z0;z<z1;z++)for(int y=1;y<NY-1;y++)for(int x=1;x<NX-1;x++){int i=I(x,y,z); U[0][i]-=k*(P[i+1]-P[i-1]);U[1][i]-=k*(P[i+NX]-P[i-NX]);U[2][i]-=k*(P[i+NX*NY]-P[i-NX*NY]);}}
void fsrc(const float*s){memcpy(S,s,sizeof S);}
void fstep(float dt,float burn,float cool,float eps,float buo,int it,const float*wind){
 for(int i=0;i<N;i++) if(S[i]>0){float s=S[i]; if(s>Y[i])Y[i]=s; if(s>T[i])T[i]=s>1?1:s;}
 vort(1,NZ-1,0); F f={dt,eps,buo}; par(force,0,NZ,&f); for(int i=0;i<N;i++){U[0][i]+=dt*wind[0]*T[i];U[1][i]+=dt*wind[1]*T[i]; float m=sqrtf(U[0][i]*U[0][i]+U[1][i]*U[1][i]+U[2][i]*U[2][i]+1e-9f); float g=m>1.6f?(1.6f+1.4f*(1-expf(-(m-1.6f)/1.4f)))/m:1; g*=.9985f; U[0][i]*=g;U[1][i]*=g;U[2][i]*=g;}
 par(dvg,0,NZ,&dt); for(int k=0;k<it;k++)for(col=0;col<2;col++)par(gs,0,NZ,0); par(sub,0,NZ,0);
 for(int y=0;y<NY;y++)for(int x=0;x<NX;x++) for(int c=0;c<3;c++) U[c][I(x,y,0)]=0;
 memcpy(U0,U,sizeof U); memcpy(Y0,Y,sizeof Y); memcpy(T0,T,sizeof T); A a;
 for(int c=0;c<3;c++){a=(A){U[c],U0[c],dt,0};par(adv,0,NZ,&a);} a=(A){Y,Y0,dt,1};par(adv,0,NZ,&a);a=(A){T,T0,dt,1};par(adv,0,NZ,&a);
 for(int i=0;i<N;i++){Y[i]-=burn*dt;if(Y[i]<0)Y[i]=0; float t=T[i];T[i]=t-cool*dt*(.25f*t+t*t*t*t);if(T[i]<0)T[i]=0;}}
void fget(float*y,float*t){memcpy(y,Y,sizeof Y);memcpy(t,T,sizeof T);}
void dbgv(float*o){ float*L[]={U[0],U[1],U[2],P,Dv,Wm,Y,T}; for(int k=0;k<8;k++){float m=0;int bad=0;for(int i=0;i<N;i++){union{float f;unsigned u;}q;q.f=L[k][i]; if((q.u&0x7f800000)==0x7f800000)bad++; else if(fabsf(q.f)>m)m=fabsf(q.f);} o[2*k]=m;o[2*k+1]=bad;}}
