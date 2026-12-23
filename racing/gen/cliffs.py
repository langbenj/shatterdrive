# Canyon walls near the road as real rock: ledges that stick out, joints that split it, blocks that have fallen away
import numpy as np,time,pickle
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter as GF,map_coordinates as MC,distance_transform_edt as edt,binary_dilation as dil
from rocks import n3,fb3,cluster
from numba import njit,prange
N=1281;H=640
@njit(parallel=True,fastmath=True)
def vor(P,f,s):
    # nearest and second nearest of jittered cells: distance to the joint between them, and a number for the block
    n=P.shape[0];e=np.zeros(n);b=np.zeros(n)
    for k in prange(n):
        x,y,z=P[k,0]*f+900.,P[k,1]*f+900.,P[k,2]*f+900.;i,j,l=int(x),int(y),int(z);d1=9.;d2=9.;id_=0.
        for a in range(-1,2):
            for c in range(-1,2):
                for g in range(-1,2):
                    q=((i+a)*374761393+(j+c)*668265263+(l+g)*1440662683+s*1274126177)&0xffffffff;q=((q^(q>>13))*1103515245)&0xffffffff;q^=q>>16
                    u=i+a+.15+.7*((q&1023)/1023.);v=j+c+.15+.7*(((q>>10)&1023)/1023.);w=l+g+.15+.7*(((q>>20)&1023)/1023.);d=np.sqrt((u-x)**2+(v-y)**2+(w-z)**2)
                    if d<d1:d2=d1;d1=d;id_=((q*2654435761)&0xffffff)/16777215.
                    elif d<d2:d2=d
        e[k]=(d2-d1)/f;b[k]=id_
    return e,b
def bedh(y):  # how far each bed stands out, by height: hard bands jut, soft ones are cut back
    o=np.c_[y*0+3.3,y*.36,y*0+1.7];a=n3(o,1.,5);b=n3(np.c_[y*0+3.3,y*1.15,y*0+4.1],1.,6);c=n3(np.c_[y*0+9.3,y*3.1,y*0+2.2],1.,7);s=lambda v,k:.5+.5*np.tanh((v-.5)*k);return 1.35*s(a,9)+.55*s(b,11)+.16*s(c,8)
def cluster_(V,T,c):
    k=np.floor(V/c).astype(np.int64);_,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel();n=np.bincount(inv);p=np.stack([np.bincount(inv,V[:,j])/n for j in range(3)],-1);t=inv[T];t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];_,u=np.unique(np.sort(t,1),axis=0,return_index=True);return p.astype(np.float32),t[u].astype(np.int32)
def main():
    t0=time.time();w=np.load('w.npz');h=w['h'].astype(np.float32);edge=w['edge'];lake=np.load('w2.npz')['lake'];gz,gx=np.gradient(GF(h,.8));ny=1/np.sqrt(gx*gx+gz*gz+1)
    want=(ny<.66)&(edge<27)&(edge>-1);want=GF(want.astype(np.float32),2.0)>.12;want&=edge<30
    print('steep cells near the road',want.sum(),'about m2 %.0f'%(want/np.maximum(ny,.15)).sum())
    hs=GF(h,.7);B=32;hstep=.8;V=[];out=[];tot=0;fade=np.clip(GF(want.astype(np.float32),2.2)*1.6-.25,0,1);foot=np.clip((edge-1.6)/4.2,0,1)
    for bz in range(0,N-1,B):
        for bx in range(0,N-1,B):
            m=want[bz:bz+B+1,bx:bx+B+1]
            if m.sum()<14:continue
            p=3;z0,x0=max(0,bz-p),max(0,bx-p);sub=h[z0:bz+B+p+1,x0:bx+B+p+1];ma=dil(want[z0:bz+B+p+1,x0:bx+B+p+1],iterations=2);lo,hi=sub[ma].min()-1.0,sub[ma].max()+2.2
            X=np.arange(bx,bx+B+hstep*1.01,hstep);Z=np.arange(bz,bz+B+hstep*1.01,hstep);X=X[X<=bx+B+hstep];Z=Z[Z<=bz+B+hstep];Y=np.arange(np.floor(lo/hstep)*hstep,hi+hstep,hstep)
            gX,gY,gZ=np.meshgrid(X,Y,Z,indexing='ij');sh=gX.shape;P=np.c_[gX.ravel()-H,gY.ravel(),gZ.ravel()-H]
            q=np.array([P[:,2]+H,P[:,0]+H]);hh=MC(hs,q,order=1,mode='nearest');gn=MC(ny,q,order=1,mode='nearest');fd=MC(fade,q,order=1,mode='nearest');ft=MC(foot,q,order=1,mode='nearest')
            near=np.abs(P[:,1]-hh)*gn<4.2;d=(P[:,1]-hh)*np.maximum(gn,.16);D=np.clip(d,-4,4)
            I=np.where(near)[0];Q=P[I]
            if len(I)<50:continue
            wy=Q[:,1]+1.5*(fb3(Q*[1,0,1],.035,31,2)-.5)*2;bd=bedh(wy)
            W=Q+np.c_[fb3(Q,.16,41,2)-.5,(fb3(Q,.16,47,2)-.5)*.4,fb3(Q,.16,51,2)-.5]*2.4;e1,b1=vor(W*[1,.62,1],.21,3);e2,b2=vor(W*[1,.9,1],.62,9)
            big=fb3(Q*[1,.35,1],.055,61,3)-.5
            disp=.25+bd*.95+(b1-.5)*1.25+(b2-.5)*.42+big*3.6+(fb3(Q,.9,71,3)-.5)*.30
            crack=1.0*np.exp(-(e1/.16)**2)+.36*np.exp(-(e2/.09)**2);disp=np.maximum(disp-crack,-.4);disp=np.minimum(disp,2.6);F2=ft[I];disp=np.where(disp>0,disp*F2,disp)
            f=fd[I];D[I]=d[I]-disp*f+.30*(1-f)
            F=D.reshape(sh)
            if F.min()>=0 or F.max()<=0:continue
            v,t,_,_=marching_cubes(F,0,spacing=(hstep,)*3);v+=[X[0],Y[0],Z[0]]
            # only what stands on a cliff is kept
            c=v[t].mean(1);k=MC(fade,np.array([c[:,2],c[:,0]]),order=1,mode='nearest')>.02;k&=(c[:,0]<bx+B)&(c[:,2]<bz+B)&(c[:,0]>=bx)&(c[:,2]>=bz);t=t[k]
            if len(t)<30:continue
            u,inv=np.unique(t.ravel(),return_inverse=True);v=v[u];t=inv.reshape(-1,3)
            gr=np.stack(np.gradient(GF(F,.55)),-1);iq=((v-[X[0],Y[0],Z[0]])/hstep).T;nn=np.stack([MC(gr[...,k],iq,order=1,mode='nearest') for k in range(3)],-1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
            s=GF((F<0).astype(np.float32),1.5);s2=GF((F<0).astype(np.float32),4.);ao=np.clip(1.32-1.0*(MC(s,iq,order=1,mode='nearest')-.32)*1.5-.55*(MC(s2,iq,order=1,mode='nearest')-.4),.22,1)
            cr=np.einsum('ij,ij->i',np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),nn[t].sum(1));t=np.where((cr<0)[:,None],t[:,::-1],t);v=v-[H,0,H]
            out.append((bx,bz,v,nn,ao,t));tot+=len(t)
        if (bz//B)%8==0:print('%.0fs row %d chunks %d tris %.2fM'%(time.time()-t0,bz,len(out),tot/1e6),flush=True)
    import fast_simplification as fs
    from scipy.spatial import cKDTree
    o=0;Vs=[];Ns=[];As=[];Ts=[]
    for bx,bz,v,nn,ao,t in out:Vs.append(v);Ns.append(nn);As.append(ao);Ts.append(t+o);o+=len(v)
    V=np.vstack(Vs);Nn=np.vstack(Ns);A_=np.hstack(As);T=np.vstack(Ts);_,fi,inv=np.unique(np.round(V*100).astype(np.int64),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();V=V[fi];Nn=Nn[fi];A_=A_[fi];T=inv[T];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])];print('welded',len(V),len(T),'%.0fs'%(time.time()-t0))
    kd=cKDTree(V);sm=Nn;res={}
    for lv,cnt in ((0,900000),(1,150000)):
        p,f=fs.simplify(V.astype(np.float32),T.astype(np.int32),target_count=cnt,agg=4) if lv==0 else (lambda c:fs.simplify(c[0],c[1],target_count=cnt,agg=9))(cluster_(V,T,2.2));_,j=kd.query(p,k=4 if lv==0 else 8,workers=-1);nn=sm[j].mean(1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;ao=A_[j].mean(1);c=p[f].mean(1);key=np.floor((c[:,0]+H)/B).astype(int)*100+np.floor((c[:,2]+H)/B).astype(int)
        fn=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]);bad=np.einsum('ij,ij->i',fn,nn[f].sum(1))<0;f[bad]=f[bad][:,::-1]
        for k in np.unique(key):
            t=f[key==k];u,inv2=np.unique(t.ravel(),return_inverse=True)
            # neighbours in the list stay neighbours on the wall
            _,fo=np.unique(inv2,return_index=True);od=np.argsort(fo);rm=np.empty(len(u),int);rm[od]=np.arange(len(u));u=u[od];t=rm[inv2].reshape(-1,3);res.setdefault(k,{})[lv]=(p[u],nn[u],ao[u],t)
        print('level',lv,len(p),len(f),'%.0fs'%(time.time()-t0),flush=True)
    pickle.dump((B,res),open('cliffs.pkl','wb'));print('chunks',len(res),max(len(r[0][0]) for r in res.values() if 0 in r))
main()
