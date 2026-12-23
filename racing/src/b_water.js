// ================================================================ the lake
// Real shallow-water flow on a half-metre grid: every cell holds an amount of water and pushes it to its neighbours. Waves run slower in
// the shallows, climb the beach, bounce off the banks and meet each other. Cars shove aside exactly the water their bodies take up.
const WA={dx:.5,nx:0,nz:0,x0:0,z0:0,g:null,d:null,u:null,w:null,f:null,b0:null,list:[],row:null,mesh:null,tex:null,buf:null,acc:0,calm:true,spray:[],on:false}
function waterUp(){if(!RW.info.lake)return sprayUp();
 let [x0,z0,W,D]=RW.info.lake,L=RW.WL,nx=WA.nx=W/WA.dx+1,nz=WA.nz=D/WA.dx+1,n=nx*nz;WA.x0=x0;WA.z0=z0;for(let k of ['g','d','u','w','f','b0'])WA[k]=new Float32Array(n);WA.row=[];WA.wet=0
 for(let j=0;j<nz;j++){let a=nx,b=-1;for(let i=0;i<nx;i++){let k=j*nx+i,g=WA.g[k]=rGround(x0+i*.5,z0+j*.5)-L,e=i<2||j<2||i>nx-3||j>nz-3;if(e)WA.g[k]=Math.max(g,2);else if(g<.75){a=Math.min(a,i);b=i}if(!e&&g<0){WA.d[k]=-g;WA.wet++}}WA.row.push([Math.max(1,a-2),Math.min(nx-2,b+2)])}
 WA.buf=new Float32Array(n*2);let t=WA.tex=new T.DataTexture(WA.buf,nx,nz,T.RGFormat,T.FloatType);t.minFilter=t.magFilter=T.NearestFilter;t.needsUpdate=true
 let st=PHONE||$('quality').value==='fast'?2:1,P=[],I=[],id=new Int32Array(n).fill(-1),add=k=>{if(id[k]<0){id[k]=P.length/3;P.push(x0+(k%nx)*.5,L,z0+Math.floor(k/nx)*.5)}return id[k]}
 for(let j=0;j<nz-st;j+=st)for(let i=0;i<nx-st;i+=st){let k=j*nx+i;if(Math.min(WA.g[k],WA.g[k+st],WA.g[k+st*nx],WA.g[k+st*nx+st])>.5)continue;let a=add(k),b=add(k+st),c=add(k+st*nx),d=add(k+st*nx+st);I.push(a,c,b,b,c,d)}
 let g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(new Float32Array(P.length).map((v,i)=>i%3===1?1:0),3));g.setIndex(I)
 let m=new T.MeshStandardMaterial({color:0xffffff,roughness:.04,metalness:0,envMapIntensity:1.15,transparent:true,depthWrite:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor})
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,{wDeep:{value:L},wS:{value:t},gNz:{value:gNz},wT:rU.rTime,wO:{value:new T.Vector4(x0,z0,nx,nz)}})
  let GL=`uniform highp sampler2D wS;uniform float wDeep;uniform sampler2D gNz;uniform float wT;uniform vec4 wO;varying vec3 wP;
  float wn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return textureLod(gNz,(i+f+.5)/64.,0.).r;}
  vec2 wA(ivec2 i){return texelFetch(wS,clamp(i,ivec2(0),ivec2(wO.zw)-1),0).rg;}
  vec2 wAt(vec2 p){vec2 q=(p-wO.xy)*2.;ivec2 i=ivec2(floor(q));vec2 f=q-vec2(i);return mix(mix(wA(i),wA(i+ivec2(1,0)),f.x),mix(wA(i+ivec2(0,1)),wA(i+1),f.x),f.y);}
  vec3 wG(vec2 p){vec2 q=(p-wO.xy)*2.-.5;ivec2 i=ivec2(floor(q));vec2 f=q-vec2(i);vec2 g=vec2(0.);float fo=0.;vec2 a0=.5*(1.-f)*(1.-f),a1=.5+f*(1.-f),a2=.5*f*f,d0=f-1.,d1=1.-2.*f,d2=f;
   for(int y=0;y<3;y++)for(int x=0;x<3;x++){vec2 s=wA(i+ivec2(x,y));float bx=x==0?a0.x:x==1?a1.x:a2.x,by=y==0?a0.y:y==1?a1.y:a2.y,dx=x==0?d0.x:x==1?d1.x:d2.x,dy=y==0?d0.y:y==1?d1.y:d2.y;g+=s.r*vec2(dx*by,bx*dy)*2.;fo+=s.g*bx*by;}return vec3(g,fo);}
  `
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+GL).replace('#include <begin_vertex>','vec3 transformed=position;transformed.y+=wAt(position.xz).r;wP=transformed;')
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+GL+'vec3 wNn;float wFo;')
  .replace('#include <map_fragment>',`vec2 p=wP.xz;vec3 g=wG(p);float far=length(vViewPosition),fd=1./(1.+far*.03);vec2 rp=vec2(0.);float t=wT;
   for(int i=0;i<4;i++){float k=.75*pow(1.93,float(i)),a=float(i)*2.1+.6,e=.12;vec2 q=mat2(cos(a),-sin(a),sin(a),cos(a))*p*k+vec2(t*.55*sqrt(k),t*.21*sqrt(k));float c=wn(q);rp+=vec2(wn(q+vec2(e,0.))-c,wn(q+vec2(0.,e))-c)*mat2(cos(a),-sin(a),sin(a),cos(a))/e*.017*(i<2?1.:fd);}
   vec2 sl=g.xy+rp*(.55+.9*wn(p*.07+t*.03));wNn=normalize(vec3(-sl.x,1.,-sl.y));
   float f=clamp(g.z,0.,1.);vec2 fp=p+g.xy*.8;float n1=wn(fp*1.7+t*.12),n2=wn(fp*4.3-t*.17),n3=wn(fp*12.),n4=wn(fp*27.),web=min(abs(2.*n2-1.),abs(2.*wn(fp*6.1+9.+t*.1)-1.));float pat=.34*n1+.62*smoothstep(.0,.42,web)+.16*n3;wFo=smoothstep(.0,.30,f*1.12-pat)*(.55+.30*n3+.25*n4)*smoothstep(.02,.14,f);wNn=normalize(wNn+vec3(n4-.5,0.,n3-.5)*.5*wFo);
   vec3 V9=normalize(cameraPosition-wP);float nv=max(dot(V9,wNn),.0),F=.02+.98*pow(1.-nv,5.);{float dp=wO.x>9e9?0.:wDeep-texelFetch(rH,clamp(ivec2(wP.xz+640.5),ivec2(0),ivec2(1280)),0).r;F*=mix(.30,1.,smoothstep(.15,1.1,dp));}diffuseColor=vec4(vec3(.74,.78,.77)*wFo,clamp(F+wFo*.80,0.,1.));`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(mix(.045,.16,smoothstep(20.,160.,length(vViewPosition))),.9,wFo);')
  .replace('#include <normal_fragment_maps>','normal=normalize((viewMatrix*vec4(wNn,0.)).xyz);')}
 let q=WA.mesh=new T.Mesh(g,m);q.renderOrder=-3;q.frustumCulled=false;q.receiveShadow=true;q.userData.keep=true;rAdd(q);sprayUp();WA.on=true}
function waterAt(x,z){ // height of the surface above the calm level, or -9 where there is none
 if(!WA.on)return -9;let a=(x-WA.x0)*2,b=(z-WA.z0)*2;if(a<1||b<1||a>=WA.nx-2||b>=WA.nz-2)return -9;let i=a|0,j=b|0,k=j*WA.nx+i,n=WA.nx,d=WA.d,g=WA.g;a-=i;b-=j;let q=(1-b)*((1-a)*d[k]+a*d[k+1])+b*((1-a)*d[k+n]+a*d[k+n+1]);if(q<.02)return -9
 return q+(1-b)*((1-a)*g[k]+a*g[k+1])+b*((1-a)*g[k+n]+a*g[k+n+1])}
function waterFlow(dt){
 let {g,d,u,w,f,row,nx,nz}=WA,G=9.81*dt/WA.dx,K=dt/WA.dx,fade=Math.exp(-dt*.62),rub=Math.exp(-dt*.16),live=0
 for(let j=1;j<nz-1;j++){let [a,b]=row[j];for(let i=a;i<=b;i++){let k=j*nx+i,h=g[k]+d[k]
  // speed across the right and lower faces
  let r=k+1,D=d[k],hr=g[r]+d[r],v=u[k];if(D<.004&&d[r]<.004||(D<.004&&g[k]>hr)||(d[r]<.004&&g[r]>h))v=0;else v=clamp((v-G*(hr-h))*rub,-8,8);u[k]=v
  r=k+nx;hr=g[r]+d[r];v=w[k];if(D<.004&&d[r]<.004||(D<.004&&g[k]>hr)||(d[r]<.004&&g[r]>h))v=0;else v=clamp((v-G*(hr-h))*rub,-8,8);w[k]=v}}
 for(let j=1;j<nz-1;j++){let [a,b]=row[j];for(let i=a;i<=b;i++){let k=j*nx+i
  let v=u[k],r=k+1,q;if(v!==0){q=v*K*(v>0?d[k]:d[r]);q=v>0?Math.min(q,d[k]*.24):Math.max(q,-d[r]*.24);d[k]-=q;d[r]+=q}
  v=w[k];r=k+nx;if(v!==0){q=v*K*(v>0?d[k]:d[r]);q=v>0?Math.min(q,d[k]*.24):Math.max(q,-d[r]*.24);d[k]-=q;d[r]+=q}
  let s=v*v+u[k]*u[k];if(s>.6)f[k]=Math.min(1.1,f[k]+dt*(s-.6)*.55*(d[k]<.5?1.3:.7));f[k]*=fade;if(s>.0009)live++}}
 WA.calm=live<30}
function waterCars(dt){ // each body takes up room in the water; what changed since last time is pushed into the cells around it
 let {b0,d,g,u,w,f,nx,nz}=WA,L=RW.WL,now=new Map
 for(let c of cars){if(!c.g.visible)continue;let X=(c.p.x-WA.x0)*2,Z=(c.p.z-WA.z0)*2;if(X<8||Z<8||X>nx-9||Z>nz-9)continue;let s=Math.sin(c.a),q=Math.cos(c.a),vx=-s*c.v+c.slide.x,vz=-q*c.v+c.slide.z,sp=Math.hypot(vx,vz),bot=c.p.y+.16-L
  for(let j=(Z|0)-6;j<=(Z|0)+7;j++)for(let i=(X|0)-6;i<=(X|0)+7;i++){let dx=(i-X)*.5,dz=(j-Z)*.5,lx=dx*q-dz*s,lz=dx*s+dz*q,e=Math.max(Math.abs(lx)-.85,Math.abs(lz)-2.0);if(e>.45)continue;let k=j*nx+i;if(d[k]<.02)continue
   let W=e<0?1:1-e/.45,in_=clamp(g[k]+d[k]-bot-lz*Math.sin(c.pitch)*.0,0,.95)*W*.62;if(in_<=0)continue;now.set(k,(now.get(k)||0)+in_);let m=Math.min(.5,in_*1.1)*Math.min(1,dt*22);u[k]+=(vx*.55-u[k])*m;w[k]+=(vz*.55-w[k])*m;if(sp>5)f[k]=Math.min(.92,f[k]+dt*sp*.055*W)}}
 for(let [k,v] of now)d[k]=Math.max(0,d[k]+(v-b0[k])*.85);for(let k of WA.list)if(!now.has(k)){d[k]=Math.max(0,d[k]-b0[k]*.85);b0[k]=0}for(let [k,v] of now)b0[k]=v;WA.list=[...now.keys()]
}
function waterStep(dt){if(!WA.on)return
 stepSpray(dt);WA.acc+=dt;let q=1/60,n=0;while(WA.acc>=q&&n++<3){WA.acc-=q;let near=cars.some(c=>c.g.visible&&Math.abs(c.p.x+5)<170&&Math.abs(c.p.z-174)<130);if(near||!WA.calm){waterCars(q);waterFlow(q);WA.dirty=true}}if(WA.acc>.1)WA.acc=0}
function waterDraw(){if(!WA.on)return;let near=cam.position.distanceToSquared(sprayMid)<420*420;WA.mesh.visible=near;if(near&&WA.dirty){WA.dirty=false;let {g,d,f,buf}=WA;for(let k=0,n=g.length;k<n;k++){buf[k*2]=d[k]>.012?g[k]+d[k]:Math.min(0,g[k]-.03);buf[k*2+1]=f[k]}WA.tex.needsUpdate=true}drawSpray()}
const sprayMid=new T.Vector3(0,7,170)
// ---- what the water does to a car: it holds it up, slows it down, and slams it if it lands hard
function waterCar(c,dt){
 c.wet=0;if(!WA.on||Math.abs(c.p.x+5)>140||Math.abs(c.p.z-174)>95)return
 let L=RW.WL,s=Math.sin(c.a),q=Math.cos(c.a),sp=Math.sin(c.pitch),sr=Math.sin(c.roll),sum=0,tx=0,tz=0,deep=0
 for(let i=0;i<4;i++){let lx=i&1?.82:-.82,lz=i&2?1.75:-1.75,h=waterAt(c.p.x+lx*q+lz*s,c.p.z-lx*s+lz*q);if(h<-5)continue;let y=c.p.y-lz*sp+lx*sr,u=clamp(L+h-y-.12,0,1.25);sum+=u*.25;deep=Math.max(deep,u);tx-=lz*u;tz+=lx*u}
 if(sum<=0){c.was=0;return}
 let g=dropG()*(c.air?heavyG(c.vy):1),v0=c.vy,f=sum/.70;c.wet=sum
 if(!c.was&&c.vy<-4)crownW(c,-c.vy,L);c.was=1
 c.vy+=(g*Math.min(f,1.7)-c.vy*Math.min(9,5.5*sum))*dt;c.wx+=tx*dt*(1.9);c.wz+=tz*dt*(3.2);c.wx*=Math.exp(-dt*3*sum);c.wz*=Math.exp(-dt*3*sum)
 // drag grows with the square of the speed and with how much of the car is under
 let k=.027*sum,V9=Math.abs(c.v);c.v-=c.v*V9*k*dt;let S=c.slide.length();c.slide.multiplyScalar(Math.exp(-dt*(.6+S*.10)*sum*2.2))
 if(c.air&&f>.55){c.air=false;c.flight=0}
 if(V9+S>3)sprayW(c,sum,V9+S,dt,L)
 if(!c.k){WA.snd=(WA.snd||0)-dt;if(WA.snd<0&&V9>4){WA.snd=.085;tone(900+V9*24,260,.17,Math.min(.17,.02+V9*.0032)*(.6+sum),'noise')}}}
// ---- spray: sheets thrown off the wheels, drops that fall back and dimple the surface
const SP={n:PHONE?420:2600,m:null}
function sprayUp(){
 let cv=document.createElement('canvas');cv.width=256;cv.height=128;let c=cv.getContext('2d'),R=(()=>{let s=77;return()=>(s=s*16807%2147483647)/2147483647})()
 for(let i=0;i<150;i++){let a=R()*6.28,d=58*Math.pow(R(),.62),x=64+Math.cos(a)*d,y=64+Math.sin(a)*d,r=(.6+3.6*Math.pow(R(),3.5))*(1.15-d/75);if(r<.4)continue;let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba(255,255,255,'+(.95-.4*R())+')');g.addColorStop(.55,'rgba(255,255,255,.6)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.beginPath();c.ellipse(x,y,r,r*(1+R()*1.4),a,0,7);c.fill()}
 for(let i=0;i<26;i++){let a=R()*6.28,d=30*R(),x=192+Math.cos(a)*d,y=64+Math.sin(a)*d,r=16+18*R(),g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba(255,255,255,.13)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(128,0,128,128)}
 let tx=new T.CanvasTexture(cv),g=new T.InstancedBufferGeometry,q=new T.PlaneGeometry(1,1);g.index=q.index;g.setAttribute('position',q.attributes.position);g.setAttribute('uv',q.attributes.uv);SP.a=new T.InstancedBufferAttribute(new Float32Array(SP.n*4),4).setUsage(T.DynamicDrawUsage);SP.b=new T.InstancedBufferAttribute(new Float32Array(SP.n*4),4).setUsage(T.DynamicDrawUsage);g.setAttribute('A',SP.a);g.setAttribute('B',SP.b);g.instanceCount=0
 let m=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:{value:tx},nz:{value:gNz},rN:rU.rN,rE:rU.rE,lk:RSU.rLampK,sunC:{value:sun.color},sunI:{value:1},skyB:skyU.skyB},vertexShader:`attribute vec4 A,B;varying vec2 u;varying float al,du;varying vec3 W;void main(){vec4 v=viewMatrix*vec4(A.xyz,1.);float c=cos(B.y),s=sin(B.y);vec2 q=position.xy*vec2(1.,abs(B.w));q=mat2(c,s,-s,c)*q*A.w;v.xy+=q;u=vec2((uv.x+B.z)*.5,uv.y);al=B.x;W=A.xyz;du=B.w<0.?1.:0.;gl_Position=projectionMatrix*v;}`,fragmentShader:`uniform sampler2D t,rN,rE,nz;float gn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return textureLod(nz,(i+f+.5)/64.,0.).r;}uniform vec3 sunC,skyB;uniform float sunI,lk;varying vec2 u;varying float al,du;varying vec3 W;void main(){float a=texture2D(t,u).a*al;if(du>.5){vec2 q=W.xz*.13+u*vec2(6.4,3.2)*1.6+al*3.;a*=smoothstep(.18,.85,gn(q)*.6+gn(q*2.3)*.4)*2.2;}if(a<.004)discard;vec2 s=textureLod(rN,(W.xz+640.5)/1281.,0.).ba;vec3 L=sunC*sunI*s.x*.30+skyB*s.y*.85+.01,e=textureLod(rE,(W.xz+640.5)/1281.,0.).rgb;L+=e*e*24.*lk*.22;gl_FragColor=vec4(L*mix(vec3(1.),vec3(.72,.50,.34),du),a);}`})
 SP.m=new T.Mesh(g,m);SP.m.frustumCulled=false;SP.m.renderOrder=7;rAdd(SP.m)}
function drop9(x,y,z,vx,vy,vz,s,life,soft=0){if(WA.spray.length>=SP.n)WA.spray.splice(0,20);WA.spray.push({x,y,z,vx,vy,vz,s,t:0,life,soft,r:rand()*6.3,k:.8+rand()*.9})}
// dust off the tyres: it hangs, drifts and thins out, and there is none on tarmac or in the water
function dust9(c,dt){if(c.air||c.wet>.05||!RW.kind||c.p.distanceToSquared(cam.position)>140*140)return;let v=Math.abs(c.v),S=c.slide.length();if(v+S<7)return;let k=clamp(Math.round(c.p.z+640),0,1280)*1281+clamp(Math.round(c.p.x+640),0,1280),d=1-Math.max(RW.kind[0][k],RW.kind[1][k]*.85)/255;if(d<.12)return;c.dq=(c.dq||0)+dt*(10+v*.95+S*4)*d*(PHONE?.35:1)*(c.k?.75:1)
 while(c.dq>=1){c.dq--;let s=Math.sin(c.a),q=Math.cos(c.a),lx=(rand()<.5?-1:1)*(.8+.25*rand()),lz=1.7+rand()*(.5+v/45),x=c.p.x+lx*q+lz*s,z=c.p.z-lx*s+lz*q;if(WA.spray.length>=SP.n)WA.spray.splice(0,20);WA.spray.push({x,y:ground(x,z)+.25,z,vx:-s*v*(.10+.2*rand())+(rand()-.5)*2.4,vy:.7+rand()*1.7,vz:-q*v*(.10+.2*rand())+(rand()-.5)*2.4,s:.9+rand()*1.1,t:0,life:.8+rand()*1.3,soft:1,r:rand()*6.3,k:-1,g:1,o:.12+.16*d*Math.min(1,(v+S*2)/40)})}}
function sprayW(c,sum,sp,dt,L){if(c.p.distanceToSquared(cam.position)>150*150)return
 let s=Math.sin(c.a),q=Math.cos(c.a),n=dt*Math.min(sp,46)*(c.k?8:17)*Math.min(1,.25+sum*2)*(PHONE?.3:1);c.spr=(c.spr||0)+n
 while(c.spr>=1){c.spr--;let side=rand()<.5?-1:1,back=rand()<.4,lx=side*(.85+.25*rand()),lz=(back?1.5:-1.9)+rand()*.5,x=c.p.x+lx*q+lz*s,z=c.p.z-lx*s+lz*q,h=waterAt(x,z);if(h<-5)continue
  let out=side*(1.4+rand()*(2.4+sp*.17)),up=1.5+rand()*(2.2+sp*.15),f=sp*(.25+.40*rand());drop9(x,L+h+.05,z,-s*f+q*out,up,-q*f-s*out,.5+rand()*(.7+sp*.034),.55+rand()*.6,rand()<.34?1:0)}}
function crownW(c,v,L){let n=Math.min(260,60+v*16)*(PHONE?.35:1);for(let i=0;i<n;i++){let a=rand()*6.283,r=1.2+rand()*1.6,o=2+rand()*v*.55;drop9(c.p.x+Math.cos(a)*r,L+.1,c.p.z+Math.sin(a)*r*1.3,Math.cos(a)*o-Math.sin(c.a)*c.v*.3,2+rand()*v*.75,Math.sin(a)*o-Math.cos(c.a)*c.v*.3,.6+rand()*1.3,.7+rand()*.8,rand()<.35?1:0)}
 if(c.p.distanceToSquared(A.p)<4000){let k=c.k?.35:1;tone(420,60,.7,.55*k*Math.min(1,v/12),'noise');tone(2400,500,.5,.30*k,'noise',.05);tone(95,34,.32,.5*k)}
 if(!c.k){shake=Math.max(shake,.12);c.v*=.93}}
function stepSpray(dt){let S=WA.spray,L=RW.WL;for(let i=S.length-1;i>=0;i--){let p=S[i];p.t+=dt;p.vy-=(p.g?.55:p.soft?5:10.5)*dt;let e=Math.exp(-dt*(p.soft?2.6:1.1));p.vx*=e;p.vz*=e;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;p.s+=dt*(p.g?4.2:p.soft?1.9:.7)
  if(p.g){if(p.t>p.life){S[i]=S[S.length-1];S.pop()}continue}if(p.t>p.life||p.vy<0&&p.y<L-.1){if(p.y<L+.3&&!p.soft&&rand()<.5){let a=((p.x-WA.x0)*2+.5)|0,b=((p.z-WA.z0)*2+.5)|0;if(a>2&&b>2&&a<WA.nx-3&&b<WA.nz-3){let k=b*WA.nx+a;if(WA.d[k]>.1){WA.d[k]+=.018;WA.f[k]=Math.min(1,WA.f[k]+.12)}}}S[i]=S[S.length-1];S.pop()}}}
function drawSpray(){let S=WA.spray,n=Math.min(S.length,SP.n),A9=SP.a.array,B9=SP.b.array;SP.m.visible=n>0;if(!n)return;SP.m.material.uniforms.sunI.value=sun.intensity
 for(let i=0;i<n;i++){let p=S[i],k=i*4,q=p.t/p.life;A9[k]=p.x;A9[k+1]=p.y;A9[k+2]=p.z;A9[k+3]=p.s;B9[k]=Math.min(1,p.t*14)*(1-q*q)*(p.g?p.o:p.soft?.55:.95);B9[k+1]=p.r;B9[k+2]=p.soft;B9[k+3]=p.k}SP.a.needsUpdate=SP.b.needsUpdate=true;SP.m.geometry.instanceCount=n}
