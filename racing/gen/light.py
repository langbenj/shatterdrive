# Every lamp on the circuit, worked out once: how much light reaches each metre of ground, what colour, and from which way
import numpy as np
from numba import njit,prange
@njit(parallel=True,fastmath=True)
def splat(h,L,E,D):
    n=h.shape[0]
    for j in prange(n):
        for k in range(L.shape[0]):
            x,y,z,R,r,g,b,ax,ay,az,cone=L[k];dz=z-j
            if abs(dz)>=R:continue
            w=np.sqrt(R*R-dz*dz);i0=max(0,int(np.ceil(x-w)));i1=min(n-1,int(np.floor(x+w)))
            for i in range(i0,i1+1):
                dx=x-i;p=h[j,i]+.35;dy=y-p;d2=dx*dx+dy*dy+dz*dz;d=np.sqrt(d2)
                if d>=R or dy<-1.:continue
                q=d/R;f=(1-q*q*q*q);f=f*f/(1+d2*.045)
                if cone>-.99:
                    c=-(dx*ax+dy*ay+dz*az)/d;s=(c-cone)/(1-cone)*1.6
                    if s<=0:s=0.;
                    f*=min(1.,s)*.97+.03
                if f<.0015:continue
                # is anything in the way?
                m=int(min(26,max(3,d*.7)));vis=1.
                for t in range(1,m):
                    u=t/m;a=i+dx*u;c=j+dz*u;ia=int(a);ic=int(c)
                    if ia<0 or ic<0 or ia>=n-1 or ic>=n-1:break
                    fa=a-ia;fc=c-ic;hh=(h[ic,ia]*(1-fa)+h[ic,ia+1]*fa)*(1-fc)+(h[ic+1,ia]*(1-fa)+h[ic+1,ia+1]*fa)*fc;o=(p+dy*u-hh)
                    if o<0:vis=min(vis,1+o/(.4+.03*d))
                    if vis<=0:break
                if vis<=0:continue
                f*=vis;E[j,i,0]+=r*f;E[j,i,1]+=g*f;E[j,i,2]+=b*f;l=(r+g+b)*f/d;D[j,i,0]+=dx*l;D[j,i,1]+=dy*l;D[j,i,2]+=dz*l
def bake(h,lamps,H=640):
    L=np.array(lamps,np.float64).copy();L[:,0]+=H;L[:,2]+=H;n=h.shape[0];E=np.zeros((n,n,3));D=np.zeros((n,n,3));splat(h.astype(np.float64),L,E,D);l=np.linalg.norm(D,axis=2,keepdims=True)+1e-9;return E,D/l
