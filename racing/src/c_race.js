// ================================================================ THE RACE: ten cars, two laps, one canyon
function checkGoals(){}function achStep(){}function watchBet(){}function placeBounty(){}function claimBounty(){}function showGoals(){}
for(let k of TIDS){airs[k]=airs[TRK[k].air];if(!SONGS.includes(k))SONGS.push(k);wallStuff[k]='stone'}function artLoad(){if(artAsked)return;artAsked=true;for(let k of TIDS)artUrl[k]='art/'+k+'.jpg';if(inLevels())showArt()}
const RC={on:true,laps:2,go:0,done:false,order:[],pads:[],haz:[],places:[],wrong:0,pay:[25000,12000,7000,4000,2500,1500,1000,500,250,100],last:0,best:0,said:0}
AIRG=2.7;cam.near=.14;cam.far=1700;cam.updateProjectionMatrix();sun.shadow.camera.far=520;sun.shadow.camera.updateProjectionMatrix()
const rRoad=k=>RW.info.roads[k],rWrap=(i,n)=>((i%n)+n)%n,rN=()=>rRoad(0).n
const mph=v=>Math.round(v*2.237)
function rAt(r,i,lat=0,o=V()){let n=r.n;if(r===rRoad(0))i=rWrap(i,n);else i=clamp(i,0,n-1);let a=Math.floor(i),b=r===rRoad(0)?(a+1)%n:Math.min(n-1,a+1),f=i-a,x=r.x[a]+(r.x[b]-r.x[a])*f,z=r.z[a]+(r.z[b]-r.z[a])*f;return o.set(x-r.tz[a]*lat,0,z+r.tx[a]*lat)}
const rAng=(r,i)=>{i=r===rRoad(0)?rWrap(Math.floor(i),r.n):clamp(Math.floor(i),0,r.n-1);return Math.atan2(-r.tx[i],-r.tz[i])}
// ---------------------------------------------------------------- where everyone is
const mainOf=(r,i)=>r===rRoad(0)?i:rWrap(r.sa+i*r.main/r.n,rN())
function nearest(r,x,z,from,back,ahead){let best=1e9,at=from,n=r.n,loop=r===rRoad(0);for(let i=from-back;i<=from+ahead;i++){let j=loop?rWrap(i,n):i;if(j<0||j>=n)continue;let dx=x-r.x[j],dz=z-r.z[j],d=dx*dx+dz*dz;if(d<best){best=d;at=j}}return [at,Math.sqrt(best)]}
function rPlace(c){ // follow a car round whichever road it has taken
 let q=c.rc,r=rRoad(q.path),x=c.p.x,z=c.p.z,[i,d]=nearest(r,x,z,q.i,14,18),old=mainOf(r,q.i);q.d=d
 if(q.path===0){for(let k=1;k<RW.info.roads.length;k++){let f=rRoad(k),e=rWrap(i-f.sa,rN());if(e>f.main+10&&e<rN()-12)continue;let g=clamp(Math.round(e*f.n/f.main),0,f.n-1);if(e>rN()/2)g=0;let [fi,fd]=nearest(f,x,z,g,60,60);if(fi>3&&fi<f.n-4&&fd<d-1.2){q.path=k;r=f;i=fi;d=fd;if(!c.k&&fi<f.n*.4&&RC.fork!==k){RC.fork=k;announce({crest:'Over the top. Bold.',mine:'The old mine. It was closed for a reason.',causeway:'Round the ruins. Coward’s route, nice view.',lagoon:'The wash. Same distance, more cacti.'}[f.name])}break}}}
 else{let m=rRoad(0),g=Math.round(mainOf(r,i)),[mi,md]=nearest(m,x,z,g,60,60);if(md<d-1.2||i>=r.n-3||i<=1&&md<d+1){q.path=0;r=m;i=mi;d=md}}
 let now=mainOf(r,i),n=rN(),s=now-old;if(s>n/2)s-=n;if(s<-n/2)s+=n;q.i=i;q.total+=s;if(q.path===0)q.total=Math.round((q.total-i)/n)*n+i; // never more or less than where the car really is
 let a=i;q.lat=-(x-r.x[a])*r.tz[a]+(z-r.z[a])*r.tx[a];q.w=r.w[a];q.d=d;q.top=Math.max(q.top,q.total)
 let lap=Math.floor(q.total/n);if(lap>q.lap){q.lap=lap;if(lap>0)rLap(c,lap)}}
function rLap(c,lap){let q=c.rc,t=RC.t-q.at;q.at=RC.t;q.best=q.best?Math.min(q.best,t):t
 if(lap>=RC.laps&&!q.fin){q.fin=RC.t;RC.places.push(c);q.pos=RC.places.length;if(!c.k)rFinish();else if(!RC.done)rFeed(c,'finished '+rNth(q.pos))}
 else if(!c.k){pop(clock9(t),'LAP '+lap+(lap===RC.laps-1?'   ·   ONE TO GO':''),'#5effc0');[523,659,784].forEach((f,i)=>tone(f,f,.3,.14,'sine',i*.07))}}
const rNth=n=>n+(['th','st','nd','rd'][n%100>10&&n%100<14?0:n%10]||'th'),clock9=t=>Math.floor(t/60)+':'+(t%60<10?'0':'')+(t%60).toFixed(2)
function rFeed(c,how){let el=document.createElement('div');el.innerHTML='<b style="letter-spacing:0;color:'+tintOf(c)+'">'+nameOf(c)+'</b><span>'+how+'</span>';let f=$('feed');f.append(el);while(f.children.length>4)f.firstChild.remove();setTimeout(()=>el.remove(),4600)}
function rRank(){let L=[...cars].sort((a,b)=>{let p=a.rc,q=b.rc;if(p.fin||q.fin)return (p.fin||1e9)-(q.fin||1e9);return q.total-p.total});L.forEach((c,i)=>{if(!c.rc.fin)c.rc.pos=i+1});RC.order=L}
// ---------------------------------------------------------------- driving. The same car as the derby, geared for the open road
const topOf=c=>63*trkTop()*(.6+.4*spec(c).speed),boostTop=c=>86*trkTop()*(.65+.35*spec(c).speed)
const turnRate=(c,v)=>Math.min(2.25,(74+40*(spec(c).grip-1))/Math.max(6,Math.abs(v)))*(.8+.2*spec(c).grip)
function playerDrive(c,dt){
 if(RC.done)return raceBrain(c,dt)
 let drifting=handbrake&&Math.abs(c.v)>6,old=forward(c),v=c.v,top=topOf(c),out=c.rc&&c.rc.d>c.rc.w+2.5?1:0
 if(turbo&&key>=0&&v>=0&&boost(c,dt)){let m=boostTop(c);c.v=v<m?Math.min(m,v+dt*40):Math.max(m,v-dt*5)}
 else if(!key){hold=0;c.v=Math.sign(v)*Math.max(0,Math.abs(v)-(2.2+Math.abs(v)*.05)*dt)}
 else if(key*v<0){let s=Math.max(0,Math.abs(v)-48*Math.abs(key)*dt);if(!s)hold=.12;c.v=Math.sign(v)*s}
 else if(hold>0)hold-=dt
 else if(v>top&&key>0)c.v=Math.max(top,v-dt*7)
 else c.v=clamp(v+key*dt*(key>0?31*(1-.74*(Math.max(0,v)/top)**2.2):15),-18,Math.max(top,v))
 if(out&&Math.abs(c.v)>24)c.v-=Math.sign(c.v)*(Math.abs(c.v)-24)*dt*(turbo?.5:1.1)
 let hp9=rSteady(c,dt);c.a-=steer*(1-.85*hp9)*dt*turnRate(c,c.v)*clamp(c.v/5,-1,1)*(drifting?1.55:1)
 if(drifting){let m=old.multiplyScalar(c.v).add(c.slide),dir=forward(c);c.v=m.dot(dir)*Math.exp(-dt*.30);c.slide.copy(m).addScaledVector(dir,-m.dot(dir))}
 c.turn=steer;c.rim.rotation.z=-steer*1.7}
// ---------------------------------------------------------------- rivals: they know the line, brake for corners, pick a fork, go round what is in the way
function raceBrain(c,dt){
 let q=c.rc,r=rRoad(q.path),main=rRoad(0),v=Math.max(0,c.v),L=8+v*.44,i=q.i,me=c.k||9,P=A.rc
 if(q.path===0&&q.fork===undefined||q.path===0&&q.lap!==q.forkLap){q.forkLap=q.lap;q.fork={};for(let k=1;k<RW.info.roads.length;k++)q.fork[k]=rand()<[0,.34,.40,.5,.5][k]}
 // look ahead along the road we mean to be on
 let R=r,j=i+L,lat=q.shift
 if(q.path===0){for(let k=1;k<RW.info.roads.length;k++){if(!q.fork[k])continue;let f=rRoad(k),e=rWrap(i+L-f.sa,main.n);if(e<60&&e>0){R=f;j=e*1.0;break}}}
 else if(j>r.n-2){R=main;j=r.sb+(j-r.n)}
 let k=R===main?rWrap(Math.floor(j),R.n):clamp(Math.floor(j),0,R.n-1),line=R.o[k]*q.trust,w=R.w[k]-2.2
 // traffic, rocks and barriers in the lane
 q.look-=dt;if(q.look<0){q.look=.12;let want=0,near=1e9,my=line+q.shift
  for(let o of cars){if(o===c||!o.rc)continue;let g=o.rc.total-q.total;if(g<1||g>8+v*.5)continue;let rel=v-o.v;if(rel<-2&&g>9)continue;let s=o.rc.lat-q.lat;if(Math.abs(s)<3.0&&g<near){near=g;let room=o.rc.lat>0?-1:1;if(Math.abs(o.rc.lat)<2.5)room=q.side;want=o.rc.lat+room*3.6-line}}
  if(q.path===0)for(let h of RC.haz){let g=rWrap(h.s-i,main.n);if(g>10+v*1.15||g<1)continue;if(Math.abs(h.lat-(line+want))<h.r+2.0&&g<near+20){near=g;let room=h.lat>0?-1:1;want=h.lat+room*(h.r+2.5)-line;break}}
  q.want=want}
 q.shift+=clamp(q.want-q.shift,-dt*7,dt*7);lat=clamp(line+q.shift+q.bias,-w,w)
 let to=rAt(R,j,lat,V()),dx=to.x-c.p.x,dz=to.z-c.p.z,err=Math.atan2(-dx,-dz)-c.a;err=Math.atan2(Math.sin(err),Math.cos(err));let tr=turnRate(c,v)*1.08*dt;if(c.k||RC.done)c.turn=-clamp(err*3,-1,1);c.a+=clamp(err*Math.min(1,dt*9),-tr,tr)*clamp(v/3,.25,1)
 // speed: what the road allows, how good this driver is, and a little mercy or spite depending on where you are
 let vi=R===main?rWrap(Math.floor(i+v*.10+3),main.n):k,cap=(q.path===r?r:R).v[vi]??50,gr={rookie:.84,derby:.935,brutal:1.01}[grade],gap=c.k?q.total-P.total:0,rub=c.k?clamp(1-gap*.0004,.90,1.10):.75,s=gr*q.skill*rub
 let straight=Math.min(R.v[k],R.v[R===main?rWrap(k+70,main.n):Math.min(R.n-1,k+70)])>76,vt=Math.min(cap*(.90+.12*gr)*q.skill,topOf(c)*s)
 if(q.path===0){if(realm.id==='canyon'){if(i>3420&&i<3606)vt=Math.max(vt,60)}else for(let l of RW.info.leaps)if(rWrap(l[0]-i,main.n)<l[3])vt=Math.max(vt,l[4])}
 if(c.burstLeft>0&&Math.abs(err)<.3&&cap>66&&boost(c,dt)){c.burstLeft-=dt;c.v=Math.min(boostTop(c)*Math.min(1,s),c.v+38*dt)}
 else{c.burstLeft=0;if(c.v<vt)c.v+=dt*31*(1-.74*Math.min(1,v/topOf(c))**2.2)*.98;else c.v=Math.max(vt,c.v-dt*(c.v-vt>4?42:12))
  if(straight&&c.charge>.30&&c.coolBoost<=0&&v>25){c.burstLeft=.8+rand();c.coolBoost=3+rand()*5}}
 if(q.d>q.w+3&&c.v>26)c.v-=(c.v-26)*dt
 // nose into something: back out and try again
 if(q.back>0){q.back-=dt;c.v=-9}else if(Math.abs(c.v)<2.5&&RC.t>2){q.jam+=dt;if(q.jam>1.1){q.jam=0;q.back=.8;if(++q.jams>2)rReturn(c)}}else{q.jam=0;if(v>15)q.jams=0}}
// ---------------------------------------------------------------- rock you cannot drive up, and rocks you cannot drive through
const cN=V(),cH=V()
function rWalls(c,dt){
 let s=Math.sin(c.a),q=Math.cos(c.a),sp=Math.sin(c.pitch),sr=Math.sin(c.roll),nx=0,nz=0,deep=0,hx=0,hz=0,n=0,W=RW.N
 for(let i=0;i<8;i++){let lx=[-1.05,1.05,-1.05,1.05,-1.05,1.05,0,0][i],lz=[-2.3,-2.3,2.3,2.3,0,0,-2.5,2.4][i],x=c.p.x+lx*q+lz*s,z=c.p.z-lx*s+lz*q,h=rGround(x,z)-(c.p.y-lz*sp+lx*sr)-.85;if(h<=0)continue
  let k=(clamp(Math.round(z+640),0,W-1)*W+clamp(Math.round(x+640),0,W-1))*4,a=RW.ns[k]/127.5-1,b=RW.ns[k+1]/127.5-1;a*=Math.abs(a);b*=Math.abs(b);let l=Math.hypot(a,b);if(l<.45)continue;nx+=a/l*h;nz+=b/l*h;hx+=x;hz+=z;n++;deep=Math.max(deep,h)}
 if(n)rBump(c,nx,nz,Math.min(.5,deep*.16+.03),hx/n,hz/n,'wall',dt)
 rNave(c,dt);rFence(c,dt)
 let L=RW.solid.get(Math.floor(c.p.x/8)*1000+Math.floor(c.p.z/8));if(L)for(let o of L){if(c.p.y>o.top-.3)continue;for(let e of [-1.45,0,1.45]){let x=c.p.x+e*s,z=c.p.z+e*q,dx=x-o.x,dz=z-o.z,d=Math.hypot(dx,dz),g=o.r+1.12-d;if(g>0){rBump(c,dx/(d||1),dz/(d||1),g+.01,o.x+dx/(d||1)*o.r,o.z+dz/(d||1)*o.r,'rock',dt);break}}}}
function rBump(c,nx,nz,push,hx,hz,what,dt){
 let l=Math.hypot(nx,nz);if(l<1e-4)return;nx/=l;nz/=l;c.p.x+=nx*push;c.p.z+=nz*push;let f=forward(c),vel=f.clone().multiplyScalar(c.v).add(c.slide),into=-(vel.x*nx+vel.z*nz);if(into<=0)return
 let sp9=what==='barrier'?(into<10?1.04:1.42):1.28;vel.x+=nx*into*sp9;vel.z+=nz*into*sp9;let keep=1-Math.min(.35,.006*into);vel.multiplyScalar(keep);c.v=vel.dot(f);c.slide.copy(vel).addScaledVector(f,-c.v);c.slide.y=0
 // the nose is turned along the wall rather than left pressed against it
 let side=f.x*nz-f.z*nx;c.yaw=clamp(c.yaw-Math.sign(side||1)*Math.min(1.5,into*.055),-1.8,1.8)
 if(what==='barrier'&&!c.k&&into>2.5)c.help=Math.max(c.help||0,into>9?1.25:.55)
 if(into<6||worldTime<(wallHits.get(c.k)||0)||c.ghost>worldTime)return;wallHits.set(c.k,worldTime+.5);cH.set(hx,c.p.y+.6,hz);cN.set(nx,0,nz);punch(cH,into*.7,c.firing);{let k=.008*Math.pow(into-5,1.13)/toughness(c)*(c.k?.35:1)*(c.firing?.5:1);c.stress=Math.min(.995,c.stress+k);if(!c.k){hurtFlash=Math.min(1,.25+k*4);if(k>.06)pop('-'+Math.round(k*100)+'% HEALTH','','#ff8a6a')}}let r=hurt(c,cH,into*.22,cN.clone());trim();if(!c.k&&into>14)announce(one(what==='barrier'?['Tires: 1. You: 0.','That is what the barrier is for, technically.','The road was the other bit.']:what==='wall'?(realm.id==='canyon'?['The canyon was here first.','Forty million years old. You hit it anyway.','That wall came out of nowhere, 40 million years ago.']:['That wall is 900 years old. Was.','Stone 1, glass 0.','The wall did not see you either.']):['Rock 1, glass 0.','It was a rock. It is still a rock.','Geology wins again.']))}
function move(c,dt){
 let q=c.rc;if(!q||!RW.ready)return
 if(c.wreck)return
 let px=c.p.x,pz=c.p.z;moveBase(c,dt);if(c.wreck)return;rRoof(c,dt);rWalls(c,dt);waterCar(c,dt);dust9(c,dt)
 if(!(Math.abs(c.p.x)<900&&Math.abs(c.p.y)<900)){c.p.set(px,rGround(px,pz),pz);c.v=0;c.vy=0}
 c.v=clamp(c.v,-22,92)}
const collideBase=collide9
function collide(a,b){if(a.ghost>worldTime||b.ghost>worldTime||a.wreck||b.wreck)return;let u=a.stress,v=b.stress;collideBase(a,b);if(a.stress>u||a.wreck){a.by9=b;a.byT=worldTime}if(b.stress>v||b.wreck){b.by9=a;b.byT=worldTime}}
// ---------------------------------------------------------------- putting a car back on the road
function rReturn(c,why){let q=c.rc,r=rRoad(q.path),i=q.path?clamp(q.i-6,2,r.n-3):rWrap(q.i-6,r.n);if(q.path===0){let hazard=true,g=0;while(hazard&&g++<12){hazard=RC.haz.some(h=>{let e=rWrap(h.s-i,r.n);return e<26});if(hazard)i=rWrap(i-9,r.n)}for(let j of RW.info.jumps){let e=rWrap(j[0]-i,r.n);if(j[1]>4&&e<(RW.info.leaps?70:130))i=rWrap(j[0]-(RW.info.leaps?118:150),r.n)}for(let l of RW.info.leaps||[])if(rWrap(l[0]-i,r.n)<34||rWrap(i-l[0],r.n)<l[1]-l[0])i=rWrap(l[0]-l[3],r.n);if(i>RW.info.ford[0]-10&&i<RW.info.ford[1]+10)i=RW.info.ford[0]-24}
 let lat=clamp(r.o[i]*.6+(c.k%3-1)*2,-r.w[i]+3,r.w[i]-3),p=rAt(r,i,lat),was=c.charge,keep=c.stress;dropWork(c);freshen(c,p.x,p.z,rAng(r,i));c.wreck=false;c.charge=was;c.slide.set(0,0,0);c.yaw=0;c.v=14;c.ghost=worldTime+2;if(why)c.stress=Math.min(.6,keep);let t=q.total,m9=rN(),b9=mainOf(r,i)-mainOf(r,q.i);if(b9>m9/2)b9-=m9;if(b9<-m9/2)b9+=m9;q.i=i;q.total=t+b9;q.jam=q.jams=0;q.back=0;q.off=0;q.shift=0;q.want=0;if(!c.k)camSnap=true}
function rStep(dt){
 if(!RW.ready||!cars[0].rc)return;RC.t+=dt
 for(let c of cars){let q=c.rc;if(c.wreck){if(c.seen9!==c.wreckAt){c.seen9=c.wreckAt;if(worldTime-(c.byT??-9)<2.5)rCredit(c,c.by9)}if(worldTime-(c.wreckAt||0)>(c.k?1.9:1.5)){if(!c.k)announce(one(['Glued back together. Mostly.','Fresh glass. Try to keep this one.','New car smell. Same driver, sadly.']));rReturn(c)}continue}
  rPlace(c)
  if(realm.id==='canyon'?q.path===0&&q.i>3560&&q.i<3720&&c.p.y<48:rDown(c)){q.fell=(q.fell||0)+dt;if(q.fell>.55){q.fell=0;if(!c.k)announce(one(realm.id==='canyon'?['The canyon wins. It usually does.','More speed next time. Much more.','Gravity: undefeated.']:['Wrong road. Right idea.','More speed next time. Much more.','That lane was for other people.']));rReturn(c,'fell')}continue}else q.fell=0
  if(!c.k&&!RC.done){if(q.top>q.mark+4||Math.abs(c.v)>9){q.mark=q.top;q.still=0}else if(key&&(q.still+=dt)>4){q.still=0;announce('Let’s pretend that didn’t happen');rReturn(c)}}
  c.stress=Math.max(0,c.stress-dt*.004)
  if(q.d>q.w+13||q.total<q.top-260){q.off+=dt;if(q.off>1.4){if(!c.k)announce(one(['Wrong bit of desert.','That was scenery, not track.','Nice detour. Back you go.']));rReturn(c,'lost')}}else q.off=0
  if(c.air&&!q.up){q.up=c.p.y}else if(!c.air)q.up=0
  // over a gap at a decent speed: the air holds you up just enough to reach the other side
  if(c.air&&c.v>26&&RW.info.nave)for(let k=0;k<3;k++){let l=RW.info.leaps[k],e=rWrap(q.i-l[0],rN());if(e<l[1]-l[0]+4){let r=rRoad(0),j=rWrap(l[1]+4,rN()),y=l[5]??=ground(r.x[j],r.z[j]);if(c.p.y<y+2.4&&c.p.y>y-2.5&&c.vy<1)c.vy=Math.min(3.5,c.vy+34*dt)}}
  // a quiet push up the ramp for anyone who is at least trying
  for(let l of RW.info.leaps||[]){let e=rWrap(l[0]-q.i,rN());if(e<62&&!c.air&&c.v>(c.k?22:7)&&(c.k||key>=0)&&c.v<l[4]&&Math.cos(c.a-rAng(rRoad(0),q.i))>.7)c.v=Math.min(l[4],c.v+(c.k?46:62)*dt)
   // lined up with the hole in the wall, gently
   if(RW.info.nave&&l===RW.info.leaps[3]&&e<62&&!c.air&&c.v>7){let r=rRoad(0),x=q.lat;if(Math.abs(x)>2.6){let m=-Math.sign(x)*Math.min(7,(Math.abs(x)-2.6)*3)*dt;c.p.x-=r.tz[q.i]*m;c.p.z+=r.tx[q.i]*m}let g=rAng(r,q.i)-c.a;g=Math.atan2(Math.sin(g),Math.cos(g));if(Math.abs(g)<1)c.a+=clamp(g,-1.4*dt,1.4*dt)}}
  for(let p of RC.pads){if(p.path!==q.path)continue;let d=Math.abs(p.i-q.i);if(d<4&&Math.abs(q.lat-p.lat)<3.1&&!c.air&&worldTime>(q.pad||0)){q.pad=worldTime+.7;c.v=Math.max(c.v,boostTop(c)*.98);c.charge=Math.min(1,c.charge+.3);c.glowTime=worldTime;if(!c.k){tone(180,900,.5,.24,'sawtooth');tone(700,2400,.35,.16,'noise');pop('BOOST','','#5fe6ff')}}}}
 rAgain();stepGlassUp(dt);stepWetLens(dt);let pos9=cars.map(c=>c.rc.pos);rRank();if(RC.t>5)cars.forEach((c,i)=>{let g=pos9[i]-c.rc.pos;if(g>0&&!c.wreck&&!c.rc.fin&&worldTime>(c.pass9||0)){c.pass9=worldTime+1.5;c.charge=Math.min(1,c.charge+(c.k?.07:.16)*Math.min(g,2));if(!c.k){c.gainUntil=worldTime+.9;RC.passed=(RC.passed||0)+1;if(RC.passed%3===1)announce(one(['Overtake. Have some boost.','Passed them. Boost for your trouble.','They saw your taillights. +Boost.']))}}});if(RC.done)return
 let q=A.rc;if(q.pos!==RC.last){let up=q.pos<RC.last;if(RC.last&&RC.t>5&&RC.t-RC.said>1.2){RC.said=RC.t;tone(up?620:330,up?930:220,.16,.10,'triangle')}RC.last=q.pos;let b=$('rcPos');b.classList.remove('up','down');void b.offsetWidth;b.classList.add(up?'up':'down')}
 let r=rRoad(q.path),f=forward(A),w=f.x*r.tx[q.i]+f.z*r.tz[q.i];RC.wrong=w<(RC.wrong>.3?.25:-.15)&&RC.t>1.5?RC.wrong+dt:0
 if(A.air&&A.flight>.9&&!A.told){A.told=true}else if(!A.air&&A.told){A.told=false;let t=A.lastFlight;pop(t.toFixed(1)+' s','AIRTIME','#ffd070')}}
// ---------------------------------------------------------------- start and finish
function gridOf(slot,n){if(!RW.ready)return [0,0,0];let r=rRoad(0),k=slot===0?7:slot<=7?slot-1:slot,i=rWrap(-10-k*7,r.n),p=rAt(r,i,k%2?4.2:-4.2);return [p.x,p.z,rAng(r,i)]}
function rSetup(){let n=rN();RC.t=0;RC.done=false;RC.places=[];RC.last=0;RC.wrong=0;RC.fork=0;RC.said=0
 cars.forEach((c,j)=>{let k=c.k===0?7:c.k<=7?c.k-1:c.k;c.ghost=0;c.wreck=false;c.charge=.5;c.coolBoost=1+rand()*3;c.burstLeft=0;c.rc={path:0,i:rWrap(-10-k*7,n),total:-10-k*7,top:-200,lap:-1,lat:0,w:13,d:0,at:0,best:0,fin:0,pos:k+1,shift:0,want:0,look:rand()*.1,side:rand()<.5?-1:1,bias:(rand()-.5)*2.4,trust:.72+.26*rand(),skill:1+(rand()-.5)*.05-(j%5)*.004,back:0,jam:0,jams:0,off:0,mark:-200,still:0,fell:0}});rRank()}
// the smallest box round the circuit, for the maps
const rBox=()=>RW.box?.id===realm.id?RW.box:(RW.box=Object.assign((r=>{let a=1e9,b=1e9,c=-1e9,d=-1e9;for(let i=0;i<r.n;i+=5){a=Math.min(a,r.x[i]);c=Math.max(c,r.x[i]);b=Math.min(b,r.z[i]);d=Math.max(d,r.z[i])}return [a,b,c,d]})(rRoad(0)),{id:realm.id}))
// under a leap: somebody did not make it across
const rDown=c=>{let N=RW.info.nave;if(N&&Math.abs(c.p.x-N[0])<24&&c.p.z>N[2]-1&&c.p.z<RW.info.lipz-4&&c.p.y<N[1]+3&&!(c.rc.i>RW.info.leaps[3][1]))return true;for(let l of RW.info.leaps||[])if(rWrap(c.rc.i-l[0],rN())<l[1]-l[0]&&c.p.y<l[2])return true;return false}
// draw it once from several places before the curtain goes up, so that nothing has to be prepared mid-race
async function rWarm(){let r=rRoad(0),T9=tone;RW.warm=true;tone=()=>{};garage=false;let step=k=>{loadBar(.62+.36*k);return pause9(0)},draw=()=>{try{frameDt=.016;followSun();stepHerds(.5);stepGround();stepStats();dv.cut=true;expose();develop()}catch(e){console.warn('warm',e.message)}}
 try{await Promise.all(['racee',realm.id==='bamboo'&&'raceg'].filter(v=>v).map(k=>rPack(k).catch(()=>0)));await pause9(30)
  // set everything off once behind the curtain: smash one of each thing, hit a car, boost, splash
  let p0=rAt(r,60),kinds={};A.p.set(p0.x,ground(p0.x,p0.z),p0.z);if(GU.L)glassUp({x:p0.x,y:A.p.y,z:p0.z+6},A,12);for(let b of G.builds){let k=b.r9||b.name;if(kinds[k])continue;kinds[k]=1;try{if(b.brittle)shatterProp(b,8,8,V(b.x,b.y+1,b.z));else topple(b,false)}catch{}}
  for(let c of cars)if(c.k<3){c.firing=true;c.shield.visible=true}draw();await step(.1);for(let c of cars)c.firing=false
  for(let c of [cars[3],cars[4]]){c.v=20;for(let i=0;i<4;i++)hurt(c,c.g.localToWorld(V(i%2?.6:-.6,.6,i<2?-2.1:2)),22,forward(c).negate())}
  for(let i=0;i<14;i++){worldTime+=.016;smash(.016);stepWrecks(.016);stepGlassUp(.016)}wetDrop();draw();await step(.2)
  // then draw every single thing there is, hidden or not, so that the graphics card has met it before the race does
  let keep=[],skip=new Set([tracks,landMesh]),go=o=>{if(skip.has(o))return;keep.push([o,o.visible,o.frustumCulled,o.count]);o.visible=true;o.frustumCulled=false;if(o.isInstancedMesh&&!o.count)o.count=1;for(let q of o.children)go(q)};
  let lights=[];scene.traverse(o=>{if(o.isLight)lights.push([o,o.visible])});for(let o of scene.children)go(o);for(let [o,v] of lights)o.visible=v;let raw=()=>{sun.shadow.needsUpdate=true;for(let q of SL.l)q.l.shadow.needsUpdate=true;let t=ren.getRenderTarget();ren.setRenderTarget(hdr);try{ren.render(scene,cam)}catch(e){console.warn('warm',e.message)}ren.setRenderTarget(t)};let D9=[],g9=new T.BoxGeometry(.02,.02,.02);t9=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);t9.needsUpdate=true;for(let sd of [0,1,2,3,4,5])for(let kd of [0,1,2]){let m=new T.MeshStandardMaterial(sd>2?{side:sd-3,map:t9,alphaTest:.5}:{side:sd}),o=kd?new T.InstancedMesh(g9,m,1):new T.Mesh(g9,m);if(kd===2)o.setColorAt(0,new T.Color(1,1,1));o.castShadow=true;o.frustumCulled=false;o.position.copy(A.p);o.position.y+=.5;scene.add(o);D9.push(o)}
  raw();await step(.4);raw();for(let o of D9){o.removeFromParent();o.material.dispose();o.dispose?.()}g9.dispose();t9.dispose();await step(.45);for(let [o,v,f,n] of keep){o.visible=v;o.frustumCulled=f;if(n!==undefined)o.count=n}
  for(let k=0;k<8;k++){let i=Math.floor(k/8*r.n),p=rAt(r,i),q=rAt(r,i+12);A.p.set(p.x,ground(p.x,p.z),p.z);cam.position.set(p.x,ground(p.x,p.z)+3,p.z);cam.lookAt(q.x,ground(q.x,q.z)+1.5,q.z);cam.updateMatrixWorld();draw();await step(.5+k/16)}
  // and a dress rehearsal of the first few seconds: the pack sets off, bumps and boosts, unseen
  resetRace();RC.done=true;for(let i=0;i<48;i++){for(let k=0;k<8;k++)update(1/120);if(i===10||i===24)for(let c of cars)if(c.k<4){c.charge=1;boost(c,.02)}if(i%2)draw();if(i%12===11)await step(.9+i/480)}
 }catch(e){console.warn('warm',e.message)}finally{tone=T9;garage=true;GU.L.length=0;WL9.L=[];messageTime=0;$('notice').textContent='';shake=0}}
function resetRace(){WL9.L=[];WL9.in=WL9.due=0;reset();if(RW.ready)rSetup()}
function launch(){
 closeBet();tryOn=null;if(cars.length<MOST){let L=cars.map(c=>c.skin);while(L.length<MOST)L.push(Math.floor(rand()*9));lineup(L)}dress(A,wearing(A.skin));dressRivals();let was=garage;dv.cut=true;lookYaw=lookLift=0;document.activeElement?.blur?.();toolStart();resetRace();BD.remove('plan','levels','home')
 let f=forward(A);introEye=A.p.clone().addScaledVector(f,34).add(V(-9,9,0));introLook=A.p.clone().addScaledVector(f,-14).add(V(0,1,0));count=3;run=true;garage=false;$('go').textContent='Pause';startSound();mixSound();render()}
function countdown(dt){let was=Math.ceil(count);count=Math.max(0,count-dt);let now=Math.ceil(count);worldTime+=dt
 if(was!==now||!$('tally').textContent){$('tally').textContent=now||'';if(now)tone(330,330,.16,.3,'triangle');else{tone(660,660,.5,.34,'triangle');tone(990,990,.5,.2,'triangle');announce(one(['Go! Second place is just the first loser.','Go! They all have a head start on you. Rude.','Go! Red means faster, right?']))}}}
function rFinish(){RC.done=true;let q=A.rc,p=q.pos,win=Math.round(RC.pay[p-1]*bfPay[grade]/10)*10;memory.bank+=win;memory.races=(memory.races||0)+1;let key=realm.id+'/'+grade,old=memory.best[key]||0,rec=!old||q.fin<old;if(rec)memory.best[key]=+q.fin.toFixed(2);let bl=memory.best[realm.id+'Lap']||0,lr=!bl||q.best<bl;if(lr)memory.best[realm.id+'Lap']=+q.best.toFixed(2);remember()
 cinema=0;orbitStart=Math.atan2(cam.position.x-A.p.x,cam.position.z-A.p.z);turbo=handbrake=false;key=steer=0;document.body.classList.add('cinema')
 $('state').textContent=p===1?'WINNER':'FINISHED';$('time').textContent=realm.name.toUpperCase()+'   •   '+grades[grade].name.toUpperCase()+'   •   '+clock9(q.fin)
 $('quip').textContent=one(p===1?['You beat nine imaginary people. Tell everyone.','First. The trophy is imaginary. The glory is too.','Won it. Now do it without touching every wall.']:p<=3?['A podium. The small, wobbly part of it.','So close. You could smell the winner’s exhaust. You did, actually.']:p<=6?['Solidly average. Your parents would shrug.','Mid-pack. The beige of motorsport.']:['Somebody has to be back there.','You drove the scenic route. All of it.','The rivals sent a postcard.'])
 endCard(p,q,win);$('ride').hidden=true;score.pause()
 if(p<=3)[330,415,494,660].forEach((f,i)=>tone(f,f,1,.25,'triangle',i*.14));else tone(380,44,2,.19,'triangle')}
function finish(){}
function movieCam(){let t=Math.min(1,cinema/3.9),m=t*t*(3-2*t),a=orbitStart+m*2.3,R=7+5*Math.exp(-t*12)+1.5*m,x=A.p.x+R*Math.sin(a),z=A.p.z+R*Math.cos(a);cam.position.set(x,Math.max(ground(x,z)+1,A.p.y+1.5+3*Math.exp(-t*12)+1.8*m),z);cam.lookAt(A.p.clone().add(V(0,.9,0)))}
addEventListener('keydown',e=>{if(e.code==='KeyR'&&run&&!garage&&!RC.done&&count<=0&&!e.repeat&&A.rc&&RC.t>3)rReturn(A)});$('again').onclick=()=>launch();$('pRestart').onclick=()=>{if(isPaused()){launch();focusOn(null)}}
// ---------------------------------------------------------------- the way in: car, skin, how mean the others are, go
function openLevels(){if(!garage)return;closeStore(1);if(tryOn!==null){tryOn=null;showGarage()}pick=Math.max(TR0,realms.indexOf(realm));gradeSet=true;BD.add('levels','plan');BD.remove('home');purses();showGrades();artLoad();showArt();rBrief();focusOn($('lvNext'))}
function closeLevels(){BD.remove('plan','levels');openGarage();openStore();focusOn($('skNext'))}
function levelsGo(){startRace()}
async function startRace(){if(starting)return;starting=true;try{startSound();if(!RW.ready||!RW.warm||realm!==realms[pick]){loadShow(pick,one(TRK[realms[pick].id].wait||['Unfolding a desert','Raking the sand','Warming the rocks']));await pause9(80);loadBar(.15);let j=loadRealm(pick);loadBar(.35);await j;loadBar(.8);reset();garage=true;await rWarm();loadBar(1);remember();loadHide()}launch()}catch(e){console.error('start',e);loadHide()}finally{starting=false}}
grades.rookie.note='Polite, slow, easily confused by corners. Good for the ego.';grades.derby.note='They race properly. You may have to as well.';grades.brutal.note='They know every apex and none of your feelings.'
$('grades').innerHTML=Object.entries(grades).map(([g,o])=>'<button data-g='+g+'>'+rosette(gradeArt[g],{rookie:6,derby:8,brutal:12}[g])+'<b>'+o.name+'</b><span>'+o.note+'</span></button>').join('')
$('hSolo').onclick=()=>{BD.remove('home');showGarage();focusOn($('launch'))};$('hSolo').innerHTML='Race<small>Nine rivals. Three tracks. No brakes, ideally.</small>';$('lvBack').onclick=()=>closeLevels();$('lvNext').onclick=()=>levelsGo();$('toGarage').onclick=()=>openGarage();$('pRestart').textContent='Restart race';startTutor=f=>f&&f()
{let st=document.createElement('style');st.textContent=`#playOnline,#gTrophies,#hHow,#endArena,#pArena,#carsBox,#scoreBox,#radar,#lvPlan>section:first-child,#gPurse{display:none!important}
#rcHud{position:fixed;inset:0;pointer-events:none;z-index:6;opacity:0;transition:opacity .4s;font-family:'Barlow Condensed',Barlow,system-ui;font-style:italic;font-weight:800;color:#fff;text-shadow:0 2px 10px #0009,0 1px 2px #000b}body.racing:not(.cinema) #rcHud{opacity:1}
#rcPos{position:absolute;left:max(26px,2.2vw);top:max(18px,2vh);display:flex;align-items:flex-start;line-height:.82;font-size:clamp(76px,13vh,150px);letter-spacing:-.03em}#rcPos b{font-weight:800;background:linear-gradient(170deg,#fff 20%,#ffd86a 55%,#ff8a3c 90%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 3px 8px #000a);padding-right:.09em}#rcPos i{font-size:.30em;margin:.12em 0 0 .02em;line-height:1}#rcPos small{display:block;font-size:.72em;opacity:.75;margin-top:.2em}#rcPos.up{animation:rcu .5s}#rcPos.down{animation:rcd .45s}@keyframes rcu{0%{transform:scale(1.45) rotate(-4deg);filter:brightness(1.7)}100%{transform:none}}@keyframes rcd{0%{transform:translateY(14px) scale(.86);filter:saturate(.3)}100%{transform:none}}
#rcLap{position:absolute;right:max(26px,2.2vw);top:max(18px,2vh);text-align:right;font-size:clamp(30px,4.6vh,50px);line-height:1}#rcLap small{display:block;font-size:.5em;opacity:.85;margin-top:.22em;font-variant-numeric:tabular-nums;font-weight:700}
#rcHud b,#rcHud small,#rcHud i,#rcHud span,#rcHud em,#rcHud u{letter-spacing:normal;font-family:inherit;font-style:inherit;font-weight:800;color:inherit;margin-left:0}#rcPos b{color:transparent;font-size:1em;text-shadow:none}#rcHud i{background:none;border:0;width:auto;height:auto;box-shadow:none;border-radius:0;display:block}#rcMap{position:absolute;right:max(20px,1.8vw);bottom:84px;width:clamp(150px,27vh,270px);height:clamp(150px,27vh,270px);filter:drop-shadow(0 2px 8px #0009)}
#rcWho{position:absolute;left:max(28px,2.3vw);top:calc(max(18px,2vh) + clamp(76px,13vh,150px)*.98);font-size:clamp(15px,1.95vh,20px);line-height:1.34;font-weight:700}#rcWho div{display:flex;gap:.5em;opacity:.86}#rcWho div.me{opacity:1;color:#ffe08a}#rcWho em{font-style:inherit;opacity:.7;min-width:1.4em;text-align:right}#rcWho u{text-decoration:none;opacity:.7;margin-left:auto;padding-left:.9em;font-variant-numeric:tabular-nums}
#rcWrong{position:absolute;left:50%;top:30%;transform:translate(-50%,-50%) rotate(-3deg);font-size:clamp(40px,8vh,92px);color:#ff4f5e;opacity:0;transition:opacity .2s}#rcWrong.on{opacity:1}
@media(max-height:560px){#rcMap{width:120px;height:120px;bottom:auto;top:74px}#rcWho{display:none}}`;document.head.append(st)
 let h=document.createElement('div');h.id='rcHud';h.innerHTML='<div id=rcPos><b>8</b><i>th<small>of 10</small></i></div><div id=rcWho></div><div id=rcLap><span>LAP 1/2</span><small>0:00.00</small></div><canvas id=rcMap width=540 height=540></canvas><div id=rcWrong>WRONG WAY</div>';document.body.append(h)}
let mapBase=null;function mapDraw(){let cv=$('rcMap'),c=cv.getContext('2d'),B=rBox(),S=500/Math.max(B[2]-B[0],B[3]-B[1]),f=(x,z)=>[270+(x-(B[0]+B[2])/2)*S,270+(z-(B[1]+B[3])/2)*S]
 if(!mapBase){mapBase=document.createElement('canvas');mapBase.width=mapBase.height=540;let g=mapBase.getContext('2d');g.lineJoin=g.lineCap='round';let path=r=>{g.beginPath();for(let i=0;i<r.n;i+=4)g.lineTo(...f(r.x[i],r.z[i]));if(r===rRoad(0))g.closePath();else g.lineTo(...f(r.x[r.n-1],r.z[r.n-1]))}
  g.save();g.beginPath();for(let k=0;k<=60;k++){let a=k/60*6.283;}g.restore();for(let [w,col] of [[17,'#0a0f1ecc'],[9,'#fff']])for(let i=RW.info.roads.length-1;i>=0;i--){path(rRoad(i));g.lineWidth=w*(i?.8:1);g.strokeStyle=w<10&&i?'#9fb4d8':col;g.stroke()}
  if(RW.info.ford[0]>=0){g.lineWidth=9;g.strokeStyle='#38c8e8';g.beginPath();for(let i=RW.info.ford[0];i<RW.info.ford[1];i+=4)g.lineTo(...f(rRoad(0).x[i],rRoad(0).z[i]));g.stroke()}let [x,z]=f(RW.start[0],RW.start[1]);g.fillStyle='#ff4f5e';g.fillRect(x-3,z-11,6,22)}
 c.clearRect(0,0,540,540);c.drawImage(mapBase,0,0);for(let i=cars.length-1;i>=0;i--){let q=cars[i],[x,z]=f(q.p.x,q.p.z);c.beginPath();c.arc(x,z,q.k?9:13,0,7);c.fillStyle=q.k?tintOf(q):'#ffd24a';c.fill();c.lineWidth=q.k?3:5;c.strokeStyle=q.k?'#0a0f1e':'#fff';c.stroke()}}
let hudT=0;function radar(){if(garage||!RW.ready||!A.rc||ended||cinema>=0)return;let q=A.rc,p=$('rcPos'),set=(e,v)=>{if(e.textContent!==v)e.textContent=v};set(p.firstChild,''+q.pos);set(p.children[1].firstChild,rNth(q.pos).slice((''+q.pos).length));set(p.querySelector('small'),'of '+cars.length)
 let L=$('rcLap');set(L.firstChild,'LAP '+clamp(q.lap+1,1,RC.laps)+'/'+RC.laps);set(L.lastChild,clock9(RC.t)+(q.best?'   best '+clock9(q.best):''));$('rcWrong').className=RC.wrong>1&&run?'on':'';mapDraw()
 if((hudT-=frameDt)<0){hudT=.25;let i=q.pos-1,a=clamp(i-2,0,cars.length-5),v=Math.max(15,A.v);$('rcWho').innerHTML=RC.order.slice(a,a+5).map((c,j)=>{let g=(c.rc.total-q.total)/v;return '<div'+(c===A?' class=me':'')+'><em>'+(a+j+1)+'</em><span>'+(c===A?'You':nameOf(c))+'</span>'+(c===A?'':'<u>'+(g>0?'+':'−')+Math.abs(g).toFixed(1)+'</u>')+'</div>'}).join('')}}
// ---------------------------------------------------------------- once the land is there
function rReady(){let I=RW.info,r=rRoad(0);RC.laps=I.laps||2;RC.pads=(I.pads||rPads).map(([path,i,lat])=>({path,i,lat}));for(let [s,q] of I.obst||[])RC.haz.push({s,lat:q,r:1.3});for(let s of I.solid){let [i,d]=nearest(r,s[0],s[1],0,0,r.n-1),lat=-(s[0]-r.x[i])*r.tz[i]+(s[1]-r.z[i])*r.tx[i];if(Math.abs(lat)<r.w[i]+s[2]-1&&s[2]<4)RC.haz.push({s:i,lat,r:s[2]})}for(let [s,q] of I.glass)RC.haz.push({s,lat:q,r:3.2});RC.haz.sort((a,b)=>a.s-b.s);{let g=garage;resetRace();if(g){garage=true;openHome()}}}
const rPads=[[0,235,-4],[0,1235,4],[0,2470,-4],[0,3468,-6],[0,3468,0],[0,3468,6],[0,4215,0],[0,5545,-5],[0,5545,5],[0,6860,4],[0,7230,-4],[1,60,0],[2,80,0],[3,120,-4],[3,300,4],[4,130,3]]
