# The crowd: ten people, each a smooth body cut from blended shapes, then thinned. Clothes stay near white so every copy can be dyed its own colour.
import numpy as np,pickle,time
from skimage.measure import marching_cubes
import assets as A,rocks
def cap(P,a,b,ra,rb):
    a=np.array(a,float);b=np.array(b,float);ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab),0,1);return np.linalg.norm(P-a-t[:,None]*ab,axis=1)-(ra+(rb-ra)*t)
def ell(P,c,r):r=np.array(r,float);q=np.linalg.norm((P-np.array(c))/r,axis=1);return (q-1)*r.min()
S=A.srgb;SK=[S(q) for q in('e6b48e','c98f66','8c5a3c','5c3a28')];HR=[S(q) for q in('1c1410','3a2416','6a4a28','b08a50','8a8580')]
def person(kind,sk,hr,hat=None,hair='short'):
    # seated: hips at the origin's seat height .46; faces -z
    sit=kind in('sit','clap','film','lean');h0=.50 if sit else .92;L=[] # (distance fn, colour, blend, group)
    W=np.array([1,1,1.]);J=S('30466a') if sk%2 else S('26262a')
    hip=[0,h0,0];ch=[0,h0+.42,.02 if kind!='lean' else -.10];nk=[0,h0+.60,.01 if kind!='lean' else -.13];hd=[0,h0+.735,-.01 if kind!='lean' else -.16]
    top=[(lambda P:ell(P,[0,h0+.10,.0],[.165,.15,.115]),W),(lambda P:ell(P,[ch[0],ch[1]-.05,ch[2]],[.185,.24,.120]),W),(lambda P:cap(P,[-.15,h0+.54,ch[2]],[.15,h0+.54,ch[2]],.070,.070),W)]
    if sit:leg=[(lambda P,s=s:cap(P,[s*.09,h0,-.02],[s*.11,h0+.02,-.42],.088,.066),J) for s in(-1,1)]+[(lambda P,s=s:cap(P,[s*.11,h0+.02,-.42],[s*.11,.09,-.40],.064,.045),J) for s in(-1,1)]+[(lambda P,s=s:ell(P,[s*.11,.055,-.47],[.052,.05,.125]),S('d8d4cc') if sk%3 else S('1a1a1a')) for s in(-1,1)]
    else:leg=[(lambda P,s=s:cap(P,[s*.09,h0,0],[s*.115,.48,-.02],.092,.066),J) for s in(-1,1)]+[(lambda P,s=s:cap(P,[s*.115,.48,-.02],[s*.12,.09,.02],.064,.046),J) for s in(-1,1)]+[(lambda P,s=s:ell(P,[s*.125,.055,-.05],[.052,.05,.13]),S('d8d4cc') if sk%3 else S('2a1a12')) for s in(-1,1)]
    y=h0+.54;z=ch[2]
    arms={'sit':([.27,y-.26,z-.05],[.15,h0+.10,-.27]),'lean':([.26,y-.24,z-.12],[.10,h0+.10,-.36]),'clap':([.27,y-.22,z-.12],[.035,y-.05,z-.33]),'film':([.22,y-.13,z-.20],[.06,y+.13,z-.33]),'cheer':([.33,y+.16,z-.02],[.27,y+.44,z-.05]),'stand':([.24,y-.28,z+.03],[.21,h0+.02,-.06]),'wave':([.31,y+.10,z-.04],[.36,y+.38,z-.06]),'arms':([.25,y-.24,z-.10],[.05,y-.18,z-.20])}[kind];ar=[]
    for s in(-1,1):
        e,w=(np.array(q) for q in arms)
        if kind=='wave' and s<0:e,w=np.array([.24,y-.28,z+.03]),np.array([.21,h0+.02,-.06])
        e=e*[s,1,1];w=w*[s,1,1];sh=[s*.175,y-.005,z];lo=e+(w-e)*.30
        ar+=[(lambda P,a=sh,b=e:cap(P,a,b,.062,.050),W),(lambda P,a=e,b=lo:cap(P,a,b,.050,.046),W),(lambda P,a=lo,b=w:cap(P,a,b,.038,.030),SK[sk]),(lambda P,b=w+(w-e)*.18:ell(P,b,[.038,.048,.040]),SK[sk])]
    hd_=[(lambda P:cap(P,[0,h0+.56,nk[2]],[0,h0+.68,hd[2]],.052,.048),SK[sk]),(lambda P:ell(P,[0,hd[1]+.02,hd[2]],[.078,.108,.095]),SK[sk]),(lambda P:ell(P,[0,hd[1]+.005,hd[2]-.095],[.013,.022,.018]),SK[sk])]
    if hat is None:hd_.append((lambda P:np.maximum(ell(P,[0,hd[1]+.045,hd[2]+.012],[.089,.108,.103]),-(P[:,1]-(hd[1]+.045)+(P[:,2]-hd[2])*(-.9))),HR[hr]))
    if hair=='long':hd_.append((lambda P:np.maximum(cap(P,[0,hd[1]+.03,hd[2]+.055],[0,hd[1]-.20,hd[2]+.075],.078,.055),-9),HR[hr]))
    if hat=='cap':hd_+=[(lambda P:np.maximum(ell(P,[0,hd[1]+.05,hd[2]],[.090,.095,.102]),-(P[:,1]-(hd[1]+.055))),W*.9),(lambda P:ell(P,[0,hd[1]+.062,hd[2]-.125],[.070,.010,.070]),W*.8)]
    if hat=='sun':hd_+=[(lambda P:np.maximum(ell(P,[0,hd[1]+.05,hd[2]],[.092,.115,.104]),-(P[:,1]-(hd[1]+.06))),S('d8c094')),(lambda P:ell(P,[0,hd[1]+.068,hd[2]],[.185,.012,.195]),S('c8ac7c'))]
    if kind=='film':hd_.append((lambda P:np.max(np.abs(P-np.array([0,y+.17,z-.365]))-[.075,.038,.006],axis=1),S('101014')))
    h=.0185;top_y=h0+1.0 if kind not in('cheer','wave') else h0+1.12;ax=[np.arange(-.50,.50,h),np.arange(-.03,top_y,h),np.arange(-.68,.30,h)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1);sh=g.shape[:3];P=g.reshape(-1,3);GR=[(leg,.035),(top,.06),(ar,.022),(hd_,.012)];D=[]
    for G,k in GR:
        d=G[0][0](P)
        for f,_ in G[1:]:d=rocks.smin(d,f(P),k)
        D.append(d)
    D[1]=D[1]+.006*np.sin(P[:,1]*46+np.sin(P[:,0]*17)*2)*(P[:,1]<h0+.42) # folds in the shirt
    d=np.minimum(np.minimum(D[0],D[1]),np.minimum(D[2],D[3]));v,t,_,_=marching_cubes(d.reshape(sh),0,spacing=(h,)*3);v+=[a[0] for a in ax];ds=[];cs=[]
    for G,_ in GR:
        for f,c in G:ds.append(f(v));cs.append(c)
    c=np.array(cs)[np.argmin(np.array(ds),0)];e=v[t[:,1]]-v[t[:,0]];return v,t[:,::-1],c
if __name__=='__main__':
    t0=time.time();K=[('sit',0,1,None,'short'),('sit',1,0,'cap','short'),('clap',0,3,None,'long'),('film',2,0,None,'short'),('lean',1,2,'sun','short'),('cheer',0,2,None,'long'),('stand',3,0,None,'short'),('wave',1,1,'cap','long'),('arms',0,4,'sun','short'),('cheer',2,0,'cap','short')]
    for i,(k,s,hr,ht,hl) in enumerate(K):
        v,t,c=person(k,s,hr,ht,hl);m=A.M();m.add(v,t.tolist(),c);A.bake('man%d'%i,m,(.055,.17),dist=.6);L=A.OUT['man%d'%i];A.OUT['man%d'%i]=L[1:]
        print([len(l[3]) for l in L])
    pickle.dump({k:v for k,v in A.OUT.items() if k.startswith('man')},open('people.pkl','wb'));print(time.time()-t0)
