window.FILM=(()=>{
const F=window.FILM||{};Object.assign(F,{fps:30,dark:false,msg:'',busy:false})
if(!F.on){F.on=true
 const nil=()=>{};tick=nil;finish=nil;watchPace=nil;remember=nil;hud=nil;radar=nil;tags=nil;pop=nil;announce=nil;resize=nil;tutCam=nil;mixSound=nil;driveAudio=nil;stepArrow=()=>{aimArrow.visible=false};stepSign=nil
 const fb=flushBends;flushBends=()=>{let c=F.camNow;if(c){cam.position.set(c[0],c[1],c[2]);cam.up.set(Math.sin(c[7]||0),Math.cos(c[7]||0),0);cam.lookAt(c[3],c[4],c[5]);cam.up.set(0,1,0);cam.fov=c[6]||45;cam.aspect=16/9;cam.near=.08;cam.updateProjectionMatrix()}fb()}
 const al=aimLights;aimLights=c=>{al(c);if(F.dark)for(let l of c.lamps){l.glow.visible=l.beam.visible=false;for(let o of l.lenses)o.material=darkLens}}
 const dv0=develop;develop=()=>{let k=frameDt;frameDt=1/60;cars.forEach((c,i)=>{if(c.g.visible)F.mates[i].copy(c.g.matrixWorld).invert();else F.mates[i].makeTranslation(1e5,0,0)});dv0();frameDt=k}
 const il=illuminate;illuminate=()=>{il();for(let c of cars)c.shield.visible=false;accent1.intensity=0}
 const tp=topple;topple=(b,m)=>{if(!F.firm)tp(b,m)}
 // keep every car sharp in the motion blur
 let fs=print9.fragmentShader,a0=fs.indexOf('vec3 b=(car*w).xyz;'),a1=fs.indexOf('vel*=1.-own;');F.shader=[a0>0,a1>a0]
 F.mates=cars.map(()=>new T.Matrix4);print9.uniforms.mates={value:F.mates}
 print9.fragmentShader=fs.slice(0,a0)+'float own=0.;for(int i=0;i<9;i++){vec3 b=(mates[i]*w).xyz;own=max(own,(1.-smoothstep(1.2,1.5,abs(b.x)))*(1.-smoothstep(2.5,2.9,abs(b.z)))*(1.-smoothstep(1.6,2.4,abs(b.y-.7))));}'+fs.slice(a1);print9.fragmentShader=print9.fragmentShader.replace('uniform mat4 iv,pv,car;','uniform mat4 iv,pv,car;uniform mat4 mates[9];');print9.needsUpdate=true
 F.or=Math.random}
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}
F.size=(w,h)=>{sharp=1;ren.setPixelRatio(1);ren.setSize(w,h,false);cam.aspect=w/h}
F.quality=()=>{$('quality').value='auto';glow.on=true;sun.castShadow=true;if(rayMode!==2){rayAuto=false;selectRays(2)}}
const S=k=>cars.find(c=>c.skin===k),fw=a=>[-Math.sin(a),-Math.cos(a)],L=(a,b,t)=>a+(b-a)*t,sm=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)}
// clear stretch of ground: [x,z,a], starting at x,z and running len along a
const block=(x,z,r)=>{for(let o of features)if(o.kind!=='gate'&&Math.hypot(o.x-x,o.z-z)<r+2.5)return true;for(let b of G.builds)if(b!==F.skip&&b.kind!=='leap'&&Math.hypot(b.x-x,b.z-z)<r+(b.brittle?2.5:(span[b.kind]||5)))return true;for(let b of G.builds)if(b.kind==='leap'&&Math.hypot(b.x-x,b.z-z)<r+8)return true;for(let [u,v] of ramps)if(Math.hypot(u-x,v-z)<r+13)return true;return Math.abs(x)>215||Math.abs(z)>215}
F.lane=(len,w,o={})=>{let R=rng(o.s||1),best=null,bs=1e9;for(let k=0;k<5000;k++){let x=(R()-.5)*380,z=(R()-.5)*380,a=o.a!==undefined?o.a+(R()-.5)*(o.da??.5):R()*6.283,[fx,fz]=fw(a),bad=false,lo=1e9,hi=-1e9;for(let t=0;t<=len&&!bad;t+=4){let X=x+fx*t,Z=z+fz*t;if(block(X,Z,w))bad=true;let g=ground(X,Z);lo=Math.min(lo,g);hi=Math.max(hi,g)}if(bad)continue;let s=(hi-lo)*(o.flat??1)+Math.hypot(x,z)*.004;if(s<bs){bs=s;best=[x,z,a]}}return best||[0,46,0]}
F.along=([x,z,a],t,side=0)=>{let [fx,fz]=fw(a);return [x+fx*t-fz*side,z+fz*t+fx*side]}
F.run=(b,len,w)=>{F.skip=b;let best=null,bs=1e9;for(let k=0;k<72;k++){let a=k*pi/36,[fx,fz]=fw(a),x=b.x-fx*len,z=b.z-fz*len,bad=0,lo=1e9,hi=-1e9;for(let t=0;t<len+30;t+=4){let X=x+fx*t,Z=z+fz*t;if(block(X,Z,w))bad++;let g=ground(X,Z);lo=Math.min(lo,g);hi=Math.max(hi,g)}let s=bad*5+(hi-lo);if(s<bs){bs=s;best=[x,z,a]}}F.skip=null;return best}
const put=(c,x,z,a,v,skin=0)=>{c.left=c.panes.length;c.g.visible=c.shade.visible=true;stand(c,x,z,a,v);dress(c,skin);c.turn=0}
const go=(c,dt,top,o={})=>{if(o.boost){c.charge=1;boost(c,dt)}c.v+=Math.max(-24*dt,Math.min((o.boost?26:16)*dt,top-c.v));if(o.turn){c.a+=o.turn*dt;c.turn=-o.turn*.8}}
const orb=(c,ang,r,h,lh=.7,fov=40,ox=0)=>{let a=c.a+ang,x=c.p.x+r*Math.sin(a),z=c.p.z+r*Math.cos(a);return [x,Math.max(c.p.y+h,ground(x,z)+.25),z,c.p.x+ox*Math.cos(a),c.p.y+lh,c.p.z-ox*Math.sin(a),fov]}
const orbA=(p,a,r,h,lh,fov)=>{let x=p.x+r*Math.sin(a),z=p.z+r*Math.cos(a);return [x,Math.max(p.y+h,ground(x,z)+.25),z,p.x,p.y+lh,p.z,fov]}
Object.assign(F,{S,put,go,orb,orbA,sm,L,fw,rng})
F.load=async id=>{let i=realms.findIndex(r=>r.id===id);if(realm.id!==id||!F.ready){loadRealm(i);reset();await arenaReady();F.ready=true}F.quality()}
// draw one shot. each(frame) is called after every drawn picture
F.play=async(s,each,only)=>{
 await F.load(s.r);Math.random=rng(s.seed||77);if(s.hero!==undefined)wear(s.hero);F.dark=false;F.firm=!!s.firm;F.camNow=null
 stage(0);garage=false;BD.remove('garage','home','levels','plan','betting','building');for(let c of cars){c.left=0;c.g.visible=c.shade.visible=false;dress(c,0)}A.left=1
 let X=F.X={hit:0};tut={i:9,t:0,s:{drive(c,dt){s.drive?.(c,dt,X)}}};s.go(X);demo='tutor';run=true;ended=false;elapsedTest=0;lookYaw=lookLift=0
 let N=Math.round(s.d*F.fps),T=0;const adv=dt=>{let n=Math.max(1,Math.ceil(dt*120-1e-6));for(let i=0;i<n;i++){X.t=T;s.step?.(T,X,dt/n);update(dt/n);T+=dt/n;tut.t=T;if(!X.hit&&cooldowns.size)X.hit=T}}
 for(let k=0;k<(s.pre||0)*60;k++)adv(1/60)
 X.t0=T;dv.ready=false;dv.cut=true
 for(let i=0;i<N;i++){let t=i/F.fps,q=typeof s.speed==='function'?s.speed(t,X):(s.speed||1),dt=q/F.fps;if(i)adv(dt);frameDt=dt;X.rt=t;F.camNow=s.cam(t,X);if(!i||!only||only(i)||1)render();await each(i,N);if(i%6===5)await new Promise(r=>{let c=new MessageChannel;c.port1.onmessage=r;c.port2.postMessage(0)})}
 F.camNow=null;run=false}
F.peek=async(ids,k=6,w=480)=>{ids=[].concat(ids);F.busy=true;F.msg='peek';try{let h=w*9/16,C=document.getElementById('peek')||document.createElement('canvas');C.id='peek';C.style.cssText='position:fixed;inset:0;width:100vw;height:100vh;z-index:99999;background:#111;object-fit:contain';document.body.append(C);C.width=w*3;C.height=h*Math.ceil(k*ids.length/3);let g=C.getContext('2d');F.size(w*2,h*2);let n=0
 for(let id of ids){let s=F.shots[id];await F.play(s,async(i,N)=>{for(let j=0;j<k;j++)if(i===Math.round(j*(N-1)/(k-1))){let q=n*k+j;g.drawImage(ren.domElement,(q%3)*w,Math.floor(q/3)*h,w,h);g.fillStyle='#fff';g.font='22px sans-serif';g.fillText(id+' '+(i/30).toFixed(2)+(F.X.hit?' h'+F.X.hit.toFixed(2):''),(q%3)*w+8,Math.floor(q/3)*h+24)}});n++}F.msg='ok'}catch(e){F.msg='ERR '+e.stack}F.busy=false}
F.film=async(ids)=>{F.busy=true;let out=[],t0=performance.now();F.out=F.out||{};try{F.size(1920,1080)
 for(let id of ids){let ch=[],err=null,n=0,E=new VideoEncoder({output:c=>{let b=new Uint8Array(c.byteLength);c.copyTo(b);ch.push(b)},error:e=>err=e});E.configure({codec:'avc1.640033',width:1920,height:1080,bitrate:42e6,framerate:30,hardwareAcceleration:'prefer-hardware',avc:{format:'annexb'},latencyMode:'quality'})
  await F.play(F.shots[id],async(i,N)=>{let f=new VideoFrame(ren.domElement,{timestamp:Math.round(i*1e6/30),duration:33333});E.encode(f,{keyFrame:i===0});f.close();F.msg=id+' '+(i+1)+'/'+N;while(E.encodeQueueSize>3)await new Promise(r=>setTimeout(r,2))});await E.flush();E.close();if(err)throw err;F.out[id]=new Blob(ch)}
 F.msg='filmed '+ids+' in '+((performance.now()-t0)/1000).toFixed(1)+'s'}catch(e){F.msg='ERR '+e.stack}F.busy=false}
F.send=async(url,ids)=>{F.busy=true;try{let names=ids||Object.keys(F.out),head=JSON.stringify(names.map(k=>[k,F.out[k].size]))+'\n';let r=await fetch(url,{method:'PUT',headers:{'Content-Type':'application/zip','If-None-Match':'*'},body:new Blob([head,...names.map(k=>F.out[k])])});F.msg='sent '+r.status}catch(e){F.msg='ERR '+e}F.busy=false}
return F})()
