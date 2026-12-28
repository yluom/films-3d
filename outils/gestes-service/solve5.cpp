// Whole-body trajectory fit. Scratch tool, not part of the film.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <fstream>
#include <sstream>
#include <iostream>
#include <map>
#include <thread>
#include <functional>
#include <algorithm>
#include <cstring>
#include <atomic>
#include <array>
#define ACCELERATE_NEW_LAPACK
#include <Accelerate/Accelerate.h>
using namespace std;
typedef double D;
struct V{D x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,D k){return{a.x*k,a.y*k,a.z*k};}
static inline D dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline D len(V a){return sqrt(dot(a,a));}
static inline V unit(V a){D l=len(a);return a*(1/max(l,1e-9));}
static const V UP{0,1,0};
static const D PI=M_PI,RD=PI/180,DG=180/PI,FLOOR_=-.76;
struct F{V x,y,z,o; V pt(V p)const{return o+x*p.x+y*p.y+z*p.z;} V vec(V p)const{return x*p.x+y*p.y+z*p.z;} V loc(V p)const{V d=p-o;return{dot(d,x),dot(d,y),dot(d,z)};} V lv(V d)const{return{dot(d,x),dot(d,y),dot(d,z)};}};
static F bone(V a,V b,V h){V y=unit(b-a),z=unit(h-y*dot(h,y));return{cross(y,z),y,z,a};}
struct Q{D w,x,y,z;};
static F qf(Q q){D n=1/sqrt(q.w*q.w+q.x*q.x+q.y*q.y+q.z*q.z+1e-18);q.w*=n;q.x*=n;q.y*=n;q.z*=n;D w=q.w,x=q.x,y=q.y,z=q.z;return{{1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)},{2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)},{2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)},{0,0,0}};}
static Q fq(const F&f){D m[3][3]={{f.x.x,f.y.x,f.z.x},{f.x.y,f.y.y,f.z.y},{f.x.z,f.y.z,f.z.z}};D t=m[0][0]+m[1][1]+m[2][2];Q q;if(t>0){D s=sqrt(t+1)*2;q={.25*s,(m[2][1]-m[1][2])/s,(m[0][2]-m[2][0])/s,(m[1][0]-m[0][1])/s};}else if(m[0][0]>m[1][1]&&m[0][0]>m[2][2]){D s=sqrt(1+m[0][0]-m[1][1]-m[2][2])*2;q={(m[2][1]-m[1][2])/s,.25*s,(m[0][1]+m[1][0])/s,(m[0][2]+m[2][0])/s};}else if(m[1][1]>m[2][2]){D s=sqrt(1+m[1][1]-m[0][0]-m[2][2])*2;q={(m[0][2]-m[2][0])/s,(m[0][1]+m[1][0])/s,.25*s,(m[1][2]+m[2][1])/s};}else{D s=sqrt(1+m[2][2]-m[0][0]-m[1][1])*2;q={(m[1][0]-m[0][1])/s,(m[0][2]+m[2][0])/s,(m[1][2]+m[2][1])/s,.25*s};}return q;}
static F rv(V r){D a=len(r);if(a<1e-9)return qf({1,r.x/2,r.y/2,r.z/2});V u=r*(sin(a/2)/a);return qf({cos(a/2),u.x,u.y,u.z});}
static F mul(const F&a,const F&b){return{a.vec(b.x),a.vec(b.y),a.vec(b.z),a.o};}
static F inv(const F&a){return{{a.x.x,a.y.x,a.z.x},{a.x.y,a.y.y,a.z.y},{a.x.z,a.y.z,a.z.z},{0,0,0}};}
static V lg(const F&f){Q q=fq(f);if(q.w<0){q.w=-q.w;q.x=-q.x;q.y=-q.y;q.z=-q.z;}D s=sqrt(q.x*q.x+q.y*q.y+q.z*q.z);D a=2*atan2(s,q.w);D k=s<1e-9?2:a/s;return{q.x*k,q.y*k,q.z*k};}
static V turned(V a,V b,V p){V k=cross(a,b);D c=max(dot(a,b),-.98);return p*c+cross(k,p)+k*(dot(k,p)/(1+c));}
// build
static const D ARM=.295,FORE=.262,TH=.435,SHN=.425,WAIST=.12,RIB=.17,TOP=.225,SHO=.178,HIP=.092,ANK=.080,BALL=.135,NECK=.085;
enum{PELVIS,SPINE,CHEST,NECKB,HEAD,CLR,ARMR,FORR,HANR,CLL,ARML,FORL,HANL,THR,SHR,FOR_,TOR,THL,SHL,FOL,TOL};
static const int N=45,NB=21;
struct Pose{F b[NB];F r;D reach[2];D ang[2][4];D knee[2];};
static const V SX{0.58710,-0.68287,-0.43474},SY{0.76408,0.64484,0.01897},SZ{0.26739,-0.34331,0.90036},SO{0.08901,0.16036,0.03609};
static F racket(const F&h){return{h.vec(SX),h.vec(SY),h.vec(SZ),h.pt(SO)};}
static F wput(const F&f,V at,D fx,D dv,D tw,D e){D t=e*(tw-PI/2);V z=f.z*cos(t)+f.x*sin(t),x=cross(f.y,z)*e;D l=max(sqrt(fx*fx+dv*dv),1e-7);V y=f.y*cos(l)+(z*fx+x*dv)*(sin(l)/l);V z1=turned(f.y,y,z);return{cross(y,z1),y,z1,at};}
static void wsee(const F&f,const F&h,D e,D&fx,D&dv,D&tw){V z=turned(h.y,f.y,h.z);tw=e*atan2(dot(z,f.x),dot(z,f.z))+PI/2;if(tw>PI)tw-=2*PI;V o=h.y-f.y*dot(h.y,f.y);D l=max(len(o),1e-7),a=atan2(l,dot(h.y,f.y))/l;fx=a*dot(o,z);dv=e*a*dot(o,cross(f.y,z));}
static void pose(const D*q,Pose&p){
 F P=qf({q[3],q[4],q[5],q[6]});P.o={q[0],q[1],q[2]};V rs{q[7],q[8],q[9]};
 F Sp=mul(P,rv(rs*.5));Sp.o=P.o+P.y*WAIST;F C=mul(P,rv(rs));C.o=Sp.o+Sp.y*RIB;V nk=C.o+C.y*TOP,rt=C.x*-1.;
 p.b[PELVIS]=P;p.b[SPINE]=Sp;p.b[CHEST]=C;V hr{q[10],q[11],q[12]};F H=mul(C,rv(hr));V nd=mul(C,rv(hr*.5)).y;V sk=nk+nd*NECK+C.z*.018;p.b[NECKB]=bone(nk,sk,C.z+H.z);H.o=sk;p.b[HEAD]=H;
 V st=nk-C.y*.045;
 for(int k=0;k<2;k++){const D*a=q+13+10*k;D e=k?-1:1;int j=k?CLL:CLR;V ac=rt*e;V sh=st+(ac*(cos(a[0])*cos(a[1]))+C.y*sin(a[0])+C.z*(cos(a[0])*sin(a[1])))*SHO;p.b[j]=bone(st+ac*.02,sh,C.z);F U=mul(C,qf({a[2],a[3],a[4],a[5]}));U.o=sh;D ce=cos(a[6]),se=sin(a[6]);F f;f.o=sh+U.y*ARM;f.y=U.y*ce+U.z*se;f.z=U.z*ce-U.y*se;f.x=U.x;p.b[j+1]=U;p.b[j+2]=f;p.b[j+3]=wput(f,f.o+f.y*FORE,a[7],a[8],a[9],e);}
 p.r=racket(p.b[HANR]);
 V pr=P.x*-1.;
 for(int k=0;k<2;k++){const D*a=q+33+6*k;D e=k?-1:1;int j=k?THL:THR;V hp=P.o+pr*(HIP*e)-P.y*.02;V d{cos(a[3]),0,sin(a[3])};V to{a[0],FLOOR_+.022+a[1],a[2]};D c=cos(a[4]),s=sin(a[4]);V an=to+d*(-BALL*c+.058*s)+UP*(.058*c+BALL*s);
  V l=an-hp;D L=len(l);p.reach[k]=L;V y=l*(1/max(L,1e-6));D m=.9995*(TH+SHN),ll=min(max(L,.05),m);V f=unit(d-y*dot(d,y)),g=cross(y,f);V kd=f*cos(a[5])+g*sin(a[5]);D cc=(TH*TH+ll*ll-SHN*SHN)/(2*ll);V kn=hp+y*cc+kd*sqrt(max(TH*TH-cc*cc,0.));
  if(L>m){an=hp+y*L;}p.b[j]=bone(hp,kn,kd);p.b[j+1]=bone(kn,an,kd);p.b[j+2]=bone(an,to,UP);p.b[j+3]=bone(to,to+d,UP);}
}
// shapes
struct Lump{int b;D y0,y1,s0,s1,f0,f1,ah,out;};
static vector<V> skin[NB];static vector<Lump> TR,HE,AR,LE;static F bindp[NB];static vector<V> bat;static D flat_;
static vector<pair<int,V>> marks;
static D sunk(const Lump&l,const F&t,V p,D r){V d=p-t.o;D y=dot(d,t.y);D mid=min(max(y,l.y0),l.y1);D e=y-mid;if(fabs(e)>.12)return 0;D x=dot(d,t.x)-l.out,z=dot(d,t.z)-l.ah;D u=(mid-l.y0)/(l.y1-l.y0);D rx=l.s0+(l.s1-l.s0)*u+r,rz=l.f0+(l.f1-l.f0)*u+r,ry=min(rx,rz);D k2=(x/rx)*(x/rx)+(z/rz)*(z/rz)+(e/ry)*(e/ry);if(k2>=1)return 0;D k=sqrt(k2),w=sqrt(x*x+e*e+z*z);return w<.001?ry:w*(1/k-1);}
static D inbox(V p,V a,V b){if(p.x<a.x||p.x>b.x||p.y<a.y||p.y>b.y||p.z<a.z||p.z>b.z)return 0;return min({p.x-a.x,b.x-p.x,p.y-a.y,b.y-p.y,p.z-a.z,b.z-p.z});}
static D rods(V a,V b,V p,V q){D best=9;V d=q-p;D dd=max(dot(d,d),1e-6);for(int k=0;k<17;k++){V x=a+(b-a)*(k/16.);D u=min(max(dot(x-p,d)/dd,0.),1.);best=min(best,len(x-(p+d*u)));}return best;}
static D rgap(const F&r,V p){V q=r.loc(p);D k=hypot(q.x/.075,q.y/.0785);D o=k>1?hypot(q.x,q.y)*(1-1/k):0;D dz=max(fabs(q.z)-.0066,0.);D pl=hypot(o,dz);D rod=len(V{q.x,q.y-min(max(q.y,-.178),-.075),q.z})-.013;return min(pl,rod)-.027;}
static V com(const Pose&p){V s{0,0,0};D all=0;auto put=[&](V a,D m){s=s+a*m;all+=m;};const F*b=p.b;put(b[0].o*.7+b[1].o*.3,.142);put((b[1].o+b[2].o)*.5,.139);put(b[2].o*.55+b[3].o*.45,.216);put(b[4].pt({0,.06,.03}),.081);put(p.r.pt({0,-.04,0}),.0024);
 for(int k=0;k<2;k++){int d=4*k;put(b[ARMR+d].pt({0,.436*ARM,0}),.028);put(b[FORR+d].pt({0,.43*FORE,0}),.016);put(b[HANR+d].pt({0,.08,0}),.006);put(b[THR+d].pt({0,.433*TH,0}),.1);put(b[SHR+d].pt({0,.433*SHN,0}),.0465);put(b[FOR_+d].pt({0,.5*BALL,0}),.0145);}return s*(1/all);}
// problem
struct Ref{F b[NB];F r;V ball;D w[8];};// weights: pelvis chest head armR handR armL handL legs
struct Hit{D t;V ball,vin,n;D vn,sp;V br;D nsig,spsig,face;};
struct Plant{int k;D a,b;D hold;};
struct GapS{D t;V ball;D d;D mode;};
static vector<Ref> R;static vector<Hit> hits;static vector<Plant> plants;static vector<GapS> gaps;static D Tend,holdTo=-1,DT;static V PALM;static bool hero;static vector<D> qend,qendv,qstart,qstartv;static D WSM=1,endScale=1;
static int NS;static D T0=0;static vector<D> frz;static int FK=4;static vector<array<int,2>> down;// planted flags per sample
static vector<array<D,2>> swing;// target height
static D KH=1./60;static int NK;
static void basis(D t,int&k0,D*w){D u=t/KH;k0=(int)floor(u);if(k0<0)k0=0;if(k0>NK-4)k0=NK-4;D f=u-k0;w[0]=(1-f)*(1-f)*(1-f)/6;w[1]=(3*f*f*f-6*f*f+4)/6;w[2]=(-3*f*f*f+3*f*f+3*f+1)/6;w[3]=f*f*f/6;}
static void at(const vector<D>&c,D t,D*q){int k;D w[4];basis(t,k,w);for(int i=0;i<N;i++){q[i]=0;for(int a=0;a<4;a++)q[i]+=w[a]*c[(k+a)*N+i];}}
static bool TAGS=false;struct RS{vector<D> r;vector<pair<int,const char*>> tg;void t(const char*n){if(TAGS)tg.push_back({(int)r.size(),n});}inline void p(D v){r.push_back(v);}inline void hi(D v,D lim,D s){r.push_back(v>lim?(v-lim)/s:0);}inline void lo(D v,D lim,D s){r.push_back(v<lim?(v-lim)/s:0);}
 inline void hub(D v,D k){D a=fabs(v);r.push_back(a<=k?v:(v>0?1:-1)*sqrt(2*k*a-k*k));}};
static D ang(V a,V b){return atan2(len(cross(a,b)),dot(a,b));}
static D ease(D u){u=min(max(u,0.),1.);return u*u*(3-2*u);}
static bool phys=true;static D CO=1;
static map<int,array<D,4>> way;
struct Act{vector<array<int,4>> prs;};// active point/lump lists chosen at the base pose
static void pairsOf(const Pose&p,V ball,int s,vector<array<int,4>>&out){// {kind, cloud bone, list, lump}
 auto near=[&](int b,const Lump&l,D r){F f=p.b[b];D L=b==HANR||b==HANL?.09:(b==FORR||b==FORL?.13:(b>=THR?.2:.15));V m=f.pt({0,L,0});V c=p.b[l.b].pt({l.out,(l.y0+l.y1)/2,l.ah});return len(m-c)<r+(l.y1-l.y0)/2;};
 auto add=[&](int kind,int b,const vector<Lump>&L,int list,int from,int to){for(int i=0;i<(int)L.size();i++)if(L[i].b>=from&&L[i].b<=to&&near(b,L[i],.36))out.push_back({kind,b,list,i});};
 for(int k=0;k<2;k++){int d=4*k;for(int b:{HANR+d,FORR+d}){add(0,b,TR,0,0,20);add(0,b,HE,1,0,20);add(0,b,LE,3,0,20);if(k==0||b==FORL||b==HANL)add(0,b,AR,2,k?ARMR:ARML,k?HANR:HANL);}add(1,ARMR+d,TR,0,0,20);}
 add(2,THR,LE,3,THL,SHL);add(0,SHR,LE,3,THL,SHL);add(0,FOR_,LE,3,THL,SHL);add(0,THL,LE,3,SHR,SHR);
}
static const vector<Lump>* LST[4]={&TR,&HE,&AR,&LE};
static map<int,D> heel_;// wanted lift of the right heel per sample
static void resid(const D*q,const Pose&p,int s,const vector<array<int,4>>&prs,RS&o){
 const Ref&g=R[s];const D*w=g.w;const F*b=p.b;D t=s*DT+T0;
 auto vv=[&](V a,V c,D sg,D W,D k){V d=(a-c)*(W/sg);o.hub(d.x,k);o.hub(d.y,k);o.hub(d.z,k);};
 o.t("ref");vv(b[0].o,g.b[0].o,.035,w[0],2);vv(b[0].y,g.b[0].y,.07,w[0],2);vv(b[0].z,g.b[0].z,.07,w[0],2);
 vv(b[2].y,g.b[2].y,.06,w[1],2);vv(b[2].z,g.b[2].z,.06,w[1],2);
 vv(b[4].z,g.b[4].z,.08,w[2],2);vv(b[4].y,g.b[4].y,.10,w[2],2);
 vv(b[FORR].o,g.b[FORR].o,.03,w[3],2);vv(b[HANR].o,g.b[HANR].o,.025,w[3],2);vv(b[HANR].y,g.b[HANR].y,.12,w[4],2);vv(b[HANR].z,g.b[HANR].z,.12,w[4],2);
 {D fo=hero&&holdTo<3?ease((t-1.58)/.06)*(1-ease((t-2.02)/.16)):0;vv(b[FORL].o,g.b[FORL].o,.03,w[5]*(1-.65*fo),2);vv(b[HANL].o,g.b[HANL].o,.025,w[5]*(1+1.8*fo),2);}vv(b[HANL].y,g.b[HANL].y,.2,w[6],2);vv(b[HANL].z,g.b[HANL].z,.2,w[6],2);
 vv(b[SHR].o,g.b[SHR].o,.08,w[7],2);vv(b[SHL].o,g.b[SHL].o,.08,w[7],2);
 o.t("foot ref/lift");for(int k=0;k<2;k++){const D*a=q+33+6*k;const F&to=g.b[TOR+4*k];bool dn=down[s][k];D W=w[7]*(dn?1:.3);o.hub((a[0]-to.o.x)/.08*W,1);o.hub((a[2]-to.o.z)/.08*W,1);V d{cos(a[3]),0,sin(a[3])};o.hub((d.x-to.y.x)/.3*max(W,1.1),1.5);o.hub((d.z-to.y.z)/.3*max(W,1.1),1.5);{auto h=heel_.find(s);if(k==0&&h!=heel_.end())o.p((a[4]-h->second)/.06);else o.p(a[4]/.5);}
  if(dn){o.p(a[1]/.0004);}else o.p((a[1]-swing[s][k])/.012);
  o.lo(a[4],0,.01);o.hi(a[4],48*RD,.03);o.p(a[5]/.5);o.hi(fabs(a[5]),26*RD,.04);
  o.t("leg reach");D L=p.reach[k];o.hi(L,.955*(TH+SHN),.006);o.hi(L,.985*(TH+SHN),.0015);o.lo(L,.36,.02);
  o.t("sole");for(auto&m:marks){D h=b[FOR_+m.first+4*k].pt({(k?-1:1)*m.second.x,m.second.y,m.second.z}).y-FLOOR_;o.lo(h,-.002,.0015);}
  o.t("ankle hip knee");const F&th=b[THR+4*k],&sh=b[SHR+4*k],&ft=b[FOR_+4*k];D e=k?-1:1;D an=ang(sh.y,ft.y)-flat_;o.hi(an,38*RD,.04);o.lo(an,-38*RD,.04);
  V hz=b[0].z,hy=b[0].y,rtt=b[0].x*-1.;D hf=atan2(dot(th.y,hz),-dot(th.y,hy));o.hi(hf,118*RD,.04);o.lo(hf,-24*RD,.04);D ho=asin(min(max(dot(th.y,rtt)*e,-1.),1.));o.hi(ho,44*RD,.03);o.lo(ho,-22*RD,.04);
  D kb=ang(th.y,sh.y);o.hi(kb,130*RD,.04);o.lo(kb,8*RD,.03);}
 o.t("snap");{const D*a=q+13;D w=0,f=0,d=0;static vector<array<D,3>> KW;static bool rd_=[]{if(const char*e=getenv("SNAP")){ifstream z(e);array<D,3> x;while(z>>x[0]>>x[1]>>x[2])KW.push_back(x);}return true;}();(void)rd_;if(KW.size()>1&&hero){D a0=KW[0][0],a1=KW.back()[0];if(t>a0&&t<a1){size_t i=0;while(i+2<KW.size()&&KW[i+1][0]<t)i++;D u=(t-KW[i][0])/(KW[i+1][0]-KW[i][0]);u=u*u*(3-2*u);f=KW[i][1]+(KW[i+1][1]-KW[i][1])*u;d=KW[i][2]+(KW[i+1][2]-KW[i][2])*u;w=ease((t-a0)/.04)*(1-ease((t-a1+.05)/.05));}}o.p(w*(a[7]-f*RD)/.06);o.p(w*(a[8]-d*RD)/.04);}
 o.t("arm joints");for(int k=0;k<2;k++){const D*a=q+13+10*k;const F&U=b[ARMR+4*k],&C=b[CHEST];D e=k?-1:1;o.p(sqrt(a[2]*a[2]+a[3]*a[3]+a[4]*a[4]+a[5]*a[5])*50-50);
  o.p(a[0]/.35);o.p(a[1]/.35);o.hi(a[0],(k&&hero&&holdTo<3&&t<1.95?4+20*ease((t-1.60)/.32):(k&&hero&&holdTo>3&&t>-1?9-5*ease((t-7.4)/.6):24))*RD,.03);o.lo(a[0],-10*RD,.03);o.hi(fabs(a[1]),26*RD,.03);o.hi(a[6],138*RD,.03);o.lo(a[6],19*RD,.03);
  bool holds=k&&hero&&t<=holdTo+.05;if(k){D on=0;for(auto&h:hits){D r=t-T0-h.t;on=max(on,ease((r+.38)/.1)*(1-ease((r-.55)/.2)));}if(on>0){D x=a[7]+14.5*RD;o.hi(sqrt(x*x+a[8]*a[8]+1e-8),9.5*RD+(1-on)*40*RD,.0045);}}D fm=k?(holds?(holdTo>3?12*RD:9*RD):(hero&&t<2.3?24*RD:26*RD)):50*RD;D fl=sqrt(a[7]*a[7]+a[8]*a[8]);o.hi(holds?fl:fabs(a[7]),fm,.015);o.hi(fabs(a[8]),(k?16:21)*RD,.015);o.hi(fabs(a[9]),(k&&hero?76:73)*RD,.02);
  V dn=C.y*-1.,ou=C.x*-e;D ra=ang(dn,U.y);o.hi(ra,160*RD,.05);o.hi(-dot(U.y,C.z),sin(52*RD),.03);if(ra>35*RD&&ra<150*RD)o.hi(atan2(dot(U.y,C.z),dot(U.y,ou)),125*RD,.05);else o.p(0);
  {V rs=turned(dn,U.y,C.z);D ro=atan2(dot(cross(rs,U.z),U.y),dot(rs,U.z));D f=ra<130*RD?1:(ra>150*RD?0:(150*RD-ra)/(20*RD));o.r.push_back(fabs(ro)>90*RD?(fabs(ro)-90*RD)/.06*f:0);}}
 o.t("trunk joints");o.p(sqrt(q[3]*q[3]+q[4]*q[4]+q[5]*q[5]+q[6]*q[6])*50-50);
 {D sp=len({q[7],q[8],q[9]});o.p(sp/1.2);o.hi(sp,58*RD,.03);o.hi(ang(b[0].y,b[2].y),52*RD,.03);D tw=ang(turned(b[0].y,b[2].y,b[0].z),b[2].z);o.hi(tw,48*RD,.03);
  o.hi(ang(b[2].y,b[3].y),44*RD,.03);o.hi(ang(turned(b[2].y,b[4].y,b[2].z),b[4].z),72*RD,.03);o.hi(ang(b[2].y,b[4].y),58*RD,.03);}
 // crossings
 o.t("crossings");for(auto&a:prs){const Lump&l=(*LST[a[2]])[a[3]];const F&f=b[a[1]],&g2=b[l.b];D from=a[0]==1?.15:a[0]==2?.2:((a[1]==FORR||a[1]==FORL)&&a[2]==0?.03:-9);D tol=a[0]==1?.004:.001;D mg=a[2]==1?.010:.004;for(size_t i=0;i<skin[a[1]].size();i+=2){V c=skin[a[1]][i];if(c.y<from){continue;}D d=sunk(l,g2,f.pt(c),mg);o.p(d>tol?(d-tol)*CO/(a[0]==1?.003:.006):0);}}
 o.t("rods");{const F&fl=b[FORL],&hl=b[HANL],&fr=b[FORR],&hr=b[HANR];V tip=hl.pt({0,.16,0});o.lo(rods(fl.o,tip,fr.o,hr.pt({0,.08,0})),.092,.006/CO);o.lo(rods(fl.o,tip,p.r.pt({0,-.07,0}),p.r.pt({0,.07,0})),.108,.006/CO);}
 o.t("racket");for(size_t i=0;i<bat.size();i++){V w3=p.r.pt(bat[i]);D m=0;for(auto&l:TR)m=max(m,sunk(l,b[l.b],w3,.012));for(auto&l:HE)m=max(m,sunk(l,b[l.b],w3,.022));for(auto&l:LE)m=max(m,sunk(l,b[l.b],w3,.012));for(auto&l:AR)if(l.b>=ARML&&l.b<=HANL)m=max(m,sunk(l,b[l.b],w3,.012));o.p(m*CO/.008);
  D ow=0;if(bat[i].y>-.08)for(auto&l:AR)if(l.b==FORR||l.b==ARMR)ow=max(ow,sunk(l,b[l.b],w3,.010));o.p(ow/.006);
  D tb=max(inbox(w3,{-1.387,-.10,-.779},{1.387,.0066*fabs(p.r.z.y)+.010,.779}),inbox(w3,{-.02,0,-.925},{.02,.16,.925}));o.p(tb/.003);}
 o.t("table");for(int k=0;k<2;k++)for(int j:{ARMR,FORR,HANR,THR,SHR}){const F&f=b[j+4*k];bool nr=fabs(f.o.x)<1.95&&fabs(f.o.z)<1.3;for(size_t i=0;i<skin[j+4*k].size();i+=3){if(!nr){o.p(0);continue;}V c=f.pt(skin[j+4*k][i]);o.p(max(inbox(c,{-1.378,-.092,-.77},{1.378,.008,.77}),inbox(c,{-.03,-.05,-.94},{.03,.16,.94}))/.003);}}
 o.t("ball body");{auto it=way.find(s);if(it!=way.end()){V c=b[HANL].pt(PALM);const auto&a=it->second;o.p((c.x-a[0])/a[3]);o.p((c.y-a[1])/a[3]);o.p((c.z-a[2])/a[3]);}}
 // ball against the body
 {D m=0;bool held=hero&&t<=holdTo+.095;for(auto&l:TR)m=max(m,sunk(l,b[l.b],g.ball,.035));for(auto&l:HE)m=max(m,sunk(l,b[l.b],g.ball,.035));for(auto&l:LE)m=max(m,sunk(l,b[l.b],g.ball,.035));for(auto&l:AR)if(!(held&&(l.b==HANL||l.b==FORL)))m=max(m,sunk(l,b[l.b],g.ball,.033));o.p(m/.004);if(!hits.empty()){bool nr=false;for(auto&h:hits)if(fabs(t-h.t)<.045)nr=true;o.p(nr?0:min(rgap(p.r,g.ball)-.004,0.)/.003);}}
 o.t("palm");if(hero&&t<=holdTo+1e-6){V c=b[HANL].pt(PALM)-g.ball;if(g.ball.y>5)c={0,0,0};o.p(c.x/.0004);o.p(c.y/.0004);o.p(c.z/.0004);o.lo(b[HANL].z.y,holdTo>3?.975:.9905,holdTo>3?.004:.0008);const D*a=q+23;o.p(sqrt(a[7]*a[7]+a[8]*a[8]+1e-8)/.5);if(t<1.25&&holdTo<3){o.lo(a[6],70*RD,.05);o.hi(a[6],88*RD,.05);}else{o.p(0);o.p(0);}
  D ep=holdTo>3?1:dot(b[FORL].o-b[ARML].o,b[CHEST].x);o.lo(ep,holdTo<3?.03+(.05-.03)*ease((t-1.35)/.2):.0,.03);}
 else if(hero&&t<holdTo+.30){o.lo(dot(b[FORL].o-b[ARML].o,b[CHEST].x),.05-max(t-holdTo-.1,0.)*.5,.02);V c=b[HANL].loc(g.ball);D w=(fabs(c.x)<.06&&c.y>-.05&&c.y<.2)?1:0;o.p(w*(c.z<.0466?(c.z-.0466)/.0015:0));o.lo(b[HANL].z.y,.985-max(t-holdTo-.05,0.)*2.4,.02);}
}
// points whose motion is watched
static const int NP=10;static const struct{int b;D at,ac,je;}WP[9]={{PELVIS,0,45,2500},{CHEST,.10,60,4000},{HEAD,.09,60,4000},{HANR,.08,450,40000},{HANL,.08,200,15000},{FORR,0,300,20000},{FORL,0,120,9000},{SHR,0,120,9000},{SHL,0,120,9000}};
static const int NFX=9*3+3+4;// + com, + toe xz of both
static void feats(const Pose&p,D*f){for(int i=0;i<9;i++){V a=p.b[WP[i].b].pt({0,WP[i].at,0});f[3*i]=a.x;f[3*i+1]=a.y;f[3*i+2]=a.z;}V c=com(p);f[27]=c.x;f[28]=c.y;f[29]=c.z;for(int k=0;k<2;k++){f[30+2*k]=p.b[TOR+4*k].o.x;f[31+2*k]=p.b[TOR+4*k].o.z;}}
static D beyond(const vector<V>&P,D x,D z){D w=-9;for(int k=0;k<90;k++){D a=2*PI*k/90,c=cos(a),s=sin(a),m=-1e3;for(auto&q:P)m=max(m,q.x*c+q.z*s);w=max(w,x*c+z*s-m);}return w;}
static vector<vector<V>> sole_;// planted sole points per sample, frozen within an iteration
static void multi(const D*const*f,const D*h,int s,RS&o){// f[0..8] samples s-4..s+4 features; h planted heights unused
 const D*m=f[4];
 o.t("m accel jerk");for(int i=0;i<9;i++){D a[3],j[3];for(int c=0;c<3;c++){int q=3*i+c;a[c]=(f[3][q]-2*m[q]+f[5][q])*14400;j[c]=(f[6][q]-2*f[5][q]+2*f[3][q]-f[2][q])*.5*1728000;}D A=sqrt(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]+1e-6)/WP[i].ac,J=sqrt(j[0]*j[0]+j[1]*j[1]+j[2]*j[2]+1e-6)/WP[i].je;o.hi(A,.72,.03);o.hi(J,.70,.04);D sm=.45*WSM;if(hero&&holdTo<3&&(i==4||i==6)){D tt=s*DT+T0;sm=tt<2.40?4:(tt<2.60?3:(tt<3.0?2:sm));}for(int c=0;c<3;c++)o.p(j[c]/WP[i].je*sm);}
 o.t("m feet still");for(int k=0;k<2;k++){D dx=(f[5][30+2*k]-f[4][30+2*k]),dz=(f[5][31+2*k]-f[4][31+2*k]);if(down[s][k]&&down[min(s+1,NS-1)][k]){D sl=.00005;o.p(dx/sl);o.p(dz/sl);}else{o.p(0);o.p(0);}}
 o.t("m com jerk");for(int c=0;c<3;c++)o.p((f[6][27+c]-2*f[5][27+c]+2*f[3][27+c]-f[2][27+c])*.5*1728000/220*.7);
 if(phys){V a;V c{m[27],m[28],m[29]};const D H=.0333333;a={(f[0][27]-2*m[27]+f[8][27])/(H*H),(f[0][28]-2*m[28]+f[8][28])/(H*H),(f[0][29]-2*m[29]+f[8][29])/(H*H)};
  D g=9.81+a.y;D up=c.y-FLOOR_,gg=max(g,5.);D px=c.x-a.x*up/gg,pz=c.z-a.z*up/gg;auto&P=sole_[s];if(!P.empty()){D bz=beyond(P,px,pz);{auto soft=[&](D v,D k){return v<=0?0:(v<k?v:sqrt(2*k*v-k*k));};D W=sqrt(CO);o.t("m pressure");o.p(W*soft((bz+.015)/.03,3));o.p(W*soft((bz-.10)/.012,3));o.t("m side force");o.p(W*soft((hypot(a.x,a.z)/gg-.75)/.04,3));}
   D sx=(f[5][27]-f[3][27])*60,sz=(f[5][29]-f[3][29])*60;D calm=(hypot(sx,sz)<.13&&hypot(a.x,a.z)<1.)?1:0;D st=beyond(P,c.x,c.z);o.t("m standing");o.p(calm*sqrt(CO)*(st>-.01?(st+.01)/.02:0));}else{o.p(0);o.p(0);o.p(0);o.p(0);}
  o.t("m push");o.hi(g/9.81,1.45,.12);o.lo(g/9.81,.62,.10);}
}
static void par(int n,function<void(int)>f){int T=thread::hardware_concurrency();vector<thread>v;atomic<int> i(0);for(int t=0;t<T;t++)v.emplace_back([&]{int k;while((k=i++)<n)f(k);});for(auto&t:v)t.join();}
struct Sys{int M,KD;vector<D>A,g;void init(){M=NK*N;KD=8*N-1;A.assign((size_t)M*(KD+1),0);g.assign(M,0);}inline void add(int i,int j,D v){if(j>i)return;A[(size_t)j*(KD+1)+(i-j)]+=v;}
 bool solve(D lam,vector<D>&x){vector<D>B=A;for(int i=0;i<M;i++)B[(size_t)i*(KD+1)]+=lam*(A[(size_t)i*(KD+1)]+1e-3);x=g;char u='L';__LAPACK_int n=M,kd=KD,nr=1,ld=KD+1,ldb=M,info;dpbsv_(&u,&n,&kd,&nr,B.data(),&ld,x.data(),&ldb,&info);return info==0;}};
// residuals of the contacts: poses at t-.003,t,t+.003 -> racket frames
static void hitres(const F*r,const Hit&h,RS&o){V q=r[1].loc(h.ball);o.p((q.z*h.face-.0336)/.00005);o.p(q.x/.004);o.p(q.y/.004);V n=r[1].z*h.face;V d=(n-h.n)*(1/h.nsig);o.p(d.x);o.p(d.y);o.p(d.z);V at{q.x,q.y,h.face*.0066};V v=(r[2].pt(at)-r[0].pt(at))*(1/.006);o.p((dot(v,n)-h.vn)/.12);V tg=v-n*dot(v,n);D L=len(tg);V b=unit(h.br-n*dot(h.br,n));V e=(unit(tg)-b)*(1/.12);o.p(e.x);o.p(e.y);o.p(e.z);o.p((len(v)-h.sp)/h.spsig);}
static void gapres(const F&r,const GapS&g,RS&o){V q=r.loc(g.ball);D face=g.mode;D k=hypot(q.x/.080,q.y/.0835);D w=k<1?1:max(0.,1-(k-1)/.35);D far=q.z*face;D need=.0337+.28*fabs(g.d)*(fabs(g.d)<.03?1:.03/fabs(g.d));if(fabs(g.d)<.0305)o.p(far<need?(far-need)*w/.0006:0);else{D gp=rgap(r,g.ball);o.p(gp<.003?(gp-.003)/.0015:0);}}
static D total(const vector<D>&c,Sys*S,map<string,D>*rep=0){
 vector<vector<D>> Q(NS,vector<D>(N));vector<Pose> P(NS);vector<vector<D>> FX(NS,vector<D>(NFX));vector<vector<D>> JF(S?NS:0);vector<D> cs(NS,0),cm(NS,0);
 vector<vector<D>> Hs(S?NS:0),gs(S?NS:0);
 static vector<vector<array<int,4>>> prs;
 if(S)prs.assign(NS,{});
 par(NS,[&](int s){at(c,s*DT,Q[s].data());pose(Q[s].data(),P[s]);feats(P[s],FX[s].data());});
 if(S||sole_.empty()){prs.assign(NS,{});sole_.assign(NS,{});par(NS,[&](int s){pairsOf(P[s],R[s].ball,s,prs[s]);for(int k=0;k<2;k++)if(down[s][k])for(auto&m:marks){V a=P[s].b[FOR_+m.first+4*k].pt({(k?-1:1)*m.second.x,m.second.y,m.second.z});if(a.y-FLOOR_<.013)sole_[s].push_back(a);}});}
 par(NS,[&](int s){RS o;resid(Q[s].data(),P[s],s,prs[s],o);for(D v:o.r)cs[s]+=v*v;if(!S)return;size_t n=o.r.size();vector<D> J(n*N);JF[s].assign(NFX*N,0);vector<D> q=Q[s];D f1[NFX];Pose p;
  for(int i=0;i<N;i++){D e=1e-6;q[i]+=e;pose(q.data(),p);RS o1;o1.r.reserve(n);resid(q.data(),p,s,prs[s],o1);feats(p,f1);q[i]-=e;if(o1.r.size()!=n){fprintf(stderr,"size %d %d\n",(int)o1.r.size(),(int)n);exit(1);}for(size_t j=0;j<n;j++)J[j*N+i]=(o1.r[j]-o.r[j])/e;for(int j=0;j<NFX;j++)JF[s][j*N+i]=(f1[j]-FX[s][j])/e;}
  Hs[s].assign(N*N,0);gs[s].assign(N,0);for(size_t j=0;j<n;j++){D*a=&J[j*N];bool z=true;for(int i=0;i<N;i++)if(a[i]!=0){z=false;break;}if(z)continue;for(int i=0;i<N;i++){if(a[i]==0)continue;gs[s][i]-=a[i]*o.r[j];for(int k=0;k<N;k++)Hs[s][i*N+k]+=a[i]*a[k];}}});
 struct ML{vector<D> r;vector<array<vector<D>,9>> J;};vector<vector<D>> Mr(NS),MJ(NS);
 par(NS,[&](int s){const D*f[9];for(int k=-4;k<=4;k++)f[k+4]=FX[min(max(s+k,0),NS-1)].data();if(s<4||s>=NS-4)return;RS o;multi(f,0,s,o);for(D v:o.r)cm[s]+=v*v;if(!S)return;size_t n=o.r.size();Mr[s]=o.r;MJ[s].assign(n*9*NFX,0);
  vector<vector<D>> g(9,vector<D>(NFX));for(int k=0;k<9;k++){g[k].assign(f[k],f[k]+NFX);}const D*h[9];for(int k=0;k<9;k++)h[k]=g[k].data();
  for(int k=0;k<9;k++)for(int j=0;j<NFX;j++){if((k<2||k>6)&&!(j>=27&&j<30&&(k==0||k==8)))continue;if(j>=30&&(k<4||k>5))continue;D e=1e-7;g[k][j]+=e;RS o1;multi(h,0,s,o1);g[k][j]-=e;for(size_t i=0;i<n;i++)MJ[s][(i*9+k)*NFX+j]=(o1.r[i]-o.r[i])/e;}});
 D tot=0;D a1=0,a2=0,a3=0,a4=0;for(int s=0;s<NS;s++){a1+=cs[s];a2+=cm[s];}
 // clusters
 auto put=[&](const vector<D>&ts,function<void(const vector<Pose>&,const D*const*,RS&)>fn,D&acc){int m=ts.size();vector<vector<D>> q(m,vector<D>(N));vector<Pose> p(m);const D*qq[8];for(int i=0;i<m;i++){at(c,ts[i],q[i].data());pose(q[i].data(),p[i]);qq[i]=q[i].data();}RS o;fn(p,qq,o);for(D v:o.r)acc+=v*v;if(!S)return;size_t n=o.r.size();vector<D> J(n*m*N);for(int i=0;i<m;i++)for(int j=0;j<N;j++){D e=1e-7;q[i][j]+=e;Pose sv=p[i];pose(q[i].data(),p[i]);RS o1;fn(p,qq,o1);p[i]=sv;q[i][j]-=e;for(size_t r=0;r<n;r++)J[(r*m+i)*N+j]=(o1.r[r]-o.r[r])/e;}
  int k0=1e9,k1=0;vector<int>k(m);vector<array<D,4>> w(m);for(int i=0;i<m;i++){basis(ts[i],k[i],w[i].data());k0=min(k0,k[i]);k1=max(k1,k[i]+4);}int W=(k1-k0)*N;vector<D> a(W);for(size_t r=0;r<n;r++){fill(a.begin(),a.end(),0);for(int i=0;i<m;i++)for(int b=0;b<4;b++)for(int j=0;j<N;j++)a[(k[i]-k0+b)*N+j]+=w[i][b]*J[(r*m+i)*N+j];for(int i=0;i<W;i++)if(a[i]!=0){S->g[k0*N+i]-=a[i]*o.r[r];for(int j=0;j<=i;j++)if(a[j]!=0)S->add(k0*N+i,k0*N+j,a[i]*a[j]);}}};
 for(auto&h:hits)put({h.t-.003,h.t,h.t+.003},[&](const vector<Pose>&p,const D*const*,RS&o){F r[3]={p[0].r,p[1].r,p[2].r};hitres(r,h,o);},a3);
 for(auto&g:gaps)put({g.t},[&](const vector<Pose>&p,const D*const*,RS&o){gapres(p[0].r,g,o);},a3);
 auto pin=[&](D t,D dt,const vector<D>&x,const vector<D>&v){put({t,t+dt},[&](const vector<Pose>&p,const D*const*q,RS&o){for(int i=0;i<N;i++){D sg=.0002;o.p((q[0][i]-x[i])/sg);o.p(((q[1][i]-q[0][i])/dt-v[i])/.02);}},a4);};
 if(!qend.empty())pin(Tend,-.008,qend,qendv);
 if(!qstart.empty())pin(0,.008,qstart,qstartv);
 // calm coefficients
 static const D sg[N]={.5,.5,.5,1,1,1,1,1.2,1.2,1.2,1.2,1.2,1.2, 1,1,3,3,3,3,4,3,2,3, 1,1,2.5,2.5,2.5,2.5,3,2,1.5,2.5, 1,1,1,2,2.5,2, 1,1,1,2,2.5,2};
 for(int k=0;k+3<NK;k++)for(int i=0;i<N;i++){D W=WSM/(sg[i]*.012);int id[4];const D co[4]={-1,3,-3,1};D d=0;for(int a=0;a<4;a++){id[a]=(k+a)*N+i;d+=co[a]*c[id[a]];}d*=W;a4+=d*d;if(S)for(int a=0;a<4;a++){S->g[id[a]]-=co[a]*W*d;for(int b=0;b<=a;b++)S->add(id[a],id[b],co[a]*co[b]*W*W);}}
 if(!frz.empty())for(int k=0;k<NK;k++)if((k<FK&&!getenv("FREE0"))||k>=NK-FK)for(int i=0;i<N;i++){D W=1e5,d=(c[k*N+i]-frz[k*N+i])*W;a4+=d*d;if(S){S->g[k*N+i]-=W*d;S->add(k*N+i,k*N+i,W*W);}}
 if(S){// map the per-sample systems to the knots
  vector<int> k0(NS);vector<array<D,4>> w(NS);for(int s=0;s<NS;s++)basis(s*DT,k0[s],w[s].data());
  for(int s=0;s<NS;s++)for(int a=0;a<4;a++){for(int i=0;i<N;i++)S->g[(k0[s]+a)*N+i]+=w[s][a]*gs[s][i];for(int b=0;b<=a;b++){D ww=w[s][a]*w[s][b];for(int i=0;i<N;i++)for(int j=0;j<N;j++)S->add((k0[s]+a)*N+i,(k0[s]+b)*N+j,ww*Hs[s][i*N+j]);}}
  // multi-sample ones: each residual as one dense row over 8 knots
  int T=thread::hardware_concurrency();vector<Sys> part;struct Row{int k0;vector<D> H,g;};vector<Row> rows(NS);
  par(NS,[&](int s){if(Mr[s].empty())return;size_t n=Mr[s].size();int a0=k0[s-4],a1_=k0[s+4]+4;int W=(a1_-a0)*N;Row&Rw=rows[s];Rw.k0=a0;Rw.H.assign(W*W,0);Rw.g.assign(W,0);vector<D> a(W);for(size_t r=0;r<n;r++){bool any=false;fill(a.begin(),a.end(),0);for(int k=0;k<9;k++){int ss=s+k-4;D row[N];bool z=true;for(int j=0;j<N;j++)row[j]=0;for(int j=0;j<NFX;j++){D v=MJ[s][(r*9+k)*NFX+j];if(v==0)continue;z=false;const D*J=&JF[ss][j*N];for(int i=0;i<N;i++)row[i]+=v*J[i];}if(z)continue;any=true;for(int b=0;b<4;b++){int o=(k0[ss]-a0+b)*N;for(int i=0;i<N;i++)a[o+i]+=w[ss][b]*row[i];}}
    if(!any)continue;D rr=Mr[s][r];for(int i=0;i<W;i++){if(a[i]==0)continue;Rw.g[i]-=a[i]*rr;D ai=a[i];D*h=&Rw.H[i*W];for(int j=0;j<=i;j++)h[j]+=ai*a[j];}}});
  for(int s=0;s<NS;s++){if(rows[s].g.empty())continue;int W=rows[s].g.size(),o=rows[s].k0*N;for(int i=0;i<W;i++){S->g[o+i]+=rows[s].g[i];for(int j=0;j<=i;j++){D v=rows[s].H[i*W+j];if(v!=0)S->add(o+i,o+j,v);}}}
 }
 if(rep){(*rep)["pose"]=a1;(*rep)["move"]=a2;(*rep)["hits"]=a3;(*rep)["calm"]=a4;}
 return a1+a2+a3+a4;}
static void fromRef(const Ref&g,D*q,const D*prev){const F*b=g.b;q[0]=b[0].o.x;q[1]=b[0].o.y;q[2]=b[0].o.z;auto sq=[&](Q a,int i){if(prev&&a.w*prev[i]+a.x*prev[i+1]+a.y*prev[i+2]+a.z*prev[i+3]<0){a={-a.w,-a.x,-a.y,-a.z};}q[i]=a.w;q[i+1]=a.x;q[i+2]=a.y;q[i+3]=a.z;};sq(fq(b[0]),3);V r=lg(mul(inv(b[0]),b[2]));q[7]=r.x;q[8]=r.y;q[9]=r.z;r=lg(mul(inv(b[2]),b[4]));q[10]=r.x;q[11]=r.y;q[12]=r.z;
 // rebuild trunk to seat the arms
 for(int k=0;k<2;k++){D*a=q+13+10*k;D e=k?-1:1;a[0]=a[1]=0;const F&u=b[ARMR+4*k],&f=b[FORR+4*k],&h=b[HANR+4*k];V uy=u.y,fy=f.y;D c=min(max(dot(uy,fy),-1.),1.);D el=acos(c);V z=fy-uy*c;if(len(z)<.05)z=u.z;z=unit(z-uy*dot(z,uy));F U{cross(uy,z),uy,z,{0,0,0}};sq(fq(mul(inv(b[2]),U)),15+10*k);a[6]=el;F ff;ff.y=uy*cos(el)+z*sin(el);ff.z=z*cos(el)-uy*sin(el);ff.x=U.x;ff.o={0,0,0};wsee(ff,h,e,a[7],a[8],a[9]);if(a[9]<-100*RD)a[9]+=2*PI;if(prev){D d=a[9]-prev[22+10*k];if(d>PI)a[9]-=2*PI;if(d<-PI)a[9]+=2*PI;}}
 for(int k=0;k<2;k++){D*a=q+33+6*k;const F&to=b[TOR+4*k],&an=b[FOR_+4*k],&th=b[THR+4*k],&sh=b[SHR+4*k];a[0]=to.o.x;a[1]=to.o.y-FLOOR_-.022;a[2]=to.o.z;a[3]=atan2(to.y.z,to.y.x);if(prev){while(a[3]-prev[36+6*k]>PI)a[3]-=2*PI;while(a[3]-prev[36+6*k]<-PI)a[3]+=2*PI;}V d{cos(a[3]),0,sin(a[3])};V l=an.o-to.o;a[4]=atan2(l.y,-dot(l,d))-atan2(.058,BALL);V y=unit(an.o-th.o);V f=unit(d-y*dot(d,y)),g2=cross(y,f);V kd=sh.o-th.o;a[5]=atan2(dot(kd,g2),dot(kd,f));if(a[5]>1.2)a[5]=1.2;if(a[5]<-1.2)a[5]=-1.2;}
}
static void rdf(istream&i,F&f){V o,y,z;i>>o.x>>o.y>>o.z>>y.x>>y.y>>y.z>>z.x>>z.y>>z.z;f={cross(y,z),y,z,o};}
int main(int ac,char**av){// solve problem shape who out [iters] [start coefs]
 if(string(av[1])=="dump"){// solve dump in.c KH out.dat name ball.log
  vector<D> c;{ifstream f(av[2]);D x;while(f>>x)c.push_back(x);}NK=c.size()/N;KH=atof(av[3]);DT=1/120.;NS=(int)((NK-3)*KH/DT+1e-6)+1;vector<V> B;if(ac>6){ifstream f(av[6]);string a,b;D w;V p;while(f>>a>>b>>w>>p.x>>p.y>>p.z)B.push_back(p);}
  ofstream f(av[4]);f.precision(8);for(int s=0;s<NS;s++){D q[N];at(c,s*DT,q);Pose p;pose(q,p);V bl=B.empty()?V{0,9,0}:B[min(s,(int)B.size()-1)];f<<"DT "<<av[5]<<" "<<s*DT<<" "<<bl.x<<" "<<bl.y<<" "<<bl.z<<"\nDR "<<p.r.o.x<<" "<<p.r.o.y<<" "<<p.r.o.z;for(V v:{p.r.x,p.r.y,p.r.z})f<<" "<<v.x<<" "<<v.y<<" "<<v.z;f<<"\n";for(int j=0;j<NB;j++){const F&b=p.b[j];f<<"DB "<<b.o.x<<" "<<b.o.y<<" "<<b.o.z<<" "<<b.y.x<<" "<<b.y.y<<" "<<b.y.z<<" "<<b.z.x<<" "<<b.z.y<<" "<<b.z.z<<"\n";}}return 0;}
 string who=av[3];{ifstream f(av[2]);string l;while(getline(f,l)){istringstream s(l);string k,w,c;s>>k>>w;if(w!=who)continue;if(k=="SK"){int j;V p;s>>j>>p.x>>p.y>>p.z;skin[j].push_back(p);}else if(k=="LU"){Lump q;s>>c>>q.b>>q.y0>>q.y1>>q.s0>>q.s1>>q.f0>>q.f1>>q.ah>>q.out;(c=="T"?TR:c=="H"?HE:c=="A"?AR:LE).push_back(q);}else{int j;s>>j;rdf(s,bindp[j]);}}}
 {const D X[3]={0.58710,-0.68287,-0.43474},Y[3]={0.76408,0.64484,0.01897},O[3]={0.08901,0.16036,0.03609};// the blade, carried by the hand
  for(int r=1;r<=2;r++)for(int i=0;i<(r==1?6:16);i++){D a=2*PI*i/(r==1?6:16),q=r==1?.04:.078;V v{O[0]+q*(cos(a)*X[0]+sin(a)*Y[0]),O[1]+q*(cos(a)*X[1]+sin(a)*Y[1]),O[2]+q*(cos(a)*X[2]+sin(a)*Y[2])};skin[HANR].push_back(v);skin[HANR].push_back(v);}}
 flat_=ang(bindp[SHR].y,bindp[FOR_].y);{V an=bindp[FOR_].o;auto M=[&](int t,D x,D z){marks.push_back({t,bindp[t?TOR:FOR_].loc({an.x+x,0,an.z+z})});};M(0,-.085,-.03);M(0,-.085,.03);M(0,BALL-.005,-.04);M(0,BALL-.005,.042);M(1,BALL+.05,-.03);M(1,BALL+.05,.025);}
 bat.push_back({0,0,0});for(int k=0;k<24;k++){D a=2*PI*k/24;bat.push_back({.0685*sin(a),.072*cos(a),0});if(k%2==0)bat.push_back({.036*sin(a),.038*cos(a),0});}for(int k=0;k<6;k++)bat.push_back({0,-.085-.017*k,0});
 {// the point of the palm where the ball lies
  D best=9;for(D y=.05;y<.10;y+=.005)for(D x=-.02;x<.021;x+=.005){for(D z=.02;z<.09;z+=.0005){D m=9;for(auto&p:skin[HANL])m=min(m,len(p-V{x,y,z}));if(m>=.0275){D c=fabs(y-.085)+fabs(x);if(c<best){best=c;PALM={x,y,z};}break;}}}}
 {ifstream f(av[1]);string l;while(getline(f,l)){istringstream s(l);string k;s>>k;if(k=="T"){s>>NS>>DT>>holdTo;int h;s>>h;hero=h;}else if(k=="R"){Ref r;for(int j=0;j<NB;j++)rdf(s,r.b[j]);s>>r.ball.x>>r.ball.y>>r.ball.z;for(int j=0;j<8;j++)s>>r.w[j];r.r=racket(r.b[HANR]);R.push_back(r);}else if(k=="Q"){D q[N];for(D&x:q)s>>x;Ref r;Pose p;pose(q,p);for(int j=0;j<NB;j++)r.b[j]=p.b[j];s>>r.ball.x>>r.ball.y>>r.ball.z;for(int j=0;j<8;j++)s>>r.w[j];r.r=p.r;R.push_back(r);}else if(k=="H"){Hit h;s>>h.t>>h.ball.x>>h.ball.y>>h.ball.z>>h.n.x>>h.n.y>>h.n.z>>h.vn>>h.sp>>h.br.x>>h.br.y>>h.br.z>>h.nsig>>h.spsig>>h.face;h.n=unit(h.n);hits.push_back(h);}else if(k=="G"){GapS g;s>>g.t>>g.ball.x>>g.ball.y>>g.ball.z>>g.d>>g.mode;gaps.push_back(g);}else if(k=="P"){Plant p;s>>p.k>>p.a>>p.b;plants.push_back(p);}else if(k=="E"||k=="B"){vector<D> x(N),v(N);for(D&a:x)s>>a;for(D&a:v)s>>a;if(k=="E"){qend=x;qendv=v;}else{qstart=x;qstartv=v;}}else if(k=="X"){int i;array<D,4> a;s>>i;for(D&v:a)s>>v;way[i]=a;}else if(k=="Y"){int i;D v;s>>i>>v;heel_[i]=v*RD;}else if(k=="KH")s>>KH;else if(k=="T0")s>>T0;else if(k=="FRZ")s>>FK,frz={0};else if(k=="WSM")s>>WSM;}}
 Tend=(NS-1)*DT;NK=(int)ceil(Tend/KH)+3;
 down.assign(NS,{0,0});swing.assign(NS,{0,0});for(int s=0;s<NS;s++)for(auto&p:plants)if(s*DT>=p.a-1e-6&&s*DT<=p.b+1e-6)down[s][p.k]=1;
 for(int k=0;k<2;k++)for(int s=0;s<NS;){if(down[s][k]){s++;continue;}int e=s;while(e<NS&&!down[e][k])e++;D n=e-s+1;D H=min(.060,.26*(n*DT));for(int i=s;i<e;i++)swing[i][k]=H*pow(sin(PI*(i-s+1)/n),.45);s=e;}
 vector<D> c(NK*N);int it=ac>5?atoi(av[5]):40;
 if(ac>6){ifstream f(av[6]);for(D&x:c)f>>x;}

 else{vector<D> prev(N);for(int k=0;k<NK;k++){int s=min(max((int)lround((k-1)*KH/DT),0),NS-1);fromRef(R[s],&c[k*N],k?&prev[0]:0);prev.assign(&c[k*N],&c[k*N]+N);}}
 {D best=9;for(D y=.088;y<.0985;y+=.002)for(D x=-.010;x<.016;x+=.005)for(D z=.02;z<.09;z+=.0005){D m=9;for(auto&p:skin[HANL])m=min(m,len(p-V{x,y,z}));if(m>=.0275){D c=fabs(y-.092)+fabs(x-.003);if(c<best){best=c;PALM={x,y,z};}break;}}}cerr<<"NS PALMIS "<<PALM.x<<" "<<PALM.y<<" "<<PALM.z<<" bone "<<(int)HANL<<"\n";
 if(!frz.empty()){if(ac>7){ifstream f(av[7]);frz.assign(NK*N,0);for(D&x:frz)f>>x;}else frz=c;}
 if(!qend.empty()&&ac<=6){for(int g:{3,15,25}){D d=0;for(int i=0;i<4;i++)d+=c[(NK-2)*N+g+i]*qend[g+i];if(d<0)for(int k=0;k<NK;k++)for(int i=0;i<4;i++)c[k*N+g+i]*=-1;}for(int g:{36,42}){D d=round((qend[g]-c[(NK-2)*N+g])/(2*PI))*2*PI;for(int k=0;k<NK;k++)c[k*N+g]+=d;}}
 fprintf(stderr,"NS %d NK %d palm %.4f %.4f %.4f hits %d gaps %d\n",NS,NK,PALM.x,PALM.y,PALM.z,(int)hits.size(),(int)gaps.size());
 for(D co:getenv("SOFT")?vector<D>{.03,.2,1}:ac>6?vector<D>{getenv("COE")?atof(getenv("COE")):1.}:vector<D>{.003,.03,.2,1}){CO=co;D lam=1e-2;for(int i=0;i<it;i++){Sys S;S.init();sole_.clear();D e=total(c,&S);bool ok=false;D dr=0;for(int tr=0;tr<9;tr++){vector<D>x;if(S.solve(lam,x)){D mx=0;for(D v:x)mx=max(mx,fabs(v));if(mx<1.5){vector<D>n=c;for(size_t j=0;j<n.size();j++)n[j]+=x[j];D en=total(n,0);if(en<e){dr=(e-en)/e;c=n;lam=max(lam*.25,1e-7);ok=true;break;}}}lam*=5;}
   if(i%5==0||!ok){map<string,D>r;sole_.clear();D t=total(c,0,&r);fprintf(stderr,"co %.2f it %d cost %.1f lam %.1e  pose %.0f move %.0f hits %.1f calm %.0f\n",co,i,t,lam,r["pose"],r["move"],r["hits"],r["calm"]);}if(!ok||dr<2e-4)break;}}
 {TAGS=true;sole_.clear();total(c,0);map<string,map<int,D>> M;map<string,D> tot;for(int s=0;s<NS;s++){D q[N];at(c,s*DT,q);Pose p;pose(q,p);vector<array<int,4>> pr;pairsOf(p,R[s].ball,s,pr);RS o;resid(q,p,s,pr,o);
  if(s>=4&&s<NS-4){vector<vector<D>> fx(9,vector<D>(NFX));const D*fp[9];for(int k=0;k<9;k++){D qq[N];at(c,(s+k-4)*DT,qq);Pose p2;pose(qq,p2);feats(p2,fx[k].data());fp[k]=fx[k].data();}multi(fp,0,s,o);}
  for(size_t i=0;i<o.tg.size();i++){int a=o.tg[i].first,b=i+1<o.tg.size()?o.tg[i+1].first:(int)o.r.size();D v=0;for(int j=a;j<b;j++)v+=o.r[j]*o.r[j];string n=o.tg[i].second;M[n][s/6]+=v/6;tot[n]+=v;}
  for(auto&a:pr){const Lump&l=(*LST[a[2]])[a[3]];D m=0;for(auto&c2:skin[a[1]]){if(a[0]==1&&c2.y<.15)continue;if(a[0]==2&&c2.y<.2)continue;if(a[0]==0&&(a[1]==FORR||a[1]==FORL)&&a[2]==0&&c2.y<.03)continue;m=max(m,sunk(l,p.b[l.b],p.b[a[1]].pt(c2),0));}if(m>.012){char bf[60];sprintf(bf,"x bone %d in %s%d",a[1],a[2]==0?"trunk":a[2]==1?"head":a[2]==2?"arm":"leg",l.b);D&w=M[bf][s/6];w=max(w,m*1000);tot[bf]=0;}}}
  if(getenv("BAL")){sole_.clear();total(c,0);for(int s=4;s<NS-4;s+=6){D qq[N];Pose p[3];for(int k=0;k<3;k++){at(c,(s+4*(k-1))*DT,qq);pose(qq,p[k]);}V A=com(p[0]),B=com(p[1]),C=com(p[2]);V a=(A+C-B*2)*900;D g=9.81+a.y,up=B.y-FLOOR_,gg=max(g,2.);D px=B.x-a.x*up/gg,pz=B.z-a.z*up/gg;fprintf(stderr,"bal %.2f com %.2f %.2f press %.2f %.2f out %.0f cm g %.2f side %.2f feet %s%s R %.2f %.2f L %.2f %.2f\n",s*DT,B.x,B.z,px,pz,sole_[s].empty()?99:100*beyond(sole_[s],px,pz),g/9.81,hypot(a.x,a.z)/gg,down[s][0]?"R":"-",down[s][1]?"L":"-",p[1].b[TOR].o.x,p[1].b[TOR].o.z,p[1].b[TOL].o.x,p[1].b[TOL].o.z);}}
  if(getenv("AT")){D t0=atof(getenv("AT"));int s=t0/DT;D q[N];at(c,s*DT,q);Pose p;pose(q,p);vector<array<int,4>> pr;pairsOf(p,R[s].ball,s,pr);RS o;resid(q,p,s,pr,o);for(size_t i=0;i<o.tg.size();i++){int a=o.tg[i].first,b=i+1<o.tg.size()?o.tg[i+1].first:(int)o.r.size();for(int j=a;j<b;j++)if(fabs(o.r[j])>.5)fprintf(stderr,"at %s #%d %.2f\n",o.tg[i].second,j-a,o.r[j]);}}
  for(auto&m:M){fprintf(stderr,"%-22s %8.0f :",m.first.c_str(),tot[m.first]);vector<pair<D,int>> v;for(auto&e:m.second)v.push_back({e.second,e.first});sort(v.rbegin(),v.rend());for(int i=0;i<(int)min<size_t>(6,v.size());i++)fprintf(stderr," %.2f(%.1f)",v[i].second*6*DT,v[i].first);fprintf(stderr,"\n");}TAGS=false;}
 {ofstream f(string(av[4])+".c");f.precision(9);for(int k=0;k<NK;k++){for(int i=0;i<N;i++)f<<c[k*N+i]<<(i==N-1?'\n':' ');}}
 {ofstream f(string(av[4])+".dat");f.precision(8);string nm=av[4];nm=nm.substr(nm.rfind('/')+1);for(int s=0;s<NS;s++){D q[N];at(c,s*DT,q);Pose p;pose(q,p);f<<"DT "<<nm<<" "<<s*DT<<" "<<R[s].ball.x<<" "<<R[s].ball.y<<" "<<R[s].ball.z<<"\nDR "<<p.r.o.x<<" "<<p.r.o.y<<" "<<p.r.o.z;for(V v:{p.r.x,p.r.y,p.r.z})f<<" "<<v.x<<" "<<v.y<<" "<<v.z;f<<"\n";for(int j=0;j<NB;j++){const F&b=p.b[j];f<<"DB "<<b.o.x<<" "<<b.o.y<<" "<<b.o.z<<" "<<b.y.x<<" "<<b.y.y<<" "<<b.y.z<<" "<<b.z.x<<" "<<b.z.y<<" "<<b.z.z<<"\n";}}}
}
