# Rocks as real solids: signed distance fields cut into meshes, with bedding ledges, joints and shaded hollows
import numpy as np,time,pickle
from skimage.measure import marching_cubes
from world import fbm,noise,njit,prange
from scipy.ndimage import gaussian_filter as G3,map_coordinates
rng=np.random.default_rng(3)
@njit(parallel=True)
def n3(P,f,s):
    o=np.zeros(P.shape[0])
    for k in prange(P.shape[0]):
        x,y,z=P[k,0]*f+500,P[k,1]*f+500,P[k,2]*f+500;i,j,l=int(x),int(y),int(z);u,v,w=x-i,y-j,z-l;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);a=0.
        for q in range(8):
            c=((i+(q&1))*374761393+(j+(q>>1&1))*668265263+(l+(q>>2))*2147483647+s*1274126177)&0xffffffff;c=((c^(c>>13))*1103515245)&0xffffffff;h=((c^(c>>16))&0xffffff)/16777215.
            a+=h*(u if q&1 else 1-u)*(v if q>>1&1 else 1-v)*(w if q>>2 else 1-w)
        o[k]=a
    return o
def fb3(P,f,s,o=4):
    r=0;a=1;t=0
    for k in range(o):r=r+a*n3(P,f,s+k);t+=a;a*=.5;f*=2.07
    return r/t
def mesh(sdf,lo,hi,h,bed=.35,joint=.25,rough=.5,seed=1,scale=1.,y0=0):
    ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1);sh=g.shape[:3];P=g.reshape(-1,3)
    W=P+ (np.c_[fb3(P,.12/scale,seed+50,3),fb3(P,.12/scale,seed+60,2),fb3(P,.12/scale,seed+70,3)]-.5)*3.2*scale
    d=sdf(W);yy=P[:,1]/scale+1.6*fb3(P,.05/scale,seed,2)
    L=(n3(np.c_[yy*0,yy*1.05,yy*0],1,seed+9)-.5)*1.3+(n3(np.c_[yy*0,yy*3.1,yy*0],1,seed+19)-.5)*.55
    d=d-bed*scale*L-rough*scale*(fb3(P,.42/scale,seed+3,4)-.5)*1.4
    v=np.abs(fb3(P*[1,.18,1],.30/scale,seed+31,2)-.5);d=d+joint*scale*np.exp(-(v/.03)**2)
    f=d.reshape(sh);v,t,n,_=marching_cubes(f,0,spacing=(h,)*3);v+=lo
    # hollows are darker: how much rock is close by
    s=G3((f<0).astype(np.float32),1.2/h*scale*.55);q=(v-lo)/h;occ=map_coordinates(s,q.T,order=1,mode='nearest');ao=np.clip(1.25-1.35*(occ-.18)*1.15,.28,1)
    gr=np.stack(np.gradient(G3(f,.7)),-1);n=np.stack([map_coordinates(gr[...,k],q.T,order=1,mode='nearest') for k in range(3)],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    c=np.einsum('ij,ij->i',np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),n[t[:,0]]);t=np.where((c<0)[:,None],t[:,::-1],t);return v,n,ao,t
def cluster(m,cell):
    v,n,ao,t=m;k=np.floor(v/cell).astype(int);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();c=np.bincount(inv);A=lambda a:np.stack([np.bincount(inv,a[:,j])/c for j in range(a.shape[1])],-1)
    V=A(v);Nn=A(n);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9;a=np.bincount(inv,ao)/c;tt=inv[t];ok=(tt[:,0]!=tt[:,1])&(tt[:,1]!=tt[:,2])&(tt[:,0]!=tt[:,2]);tt=tt[ok];_,u=np.unique(np.sort(tt,1),axis=0,return_index=True);return V,Nn,a,tt[u]
smin=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1))
def ell(c,r):return lambda P:(np.linalg.norm((P-c)/r,axis=1)-1)*min(r)
def box(c,b,r):
    def f(P):q=np.abs(P-c)-(np.array(b)-r);return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-r
    return f
def tub(P,pts,R):
    d=np.full(len(P),1e9)
    for i in range(len(pts)-1):
        a,b=np.array(pts[i],float),np.array(pts[i+1],float);ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);d=smin(d,np.linalg.norm(P-a-t[:,None]*ab,axis=1)-(R[i]+(R[i+1]-R[i])*t),1.5) if i else np.linalg.norm(P-a-t[:,None]*ab,axis=1)-(R[0]+(R[1]-R[0])*t)
    return d
def main():
    t0=time.time();out={}
    def add(n,m,cells):
        lv=[cluster(m,c) if c else m for c in cells];out[n]=lv;print('%.0fs'%(time.time()-t0),n,[(len(l[0]),len(l[3])) for l in lv],flush=True)
    for k,(b,r) in enumerate([((1.0,.72,.85),.25),((.8,.9,.7),.2),((1.15,.5,.95),.22),((.7,1.05,.8),.16)]):
        f=box(np.array([0,.45*b[1],0]),b,r);add('b%d'%k,mesh(f,[-1.8,-.9,-1.8],[1.8,2.1,1.8],.052,bed=.42,joint=.32,rough=.7,seed=11+k*7,scale=.30),[.075,.24])
    # arches over the road: 36 m between the feet
    def arch(P,k):
        a=np.linspace(0,np.pi,13);X=22.5+k*1.5;pts=[(X*np.cos(q)+(1.5*np.sin(3*q) if k else 0),-4+ (17+3*k)*np.sin(q)**.72,1.8*np.sin(q*2+k)) for q in a];R=[6.8-2.4*np.sin(q)**.8 for q in a];return tub(P,pts,R)
    for k in range(2):add('arch%d'%k,mesh(lambda P:arch(P,k),[-33,-6,-11],[33,24,11],.46,bed=1.0,joint=.9,rough=1.5,seed=70+k*9,scale=1.6),[.62,1.7])
    # hoodoos: hard caps on worn stems
    def hood(P,k):
        r=np.hypot(P[:,0],P[:,2]);y=P[:,1];R=3.0-1.3*np.clip(y/9,0,1)+.5*np.sin(y*.9+k);st=np.maximum(r-R,np.abs(y-3)-10);cap=(np.linalg.norm((P-[.4*k-.3,14.2+k,0])/[3.6,1.7,3.3],axis=1)-1)*1.7;return smin(st,cap,1.2)
    for k in range(2):add('hood%d'%k,mesh(lambda P:hood(P,k),[-6,-4,-6],[6,18.5,6],.26,bed=.75,joint=.5,rough=.9,seed=40+k*5,scale=1.),[.36,1.0])
    # a leaning slab that makes a natural ramp-side wall
    add('slab',mesh(box(np.array([0,2.2,0]),(6.5,3.0,2.2),.5),[-9,-3,-5],[9,7,5],.26,bed=.7,joint=.7,rough=1.,seed=91,scale=1.),[.36,1.1])
    pickle.dump(out,open('/home/claude/race/gen/rocks.pkl','wb'))
if __name__=='__main__':main()
