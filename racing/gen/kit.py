# building stone pieces in Blender and handing them over as plain arrays: position, normal, ambient shade, colour, near and far
import sys;sys.path.insert(0,'/home/claude/work/bl')
from blk import *
import fast_simplification as fs
class K:
    def __init__(s):s.p=[]
    def add(s,m,c,*xs):
        for x in (xs or (M(),)):
            for y in (x if isinstance(x,list) else [x]):s.p.append((m,y,c))
        return s
col=lambda h:np.array(hexc(h))
def fine(m,e):
    "cut long edges so that shade can vary across a wall"
    bm=bmesh.new();bm.from_mesh(m)
    for _ in range(5):
        L=[q for q in bm.edges if q.calc_length()>e]
        if not L:break
        bmesh.ops.subdivide_edges(bm,edges=L,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=bm.faces);o=bpy.data.meshes.new('f');bm.to_mesh(o);bm.free();return o
def arrays(k,edge=1.6):
    P=[];N_=[];C=[]
    done={}
    for m,x,c in k.p:
        if m.name not in done:
            f=fine(m,edge or 1e9);n=len(f.loops);vi=np.empty(n,int);f.loops.foreach_get('vertex_index',vi);co=np.empty(len(f.vertices)*3,np.float32);f.vertices.foreach_get('co',co);co=co.reshape(-1,3)[vi]
            nr=np.empty(n*3,np.float32);f.corner_normals.foreach_get('vector',nr);nr=nr.reshape(-1,3)
            fn=np.repeat(np.cross(co[1::3]-co[::3],co[2::3]-co[::3]),3,0);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9;nr=np.where(((nr*fn).sum(1)>.80)[:,None],nr,fn);done[m.name]=(co,nr)
        co,nr=done[m.name];A=np.array(x);R=A[:3,:3];p=co@R.T+A[:3,3];q=nr@np.linalg.inv(R);q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9
        if np.linalg.det(R)<0:p=p.reshape(-1,3,3)[:,::-1].reshape(-1,3);q=q.reshape(-1,3,3)[:,::-1].reshape(-1,3)
        P.append(p);N_.append(q);C.append(np.repeat((c if np.ndim(c) else col(c))[None],len(p),0))
    P,N_,C=(np.concatenate(q) for q in (P,N_,C));P=np.c_[P[:,0],P[:,2],-P[:,1]];N_=np.c_[N_[:,0],N_[:,2],-N_[:,1]]
    key=np.c_[np.round(P*400),np.round(N_*12),np.round(C*60)].astype(np.int64);_,f,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);t=inv.ravel().reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];return P[f],N_[f],C[f],t
def shadeao(P,N_,t,rays=26,far=5.,ground=True,extra=None):
    T_=BVHTree.FromPolygons([V(q) for q in P.tolist()]+([V(q) for q in extra[0].tolist()] if extra else []),t.tolist()+((extra[1]+len(P)).tolist() if extra else []));a=[]
    d=[]
    for i in range(rays):z=1-(i+.5)/rays;g=i*2.39996;s=math.sqrt(1-z*z);d.append((s*cos(g),s*sin(g),z))
    d=[V(q) for q in d];tot=sum(q.z for q in d)
    for p,n in zip(P.tolist(),N_.tolist()):
        n=V(n);q=n.to_track_quat('Z','Y');b=V(p)+n*.03;w=0
        for r0 in d:
            r=q@r0;h=T_.ray_cast(b,r,far)[3]
            if ground and r.y<-.05 and b.y/-r.y<(h or far):h=max(.02,b.y/-r.y)
            w+=r0.z*(1 if h is None else (h/far)**.7)
        a.append(min(1,w/tot*1.05))
    return np.array(a)
def simple(P,N_,A,C,t,cnt):
    if len(t)<=cnt:return P,N_,A,C,t
    # weld by place, simplify, then borrow shade and colour from the nearest original
    from scipy.spatial import cKDTree
    _,f,inv=np.unique(np.round(P*60).astype(np.int64),axis=0,return_index=True,return_inverse=True);q=inv.ravel()[t];q=q[(q[:,0]!=q[:,1])&(q[:,1]!=q[:,2])&(q[:,0]!=q[:,2])];p,g=fs.simplify(P[f].astype(np.float32),q.astype(np.int32),target_count=int(cnt),agg=7)
    c=p[g].reshape(-1,3);fn=np.repeat(np.cross(p[g[:,1]]-p[g[:,0]],p[g[:,2]]-p[g[:,0]]),3,0);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9;_,j=cKDTree(np.c_[P,N_*.6]).query(np.c_[c,fn*.6]);key=np.c_[np.round(c*100),np.round(fn*8)].astype(np.int64);_,f2,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);return c[f2],fn[f2],A[j][f2],C[j][f2],inv.ravel().reshape(-1,3)
def finish(k,far=800,edge=1.6,ao=5.,ground=True,extra=None,near=None,lite=None):
    P,N_,C,t=arrays(k,edge);A=shadeao(P,N_,t,far=ao,ground=ground,extra=extra);n=(P,N_,A,C,t)
    if near and len(t)>near:n=simple(*n,near)
    if lite:q=arrays(lite,0);f=(q[0],q[1],shadeao(q[0],q[1],q[3],14,far=ao,ground=ground),q[2],q[3])
    else:f=simple(P,N_,A,C,t,far)
    w=lambda q:(q[0],q[1],q[2],q[4],np.clip(q[3],0,1));print('   ',len(n[4]),len(f[4]),'size',np.ptp(P,axis=0).round(1),flush=True);return [w(n),w(f)]
def look(models,path,res=(520,420)):
    "quick picture of finished pieces, with their shade and colour"
    reset();start();sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.68,.8,1);s=bpy.data.lights.new('s','SUN');s.energy=3.2;link(s,T(rx=.8,rz=.7));cm=bpy.data.cameras.new('c');cm.lens=42;co=link(cm);sc.camera=co;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=res;O=[];F=[]
    mt=bpy.data.materials.new('v');mt.use_nodes=True;nt=mt.node_tree;a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='c';nt.links.new(a.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
    for k,L in models.items():
        p,nn,ao,t,c=L[0];m=bpy.data.meshes.new(k);m.from_pydata(np.c_[p[:,0],-p[:,2],p[:,1]].tolist(),[],t.tolist());q=m.color_attributes.new('c','FLOAT_COLOR','POINT');q.data.foreach_set('color',np.c_[c*ao[:,None],np.ones(len(c))].astype(np.float32).ravel());m.materials.append(mt);O.append(link(m))
    for i,o in enumerate(O):
        for q in O:q.hide_render=q is not o
        W=np.array([v.co for v in o.data.vertices]);c=(W.min(0)+W.max(0))/2;r=np.linalg.norm(np.ptp(W,axis=0))/2;dr=V((.6,-1,.35)).normalized();co.matrix_world=M.Translation(V(c)+dr*r*2.7)@(-dr).to_track_quat('-Z','Y').to_matrix().to_4x4();sc.render.filepath=f'{path[:-4]}_{i}.png';bpy.ops.render.render(write_still=True);F.append(sc.render.filepath)
    from PIL import Image
    n=len(F);c=min(3,n);S=Image.new('RGB',(c*res[0],((n+c-1)//c)*res[1]))
    for i,f in enumerate(F):S.paste(Image.open(f).convert('RGB'),(i%c*res[0],i//c*res[1]))
    S.save(path,quality=88)
