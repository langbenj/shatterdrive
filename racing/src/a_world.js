// ================================================================ GLASS CANYON: a circuit seven and a half kilometres round
// The land, the road through it and everything that stands on it were sculpted beforehand; this unpacks and draws them.
// Every circuit: its surfaces, sky, light, sound, and the things only it has
const TRK={
 canyon:{name:'Glass Canyon',line:'One canyon jump, one tunnel, one lake. Zero refunds.',from:'amber',sky:'amber',song:'canyon',air:'amber',tiles:['sand','clay','stony','strata','asphalt','slabs','gravel'],bio:0},
 abbey:{name:'Rose Abbey',top:.85,wait:['Lighting four hundred candles','Dusting the pews you are about to destroy','Asking the bishop for permission. He said no.'],line:'Drive through a cathedral. Leave by the window.',from:'nave',sky:'nave',song:'nave',air:'nave',tiles:['turf','cobbles','worn','ashlar','flags','setts','gravel'],bio:1,packs:['nave'],hour:{sun:1.25,sky:.86,lamp:1.35,lim:[.55,3.0],key:.25},
  light:{ground:[.20,.22,.12],sun:1.5,dust:.0010,dustH:18,fog:.0009,look:[1.36,1.16,.04,.30],dir:[.40,.40,-.82]}},
 bamboo:{name:'Bamboo Run',wait:['Growing seventeen thousand bamboo','Rolling in the fog','Relocating the pandas'],line:'Peaceful forest. Ten engines. Nobody asked the bamboo.',from:'lantern',sky:'garden',song:'lantern',air:'garden',tiles:['humus','worn','moss','ishigaki','straws','slabs','gravel'],bio:2,packs:['lantern'],hour:{tone:'#ffe2a8',sun:1.25,sky:.60,lamp:1.5,lim:[.6,3.2],key:.23},
  light:{ground:[.10,.13,.05],sun:1.25,dust:.0016,dustH:14,fog:.0016,look:[1.34,1.14,.05,.32],dir:[-.60,.62,.50],fogC:[.34,.44,.30]}}}
const TIDS=Object.keys(TRK),trk=()=>TRK[realm.id],trkTop=()=>TRK[realm.id]?.top||1
const RW={N:1281,H:640,ready:false,job:null,info:null,h:null,items:{},solid:new Map,rk:null}
window.raceData=(info,maps,rocks)=>{RW.pack=[info,maps,rocks]}
// track files are large, so only the last two are kept in memory once read
const rFetch=async id=>{RW.pack=null;await new Promise((ok,no)=>{let s=document.createElement('script');if(id==='canyon')s.src='ground/canyon.js';else s.src=rSrc(id);s.onload=()=>{s.remove();RW.pack?ok():no(Error(id))};s.onerror=()=>no(Error('no '+id));document.head.append(s)});return RW.pack},rSrc=f=>{let n=f,s={};s.src='ground/'+n+'.js';return s.src}
// people live in a file of their own, because every circuit has them
window.raceFolk=(meta,b)=>{RW.folk=[meta,b]}
for(let k of TIDS)Object.defineProperty(gWait,'sky_'+k,{get:()=>gFetch('sky_'+TRK[k].sky),set(){}})
for(let k of TIDS){let r0=realms.find(r=>r.id===TRK[k].from);realms.push({...r0,id:k,name:TRK[k].name,note:TRK[k].line});if(TRK[k].light)realLight[k]=TRK[k].light;horizon[k]=[];gSets[k]=gSets.amber}
const TR0=realms.length-TIDS.length
Object.assign(realLight,{canyon:{ground:[.42,.27,.17],sun:1.55,dust:.00055,dustH:26,fog:.0004,look:[1.40,1.17,.035,.30]}});horizon.canyon=[];gSets.canyon=gSets.amber
const rBlank0=()=>{let t=new T.DataTexture(new Uint8Array(4),1,1);t.needsUpdate=true;return t}
const rBlank=()=>{let t=new T.DataTexture(new Uint8Array([128,128,255,255]),1,1);t.needsUpdate=true;return t},rBlankF=(()=>{let t=new T.DataTexture(new Float32Array(1),1,1,T.RedFormat,T.FloatType);t.needsUpdate=true;return t})()
const rU={rH:{value:rBlankF},rT:{value:rBlank()},rS:{value:rBlank()},rN:{value:rBlank()},gNz:{value:gNz},rC:{value:null},rM:{value:null},rI:{value:new Float32Array(8)},rA:{value:new Float32Array(8)},rD:{value:new Float32Array(8)},rE:{value:rBlank0()},rF:{value:rBlank()},rTime:{value:0},rWL:{value:-99},rSunDir:{value:lightDir},rStart:{value:new T.Vector4}}
// every solid thing asks the same map how much sun and open sky reach it, so nothing glows in the shade of the canyon
Object.assign(RSU,{rH:rU.rH,rN:rU.rN,rE:rU.rE,rF:rU.rF,rSunK:{value:1},rLampK:{value:1},rGK:{value:0},rGo:{value:[new T.Vector4,new T.Vector4]},rSD:{value:lightDir}})
const R_GL=`

#ifndef RSUN
uniform highp sampler2D rH;uniform sampler2D rN;
#endif
uniform sampler2D rT,rS,gNz;uniform highp sampler2DArray rC,rM;uniform float rI[8],rA[8],rD[8],rTime,rWL;
const mat2 GR=mat2(.80,-.60,.60,.80);
float gn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return textureLod(gNz,(i+f+.5)/64.,0.).r;}
float gf(vec2 p){return gn(p)*.55+gn(p*2.13+7.7)*.29+gn(p*4.4+3.1)*.16;}
float hAt(ivec2 i){return texelFetch(rH,clamp(i,ivec2(0),ivec2(1280)),0).r;}
float landH(vec2 p){vec2 q=p+640.;vec2 o=max(abs(p)-640.,0.);q=clamp(q,vec2(0.),vec2(1279.999));ivec2 i=ivec2(q);vec2 f=q-vec2(i);float b=hAt(i+ivec2(1,0)),c=hAt(i+ivec2(0,1)),h=f.x+f.y<=1.?hAt(i)*(1.-f.x-f.y)+b*f.x+c*f.y:hAt(i+1)*(f.x+f.y-1.)+b*(1.-f.y)+c*(1.-f.x);float e=max(o.x,o.y);return e>0.?mix(h,8.+55.*gf(p*.006)*smoothstep(700.,400.,e),smoothstep(0.,90.,e)):h;}
vec2 rUV(vec2 p){return (p+640.5)/1281.;}
vec3 rNorm(vec2 p){vec2 e=textureLod(rN,rUV(p),0.).rg*2.-1.004;e=sign(e)*e*e;return vec3(e.x,sqrt(max(0.,1.-dot(e,e))),e.y);}
uniform vec4 rStart;
//MIX
// layers: 0 sand 1 packed clay 2 stony 3 bedded rock 4 asphalt 5 paving 6 gravel. Returns how much of each, before their own relief has a say
void rMix(vec2 p,vec3 N,out float w[7],out vec4 road){
 vec4 t=textureLod(rT,rUV(p),0.),s=textureLod(rS,rUV(p),0.);float n1=gf(p*.033+3.),n2=gf(p*.21+11.),n3=gn(p*.9);
 float rock=smoothstep(.83,.66,N.y+(n2-.5)*.16),asp=s.r,slab=s.g,sand=s.b,wet=s.a;
 float edge=t.r+(n2-.5)*mix(2.6,.5,max(asp,slab))+(n3-.5)*mix(1.2,.1,max(asp,slab)),in_=smoothstep(.7,-.9,edge);
 float st=smoothstep(.46,.60,n1+(1.-sand)*.10-sand*.2-wet*.3),gr=smoothstep(.60,.70,gf(p*.09+40.))*(1.-wet);
 w[0]=(1.-st)*(1.-.0);w[2]=st*(1.-gr);w[6]=st*gr*.8;w[1]=0.;w[3]=0.;w[4]=0.;w[5]=0.;
 // the driven surface: dirt packed by tyres, with paving at the temple and tarmac by the stands. Sand drifts over all of it
 float hard=max(asp,slab),dr=smoothstep(.50,.72,gf(p*.055+vec2(9.,2.)))*(.35+.65*smoothstep(-6.,0.,t.r)),a=in_*(1.-dr*mix(.55,.9,sand)*(1.-hard*.35));
 float k=a*(1.-hard);w[0]*=1.-a;w[2]*=1.-a;w[6]*=1.-a;w[1]+=k*(.55+.45*(1.-sand));w[0]+=k*.45*sand;w[4]+=a*asp;w[5]+=a*slab*(1.-asp);
 for(int i=0;i<7;i++)if(i!=3)w[i]*=1.-rock;w[3]=rock;road=vec4(t.r,t.g,t.b,in_);}
//ENDMIX
vec4 rTap(float L,vec2 p,float k,float mx,vec2 dx,vec2 dy,out vec3 nr){vec4 c=vec4(0.);nr=vec3(0.);
 if(mx<.99){c=textureGrad(rC,vec3(p*k,L),dx*k,dy*k);nr=textureGrad(rM,vec3(p*k,L),dx*k,dy*k).rgb;nr.xy=nr.xy*2.-1.;}
 if(mx>.01){vec2 q=GR*p*k*.87+.37,ex=GR*dx*k*.87,ey=GR*dy*k*.87;vec4 e=textureGrad(rC,vec3(q,L),ex,ey);vec3 f=textureGrad(rM,vec3(q,L),ex,ey).rgb;f.xy=(f.xy*2.-1.)*GR;c=mix(c,e,mx);nr=mix(nr,f,mx);}return c;}
float rLift(vec2 p,vec3 N,float lod){float w[7];vec4 rd;rMix(p,N,w,rd);float mx=smoothstep(.44,.56,gn(p*.23)),H=0.,W=0.;for(int i=0;i<7;i++){if(i==3||w[i]<.03)continue;float L=float(i),fx=i>=4&&i<6?0.:mx,h=mix(textureLod(rC,vec3(p*rI[i],L),lod).a,textureLod(rC,vec3(GR*p*rI[i]*.87+.37,L),lod).a,fx);float q=w[i]*(.25+h);H+=q*(h-rD[i])*rA[i];W+=q;}return W>0.?H/max(W,.2)*(1.-.45*rd.w):0.;}
vec3 rGlow(vec3 P){vec2 p=P.xz;return smoothstep(21.,11.,P.y)*textureLod(rT,rUV(p),0.).a*mix(vec3(.10,.62,.95),vec3(.72,.22,.95),smoothstep(.35,.65,gn(p*.045+7.)));}
// the colours of the country: beds of rust, cream and rose, each with its own thickness
vec3 rBeds(vec3 P){float y=P.y+1.5*gf(P.xz*.021)+.6*gf(P.xz*.11)+.5*gn(P.xz*.3),a=gn(vec2(y*.115,3.7)),b=gn(vec2(y*.43,9.1)),c=gn(vec2(y*1.7,5.5));float d=gn(vec2(y*6.3,1.5));vec3 k=mix(vec3(.47,.205,.115),vec3(.66,.385,.225),smoothstep(.30,.72,a));k=mix(k,vec3(.78,.60,.43),smoothstep(.72,.90,b)*.70);k=mix(k,vec3(.33,.135,.085),smoothstep(.30,.14,b)*.65);return k*(.80+.26*c+.16*d);}
float rLedge(float y,vec2 p){float q=y+1.5*gf(p*.021);return gn(vec2(q*.42,9.1))*1.1+gn(vec2(q*1.3,2.2))*.45-.7;}
`
const R_FS=`
vec4 rRock(vec3 P,vec3 N,float k,vec2 dxz,out vec3 Nn,out float ro){vec3 A=pow(abs(N),vec3(4.));A.y*=2.2;A/=A.x+A.y+A.z;vec4 c=vec4(0.);Nn=vec3(0.);ro=0.;vec3 nr;vec3 dX=dFdx(P),dY=dFdy(P);
 if(A.x>.02){vec2 q=vec2(P.z,-P.y);vec4 e=rTap(3.,q,k,0.,vec2(dX.z,-dX.y),vec2(dY.z,-dY.y),nr);c+=e*A.x;Nn+=A.x*vec3(0.,-nr.y,nr.x);ro+=A.x*nr.z;}
 if(A.z>.02){vec2 q=vec2(P.x,-P.y)+3.3;vec4 e=rTap(3.,q,k,0.,vec2(dX.x,-dX.y),vec2(dY.x,-dY.y),nr);c+=e*A.z;Nn+=A.z*vec3(nr.x,-nr.y,0.);ro+=A.z*nr.z;}
 if(A.y>.02){vec4 e=rTap(2.,P.xz,rI[2],0.,dX.xz,dY.xz,nr);e.rgb=vec3(dot(e.rgb,vec3(.5,.35,.15)))*2.1;c+=e*A.y;Nn+=A.y*vec3(nr.x,0.,nr.y);ro+=A.y*nr.z;}return c;}
float rStreak(float u,float y){return smoothstep(.56,.80,gn(vec2(u*.42,y*.028+u*.02))*.7+gn(vec2(u*1.9,y*.07))*.35);}
vec3 rVarnish(vec3 P,vec3 N,vec3 c){float a=smoothstep(.35,.65,abs(N.x)/(abs(N.x)+abs(N.z)+1e-4)),v=mix(rStreak(P.x,P.y),rStreak(P.z+31.,P.y),a)*smoothstep(.85,.45,abs(N.y));return mix(c,c*vec3(.34,.28,.27),v*.75);}
`
// what grows and lies about elsewhere: the same machinery with other ingredients
const BIOS=[null,`
void rMix(vec2 p,vec3 N,out float w[7],out vec4 road){vec4 t=textureLod(rT,rUV(p),0.),s=textureLod(rS,rUV(p),0.);float n1=gf(p*.05+3.),n2=gf(p*.3+11.),rock=smoothstep(.80,.60,N.y);
 for(int i=0;i<7;i++)w[i]=0.;float cob=smoothstep(.35,.65,s.g+(n2-.5)*.3),fl=smoothstep(.3,.7,s.r),g=1.-max(cob,fl),wn=smoothstep(.56,.70,n1)*.8+smoothstep(3.2,1.2,t.r)*.6;wn=clamp(wn+(n2-.5)*.4,0.,1.);
 float gut=smoothstep(-1.5,-1.1,t.r)*cob;w[4]=fl;w[1]=cob*(1.-gut);w[5]=cob*gut;w[0]=g*(1.-wn);w[2]=g*wn*(1.-smoothstep(.6,.75,n2));w[6]=g*wn*smoothstep(.6,.75,n2);
 for(int i=0;i<7;i++)if(i!=3)w[i]*=1.-rock;w[3]=rock;road=vec4(t.r,t.g,t.b,max(cob,fl*.6));}
`,`
void rMix(vec2 p,vec3 N,out float w[7],out vec4 road){vec4 t=textureLod(rT,rUV(p),0.),s=textureLod(rS,rUV(p),0.);float n1=gf(p*.045+3.),n2=gf(p*.27+11.),n3=gn(p*.8),rock=smoothstep(.74,.56,N.y);
 for(int i=0;i<7;i++)w[i]=0.;float e=t.r+(n2-.5)*2.6+(n3-.5)*.8,in_=smoothstep(.6,-1.1,e),st=smoothstep(.4,.6,s.r+(n3-.5)*.15),mo=smoothstep(.50,.62,n1+(n2-.5)*.25)*(1.-in_)+in_*smoothstep(.62,.72,n1)*.55*smoothstep(-5.,-1.5,t.r),strw=smoothstep(.55,.68,gf(p*.08+20.));
 w[5]=st*in_;float r=in_*(1.-st);w[1]=r*(1.-mo)*(1.-strw*.5);w[4]=r*(1.-mo)*strw*.5;w[6]=in_*(1.-st)*smoothstep(.62,.7,n2)*.35;float o=1.-in_;w[2]=mo*(o+r);w[0]=o*(1.-mo);
 for(int i=0;i<7;i++)if(i!=3)w[i]*=1.-rock;w[3]=rock;road=vec4(t.r,t.g,t.b,in_);}
`],BTONE=['',`vec3 rTone(int i,vec3 c){if(i==0)return c*vec3(1.05,.92,.62)*.92;if(i==1)return mix(vec3(dot(c,vec3(.33))),c,.6)*vec3(1.16,1.06,.92);if(i==2)return c*vec3(1.1,1.0,.85);if(i==4)return c*vec3(.86,.80,.72);if(i==5)return vec3(dot(c,vec3(.33)))*vec3(1.75,1.62,1.45);return vec3(dot(c,vec3(.33)))*vec3(.95,.86,.70);}
vec3 rWall(vec3 P,vec3 N,vec4 c){float g=gf(P.xz*.12+P.y*.09),m=smoothstep(.56,.74,gf(vec2(P.x+P.z,P.y*1.3)*.22)+.10*N.y);vec3 k=mix(vec3(dot(c.rgb,vec3(.33))),c.rgb,.55)*vec3(1.02,.94,.80)*(.62+.55*g);return mix(k,k*vec3(.55,.68,.36),m*.7);}`,
`vec3 rTone(int i,vec3 c){if(i==0)return c*vec3(1.35,1.2,1.0);if(i==1)return c*vec3(1.05,.98,.86);if(i==2)return mix(vec3(dot(c,vec3(.33))),c,.72)*vec3(.92,.88,.62)*.82;if(i==4)return c*vec3(1.15,1.1,.95);if(i==5)return vec3(dot(c,vec3(.33)))*vec3(1.05,1.08,.95);return vec3(dot(c,vec3(.33)))*vec3(1.0,.95,.82);}
vec3 rWall(vec3 P,vec3 N,vec4 c){float m=smoothstep(.45,.70,gf(vec2(P.x+P.z,P.y)*.3)+.15*N.y);return mix(vec3(dot(c.rgb,vec3(.33)))*vec3(.95,.95,.88),c.rgb*vec3(.7,.9,.45),m*.7)*.95;}`]
const rGL=()=>{let b=trk().bio;if(!b)return R_GL;let i=R_GL.indexOf('//MIX'),j=R_GL.indexOf('//ENDMIX');return R_GL.slice(0,i)+BIOS[b]+R_GL.slice(j)},rFS=()=>{let b=trk().bio;return b?R_FS.replace('vec4 e=rTap(2.,P.xz,rI[2],0.,dX.xz,dY.xz,nr);e.rgb=vec3(dot(e.rgb,vec3(.5,.35,.15)))*2.1;','vec4 e=rTap('+(b===1?4:2)+'.,P.xz,rI['+(b===1?4:2)+'],0.,dX.xz,dY.xz,nr);')+BTONE[b]:R_FS}
// a source written for the desert, turned into one for somewhere else
const bioFix=t=>{let b=trk().bio;if(!b)return t
 t=t.replace(/if\(i==0\)c\*=vec3\(1\.02[^;]*;(?:if\(i==\d\)[^;]*;)*/,'c=rTone(i,c);').replace(/vec3 k=mix\(rBeds\(gP\)[^;]*;/g,'vec3 k=rWall(gP,N,c);').replace(/k=rVarnish\(gP,N,k\);/g,'').replace(/if\(gS>=3\.\|\|gS==1\.\)/g,'').replace('float ph=smoothstep(.45,.75,s.r)','float ph=0.').replace(/\{c\.rgb=mix\(vec3\(\.46\),c\.rgb,\.95\);\}/g,'');return t}
// ---- a net of land that travels with the camera: fine underneath it, four times coarser with every step outwards
const rNets=[];function rNet(n,s,i,patch){
 let W=n+1,p=new Float32Array(W*W*3),I=new Uint32Array(n*n*6),k=0;for(let j=0;j<W;j++)for(let i=0;i<W;i++){let a=(j*W+i)*3;p[a]=(i-n/2)*s;p[a+2]=(j-n/2)*s}for(let j=0;j<n;j++)for(let i=0;i<n;i++){let a=j*W+i;I[k++]=a;I[k++]=a+W;I[k++]=a+1;I[k++]=a+1;I[k++]=a+W;I[k++]=a+W+1}
 let g=new T.BufferGeometry;g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(new Float32Array(p.length),3));g.setIndex(new T.BufferAttribute(I,1))
 let u={nC:{value:new T.Vector4(0,0,n*s/2,s)},nIn:{value:new T.Vector4(0,0,0,0)}},m=rLandMat(i,u),q=new T.Mesh(g,m);q.frustumCulled=false;q.receiveShadow=true;q.userData.keep=true;q.renderOrder=-5+i;rNets.push({m:q,u,s,half:n*s/2});return q}
function rLandMat(i,u){
 let m=new T.MeshStandardMaterial({roughness:1,metalness:0,envMapIntensity:1});m.onBeforeCompile=s=>{Object.assign(s.uniforms,rU,u)
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 gP;uniform vec4 nC;\n'+rGL())
  .replace('#include <beginnormal_vertex>',`vec2 q0=nC.xy+position.xz;float bd=max(abs(position.x),abs(position.z))/nC.z,mo=smoothstep(.80,.97,bd);vec2 g4=nC.w*4.*floor(q0/(nC.w*4.)+.5);vec2 Q=mix(q0,g4,mo);vec3 objectNormal=rNorm(Q);`)
  .replace('#include <begin_vertex>',`vec3 transformed=vec3(Q.x,landH(Q),Q.y);float sl=smoothstep(.80,.45,objectNormal.y);if(sl>.01){vec2 hn=normalize(objectNormal.xz+1e-5);float eg=textureLod(rT,rUV(Q),0.).r;transformed.xz+=hn*(rLedge(transformed.y,Q)*1.1*smoothstep(26.,44.,eg)-.25*smoothstep(44.,26.,eg))*sl;}
   ${i===0?'float nr=1.-smoothstep(.62,.93,length(position.xz)/nC.z);if(nr>.01)transformed.y+=nr*(1.-sl)*rLift(Q,objectNormal,2.6);':''}gP=transformed;`)
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 gP;uniform vec4 nIn;float gRough;vec3 gBump,gEmit;\n'+rGL()+rFS())
  .replace('#include <map_fragment>',`
   ${i?'vec2 pd=abs(gP.xz-nIn.xy);if(max(pd.x,pd.y)<nIn.z)discard;':''}
   vec2 p=gP.xz,dx=dFdx(p),dy=dFdy(p);float far=length(vViewPosition);vec3 N=rNorm(p);float w[7];vec4 rd;rMix(p,N,w,rd);float mx=smoothstep(.44,.56,gn(p*.23));gEmit=vec3(0.);
   vec3 col=vec3(0.),nn=vec3(0.);float ro=0.,W=0.;float hh[7];vec4 cc[7];vec3 mm[7];float top=0.;
   for(int i=0;i<7;i++){hh[i]=0.;if(i==3||w[i]<.012)continue;float fx=(i==4||i==5)?0.:mx;cc[i]=rTap(float(i),p,rI[i],fx,dx,dy,mm[i]);
    if(far>30.){vec3 z;vec4 e=rTap(float(i),p+17.,rI[i]*.23,0.,dx,dy,z);cc[i].rgb=mix(cc[i].rgb,e.rgb,.5*smoothstep(30.,90.,far));}
    hh[i]=w[i]+(cc[i].a-rD[i])*.9*min(1.,w[i]*(1.-w[i])*4.+.05);top=max(top,hh[i]);}
   for(int i=0;i<7;i++){if(i==3||w[i]<.012)continue;float q=max(hh[i]-top+.22,0.)*step(.012,w[i]);vec3 c=cc[i].rgb;if(i==0)c*=vec3(1.02,.90,.80);if(i==1)c=mix(vec3(.225,.103,.046),c,.62)*vec3(1.46,1.18,.98);if(i==2)c*=vec3(1.62,1.32,1.10);if(i==5)c=vec3(dot(c,vec3(.33)))*vec3(2.05,1.42,.92)*.95;if(i==6)c=vec3(dot(c,vec3(.33)))*vec3(1.75,1.10,.66);if(i==4)c=vec3(dot(c,vec3(.33)))*vec3(1.85,1.62,1.42)+vec3(.010,.008,.006);col+=c*q;nn+=mm[i]*q;ro+=mm[i].z*q;W+=q;}
   if(W>0.){col/=W;nn/=W;ro/=W;}
   // tyre lines, always the same few, worn into whatever the road is made of
   {float l=rd.g+1.6*(gf(p*.018)-.5),a=gn(vec2(l*1.55,gf(p*.012)*5.)),b=gn(vec2(l*4.3+9.,gf(p*.03)*3.)),k=rd.w*(smoothstep(.42,.72,a)*.55+smoothstep(.55,.8,b)*.35)*(.55+.45*gn(p*.13));col*=mix(vec3(1.),vec3(.62,.60,.60),k);ro-=.10*k;nn.xy*=1.-.5*k;
    float g=smoothstep(.5,1.4,rd.r)*smoothstep(3.6,1.6,rd.r)*(1.-w[3]);col*=1.+.10*g;}
   // painted kerbs and the start line
   {vec4 s=textureLod(rS,rUV(p),0.);float ph=smoothstep(.45,.75,s.r),e=rd.r,k=ph*smoothstep(-1.15,-1.05,e)*smoothstep(.06,-.04,e);float st=smoothstep(-.05,.05,textureLod(rT,rUV(p),0.).b);vec3 kc=mix(vec3(.62,.035,.03),vec3(.78,.74,.68),st);float wear=.55+.45*smoothstep(.35,.6,gf(p*1.3));col=mix(col,kc,k*wear);ro=mix(ro,.42,k*wear);
    vec2 g=p-START.xy;float al=dot(g,START.zw),la=dot(g,vec2(-START.w,START.z));if(abs(al)<3.&&abs(la)<20.&&rd.r<-.6&&e<0.){vec2 c=floor(vec2(al,la)/1.);float q=mod(c.x+c.y,2.);col=mix(col,mix(vec3(.02),vec3(.80,.78,.74),q),.86*wear+.1);ro=mix(ro,.45,.7);}}
   vec3 B=normalize(vec3(N.x/max(N.y,.2)+nn.x*1.1,1.,N.z/max(N.y,.2)+nn.y*1.1));
   if(w[3]>.01){vec3 rn;float rr;vec4 c=rRock(gP,N,rI[3],dx,rn,rr);vec3 far4,fn;float fr;vec4 c2=far>25.?rRock(gP+9.,N,rI[3]*.27,dx,fn,fr):c;float ff=smoothstep(25.,110.,far)*.6;c=mix(c,c2,ff);if(far>25.)rn=mix(rn,fn,ff);{c.rgb=mix(vec3(.46),c.rgb,.95);}vec3 k=mix(rBeds(gP),vec3(.42,.35,.32),smoothstep(.15,.55,-N.y))*(.30+c.rgb*1.45);k=rVarnish(gP,N,k);float q=smoothstep(.25,.75,w[3]+(c.a-.5)*.5*(1.-abs(2.*w[3]-1.)));col=mix(col,k,q);ro=mix(ro,rr,q);B=normalize(mix(B,normalize(N+rn*1.25),q));}
   col*=(.86+.30*gf(p*.012+5.))*(.95+.1*gn(p*.6));
   float D=rWL-gP.y;if(D>-.7){float wt=smoothstep(-.55,-.05,D+(gf(p*.7)-.5)*.35);col*=mix(1.,.62,wt);ro=mix(ro,.16+.3*gn(p*3.),wt*.8);
    if(D>0.){vec3 v=normalize(cameraPosition-gP);float path=D*(1.+1./max(v.y,.22));vec3 ab=exp(-path*vec3(.62,.155,.125));vec2 q=p*.55;float t=rTime*.55,a=gn(q*1.3+vec2(t,t*.7)),b=gn(GR*q*1.7-vec2(t*.8,-t)),ca=pow(1.-abs(a+b-1.),8.)+.6*pow(1.-abs(gn(q*3.1-t)+gn(GR*q*3.3+t)-1.),8.);float S=textureLod(rN,rUV(p),0.).b;col*=ab*(.9+1.9*ca*S*exp(-D*.7));col+=vec3(.006,.060,.055)*(1.-exp(-path*.42));ro=.9;B=normalize(mix(B,vec3(0.,1.,0.),.5));}}
   gEmit=mix(col,vec3(dot(col,vec3(.4))),.7)*rGlow(gP)*1.0;gRough=ro;gBump=B;diffuseColor.rgb*=col;`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(gRough,.06,1.);')
  .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=gEmit;').replace('#include <normal_fragment_maps>','normal=normalize((viewMatrix*vec4(gBump,0.)).xyz);')
  .split('START').join('rStart');s.fragmentShader=bioFix(s.fragmentShader)}
 {let b=trk().bio;m.customProgramCacheKey=()=>'rland'+i+'b'+b}return m}
// ---- loose rock, arches and the cave, in the same stone as the cliffs behind them
function rRockMat(o={}){
 let m=new T.MeshStandardMaterial({roughness:1,metalness:0,envMapIntensity:1,...o});m.onBeforeCompile=s=>{Object.assign(s.uniforms,rU)
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float ao;varying float vA;varying vec3 gP,gN9,gO;varying float gS;').replace('#include <begin_vertex>',`vec3 transformed=position;vA=ao;vec4 w9=vec4(position,1.);vec3 n9=normal;gS=1.;
   #ifdef USE_INSTANCING
   w9=instanceMatrix*w9;n9=mat3(instanceMatrix)*n9;gS=length(instanceMatrix[0].xyz);
   #endif
   gP=(modelMatrix*w9).xyz;gN9=mat3(modelMatrix)*n9;gO=position*gS;`)
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vA,gS;varying vec3 gP,gN9,gO;vec3 gGl;float gRough;vec3 gBump;\n'+rGL()+rFS())
  .replace('#include <map_fragment>',`vec3 N=normalize(gN9),rn;float rr,far=length(vViewPosition);vec4 c=rRock(gP,N,rI[3]*(gS<3.?1.9:1.),vec2(0.),rn,rr);{c.rgb=mix(vec3(.46),c.rgb,.95);}vec3 k=mix(rBeds(gP),vec3(.42,.35,.32),smoothstep(.15,.55,-N.y))*(.30+c.rgb*1.45);if(gS>=3.||gS==1.)k=rVarnish(gP,N,k);
   float dust=smoothstep(.50,.86,N.y+(gf(gP.xz*.6)-.5)*.5);if(dust>.01){vec3 sn;vec4 sd=rTap(0.,gP.xz,rI[0],0.,dFdx(gP.xz),dFdy(gP.xz),sn);k=mix(k,sd.rgb*vec3(1.0,.86,.74),dust*.85);rn=mix(rn,vec3(sn.x,0.,sn.y),dust*.8);}k*=vA*(.9+.2*gn(gP.xz*.3));float D=rWL-gP.y;if(D>-.4){k*=mix(1.,.5,smoothstep(-.4,-.05,D));}
   gRough=clamp(rr,.4,1.);gBump=normalize(N+rn*1.2*smoothstep(120.,30.,far));diffuseColor.rgb*=k;gGl=vec3(dot(k,vec3(.36)))*rGlow(gP)*.8;`).replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=gGl;')
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=gRough;').replace('#include <normal_fragment_maps>','normal=normalize((viewMatrix*vec4(gBump,0.)).xyz);')
  .replace('#include <aomap_fragment>','reflectedLight.indirectDiffuse*=vA;reflectedLight.indirectSpecular*=vA*vA;')}
 {let b=trk().bio;m.customProgramCacheKey=()=>'rrock'+(o.side||0)+'b'+b}return m}
// ---------------------------------------------------------------- unpacking
async function rUnpack(){
 let [info,maps,rocks]=await rFetch(realm.id);RW.pack=null;let u=await inflate(b64(maps)),W=RW.N,n=W*W,o=0;RW.info=info;RW.WL=info.WL
 let H16=new Uint16Array(n),up=v=>(v>>>1)^-(v&1);for(let j=0,k=0;j<W;j++){let a=0;for(let i=0;i<W;i++,k++){let v=up(u[k]|u[n+k]<<8);a=(a+v)&65535;H16[k]=a}}for(let k=W;k<n;k++)H16[k]=(H16[k]+H16[k-W])&65535
 // rows were stored as differences of differences
 o=2*n;let h=RW.h=new Float32Array(n);for(let k=0;k<n;k++)h[k]=H16[k]*.004
 let two=()=>{let r=new Float32Array(n);for(let j=0,k=0;j<W;j++){let a=0;for(let i=0;i<W;i++,k++){a=(a+up(u[o+k]|u[o+n+k]<<8))&65535;r[k]=a}}o+=2*n;return r},one8=()=>{let r=new Uint8Array(n);for(let j=0,k=0;j<W;j++){let a=0;for(let i=0;i<W;i++,k++){a=(a+u[o+k])&255;r[k]=a}}o+=n;return r}
 let e=two(),l=two(),kb=one8(),ns=[0,0,0,0].map(one8),s2=[0,0,0,0].map(one8),el=[0,0,0].map(one8),dd=[0,0].map(one8),half=T.DataUtils.toHalfFloat,Q=new Uint16Array(n*4);RW.edge=new Float32Array(n);for(let k=0;k<n;k++){let ed=e[k]/400-40;RW.edge[k]=ed;Q[k*4]=half(ed);Q[k*4+1]=half(l[k]/400-60);Q[k*4+2]=half((kb[k]-127.5)/127.5)}
 if(false){let g=new Float32Array(n),P=info.props;for(let q of [0,1,2])for(let v of P['cryst'+q]||[]){let I=Math.round(v[0]+640),J=Math.round(v[2]+640),R=22;for(let j=-R;j<=R;j++)for(let i=-R;i<=R;i++){let d=i*i+j*j,k=(J+j)*W+I+i;g[k]+=v[3]*v[3]*.55*Math.max(0,1/(1+d*.085)-.0238)}}for(let k=0;k<n;k++)Q[k*4+3]=half(g[k])}
 for(let k of ['rH','rT','rS','rN','rE','rF'])if(rU[k].value?.image?.width>4)rU[k].value.dispose();let mk=(d,f,t,flt=T.LinearFilter)=>{let x=new T.DataTexture(d,W,W,f,t);x.minFilter=x.magFilter=flt;x.needsUpdate=true;return x},weave=L=>{let r=new Uint8Array(n*4);for(let k=0;k<n;k++)for(let c=0;c<4;c++)r[k*4+c]=L[c][k];return r}
 rU.rH.value=rtUniforms.landMap.value=mk(h,T.RedFormat,T.FloatType,T.NearestFilter);rU.rT.value=mk(Q,T.RGBAFormat,T.HalfFloatType);rU.rN.value=mk(RW.ns=weave(ns),T.RGBAFormat,T.UnsignedByteType);{let z=new Uint8Array(n).fill(255),z2=new Uint8Array(n).fill(255);if(info.nave)gGlassInto(el,W);if(trk().bio===2)rLeafMap(z2,W);rU.rE.value=mk(weave([...el,z2]),T.RGBAFormat,T.UnsignedByteType);rU.rF.value=mk(weave([...dd,z,z]),T.RGBAFormat,T.UnsignedByteType)}
 RW.lim=info.lim.map(s=>b64(s));RW.kind=s2;rU.rS.value=mk(weave(s2),T.RGBAFormat,T.UnsignedByteType);rU.rWL.value=info.WL
 let R=info.roads[0];RW.start=[R.x[0]/50,R.z[0]/50,R.tx[0]/1000,R.tz[0]/1000];rU.rStart.value.set(...RW.start)
 for(let r of info.roads){for(let [k,q] of [['x',50],['z',50],['y',50],['w',10],['tx',1000],['tz',1000],['o',20],['v',5]])r[k]=Float32Array.from(r[k],v=>v/q)}
 for(let [x,z,r,t] of info.solid){let y=rGround(x,z),q={x,z,r,y,top:y+t};for(let i=Math.floor((x-r-3)/8);i<=Math.floor((x+r+3)/8);i++)for(let j=Math.floor((z-r-3)/8);j<=Math.floor((z+r+3)/8);j++){let k=i*1000+j;RW.solid.has(k)?RW.solid.get(k).push(q):RW.solid.set(k,[q])}}
 let b=await inflate(b64(rocks));RW.rk={};for(let k in info.rocks)RW.rk[k]=info.rocks[k].map(m=>rGeo(b,m))}
function rGeo(b,m){let nv=m.nv,P=new Float32Array(nv*3),N=new Float32Array(nv*3),A=new Float32Array(nv),u=new Uint16Array(b.buffer.slice(b.byteOffset+m.at,b.byteOffset+m.at+nv*6)),o=m.at+nv*6,C=m.col?new Float32Array(nv*3):null
 for(let i=0;i<nv*3;i++)P[i]=m.lo[i%3]+u[i]/65535*(m.hi[i%3]-m.lo[i%3]);for(let i=0;i<nv;i++){for(let k=0;k<3;k++)N[i*3+k]=(b[o+i*4+k]<<24>>24)/127;A[i]=b[o+i*4+3]/127}o+=nv*4
 if(C){for(let i=0;i<nv*3;i++){let v=b[o+i]/255;C[i]=v*v}o+=nv*3;o+=(4-o%4)%4}
 let I=nv>65535?new Uint32Array(b.buffer.slice(b.byteOffset+o,b.byteOffset+o+m.nt*12)):new Uint16Array(b.buffer.slice(b.byteOffset+o,b.byteOffset+o+m.nt*6)),g=new T.BufferGeometry;g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N,3));g.setAttribute('ao',new T.BufferAttribute(A,1));if(C)g.setAttribute('color',new T.BufferAttribute(C,3));g.setIndex(new T.BufferAttribute(I,1));g.computeBoundingSphere();return g}
function rGround(x,z){let h=RW.h;if(!h)return 0;x=clamp(x+640,0,1279.999);z=clamp(z+640,0,1279.999);let i=Math.floor(x),j=Math.floor(z),a=j*1281+i,b=a+1281;x-=i;z-=j;return x+z<=1?h[a]*(1-x-z)+h[a+1]*x+h[b]*z:h[b+1]*(x+z-1)+h[b]*(1-x)+h[a+1]*(1-z)}
function ground(x,z){return rGround(x,z)}
const rEdge=(x,z)=>{let i=clamp(Math.round(x+640),0,1280),j=clamp(Math.round(z+640),0,1280);return RW.edge?RW.edge[j*1281+i]:0}
async function rTiles(){ // seven sculpted surfaces, stacked in one texture
 let L=trk().tiles,size=PHONE?512:1024,mk=srgb=>{let t=new T.WebGLArrayRenderTarget(size,size,7,{depthBuffer:false});Object.assign(t.texture,{format:T.RGBAFormat,type:T.UnsignedByteType,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,anisotropy:Math.min(8,ren.capabilities.getMaxAnisotropy()),generateMipmaps:false,colorSpace:srgb?T.SRGBColorSpace:T.NoColorSpace});return t}
 let C=mk(1),M=mk(0),all=await Promise.all(L.map(n=>gFetch(n))),i=0
 for(let d of all){let [c,m]=await Promise.all([gImage(d.c),gImage(d.m)]),tx=i=>{let t=new T.Texture(i);t.colorSpace=T.NoColorSpace;t.generateMipmaps=false;t.minFilter=t.magFilter=T.LinearFilter;t.flipY=false;t.needsUpdate=true;return t},a=tx(c),b=tx(m),U=gMerge.uniforms;U.a.value=a;U.b.value=b;U.tint.value.set(1,1,1)
  for(let [k,t] of [[0,C],[1,M]]){U.pass_.value=k;ren.setRenderTarget(t,i);ren.render(gScene,floorCam)}ren.setRenderTarget(null);U.a.value=U.b.value=null;a.dispose();b.dispose();c.close();m.close()
  rU.rI.value[i]=1/d.size;rU.rA.value[i]=(d.z1-d.z0)*1.1;rU.rD.value[i]=d.mid;i++;await pause9(0)}
 let g=ren.getContext();for(let t of [C,M]){ren.state.bindTexture(g.TEXTURE_2D_ARRAY,ren.properties.get(t.texture).__webglTexture);g.generateMipmap(g.TEXTURE_2D_ARRAY)}ren.state.unbindTexture()
 RW.arr?.forEach(t=>t.dispose());RW.arr=[C,M];rU.rC.value=C.texture;rU.rM.value=M.texture
 {let u=gMerge.uniforms,q=await gTile(L[0],gSlots[0]);q.put();u.a.value=gSlots[0][0].texture;u.pass_.value=2;u.rep.value=5;ren.setRenderTarget(floorMaps[0]);ren.render(gScene,floorCam);ren.setRenderTarget(null)}}
// an instanced herd of ready-made geometry, near and far versions
function rHerd(geos,items,mat,{hi=70,cast=true,max=9999}={}){if(!items?.length)return;let H={items,hi,max,parts:[],R:0}
 geos.forEach((g,l)=>{if(l>1)return;H.R=Math.max(H.R,g.boundingSphere.radius+g.boundingSphere.center.length()*.6);for(let v of geos.length>1?[l]:[0,1]){let I=new T.InstancedMesh(g,mat,items.length);I.instanceMatrix.setUsage(T.DynamicDrawUsage);I.setColorAt(0,WHITE);I.instanceColor.setUsage(T.DynamicDrawUsage);I.count=0;I.frustumCulled=false;I.castShadow=cast&&v===0;I.receiveShadow=true;I.userData.keep=true;world.add(I);H.parts.push([I,v])}})
 for(let o of items){o.tint=o.tint||WHITE;o.grow=1;o.on=true}herds.push(H);return H}
const rIt=a=>a.map(v=>({x:v[0],y:v[1],z:v[2],s:v[3],ry:v[4],rx:v[5]||0,rz:v[6]||0}))
// ---------------------------------------------------------------- putting it all up
// everything a circuit adds to the scene goes through here, so that it can all be taken away again
const rAdd=(...L)=>{for(let o of L){RW.own.push(o);scene.add(o)}};RW.own=[]
function rLeave(){RW.ready=RW.warm=false;for(let o of RW.own){o.removeFromParent();o.traverse?.(q=>{if(q.isInstancedMesh)q.dispose();q.geometry?.dispose();for(let m of [q.material].flat())if(m){m.dispose?.()}})}RW.own=[]
 RW.ticks=[];rNets.length=rStats.length=rWall.length=0;SL.on=false;SL.l=[];SL.S=[];SL.deep=false;sun.shadow.autoUpdate=true;RB.back=[];RW.solid.clear();RC.pads=[];RC.haz=[];rMarg=null;mapBase=null;BF.base=null;rPeb=null;WA.on=false;WA.mesh=null;WA.spray=[];WA.list=[];SP.m=null;RW.s0=null;RW.cl=null;RW.rk=null;for(let c of cars)c.rc=null;for(let c of cars)c.wet=0}
function loadRealm(i){
 if(i<TR0)i=TR0+Math.max(0,TIDS.indexOf(memory.track));if(RW.up&&realm===realms[i])return RW.job;if(RW.up)rLeave();
 realm=realms[i];pick=i;let r=realm,B=trk();seed=771;memory.track=r.id
 RW.up=true;r.jewelC=r.jewel.map(hex);r.frameC=hex(r.frame);r.goldC=hex(r.jewel[5]).lerp(hex('#ffc860'),.8);r.centre=null;clearWorld();r.stoneC=hex('#c08a5a')
 matSolid=solidMaterial({gild:r.goldC});matMetal=solidMaterial({metal:.8,rough:.34,grain:.35,scale:1.6});matLand=solidMaterial({rough:.92,grain:1.1,scale:.16});matMurano=muranoMaterial();matGlow=new T.MeshBasicMaterial({vertexColors:true,side:2,fog:true})
 lightDir.set(...(B.light?.dir||r.sun)).normalize();r.sky.forEach((c,k)=>skyU[['skyA','skyB','skyC','cloudC','sunC'][k]].value.set(c));skyU.skyF.value.set(...r.skyF);skyU.groundC.value.set(r.ground[0])
 scene.background=hex(r.sky[0]);scene.fog.color.set(r.fog[0]);scene.fog.density=.0005;archU.dusk.value=r.dusk;lamp0.intensity=0;sun.color.set(r.light[0]);sun.intensity=r.light[1];bakeFloor(r);drawAtlas(r)
 envRT?.dispose();envRT=pmrem.fromScene(envScene,.02,.1,100);scene.environment=envRT.texture;realSky(r);tracks.visible=false;landMesh.visible=false;circuits.push(V(0,-50,0),V(0,-50,0));raise()
 gLive=false;gSet=gSets.amber;sun.shadow.normalBias=.06;RSU.rGK.value=0
 let job=RW.job=gJob=(async()=>{await rUnpack();await rTiles();await rBuild();await Promise.race([sJob,pause9(15000)]);rHour();rStrings();RW.ready=true;rReady();return true})().catch(e=>{console.error(realm.id,e.message,e.stack);return false})
 memory.realm=i;return job}
async function rFolk(){if(!RW.folk)await rScript('folk',()=>RW.folk);let [meta,b64_]=RW.folk;if(!RW.folkG){let b=await inflate(b64(b64_));RW.folkG={};for(let k in meta)RW.folkG[k]=meta[k].map(m=>rGeo(b,m));RW.folk[1]=''}
 for(let k in RW.folkG)RW.rk[k]=RW.folkG[k].map(g=>g.clone())}
async function rBuild(){await rFolk();
 let P=RW.info.props,G9=[[384,.125],[480,.5],[256,2],[256,8]];if(PHONE||$('quality').value==='fast')G9=[[192,.25],[144,1],[128,4],[96,16]]
 G9.forEach(([n,s],i)=>rAdd(rNet(n,s,i)));if(trk().bio)return rPlaces(P)
 let rock=rRockMat(),roof=rRockMat({side:2});rock.userData.keep=roof.userData.keep=true
 for(let k in RW.rk)if(P[k]&&!RW.rk[k][0].attributes.color)rHerd(RW.rk[k],rIt(P[k]),rock,{hi:/^b/.test(k)?26:/arch/.test(k)?170:110,max:/^b/.test(k)?260:9999})
 {let q=new T.Mesh(RW.rk.cave[0],roof);q.castShadow=q.receiveShadow=true;q.userData.keep=true;q.frustumCulled=true;rAdd(q)}
 if(typeof rDecor==='function')rDecor(P,rock);if(typeof waterUp==='function')waterUp();await rFurnish(P,rock)}
function stepDust(){let ns=RW.ns;if(!ns)return;for(let m of dust)m.visible=false;for(let m of dust)if(m.visible){let k=(clamp(Math.round(m.position.z+640),0,1280)*1281+clamp(Math.round(m.position.x+640),0,1280))*4,s=.10+.62*ns[k+2]/255+.28*ns[k+3]/255;m.material.color.setRGB(.62*s,.43*s,.27*s);if(m.position.y<RW.WL+1.6&&rGround(m.position.x,m.position.z)<RW.WL+.05)m.visible=false}}
function stepNets(){stepDust();if(!rNets.length)return;rU.rTime.value=worldTime%1000;let c=cam.position;cam.getWorldDirection(gF);let l=Math.hypot(gF.x,gF.z)||1
 for(let i=0;i<rNets.length;i++){let q=rNets[i],g=q.s*4,k=i===0?q.half*.55:0;q.u.nC.value.x=Math.round((c.x+gF.x/l*k)/g)*g;q.u.nC.value.y=Math.round((c.z+gF.z/l*k)/g)*g;if(i){let p=rNets[i-1];q.u.nIn.value.set(p.u.nC.value.x,p.u.nC.value.y,p.half-3)}}}
function stepGround(){stepNets();stepScene();if(typeof waterDraw==='function')waterDraw()}
function layGround(){}
function followSun(){let q=.0625,f=forward(A),x=A.p.x,z=A.p.z;if(!garage){x+=f.x*26;z+=f.z*26}x=Math.round(x/q)*q;z=Math.round(z/q)*q;sun.target.position.set(x,A.p.y,z);sun.position.set(x,A.p.y,z).addScaledVector(lightDir,220)}
