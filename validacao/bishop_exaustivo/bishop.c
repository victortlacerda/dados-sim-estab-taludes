/* Bishop simplificado, superficie circular, busca exaustiva com refinamento. Geometria de geo/geometria.py.
   entrada por linha: id H beta c phi gamma gsat hw(-1 seco) z(trinca, 0 sem)
   saida: id FS x1 x2 ymin */
#include <stdio.h>
#include <math.h>
#include <string.h>
#define N 50
static double H,D,xp,xc,W,ytop,c,tp,g,gs,hw,z,xf;
static double ter(double x){return x<=xp?D:x>=xc?ytop:D+(x-xp)*H/(xc-xp);}
static double wt(double x){ if(hw<0)return -1e9; double y=x<=xp?D:x>=xf?D+hw:D+hw*(x-xp)/(xf-xp); double t=ter(x); return y<t?y:t;}
static double fs(double x1,double x2,double s,double*ym){ /* s = flecha/corda */
  double y1=ter(x1),y2=ter(x2),dx=x2-x1,dy=y2-y1,L=hypot(dx,dy); if(dx<=0.02*H)return 1e9;
  double sg=s*L,r=(L*L/4+sg*sg)/(2*sg),h=r-sg,xm=(x1+x2)/2,ymid=(y1+y2)/2;
  double cx=xm-dy/L*h,cy=ymid+dx/L*h;
  if(cy<y2)return 1e9;                       /* sem trecho negativo */
  double ymin=(cx>x1&&cx<x2)?cy-r:fmin(y1,y2); if(ymin<0)return 1e9;
  double xe=x2; if(z>0){double yt=ytop-z; double q=r*r-(cy-yt)*(cy-yt); if(q<=0)return 1e9; xe=cx+sqrt(q); if(xe<=x1+0.02*H)return 1e9; if(ter(xe)<=yt)return 1e9; if(xe>x2)xe=x2;}
  double b=(xe-x1)/N,A[N],B[N],drv=0;
  double ca[N],sa[N];
  for(int i=0;i<N;i++){double x=x1+(i+.5)*b,yb=cy-sqrt(r*r-(x-cx)*(x-cx)),yt=ter(x),yw=wt(x),hh=yt-yb; if(hh<-1e-6)return 1e9; if(hh<0)hh=0;
    double hwet=yw-yb; if(hwet<0)hwet=0; double w=b*(g*(hh-hwet)+gs*hwet),u=9.81*hwet;
    sa[i]=(x-cx)/r;ca[i]=sqrt(1-sa[i]*sa[i]); drv+=w*sa[i]; A[i]=c*b+(w-u*b)*tp;}
  if(drv<=0)return 1e9; double F=1.5;
  for(int k=0;k<60;k++){double R=0; for(int i=0;i<N;i++){double m=ca[i]+sa[i]*tp/F; if(m<0.2)return 1e9; R+=A[i]/m;} double Fn=R/drv; if(!(Fn>0))return 1e9; if(fabs(Fn-F)<1e-6*F){F=Fn;break;} F=Fn;}
  *ym=ymin; return F;}
int main(){char id[64];double be,ph;
 while(scanf("%63s %lf %lf %lf %lf %lf %lf %lf %lf",id,&H,&be,&c,&ph,&g,&gs,&hw,&z)==9){
  if(c<.1)c=.1; tp=tan(ph*M_PI/180); D=1.5*H;xp=2*H;xc=xp+H/tan(be*M_PI/180);W=xc+2.5*H;ytop=D+H;xf=xc+H;
  enum{K=8}; double top[K][4]; for(int k=0;k<K;k++)top[k][0]=1e9; double ym;
  for(int i=0;i<=48;i++)for(int j=1;j<=48;j++)for(int k=0;k<24;k++){
    double x1=xp-1.6*H+(1.6*H+(xc-xp)*.9)*i/48,x2=(xc-0.3*(xc-xp))+(W-1e-6-(xc-0.3*(xc-xp)))*pow(j/48.,1.7),s=0.01*pow(50,k/23.);
    if(x2<=x1)continue; double f=fs(x1,x2,s,&ym);
    int w=0; for(int q=1;q<K;q++)if(top[q][0]>top[w][0])w=q; if(f<top[w][0]){top[w][0]=f;top[w][1]=x1;top[w][2]=x2;top[w][3]=s;}}
  double best=1e9,b1=0,b2=0,bs=0,by=0;
  for(int t=0;t<K;t++){ double f0=top[t][0],p[3]={top[t][1],top[t][2],log(top[t][3])},st[3]={.04*H,.05*H,.15}; if(f0>1e8)continue;
    for(int it=0;it<60;it++){int im=0; for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int d=-1;d<2;d++){double q[3]={p[0]+a*st[0],p[1]+b*st[1],p[2]+d*st[2]}; if(q[0]<0||q[1]>=W)continue; double f=fs(q[0],q[1],exp(q[2]),&ym); if(f<f0-1e-9){f0=f;memcpy(p,q,sizeof q);im=1;}} if(!im){for(int a=0;a<3;a++)st[a]/=2; if(st[0]<1e-4*H)break;}}
    if(f0<best){best=f0;b1=p[0];b2=p[1];bs=exp(p[2]);}}
  fs(b1,b2,bs,&by); printf("%s %.5f %.3f %.3f %.3f\n",id,best>1e8?-1:best,b1,b2,by);}
}
