# Palms, bones, serpent, stands and ruins: built and shaded in Blender (ambient occlusion baked to the vertices with Cycles)
import bpy,numpy as np,pickle,sys,time
import track,rocks
from rocks import fb3,n3
rng=np.random.default_rng(21);t0=time.time()
class M:
    def __init__(s):s.v=[];s.f=[];s.c=[];s.n=0
    def add(s,v,f,c):
        v=np.asarray(v,float).reshape(-1,3);c=np.asarray(c,float);c=np.broadcast_to(c,(len(v),3)) if c.ndim==1 else c;s.v.append(v);s.c.append(c);s.f+=[tuple(int(i)+s.n for i in q) for q in f];s.n+=len(v);return s
    def join(s,o,R=np.eye(3),t=(0,0,0),k=1.,tint=1.):
        return s.add(np.vstack(o.v)@np.asarray(R).T*k+np.asarray(t),o.f,np.vstack(o.c)*tint)
def rot(ax,a):c,s=np.cos(a),np.sin(a);return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[ax]
def gridf(nu,nv,wrap=False):return [(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu if wrap else nu-1)]
def tube(P,R,seg,col,shape=None,cap=True):
    P=np.asarray(P,float);n=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);u=np.cross(T[0],[0.13,1,.21]);u/=np.linalg.norm(u);V=[];a=np.arange(seg)/seg*2*np.pi
    for i in range(n):
        u=u-T[i]*(u@T[i]);u/=np.linalg.norm(u);w=np.cross(T[i],u);r=R[i] if np.ndim(R) else R;q=np.ones(seg) if shape is None else shape(a,i/(n-1));V.append(P[i]+(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w)*(r*q)[:,None])
    V=np.array(V);f=gridf(seg,n,True);C=col(np.repeat(np.linspace(0,1,n),seg),np.tile(a,n),V.reshape(-1,3)) if callable(col) else col
    V=V.reshape(-1,3)
    if cap:f+=[tuple(range(seg))[::-1],tuple(range((n-1)*seg,n*seg))]
    return V,f,C
def boxm(c,b,col,R=np.eye(3)):
    s=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*np.array(b)/2;return s@np.asarray(R).T+np.array(c),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],col
def bez(a,b,c,n):t=np.linspace(0,1,n)[:,None];return (1-t)**2*np.array(a,float)+2*t*(1-t)*np.array(b,float)+t*t*np.array(c,float)
srgb=lambda h:np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])**2.2
OUT={}
def bake(name,m,ratio=(.0,),ao=True,smooth=True,dist=4.,bevel=0,sub=0):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('m');V=np.vstack(m.v);me.from_pydata(V.tolist(),[],[list(f) for f in m.f]);me.update();o=bpy.data.objects.new('m',me);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    ca=me.color_attributes.new('col','FLOAT_COLOR','POINT');C=np.c_[np.vstack(m.c),np.ones(len(V))];ca.data.foreach_set('color',C.astype(np.float32).ravel())
    if bevel:q=o.modifiers.new('b','BEVEL');q.width=bevel;q.segments=2;q.limit_method='ANGLE'
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=sub
    q=o.modifiers.new('t','TRIANGULATE');
    for q in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=q.name)
    me=o.data;lv=[]
    if ao:
        me.color_attributes.new('ao','FLOAT_COLOR','POINT');me.color_attributes.active_color=me.color_attributes['ao'];me.color_attributes.render_color_index=1
        s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24;w=bpy.data.worlds.new('w');s.world=w;w.light_settings.distance=dist
        g=bpy.data.meshes.new('g');g.from_pydata([(-60,-.02,-60),(60,-.02,-60),(60,-.02,60),(-60,-.02,60)],[],[(0,3,2,1)]);go=bpy.data.objects.new('g',g);bpy.context.collection.objects.link(go)
        mt=bpy.data.materials.new('k');me.materials.append(mt);s.render.bake.target='VERTEX_COLORS';bpy.ops.object.bake(type='AO')
        bpy.data.objects.remove(go)
    def grab(me):
        n=len(me.vertices);v=np.zeros(n*3,np.float32);me.vertices.foreach_get('co',v);nn=np.zeros(n*3,np.float32);me.vertices.foreach_get('normal',nn);c=np.zeros(n*4,np.float32);me.color_attributes['col'].data.foreach_get('color',c);a=np.ones(n*4,np.float32)
        if ao:me.color_attributes['ao'].data.foreach_get('color',a)
        me.calc_loop_triangles();t=np.zeros(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',t);v=v.reshape(-1,3);nn=nn.reshape(-1,3);t=t.reshape(-1,3);c=c.reshape(-1,4)[:,:3];a=np.clip(a.reshape(-1,4)[:,0]*1.12,.12,1)
        if not smooth: # flat: every triangle keeps its own corners
            fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12;k=t.ravel();v,nn,c,a=v[k],np.repeat(fn,3,0),c[k],a[k];t=np.arange(len(k)).reshape(-1,3)
        return v,nn,a,t,np.clip(c,0,1)
    lv.append(grab(o.data))
    for r in ratio:
        if r:q=o.modifiers.new('d','DECIMATE');q.ratio=r;bpy.ops.object.modifier_apply(modifier='d');lv.append(grab(o.data))
    OUT[name]=lv;print('%.0fs'%(time.time()-t0),name,[(len(l[0]),len(l[3])) for l in lv],flush=True)
def build_all():
    global m,hi
    # ---------------- palms
    def frond(L,droop,n,dead=False,wide=1.):
        m=M();P=bez((0,0,0),(L*.45,L*(.42-droop*.3),0),(L*.95,-L*droop,0),15);g=srgb('5f7a35') if not dead else srgb('8a6638');g2=srgb('9db054') if not dead else srgb('b08a52');m.add(*tube(P,np.linspace(.05,.012,15),4,srgb('8c8a4c') if not dead else srgb('7a5a34'),cap=False))
        T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);s=np.linspace(.12,.99,n)*14
        for q in s:
            i=int(q);f=q-i;p=P[i]*(1-f)+P[min(i+1,14)]*f;t=T[i];up=np.array([-t[1],t[0],0]);u=q/14;l=L*.27*np.sin(np.pi*min(1,.16+u*.86))**.8
            for sd in (-1,1):
                d=t*(.55+.35*u)+np.array([0,0,sd])*(.85)+up*(.28-.5*droop);d/=np.linalg.norm(d);e=p+d*l*.55;tip=p+d*l+np.array([0,-1,0])*l*(.16+.35*droop+.1*rng.random());wd=t*.032*wide*(L/3.4)
                c=g*(.8+.4*rng.random());m.add([p-wd,p+wd,e+wd*1.1,e-wd*1.1,tip],[(0,1,2,3),(3,2,4)],np.array([c*.8,c*.8,c,c,g2*(.8+.4*rng.random())]))
        return m
    def palm(h,bend,n,leaf,wide):
        m=M();P=bez((0,-.4,0),(bend*.25,h*.5,bend*.12),(bend,h,bend*.1),46);R=.17+.12*np.exp(-np.linspace(0,1,46)*9)+.05*np.linspace(1,0,46)
        def col(t,a,V):k=.5+.5*np.sin(t*h*2*np.pi/.23);return srgb('8a6a4a')*(.55+.6*k[:,None])*(.85+.3*n3(V,3.,4)[:,None])
        PP=np.array([np.interp(np.linspace(0,1,150),np.linspace(0,1,46),P[:,k]) for k in range(3)]).T;RR=np.interp(np.linspace(0,1,150),np.linspace(0,1,46),R)*(1+.10*np.abs(np.sin(np.linspace(0,1,150)*h*np.pi/.23)));m.add(*tube(PP,RR,9,col));top=P[-1]
        for i in range(n):
            a=i*2.39996+rng.random()*.3;k=i/n;m.join(frond(3.5*(1-.16*k)*(.92+.16*rng.random()),.05+.62*(1-k)**1.2,leaf,wide=wide),rot('y',a)@rot('z',.78*k),top+np.array([0,.05+.2*k,0]))
        for i in range(9):m.join(frond(2.3,1.0,max(8,leaf//2),True,wide),rot('y',i*.7+.2)@rot('z',-1.0-.2*rng.random()),top-np.array([0,.22,0]))
        for i in range(3):
            a=i*2.1;b=top+np.array([np.cos(a)*.38,-.42,np.sin(a)*.38])
            for _ in range(16):
                q=b+rng.normal(size=3)*[.10,.17,.10];s=.055;m.add(q+np.array([[s,0,0],[-s,0,0],[0,s*1.3,0],[0,-s*1.3,0],[0,0,s],[0,0,-s]]),[(0,2,4),(4,2,1),(1,2,5),(5,2,0),(4,3,0),(1,3,4),(5,3,1),(0,3,5)],srgb('c8761e')*(.7+.5*rng.random()))
        return m
    for k,(h,b) in enumerate([(7.6,1.6),(9.4,-2.4),(6.0,.9)]):
        st=rng.bit_generator.state;bake('palm%d'%k,palm(h,b,21,25,1.));hi=OUT['palm%d'%k][0];rng.bit_generator.state=st;bake('palm%d'%k,palm(h,b,13,8,3.0));OUT['palm%d'%k]=[hi,OUT['palm%d'%k][0]]
    # ---------------- waterside and desert plants
    def blades(n,h,w,sp,c1,c2,lean,seg=3):
        m=M()
        for i in range(n):
            a=rng.random()*6.283;o=np.array([rng.normal()*sp,0,rng.normal()*sp]);H=h*(.55+.6*rng.random());d=np.array([np.cos(a),0,np.sin(a)]);s=np.array([-d[2],0,d[0]])*w*(.7+.6*rng.random());l=lean*(.4+rng.random());V=[];C=[];k=.8+.4*rng.random()
            for j in range(seg+1):
                t=j/seg;p=o+d*l*H*t*t+np.array([0,H*t*(1-.18*l*t),0]);q=1-t**2.2;V+=[p-s*q,p+s*q];C+=[(np.array(c1)*(1-t)+np.array(c2)*t)*k]*2
            m.add(V,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(seg)],np.array(C))
        return m
    for k in range(2):
        m=blades(46,2.1+.5*k,.028,.34,srgb('3f5a26'),srgb('9aa85a'),.30)
        if k:
            for i in range(9):o=np.array([rng.normal()*.3,0,rng.normal()*.3]);h=1.7+.7*rng.random();m.add(*tube([o,o+[.03,h*.6,0],o+[.08,h,.02]],[.012,.010,.008],4,srgb('8a8a50')));m.add(*tube([o+[.08,h,.02],o+[.085,h+.12,.02],o+[.09,h+.26,.02]],[.03,.036,.02],6,srgb('5a3a22')))
        bake('reed%d'%k,m,(),dist=1.);hi=OUT['reed%d'%k][0];bake('reed%d'%k,blades(12,2.1+.5*k,.075,.34,srgb('3f5a26'),srgb('9aa85a'),.30,2),(),dist=1.);OUT['reed%d'%k]=[hi,OUT['reed%d'%k][0]]
    m=blades(150,.95,.030,.42,srgb('4a5f2c'),srgb('a8b060'),.9);bake('bush',m,(),dist=.8);hi=OUT['bush'][0];bake('bush',blades(34,.95,.085,.42,srgb('4a5f2c'),srgb('a8b060'),.9,2),(),dist=.8);OUT['bush']=[hi,OUT['bush'][0]];m=blades(90,.62,.016,.26,srgb('6a5a34'),srgb('c8ac6c'),1.1,2);bake('scrub',m,(),dist=.6);hi=OUT['scrub'][0];bake('scrub',blades(20,.62,.05,.26,srgb('6a5a34'),srgb('c8ac6c'),1.1,1),(),dist=.6);OUT['scrub']=[hi,OUT['scrub'][0]]
    m=M()
    for i in range(7):
        a=i*2.4;d=.35+.32*np.sqrt(i);r=.26+.16*rng.random();t=np.linspace(.18,6.1,15);V=[[np.cos(a)*d,0.015,np.sin(a)*d]]+[[np.cos(a)*d+r*np.cos(q+a),.02+.02*np.sin(q*5),np.sin(a)*d+r*np.sin(q+a)] for q in t];m.add(V,[(0,j+1,j) for j in range(1,15)],np.array([srgb('8aa050')]+[srgb('3f6a30')*(.8+.4*rng.random())]*15))
        if i==3:
            for L in range(3):
                for j in range(8):b=j*.785+L*.4;h=.05+.05*L;l=.20-.045*L;c=np.array([np.cos(a)*d,.03,np.sin(a)*d]);u=np.array([np.cos(b),0,np.sin(b)]);w=np.array([-u[2],0,u[0]]);m.add([c,c+u*l*.6+w*.05+[0,h,0],c+u*l+[0,h*1.9,0],c+u*l*.6-w*.05+[0,h,0]],[(0,1,2,3)],np.array([srgb('ffd070'),srgb('f0a0c0'),srgb('ffe4ee'),srgb('f0a0c0')]))
    bake('pad',m,(),ao=False)
    # ---------------- the fossil: one great rib, and the skull
    def bone(t,a,V):return srgb('e2d3b4')*(.62+.5*fb3(V,.9,5,4)[:,None])*(1-.42*np.clip(1-V[:,1:2]/3.2,0,1))*np.where(n3(V*[1,1,1],5.,8)[:,None]>.72,.72,1)
    P=np.array([[19.5-1.2*np.sin(q*1.2)-15.6*np.sin(q*1.5)**2.4*(q/1.5),-2.5+17.5*np.sin(q),2.2*np.sin(q*1.4)] for q in np.linspace(0,1.52,44)]);m=M();m.add(*tube(P,1.05*(1-np.linspace(0,1,44)**3*.82)+.35*np.exp(-np.linspace(0,1,44)*7),12,bone,lambda a,t:1+.28*np.cos(2*a)+.10*np.sin(3*a+t*7)));bake('rib',m,(.3,),dist=6)
    def skull(P):
        s=rocks.smin;e=lambda c,r:rocks.ell(np.array(c,float),np.array(r,float))(P);Q=P*[1,1,1];sx=np.abs(P[:,0]);S=np.c_[sx,P[:,1:]];f=lambda c,r:rocks.ell(np.array(c,float),np.array(r,float))(S)
        d=s(e([0,5.4,3.2],[3.3,2.6,3.6]),e([0,4.0,-3.2],[2.1,1.55,5.2]),1.6);d=s(d,f([2.5,5.7,1.2],[1.1,.8,2.4]),.7);d=s(d,f([1.35,4.9,-5.8],[.7,.6,1.6]),.6);d=np.maximum(d,-f([2.45,5.2,.2],[1.15,1.05,1.35]));d=np.maximum(d,-f([.75,4.95,-7.3],[.42,.55,1.0]));d=np.maximum(d,-f([3.3,4.3,4.0],[1.0,1.0,1.4]))
        j=s(f([1.75,1.0,-1.6],[.62,.75,5.8]),f([2.5,2.4,4.2],[.6,1.9,1.1]),.8);j=s(j,e([0,.9,-7.0],[1.7,.65,.9]),.8);d=np.minimum(d,j)
        for i in range(11):
            z=-7.4+i*.86;x=1.0+.95*np.clip((z+8)/4,0,1)**.6;h=1.15-.05*i
            for y0,sg in ((3.05,-1),(1.55,1)):q=np.sqrt((S[:,0]-x)**2+(S[:,2]-z-(.4 if sg>0 else 0))**2);yy=(S[:,1]-y0)*sg;d=np.minimum(d,np.maximum(q-.30*(1-np.clip(yy/h,-.3,1)),np.maximum(-yy-.5,yy-h)))
        return d
    v,nn,ao,t=rocks.mesh(skull,[-5,-.6,-9.5],[5,9,8],.17,bed=.03,joint=.04,rough=.16,seed=5,scale=.6);m=M();m.add(v,t.tolist(),bone(0,0,v));bake('skull',m,(.14,),dist=5)
    # ---------------- temple columns: fluted, chipped, some with their tops gone
    def colu(h,broken):
        m=M();y=np.r_[np.linspace(0,.25,3),.3,.55,.6,np.linspace(.7,h,34)];r=np.r_[[1.25]*3,1.3,1.3,1.0,np.linspace(.98,.80,34)];a=np.arange(40)/40*2*np.pi;V=[]
        for i,(Y,R) in enumerate(zip(y,r)):
            f=1-(.07*np.abs(np.sin(a*10)) if i>5 else 0);V.append(np.c_[np.cos(a)*R*f,np.full(40,Y),np.sin(a)*R*f])
        V=np.array(V)
        if broken:V[-14:,:,1]-=np.clip(V[-14:,:,1]-(h*.80+.9*np.cos(a*1.0+1)*.8+.35*np.sin(a*5)),0,9)
        V=V.reshape(-1,3);V+=((fb3(V,1.6,3,4)-.5)*.16)[:,None]*np.c_[V[:,0],V[:,0]*0,V[:,2]];sand=lambda V:srgb('c79a66')*(.66+.55*fb3(V,.8,6,4)[:,None])*(1-.25*np.clip(1-V[:,1:2],0,1));m.add(V,gridf(40,len(y),True)+[tuple(range((len(y)-1)*40,len(y)*40))],sand(V))
        if not broken:
            for (yy,w,hh) in ((h+.2,2.1,.4),(h+.62,2.6,.45)):b=boxm([0,yy,0],[w,hh,w],srgb('c79a66'));m.add(*b)
        return m
    bake('column',colu(8.2,False),(.3,),dist=4,bevel=0);bake('columnb',colu(8.2,True),(.3,),dist=4)
    # ---------------- grandstand with a full house, start gantry
    def stand():
        m=M();W=30;rows=9;conc=srgb('b09a80');dk=srgb('3a3634');st=srgb('6a4a34')
        for i in range(rows):m.add(*boxm([0,.55+i*.29,i*.95],[W,1.1+i*.58,.97],conc*(.82+.1*(i%2))))
        for x in np.linspace(-W/2,W/2,7):m.add(*tube([(x,0,rows*.95+.3),(x,8.6,rows*.95+.3)],.16,8,st));m.add(*tube([(x,8.6,rows*.95+.3),(x,9.6,-1.2)],.12,6,st));m.add(*tube([(x,6.2,rows*.95+.3),(x,9.1,4.2)],.08,6,st))
        m.add(*boxm([0,.9,-.75],[W,1.8,.12],srgb('8a1f22')));
        pal=[srgb(q) for q in ('e84a3a','f0b03a','2f7fd0','f4ece0','30a070','8a4ac0','e07aa0','2a2f45','f08030')];skin=[srgb(q) for q in ('e8b890','c08a60','8a5a3a','5a3a28')]
        for i in range(rows):
            for x in np.arange(-W/2+.5,W/2-.3,.62):
                if rng.random()<.12:continue
                p=np.array([x+rng.normal()*.06,1.1+i*.58,i*.95-.1]);c=pal[rng.integers(9)]*(.7+.5*rng.random());h=.62+.14*rng.random();up=rng.random()<.28;m.add(*tube([p,p+[0,h*.55,0],p+[0,h,0]],[.17,.21,.12],6,c));q=p+np.array([0,h+.14,0]);s=.12;m.add(q+np.array([[s,0,0],[-s,0,0],[0,s*1.25,0],[0,-s,0],[0,0,s],[0,0,-s]]),[(4,2,0),(1,2,4),(5,2,1),(0,2,5),(0,3,4),(4,3,1),(1,3,5),(5,3,0)],skin[rng.integers(4)])
                if up:
                    for sd in(-1,1):m.add(*tube([p+[sd*.18,h*.9,0],p+[sd*.3,h+.42,-.05]],[.05,.04],4,skin[rng.integers(4)],cap=False))
        return m
    bake('stand',stand(),(),dist=2.5)
    g=M()
    for x in np.arange(-15,15,5):
        for k in range(3):
            c=srgb(['e0403a','f4a828','2a80d8','18a088','8840c8','f0e6d0'][int((x+15)/5+k*2)%6]);z0=-1.2+k*3.4;y=lambda z:9.6-(z+1.2)*.106;n=6
            g.add([[x+.1,y(z0)+.08,z0+.05],[x+4.9,y(z0)+.08,z0+.05],[x+4.9,y(z0+3.3)+.08,z0+3.3],[x+.1,y(z0+3.3)+.08,z0+3.3]],[(0,3,2,1)],c)
    bake('standg',g,(),ao=False,smooth=False)
    m=M();st=srgb('3c3230');gd=srgb('d8a040')
    for sd in(-1,1):
        for a in(-1,1):
            for b in(-1,1):m.add(*tube([(sd*17.2+a*.75,-1,b*.75),(sd*17.2+a*.55,12.6,b*.55)],.11,8,st))
        for k in range(9):
            y=k*1.45;
            for a,b,c,d in ((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)):m.add(*tube([(sd*17.2+a*.7,y,b*.7),(sd*17.2+c*.7,y+1.45,d*.7)],.05,5,st))
        m.add(*boxm([sd*17.2,.35,0],[3.4,1.5,3.4],srgb('b09070')))
    for y in(9.0,12.4):
        for z in(-.6,.6):m.add(*tube([(-17.6,y,z),(17.6,y,z)],.13,8,st))
    for k in range(24):x=-17+k*1.417;m.add(*tube([(x,9,-.6),(x+1.4,12.4,-.6)],.05,5,st));m.add(*tube([(x,12.4,.6),(x+1.4,9,.6)],.05,5,st));m.add(*tube([(x,12.4,-.6),(x,12.4,.6)],.05,5,st))
    bake('gantry',m,(.35,),dist=3,smooth=True)
    # ---------------- the serpent that lives in the temple: a chain of leaps over the road, scaled in stained glass
    T=track.build();w=np.load('w.npz');h=w['h'];gh=lambda x,z:h[int(np.clip(round(z+640),0,1280)),int(np.clip(round(x+640),0,1280))]
    ctl=[(5560,-34,-6),(5572,-24,5),(5584,-8,12.5),(5596,8,12.5),(5608,23,5),(5617,28,-4.5),(5630,24,5),(5644,8,12.8),(5658,-8,12.8),(5672,-23,5),(5682,-28,-4.5),(5694,-24,5),(5706,-10,13),(5716,3,14.5),(5722,11,12.5),(5722,16.5,9.6)]
    P=[]
    for s,l,y in ctl:x=T['x'][s]-T['tz'][s]*l;z=T['z'][s]+T['tx'][s]*l;P.append((x,(w['yb'][s] if y>2 else gh(x,z))+y,z))
    from scipy.interpolate import CubicSpline
    P=np.array(P);tt=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.6)];cs=CubicSpline(tt,P);n=300;q=cs(np.linspace(0,tt[-1],n));l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];q=np.array([np.interp(np.linspace(0,l[-1],n),l,q[:,k]) for k in range(3)]).T;O=q.mean(0).round();q-=O
    u=np.linspace(0,1,n);R=1.75*np.clip(u*9,0.02,1)**.7*(1-.25*u);seg=30;jw=[srgb(c) for c in ('0a8a96','12b890','1a5ac8','6a3ac8','e8a020','e0483a')]
    def sc(t,a,V):
        i=np.round(t*(n-1)).astype(int);j=np.round(a/(2*np.pi)*seg).astype(int);k=((j+(i%2)*0)//1);b=(i//3+(j//3)*2);c=np.array([jw[int((ii*.05+np.sin(ii*.07)*1.2+(jj%4==0)*.7))%4] for ii,jj in zip(i,j)]);e=((i+(j//3%2)*2)%4==0)|(j%3==0);return np.where(e[:,None],c*.30,c*(1.0+.35*((i*7+j*3)%5)[:,None]/5))
    m=M();m.add(*tube(q,R,seg,sc,lambda a,t:1+.035*np.cos(a*10)));bake('serpent',m,(),ao=False,dist=5)
    # spines along the back, belly plates and the head
    m=M();tg=np.gradient(q,axis=0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    for i in range(16,n-6,4):
        up=np.array([0,1.,0]);up=up-tg[i]*(up@tg[i]);
        if np.linalg.norm(up)<.2:continue
        up/=np.linalg.norm(up);s=np.cross(tg[i],up);b=q[i]+up*R[i]*.93;hh=1.35*(.5+.5*np.sin(i*.4)**2)+.4;m.add([b-tg[i]*.55+s*.12,b+tg[i]*.35+s*.12,b+tg[i]*.35-s*.12,b-tg[i]*.55-s*.12,b-tg[i]*.75+up*hh],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],np.array([gd,gd,gd,gd,srgb('ffe2a0')]))
    bake('spines',m,(),ao=False,smooth=False)
    def head(P):
        s=rocks.smin;S=np.c_[np.abs(P[:,0]),P[:,1:]];f=lambda c,r:rocks.ell(np.array(c,float),np.array(r,float))(S);d=s(f([0,.2,1.2],[1.5,1.25,2.2]),f([.35,.35,-1.6],[.85,.55,2.3]),.7);d=s(d,f([1.0,1.0,.3],[.55,.45,1.0]),.35);j=s(f([.3,-1.15,-1.0],[.8,.34,2.2]),f([.6,-.7,1.2],[.7,.8,1.1]),.5);d=s(d,j,.25);d=np.maximum(d,-f([1.32,.95,-.25],[.35,.33,.42]))
        for x,z,l in ((.85,-3.0,1.0),(.95,-2.2,.75),(.98,-1.5,.6)):
            q=np.hypot(S[:,0]-x,S[:,2]-z);yy=-.05-S[:,1];d=np.minimum(d,np.maximum(q-.14*(1-np.clip(yy/l,-.3,1)),np.maximum(-yy-.3,yy-l)))
        for k in range(3):
            a=np.array([.7+.4*k,1.0-.2*k,2.0]);b=a+np.array([.9+.2*k,1.3-.5*k,2.6]);ab=b-a;t=np.clip(((S-a)@ab)/(ab@ab),0,1);d=np.minimum(d,np.linalg.norm(S-a-t[:,None]*ab,axis=1)-.30*(1-t*.93))
        return d
    v,_,_,t=rocks.mesh(head,[-3.6,-2.2,-4.6],[3.6,4,5.6],.13,bed=.0,joint=.0,rough=.05,seed=9,scale=.4);c=np.where((v[:,1:2]<-.55),srgb('e8c070'),srgb('12988e'))*(.75+.5*n3(v*[1,1,1],3.,6)[:,None]);c=np.where((v[:,2:3]>2.1)&(np.abs(v[:,0:1])>.9)|(v[:,1:2]<-.02)&(v[:,1:2]>-1.0)&(np.abs(v[:,0:1])>.7)&(v[:,2:3]<-1),srgb('ffe0a0'),c)
    fw=tg[-1];up=np.array([0,1.,0]);up-=fw*(up@fw);up/=np.linalg.norm(up);rt=np.cross(up,-fw);B=np.c_[rt,up,-fw];m=M();m.add((v*1.35)@B.T+q[-1]+fw*1.6,t.tolist(),c);bake('shead',m,(.2,),ao=False)
    eye=[(np.array([sd*1.32,.95,-.28])*1.35)@B.T+q[-1]+fw*1.6+O for sd in(-1,1)]
    pickle.dump(dict(m=OUT,O=O.tolist(),eye=[e.tolist() for e in eye]),open('assets.pkl','wb'));print(sum(len(l[3]) for L in OUT.values() for l in L))
if __name__=='__main__':build_all()
