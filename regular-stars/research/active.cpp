// Winding/visible-edge sweep oracle. Each input row is (x,y,theta).
// The endpoint and critical curves are discretised only during evaluation.
// Numerical optimizer; independent, rigorous enclosure uses another program.
#include <vector>
#include <algorithm>
#include <cmath>
#include <array>
#include <numbers>
#include <limits>
#include <cassert>
#include <cstdio>
#include <utility>
#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C"
#endif

namespace sweep {
constexpr double pi = std::numbers::pi;
struct P {
 double x=0,y=0;
 P operator+(P a)const{return {x+a.x,y+a.y};}
 P operator-(P a)const{return {x-a.x,y-a.y};}
 P operator*(double t)const{return {x*t,y*t};}
 P operator*(P b)const{return {x*b.x-y*b.y,x*b.y+y*b.x};}
 P cw()const{return {y,-x};}
 P ccw()const{return {-y,x};}
 P conj()const{return {x,-y};}
 double norm2()const{return x*x+y*y;}
 double abs()const{return std::sqrt(norm2());}
};
double cross(P a,P b){return a.x*b.y-a.y*b.x;}
double dot(P a,P b){return a.x*b.x+a.y*b.y;}
P unit(double a){return {std::cos(a),std::sin(a)};}
int sign(double v){return (v>0)-(v<0);}
struct Pos {P c; double a;};
struct Arc {P p,q; int w;}; // directed edge with signed jump
struct Source {int j,k,type; double t0,t1,r0,r1;};
struct Clip {double s; int dw; int dc; int dk;};
struct Box {
 double X=1e30,Y=1e30,x=-1e30,y=-1e30;
 void add(P p){x=std::max(p.x,x);X=std::min(p.x,X);y=std::max(p.y,y);Y=std::min(p.y,Y);}
};
struct Node {P o,b;int from,to,left,right;};
struct Patch {
 P c,v,u0;
 double a,d;
 P u(double t)const{return unit(a+t*d);}
 bool parallel()const{return std::abs(d)<2.e-14 && std::abs(cross(v,u0))<2.e-14;}
 double det0(P z)const{return cross(v,z);}
 double det(P z,double r)const{return det0(z)-r*d;}
 double fold(P z)const{return std::clamp(det0(z)/d,0.,1.);}
 P loc(double t,P z,double r)const{return c+v*t+z*r;}
};
struct Model {
 int n,m,sym,q,mode;
 const Pos *z; // includes final knot
 Pos *grad;
 std::vector<Arc> edges;
 std::vector<Source> src;
 std::vector<Patch> patches;
 std::vector<Node> tree;
 std::vector<int> ix;
 std::vector<Clip> events;
 long long visits=0;
 int visible=0,neg=0,singular=0;
 double A=0,errx=0,erry=0,perim=0,balance=0;
 double core2=0;
 P balance_s;
 double *trace=nullptr;
 P *vertex_grad=nullptr;
 int maxtrace=0;
 void emit(P a,P b,int w,Source source) {
   if(!w || (a-b).norm2()<1e-30)return;
   if(core2>0) {
     const double aa=a.norm2(),bb=b.norm2();
     if(aa<core2 && bb<core2)return;
     const P d=b-a;
     const double t=-dot(a,d)/d.norm2();
     if((aa<core2||bb<core2||(t>0&&t<1))) {
        const double dis=core2-(a+d*t).norm2();
        if(dis>0.){
           const double h=std::sqrt(dis/d.norm2());
           auto part=[&](double x,double y){
              if(y-x<=1.e-10)return;
              Source v=source;
              v.t0=source.t0+(source.t1-source.t0)*x;
              v.t1=source.t0+(source.t1-source.t0)*y;
              v.r0=source.r0+(source.r1-source.r0)*x;
              v.r1=source.r0+(source.r1-source.r0)*y;
              edges.push_back({x==0?a:a+d*x,y==1?b:a+d*y,w});src.push_back(v);
           };
           if(aa>=core2)part(0,std::clamp(t-h,0.,1.));
           if(bb>=core2)part(std::clamp(t+h,0.,1.),1.);
           return;
        }
     }
   }
   edges.push_back({a,b,w});
   src.push_back(source);
 }
 void buildedges() {
   patches.resize(m*n);
   edges.reserve((size_t)m*n*(q+2)*2*sym);
   src.reserve((size_t)m*n*(q+2)*2);
   for(int j=0;j<m;j++)for(int k=0;k<n;k++){
     const auto &a=z[j], &b=z[j+1]; double angle=a.a+2*pi*k/n;
     patches[j*n+k]={a.c,b.c-a.c,unit(angle),angle,b.a-a.a};
   }
   for(int j=0;j<m;j++)for(int k=0;k<n;k++){
     auto &p=patches[j*n+k];
     const int shift=int(std::round((z[m].a-z[0].a-rotation)*n/(2*pi)));
     const int prevk=j==0?(k+n-shift%n)%n:k;
     const auto &last=patches[((j+m-1)%m)*n+prevk];
     auto prev=last;
     if(j==0) {
       // Seam uses the end velocity in this sector's frame; the label k
       // is immaterial, since all arms have the same centre velocity.
       prev.v=prev.v*unit(-sector_angle());
     }
     P u=p.u0;
     double br[4]={0,1,0,0}; int count=2;
     if(prev.d!=0)br[count++]=last.fold(last.u(1));
     if(p.d!=0)br[count++]=p.fold(u);
     std::sort(br,br+count);
     for(int l=1;l<count;l++){
       double l0=br[l-1],l1=br[l],r=.5*(l0+l1);
       if(l0>=l1)continue;
       int w=(((mode&32) && last.parallel())?0:sign(last.det(last.u(1.),r)))
            -(((mode&32) && p.parallel())?0:sign(p.det(u,r)));
       emit(p.c+u*l0,p.c+u*l1,w,{j,k,2,0,0,l0,l1});
     }
     if((mode&32) && p.parallel())continue;
     // Events at which a fold reaches a ray's endpoints.
     double cuts[16]={0,1};int cnt=2;
     if(p.d!=0 && p.v.norm2()>1e-32){
       const double phi=std::atan2(p.v.y,p.v.x), length=p.v.abs();
       for(int side=0;side<=1;side++){
         const double b=side*p.d/length;
         if(std::abs(b)>1) continue;
         double alpha=std::asin(b);
         for(double a:{alpha,pi-alpha}){
           double v=std::remainder(phi+a-p.a,2*pi)/p.d;
           if(v>1e-12&&v<1-1e-12)cuts[cnt++]=v;
         }
       }
       // At a cusp d/dt H=0, so insert a node there as well.
       double v=std::remainder(phi+pi/2-p.a,pi)/p.d;
       if(v>1e-12&&v<1-1e-12)cuts[cnt++]=v;
     }
     std::sort(cuts,cuts+cnt);
     for(int h=1;h<cnt;h++){
       const double l=cuts[h-1],r=cuts[h],mid=.5*(l+r);
       if(l>=r)continue;
       P um=p.u(mid);
       int w0=sign(p.det0(um)), w1=-sign(p.det(um,1));
       bool fold=p.d!=0&&w0*w1>0;
       emit(p.c+p.v*l,p.c+p.v*r,w0,{j,k,0,l,r,0,0});
       int cntseg=p.d==0?1:std::max(1,int(std::ceil((r-l)*q-1e-10)));
       if(mode&64){
         cntseg=std::max(1,int(std::ceil((r-l)*q*std::abs(p.d)/.013-1e-9)));
       }
       double t0=l; P u0=p.u(t0); double R0=fold?p.fold(u0):0;
       for(int i=1;i<=cntseg;i++){
         double t1=i==cntseg?r:l+(r-l)*i/cntseg;
         P u1=p.u(t1);
         emit(p.loc(t0,u0,1),p.loc(t1,u1,1),w1,{j,k,1,t0,t1,1,1});
         if(fold){
           double R1=p.fold(u1);
           emit(p.loc(t0,u0,R0),p.loc(t1,u1,R1),-2*sign(p.d),{j,k,3,t0,t1,R0,R1});
           R0=R1;
         }
         t0=t1;u0=u1;
       }
     }
   }
   const size_t base=edges.size();
   for(int s=1;s<sym;s++){
     P rot=unit(s*sector_angle());
     for(size_t i=0;i<base;i++){
       auto e=edges[i];
       edges.push_back({rot*e.p,rot*e.q,e.w});
     }
   }
 }
 double rotation;
 double sector_angle()const{return rotation;}

 int branch(int from,int to){
   int root=(int)tree.size();tree.emplace_back();
   Box box;
   for(int i=from;i<to;i++){auto &e=edges[ix[i]];box.add(e.p);box.add(e.q);}
   auto &nd=tree[root];
   nd.o={(box.x+box.X)*.5,(box.y+box.Y)*.5};
   nd.b={(box.x-box.X)*.5+2e-13,(box.y-box.Y)*.5+2e-13};
   if(to-from<=8){nd.from=from;nd.to=to;nd.left=-1;return root;}
   bool x=nd.b.x>=nd.b.y;
   int mid=(from+to)/2;
   std::nth_element(ix.begin()+from,ix.begin()+mid,ix.begin()+to,[&](int j,int k){
     P a=edges[j].p+edges[j].q,b=edges[k].p+edges[k].q;
     return x?a.x<b.x:a.y<b.y;
   });
   int l=branch(from,mid),r=branch(mid,to);
   tree[root].left=l;tree[root].right=r;return root;
 }
 P e0,dir,perp;
 double lensq,eps,cross0;
 int startL,startR;
 void push(double t,int left,int right) {
   if(t<=eps){startL+=left;startR+=right;}
   else if(t<1-eps)events.push_back({t,left,right,0});
 }
 void follow(int id){
   auto &nd=tree[id];
   P p=nd.o-e0;
   if(std::abs(dot(p,perp))>nd.b.x*std::abs(perp.x)+nd.b.y*std::abs(perp.y))return;
   if(std::abs(dot(p,dir)-.5*lensq)>.5*lensq+nd.b.x*std::abs(dir.x)+nd.b.y*std::abs(dir.y))return;
   if(nd.left>=0){follow(nd.left);follow(nd.right);return;}
   for(int j=nd.from;j<nd.to;j++){
     const Arc& e=edges[ix[j]];
     P a=e.p-e0,b=e.q-e0;
     double A0=dot(a,perp),A1=dot(b,perp);
     int d0=(A0>cross0)-(A0<-cross0),d1=(A1>cross0)-(A1<-cross0);
     if(d0==d1)continue;
     int dl=((d0>0)-(d1>0))*e.w,dr=((d0>=0)-(d1>=0))*e.w;
     double t=d0==0?dot(a,dir)/lensq:d1==0?dot(b,dir)/lensq:cross(a,b)/(A1-A0);
     if(t>=-eps)push(t,dl,dr);
   }
 }
 int anchor(int id,P pt,P ray,P nor)const{
   auto &nd=tree[id];
   P p=nd.o-pt;
   if(std::abs(dot(p,nor))>nd.b.x*std::abs(nor.x)+nd.b.y*std::abs(nor.y))return 0;
   if(dot(p,ray)+nd.b.x*std::abs(ray.x)+nd.b.y*std::abs(ray.y)<0.)return 0;
   if(nd.left>=0)return anchor(nd.left,pt,ray,nor)+anchor(nd.right,pt,ray,nor);
   int w=0;
   for(int j=nd.from;j<nd.to;j++){
     const Arc &e=edges[ix[j]];
     P a=e.p-pt,b=e.q-pt;
     double y0=dot(a,nor),y1=dot(b,nor);
     if((y0>0)==(y1>0))continue;
     if(y1>y0 ? cross(a,b)>4e-14*(y1-y0):cross(a,b)<4e-14*(y1-y0))
       w+=y1>y0?e.w:-e.w;
   }
   return w;
 }
 void deriv(const Source& b,double t,double r,P vec) {
   auto &p=patches[b.j*n+b.k];
   P u=p.u(t); double da=dot(vec,u.ccw())*r;
   auto &l=grad[b.j], &h=grad[b.j+1];
   if(b.type==3 && std::abs(p.d)>1e-13 && (mode&1)){
     double eta=dot(vec,u)/p.d;
     P dv=u.cw()*eta;
     l.c=l.c-dv;h.c=h.c+dv;
     l.a+=eta*r;h.a-=eta*r;
     da+=eta*dot(p.v,u);
   }
   l.c=l.c+vec*(1.-t);h.c=h.c+vec*t;
   l.a+=da*(1.-t);h.a+=da*t;
 }
 void piece(int i,double lo,double hi,int l,int r){
   if(l<0||r<0)neg++;
   if((l>0)==(r>0))return;
   auto &e=edges[i];auto &b=src[i];
   double w=double((l>0)-(r>0))*e.w/(l-r);
   double t=.5*(hi+lo),f=w*(hi-lo);
   visible++;
   P c0=e0+dir*lo,c1=e0+dir*hi;
   balance+=(c1.norm2()-c0.norm2())*w;
   P z0=c0,z1=c1;
   for(int j=1;j<sym;j++){z0=z0*c0;z1=z1*c1;}
   balance_s=balance_s+(z1-z0)*w;
   A+=.5*cross(e.p,dir)*f;
   errx+=dir.x*f;erry+=dir.y*f;
   perim+=dir.abs()*f*((l>0)?1:-1);
   if(grad){
     const P normal=dir.cw()*f;
     deriv(b,b.t0,b.r0,normal*(1-t));
     deriv(b,b.t1,b.r1,normal*t);
   }
   if(vertex_grad){
     const P normal=dir.cw()*f;
     double tt=b.t0+(b.t1-b.t0)*t;
     vertex_grad[b.j]=vertex_grad[b.j]+normal*(1-tt);
     vertex_grad[b.k]=vertex_grad[b.k]+normal*tt;
   }
   if(trace && visible<=maxtrace){
     double *out=trace+(visible-1)*12;
     P a=e0+dir*lo,c=e0+dir*hi;
     out[0]=a.x;out[1]=a.y;out[2]=c.x;out[3]=c.y;
     out[4]=w;out[5]=b.j;out[6]=b.k;out[7]=b.type;
     out[8]=(1-lo)*b.t0+lo*b.t1;
     out[9]=(1-hi)*b.t0+hi*b.t1;
     out[10]=(1-lo)*b.r0+lo*b.r1;
     out[11]=(1-hi)*b.r0+hi*b.r1;
   }
 }
 void solve(){
   double limit=0;
   if((mode&128)&&core2>0) limit=core2;
   if(mode&2){
     double maxc=0;for(int i=0;i<m+1;i++)maxc=std::max(maxc,z[i].c.abs());
     limit=std::max(0.,1.-maxc-0.00001); limit*=limit;
   }
   if((mode&16)&&limit>0)core2=std::max(0.,limit-.001);
   if(!(mode&128))buildedges();
   int sz=(int)edges.size();
   if(sz==0)return;
   ix.resize(sz);
   for(int i=0;i<sz;i++)ix[i]=i;
   tree.reserve(sz);
   branch(0,sz);
   for(int i=0;i<(int)src.size();i++){
     const auto &e=edges[i];
     if(std::max(e.p.norm2(),e.q.norm2())<limit)continue;
     e0=e.p;dir=e.q-e.p;perp=dir.ccw();lensq=dir.norm2();
     const double length=std::sqrt(lensq);
     cross0=length*4.e-14;
     eps=std::min(1.e-5,1e-14/length);
     events.clear();startL=0;startR=0;
     follow(0);
     std::sort(events.begin(),events.end(),[](const Clip&a,const Clip&b){return a.s<b.s;});
     double last=0;
     double anchor_t=.5,most=0;
     int l=0,r=0,ll=0,rr=0;
     for(const auto &ev:events){
       if(ev.s-last>most){most=ev.s-last;anchor_t=.5*(ev.s+last);ll=l;rr=r;}
       l+=ev.dw;r+=ev.dc;
       last=ev.s;
     }
     if(1.-last>most){anchor_t=.5*(1.+last);ll=l;rr=r;}
     P pt=e0+dir*anchor_t,ray=(perp+dir*.43716823)*(1./length);
     const bool exactjump=(mode&8)||l!=r||ll!=rr;
     if((mode&16)&&exactjump) {
        const double x=dot(pt,dir),y=dot(pt,perp);
        double v=std::min(1.e5,(std::abs(y)+length*.3)/(std::abs(x)+length*1.e-6));
        P disp=dir*((x<0?-1.:1.)*v);
        const double scale=1./(length*std::sqrt(1.+v*v));
        P left=(perp+disp)*scale,right=(disp-perp)*scale;
        l=anchor(0,pt,left,left.ccw())-ll;
        r=anchor(0,pt,right,right.ccw())-rr;
     } else if(mode&16){
        const double sign_out=dot(pt,perp)>=0?1.:-1.;
        const double sign_along=dot(pt,dir)>=0?1.:-1.;
        P out=(perp*sign_out+dir*(.8719233*sign_along))*(.75375/length);
        int k=anchor(0,pt,out,out.ccw());
        int L=k+(sign_out<0?e.w:0);
        l=L-ll;r=L-e.w-rr;
     } else {
     int L=anchor(0,pt,ray,ray.ccw());
     int jump=e.w;
     if((mode&8)||l!=r||ll!=rr){
       int H=anchor(0,pt,ray*(-1.),ray.cw());
       jump=L-H;
     }
     l=L-ll;r=L-jump-rr;
     }
     last=0;
     for(auto &ev:events){
       if(ev.s-last>eps)piece(i,last,ev.s,l,r);
       l+=ev.dw;r+=ev.dc;
       last=ev.s;
     }
     if(1-last>eps)piece(i,last,1,l,r);
   }
 }
};
}

API double evaluate(int n,int m,int sym,double rotation,int q,int mode,const sweep::Pos *z,
                    sweep::Pos *grad,double *info,double *trace,int maxtrace){
 using namespace sweep;
 Model M;
 M.n=n;M.m=m;M.sym=sym;M.q=q;M.mode=mode;M.rotation=rotation;M.z=z;M.grad=grad;
 M.trace=trace; M.maxtrace=maxtrace;
 if(grad)std::fill(grad,grad+m+1,Pos{});
 M.solve();
 if(info){
   info[0]=M.errx;info[1]=M.erry;info[2]=M.perim*sym;info[3]=(double)M.edges.size();
   info[4]=M.visible;info[5]=M.neg;info[6]=M.balance;info[7]=M.balance_s.abs();
 }
 if(grad)for(int i=0;i<=m;i++){grad[i].c=grad[i].c*sym;grad[i].a*=sym;}
 return M.A*sym;
}
