#include "active.cpp"
using namespace sweep;
namespace swept_strip{
struct K { P c; double theta,w; };
struct Ref {
 int j;
 double t;
 P e,h,g;
 double ds;
 P slope;
 double dtheta;
 double dw;
 double delta;
 double sf;
};
struct Vert {P p;Ref dr;};
struct Curve {
 Model M;
 const K* x;
 K* g;
 std::vector<Ref> refs;
 std::vector<P> gradients;
 int size;
 int m,q,sym,flags;
 const int *splits=nullptr;
 int save(Vert v){
   refs.push_back(v.dr);
   return int(refs.size())-1;
 }
 void edge(Vert a,Vert b,int val){
   if(!val||(a.p-b.p).norm2()<1.e-28)return;
   M.emit(a.p,b.p,val,{save(a),save(b),0,0,1,0,1});
 }
 void band(int j,int direction){
    // e = local tangent, offset along the clockwise normal m, h is half-length.
    auto X=x[j],Y=x[j+1];P vc=Y.c-X.c;
    const double omega=Y.theta-X.theta,dw=Y.w-X.w;
    bool spine=direction==4,side=!spine&&direction%2==1;
    double d0=side?X.w:spine?0.:1.;
    double dd=side?dw:0.;
    double h0=side?1.:spine?1.-X.w:X.w;
    double dh=side?0.:spine?-dw:dw;
    double arg=X.theta+direction*pi/2.;
    auto ev=[&](double t,int pm)->double{
       return cross(vc,unit(arg+t*omega))+dd-pm*(h0+dh*t)*omega;
    };
    auto point=[&](double t,int pm)->Vert{
       P e=unit(arg+t*omega),k=e.cw();
       double h=h0+dh*t, a=d0+dd*t;
       double b=pm==0?(cross(vc,e)+dd)/omega:pm*h;
       P radial=k*a+e*b;
       P p=X.c+vc*t+radial;
       P wdir=side?k:spine?e*(-pm):e*pm;
       return {p,{j,t,e,radial.ccw(),wdir,pm==0?1./omega:0.,e.cw(),dot(vc,e),double(side),omega,b}};
    };
    // Locate fold crossings by bracketing a segment at extrema.
    double cuts[32]={0.,1.};int n=2;
    if(std::abs(omega)>1.e-13){
       for(int pm:{1,-1}){
           double critical[8]={0.,1.};int nc=2;
           double vcabs=vc.abs();
           if(vcabs>0 && std::abs(dh)<vcabs){
              double phi=std::atan2(vc.y,vc.x),alpha=std::acos(std::clamp(pm*dh/vcabs,-1.,1.));
              for(double z:{-alpha,alpha}){
                 double t=std::remainder(phi+z-arg,2*pi)/omega;
                 if(t>1.e-11&&t<1.-1.e-11)critical[nc++]=t;
              }
           }
           std::sort(critical,critical+nc);
           for(int i=0;i<nc-1;i++){
             double a=critical[i],b=critical[i+1],fa=ev(a,pm),fb=ev(b,pm);
             if((fa<0)==(fb<0))continue;
             for(int it=0;it<42;it++){
               double t=.5*(a+b),ft=ev(t,pm);
               if((ft<0)==(fa<0))a=t;else b=t;
             }
             double t=.5*(a+b);if(t>1.e-10&&t<1.-1.e-10)cuts[n++]=t;
           }
       }
    }
    std::sort(cuts,cuts+n);
    for(int l=1;l<n;l++){
       double a=cuts[l-1],b=cuts[l],mid=(a+b)*.5;
       if(b-a<1e-11)continue;
       double bot=ev(mid,-1),top=ev(mid,1);
       int wbot=spine?sign(bot):int(bot>0),wtop=spine?sign(top):int(top>0);
       if(!wbot&&!wtop)continue;
       if(std::abs(omega)<1.e-13)wtop=wbot;
       int k=std::max(1,int(std::ceil((b-a)*q-1e-7)));
       auto line=[&](int pm,int w){
          if(!w)return;
          Vert p=point(a,pm);
          for(int i=1;i<=k;i++){
            double t=i==k?b:a+(b-a)*(double(i)/k);
            Vert z=point(t,pm);
            edge(p,z,w);p=z;
          }
       };
       line(-1,wbot);line(1,-wtop);
       if(wbot!=wtop)line(0,wtop-wbot);
       auto end=[&](double t,int s){
          Vert bot=point(t,-1),top=point(t,1);
          if(wbot==wtop)edge(bot,top,s*wbot);
          else{
             Vert f=point(t,0);
             edge(bot,f,s*wbot);
             edge(f,top,s*wtop);
          }
       };
       end(a,-1);end(b,1);
    }
 }
 void initial(int j=0){
   auto p=[&](int a,int b)->Vert{
     P u=unit(x[j].theta),v=u.ccw(),d=u*(a*x[j].w)+v*b;
     return {x[j].c+d,{j,0.,u,d.ccw(),u*a,0.}};
   };
   auto a=p(-1,-1),b=p(1,-1),c=p(1,1),d=p(-1,1);
   edge(a,b,1);edge(b,c,1);edge(c,d,1);edge(d,a,1);
 }
 void copy(){
   size=M.edges.size();
   for(int i=0;i<sym;i++){
     P r=unit(-2*pi*i/sym);
     for(int reflect: {0,1}){
       if(!reflect&&!i)continue;
       if(reflect&&(flags&1))continue;
       for(int v=0;v<size;v++){
         auto e=M.edges[v];
         if(reflect){e.p=e.p.conj();e.q=e.q.conj();e.w*=-1;}
         M.edges.push_back({r*e.p,r*e.q,e.w});
       }
     }
   }
 }
 double area(double* info){
   M.n=4;M.m=m;M.sym=sym;M.rotation=-2*pi/sym;
   M.q=q;M.mode=128+8;M.z=nullptr;M.grad=nullptr;
   if(flags&2){
      double cap=0.;
      for(int j=0;j<=m;j++) cap=std::max(cap,x[j].c.abs()+x[j].w);
      double inner=std::max(0.,.994-cap);
      M.core2=inner*inner;
      M.mode=128+8+16;
   }
   M.edges.reserve(m*q*16*sym*2);M.src.reserve(m*q*16);
   refs.reserve(m*q*32);
   initial();
   for(int j=0;j<m;j++){
     if(splits&&splits[j]){
       initial(j+1);
       continue;
     }
     for(int k=0;k<5;k++)band(j,k);
   }
   copy();gradients.resize(refs.size());M.vertex_grad=gradients.data();
   M.solve();
   const int mult=sym*((flags&1)?1:2);
   std::fill(g,g+m+1,K{});
   for(size_t i=0;i<refs.size();i++){
     P v=gradients[i]*mult;
     auto &r=refs[i];auto &a=g[r.j];auto &b=g[r.j+1];
     double t=r.t;
     double ang=dot(r.h,v),width=dot(r.g,v);
     if(r.ds){
       double eta=dot(v,r.e)*r.ds;
       P dv=r.slope*eta;
       a.c=a.c-dv;b.c=b.c+dv;
       a.theta+=eta*r.sf;b.theta-=eta*r.sf;
       a.w-=eta*r.dw;b.w+=eta*r.dw;
       ang+=eta*r.dtheta;
     }
     a.c=a.c+v*(1-t);b.c=b.c+v*t;
     a.theta+=ang*(1-t);b.theta+=ang*t;
     a.w+=width*(1-t);b.w+=width*t;
   }
   info[0]=M.balance;info[1]=M.balance_s.x;info[2]=M.balance_s.y;
   info[3]=M.neg;info[4]=M.edges.size();info[5]=M.perim*mult;info[6]=M.visible;
   return M.A*mult;
 }
};
}
API double wings(int m,int q,int sym,int flags,const swept_strip::K* x,swept_strip::K* g,double* info){
 swept_strip::Curve W;W.m=m;W.q=q;W.sym=sym;W.flags=flags;W.x=x;W.g=g;
 return W.area(info);
}
API double mixed(int m,int q,int sym,int flags,const swept_strip::K* x,swept_strip::K* g,double* info,const int* breaks){
 swept_strip::Curve W;W.m=m;W.q=q;W.sym=sym;W.flags=flags;W.x=x;W.g=g;
 W.splits=breaks;
 return W.area(info);
}
