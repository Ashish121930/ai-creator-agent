#include <math.h>
// rasterise K vertex attributes into a texture; tri uv in [0,1]
void uvr(const float*UV,const float*A,int nt,int K,float*out,unsigned char*mask,int S){
 for(int t=0;t<nt;t++){const float*u=UV+6*t; float x[3],y[3]; for(int i=0;i<3;i++){x[i]=u[2*i]*S-.5f;y[i]=(1-u[2*i+1])*S-.5f;}
  float den=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2]); if(fabsf(den)<1e-9f)continue; float x0=fminf(x[0],fminf(x[1],x[2])),x1=fmaxf(x[0],fmaxf(x[1],x[2])),y0=fminf(y[0],fminf(y[1],y[2])),y1=fmaxf(y[0],fmaxf(y[1],y[2]));
  for(int j=floorf(y0)-1;j<=y1+1;j++)for(int i=floorf(x0)-1;i<=x1+1;i++){ if(i<0||j<0||i>=S||j>=S)continue; float a=((y[1]-y[2])*(i-x[2])+(x[2]-x[1])*(j-y[2]))/den,b=((y[2]-y[0])*(i-x[2])+(x[0]-x[2])*(j-y[2]))/den,c=1-a-b; float e=-.02f; int in=a>=-1e-4f&&b>=-1e-4f&&c>=-1e-4f; if(a<e||b<e||c<e)continue; if(mask[j*S+i]==2&&!in)continue; mask[j*S+i]=in?2:1; for(int k=0;k<K;k++)out[(j*S+i)*K+k]=a*A[(t*3)*K+k]+b*A[(t*3+1)*K+k]+c*A[(t*3+2)*K+k]; } } }
