import t,sys,time
views=eval(sys.argv[1]);W,H=(int(v) for v in (sys.argv[2] if len(sys.argv)>2 else '800x450').split('x'))
JS="""async([i,x,z,up,yaw,pit,fov])=>{garage=false;run=false;cinema=-1;A.p.set(x,ground(x,z),z);cam.fov=fov||55;cam.updateProjectionMatrix();cam.position.set(x,ground(x,z)+up,z);cam.rotation.set(pit,yaw,0,'YXZ');cam.updateMatrixWorld();for(let c of cars)c.g.visible=c.shade.visible=false;worldTime+=3;frameDt=.3;document.querySelectorAll('body>*:not(canvas)').forEach(e=>{e.style.visibility='hidden'});let n0=performance.now();for(let k=0;k<3;k++){followSun();stepHerds(.5);stepGround();expose();develop()}let g=ren.getContext();g.finish();return [ren.info.render.triangles,ren.info.render.calls,Math.round(performance.now()-n0),g.getError()]}"""
def f(p):
    t0=time.time();p.evaluate("()=>{window.render0=render;render=()=>{}}")
    p.wait_for_function("RW.ready",timeout=80000,polling=300);print('ready %.0f'%(time.time()-t0),flush=True)
    p.wait_for_function("skyU.pano.value",timeout=60000,polling=300)
    for v in views:
        print(v,p.evaluate(JS,v),flush=True);p.screenshot(path='/tmp/v%d.png'%v[0],timeout=60000)
t.go(f,W,H)
