// ================================================================ water on the lens: a few drops land on the glass, hang there, then run down and off
const WL9={L:[],in:0,due:0,N:22},wetM=lens9({t:tx9(),asp:{value:1},n:{value:0},D:{value:Array.from({length:22},()=>new T.Vector4)},E:{value:Array.from({length:22},()=>new T.Vector4)}},`uniform sampler2D t;uniform float asp;uniform int n;uniform vec4 D[22],E[22];
void main(){vec2 p=vec2(u.x*asp,u.y),off=vec2(0.);float A=0.,sh=1.,hi=0.;
 for(int i=0;i<22;i++){if(i>=n)break;vec4 c=D[i],e=E[i];vec2 d=p-c.xy;
  // the wet line it leaves behind
  if(e.y>.001&&abs(d.x)<c.z*2.&&d.y>0.&&d.y<e.y){float y=d.y/e.y,wv=c.z*.18*sin(d.y*60.+e.x*9.)*y,x=(d.x-wv)/(c.z*(.52-.30*y)),k=(1.-smoothstep(.55,1.,abs(x)))*(1.-smoothstep(.45,1.,y))*c.w;off.x-=x*k*c.z*.55;sh*=1.-.10*k*smoothstep(.3,.9,x)+.10*k*smoothstep(-.3,-.9,x);}
  // the drop: round underneath, drawn out above, never quite a circle
  float a=atan(d.y,d.x),r=c.z*(1.+.06*sin(a*2.+e.x)+.03*sin(a*3.+e.x*2.7));vec2 q=vec2(d.x*(1.+max(0.,d.y/r)*.20*e.z),d.y>0.?d.y/(1.+.55*e.z):d.y);float l=length(q)/r;if(l>=1.)continue;
  float m=(1.-smoothstep(.86,1.,l))*c.w,b=pow(l,2.4);vec2 o=(-q*(1.9+1.2*b));off=mix(off,o,m);A=max(A,m);sh=mix(sh,1.05-.48*smoothstep(.62,1.,l)*(.55+.45*q.y/(r*max(l,.01)))+.30*smoothstep(.55,.95,l)*max(0.,-q.y/r),m);
  vec2 g=q/r-vec2(-.34,.40);hi=mix(hi,(1.-smoothstep(.05,.20,length(g*vec2(1.,1.5))))*.55+(1.-smoothstep(.0,.35,length(q/r-vec2(.25,-.62))))*.22,m);}
 vec2 v=clamp(u+off/vec2(asp,1.),vec2(.002),vec2(.998));vec3 c=textureLod(t,v,0.).rgb;if(A>0.){vec2 z=vec2(.0016/asp,.0016);c=mix(c,(textureLod(t,v+z,0.).rgb+textureLod(t,v-z,0.).rgb+textureLod(t,v+vec2(z.x,-z.y),0.).rgb+textureLod(t,v-vec2(z.x,-z.y),0.).rgb)*.25,A);}
 gl_FragColor=vec4(c*sh+hi*(max(c,vec3(.0))*1.2+dot(c,vec3(.33))*.9),1.);}`)
function wetDrop(){let L=WL9.L;if(L.length>=WL9.N)return;let asp=innerWidth/innerHeight,big=rand()<.30,r=big?.024+rand()*.020:.008+rand()*.012,x,y,k=0;
 // keep the big ones out of the middle, where the road is
 do{x=rand();y=.22+rand()*.74}while(k++<8&&(big&&Math.abs(x-.5)<.20&&y<.72||L.some(d=>Math.hypot(d.x-x*asp,d.y-y)<d.r+r+.02)));L.push({x:x*asp,y,r,a:0,t:0,go:.35+rand()*1.3,v:0,s:rand()*6.28,trail:0,q:0,w:rand()*9})}
function stepWetLens(dt){let L=WL9.L,w=!garage&&!A.wreck&&A.wet>.02&&Math.abs(A.v)>7;
 if(w){let f=clamp((Math.abs(A.v)-7)/35,.15,1);if(!WL9.in){WL9.in=1;for(let i=0,n=Math.round(4+5*f);i<n;i++)WL9.due+=1}WL9.due+=dt*(1.2+2.2*f);WL9.out=0}else if((WL9.out=(WL9.out||0)+dt)>.7){WL9.in=0;WL9.due=0}
 WL9.tick=(WL9.tick||0)-dt;if(WL9.due>=1&&WL9.tick<=0){WL9.due--;WL9.tick=.02+rand()*.09;wetDrop()}
 for(let i=L.length-1;i>=0;i--){let d=L[i];d.t+=dt;d.a=Math.min(1,d.t*14);if(d.t>d.go){let top=(.035+d.r*3.6)*(1+Math.max(0,d.t-d.go)*.32),grip=.35+.65*Math.max(0,Math.sin(d.t*2.3+d.s)+.55);d.v+=(top*Math.min(1.3,grip)-d.v)*Math.min(1,dt*3.2);d.y-=d.v*dt;d.x+=Math.sin(d.y*34+d.s)*d.v*.16*dt;d.q+=(Math.min(1,d.v*9)-d.q)*Math.min(1,dt*3);d.trail=Math.min(.20,d.trail+d.v*dt)-dt*.012;d.trail=Math.max(0,d.trail)}if(d.y+d.r+d.trail<-.02)L.splice(i,1)}}
function wetPass(now,F,w,h){let L=WL9.L,q=dv.rt;if(!L.length||garage||$('quality').value==='fast')return now;if(!q.w9||q.w9.width!==w||q.w9.height!==h){q.w9?.dispose();q.w9=new T.WebGLRenderTarget(w,h,HALF)}
 let U=wetM.uniforms;U.t.value=now.texture;U.asp.value=w/h;U.n.value=L.length;L.forEach((d,i)=>{let pop=d.t<.16?1+.28*Math.sin(d.t/.16*pi):1;U.D.value[i].set(d.x,d.y,d.r*pop*Math.min(1,d.t*22),d.a);U.E.value[i].set(d.s,d.trail,d.q,0)});F(wetM,q.w9);return q.w9}
