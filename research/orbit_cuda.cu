// One trajectory per thread. D stores a value and a directional derivative.
// The three directions run independently to avoid a full trajectory tape.
#define F __device__ __forceinline__
struct D {
    double v,g;
    F D(double x=0.,double y=0.):v(x),g(y){}
};
F D operator+(D a,D b){return D(a.v+b.v,a.g+b.g);}
F D operator-(D a,D b){return D(a.v-b.v,a.g-b.g);}
F D operator-(D a){return D(-a.v,-a.g);}
F D operator*(D a,D b){return D(a.v*b.v,a.v*b.g+a.g*b.v);}
F D operator/(D a,D b){double z=a.v/b.v;return D(z,(a.g-z*b.g)/b.v);}
F D root(D a){double z=sqrt(a.v);return D(z,.5*a.g/z);}
F D exponential(D a){double z=exp(a.v);return D(z,z*a.g);}
struct State {D a[6];};
constexpr double R=6378137.,MU=3.986004418e14,J2=1.08262668e-3,AU=149597870700.;
F State add(State y,State dy,double h){
    #pragma unroll
    for(int i=0;i<6;i++) y.a[i]=y.a[i]+dy.a[i]*h;
    return y;
}
// Mirrors compiled_orbit.rate with fixed density and its piecewise derivatives.
F State rate(double t,State y,D area,const double *env){
    D p=y.a[0],f=y.a[1],g=y.a[2],h=y.a[3],k=y.a[4],L=y.a[5];
    double sn,cs; sincos(L.v,&sn,&cs);
    D c(cs,-sn*L.g),s(sn,cs*L.g);
    D w=1+f*c+g*s,q=1+h*h+k*k;
    D ax=(1+h*h-k*k)/q,ay=2*h*k/q,az=-2*k/q;
    D bx=ay,by=(1-h*h+k*k)/q,bz=2*h/q;
    D scale=root(p/MU),d0=p/w;
    D x=d0*(c*ax+s*bx),yy=d0*(c*ay+s*by),z=d0*(c*az+s*bz);
    D speed=root(MU/p);
    D u=speed*(-(s+g)*ax+(c+f)*bx),v=speed*(-(s+g)*ay+(c+f)*by),j=speed*(-(s+g)*az+(c+f)*bz);
    D d=root(x*x+yy*yy+z*z),rx=x/d,ry=yy/d,rz=z/d;
    D nx=yy*j-z*v,ny=z*u-x*j,nz=x*v-yy*u;
    D nn=root(nx*nx+ny*ny+nz*nz);
    nx=nx/nn;ny=ny/nn;nz=nz/nn;
    D a=1.5*J2*MU*R*R/((d*d)*(d*d)),term=a*(5*rz*rz-1);
    D X=term*rx,Y=term*ry,Z=term*rz-2*a*rz;
    int hour=int(t/3600.);
    double frac=t/3600.-hour;
    for(int m=0;m<2;m++){
        const double *b=env+1+hour*6+3*m;
        double xx=b[0]+frac*(b[6]-b[0]),yb=b[1]+frac*(b[7]-b[1]),zz=b[2]+frac*(b[8]-b[2]);
        D dx=xx-x,dy=yb-yy,dz=zz-z,dist=root(dx*dx+dy*dy+dz*dz),dr=dist*dist*dist;
        double norm=sqrt(xx*xx+yb*yb+zz*zz),body=norm*norm*norm;
        double mu=m==0?1.32712440018e20:4.90487e12;
        X=X+mu*(dx/dr-xx/body);
        Y=Y+mu*(dy/dr-yb/body);
        Z=Z+mu*(dz/dr-zz/body);
        D along=(x*xx+yy*yb+z*zz)/norm;
        if(m==0 && (along.v>=0 || (d*d-along*along).v>R*R)){
            D fac=4.56e-6*1.3*area*(AU*AU)/dr;
            X=X-fac*dx;Y=Y-fac*dy;Z=Z-fac*dz;
        }
    }
    int day=int((t+env[0])/86400.);
    D height=((d-R)/1000.-100.)/50.;
    if(height.v<0) height=D(0);
    if(height.v>40) height=D(40);
    int lo=min(int(height.v),39);
    const double *rho=env+1+746*6+day*41+lo;
    D log_rho=rho[0]+(height-lo)*(rho[1]-rho[0]);
    D U=u+7.292115e-5*yy,V=v-7.292115e-5*x;
    D drag=.5*2.2*area*exponential(log_rho)*root(U*U+V*V+j*j);
    X=X-drag*U;Y=Y-drag*V;Z=Z-drag*j;
    D A=X*rx+Y*ry+Z*rz,B=X*(ny*rz-nz*ry)+Y*(nz*rx-nx*rz)+Z*(nx*ry-ny*rx);
    D C=X*nx+Y*ny+Z*nz,drift=(h*s-k*c)*C/w,tilt=q*C/(2*w);
    State out={{scale*2*p*B/w,scale*(A*s+((w+1)*c+f)*B/w-g*drift),
        scale*(-A*c+((w+1)*s+g)*B/w+f*drift),scale*tilt*c,scale*tilt*s,
        w*w/(p*scale)+scale*drift}};
    return out;
}
F State step(double t,State y,double h,D area,const double* env){
    State tmp=y,sum;
    // A single inlined force evaluation reduces local memory and register spills.
    #pragma unroll 1
    for(int stage=0;stage<4;stage++){
        State dy=rate(t+(stage==0?0.:(stage==3?h:h/2)),tmp,area,env);
        #pragma unroll
        for(int i=0;i<6;i++){
            if(stage==0) sum.a[i]=dy.a[i];
            else sum.a[i]=sum.a[i]+dy.a[i]*(stage==3?1.:2.);
        }
        tmp=add(y,dy,stage==2?h:h/2);
    }
    #pragma unroll
    for(int i=0;i<6;i++) y.a[i]=y.a[i]+h/6*sum.a[i];
    return y;
}
F bool valid(State y){
    double l=y.a[5].v;
    double r=y.a[0].v/(1+y.a[1].v*cos(l)+y.a[2].v*sin(l));
    return r>R+120000 && r<=R+2100000;
}
// Split long trajectories into short launches on Windows display GPUs.
// Fractional readouts never change the main 60-second integration grid.
extern "C" __global__ void propagate(const double *envs,const double *input,
    double *states,double *out,int count,int cols,int first,int last){
    int tid=blockIdx.x*blockDim.x+threadIdx.x;
    if(tid>=count*cols) return;
    int row=tid/cols,col=tid%cols;
    const double *r=input+row*12,*env=envs+row*(1+746*6+32*41);
    double *cache=states+tid*12;
    State y;
    for(int i=0;i<6;i++) y.a[i]=first?D(cache[2*i],cache[2*i+1]):D(r[i]);
    if(first && !isfinite(y.a[0].v)) return;
    if(!first && cols==3){if(col==0)y.a[5].g=r[7];if(col==1)y.a[0].g=1;}
    D area(r[6],col==2?1.:0.);
    for(int i=0;i<4;i++){
        double end=r[8+i];
        if(end<first*60. || end<0.) continue;
        int stop=min(last,int(end/60.));
        for(;first<stop;first++){
            y=step(first*60.,y,60.,area,env);
            if(!valid(y)){cache[0]=nan("");return;}
        }
        if(end>=last*60.) break;
        State z=end>first*60.?step(first*60.,y,end-first*60.,area,env):y;
        if(valid(z)){
            double *dest=out+(tid*4+i)*12;
            for(int j=0;j<6;j++){dest[2*j]=z.a[j].v;dest[2*j+1]=z.a[j].g;}
        }
    }
    for(int i=0;i<6;i++){cache[2*i]=y.a[i].v;cache[2*i+1]=y.a[i].g;}
}
