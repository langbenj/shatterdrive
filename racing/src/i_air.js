// ================================================================ the air itself: beams, dust in the light, and mist that lies on the ground and takes the colour of whatever shines in it
const AR9={k:null}
const airM=lens9({z:tx9(),iv:m4(),eye:{value:V()},rE:tx9(),rN:tx9(),rH:tx9(),rF:tx9(),nz:tx9(),sm:tx9(),sM:m4(),smOn:{value:0},rGK:{value:0},rGo:{value:[new T.Vector4,new T.Vector4]},rSD:{value:V()},sunL:{value:new T.Color},amb:{value:new T.Color},t:{value:0},j:{value:0},den:{value:new T.Vector4(.01,30,0,1)},lampK:{value:1},cP:{value:Array.from({length:5},()=>new T.Vector4)},cD:{value:Array.from({length:5},()=>new T.Vector4)},cC:{value:Array.from({length:5},()=>new T.Vector3)},fogC:{value:new T.Color}},'')
let airReady=false
function airBuild(){airReady=true;let L=RSUN_GL,i=L.indexOf('uniform vec4 rGo[2]'),j=L.indexOf('vec2 rSunAt(');
 airM.fragmentShader=`precision highp float;varying vec2 u;uniform sampler2D z,rE,rN,rF,nz,sm;uniform highp sampler2D rH;uniform mat4 iv,sM;uniform vec3 eye,sunL,amb,fogC;uniform vec4 den;uniform float t,j,smOn,lampK;uniform int rGK;uniform vec4 cP[5],cD[5];uniform vec3 cC[5];
#include <packing>
`+L.slice(i,j)+`
 float n3(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return textureLod(nz,(i+f+.5)/64.,0.).r;}
 float hA(vec2 p){return textureLod(rH,(clamp(p,vec2(-638.),vec2(638.))+640.5)/1281.,0.).r;}
 float hg(float c,float g){return (1.-g*g)/pow(1.+g*g-2.*g*c,1.5)*.0796;}
 void main(){float d=texture2D(z,u).r;vec4 w=iv*vec4(u*2.-1.,d*2.-1.,1.);w/=w.w;vec3 r=w.xyz-eye;float L=min(length(r),${PHONE?'60.':'120.'});r=normalize(r);float J=fract(52.9829189*fract(dot(gl_FragCoord.xy+j,vec2(.06711056,.00583715))));
  vec3 S=vec3(0.);float T_=1.;const int N=30;float c=dot(r,rSD),ph=hg(c,.62)*6.+.35,p0=0.;
  for(int i=0;i<N;i++){float a=(float(i)+J)/float(N),q=L*a*(.25+.75*a),e=L*(float(i)+1.)/float(N)*(.25+.75*(float(i)+1.)/float(N)),dt=e-p0;p0=e;vec3 P=eye+r*q;float g=hA(P.xz),up=P.y-g;
   // thin haze everywhere; under it, if the place has any, a layer of mist that rolls
   float D=den.x*exp(-max(0.,up)/den.y),m=0.;if(den.z>0.&&up<4.5){float b=n3(P.xz*.11+vec2(t*.22,t*.09)),f=n3(P.xz*.38-vec2(t*.31,-t*.17)+P.y*.35),top=(.35+1.25*b+.35*f)*1.1;m=den.z*smoothstep(top,top*.15,max(up,0.))*(.35+.9*f)*smoothstep(110.,60.,q);
    for(int k=0;k<5;k++){vec3 o=P-cP[k].xyz;float al=dot(o.xz,cD[k].xz),si=dot(o.xz,vec2(cD[k].z,-cD[k].x));m*=1.-.85*cD[k].w*exp(-si*si*.55)*smoothstep(3.,0.,al)*smoothstep(-13.,-1.,al)+.9*cD[k].w*exp(-pow(abs(si)-2.6,2.)*1.1)*smoothstep(1.,-2.,al)*smoothstep(-16.,-3.,al);}m=max(m,0.);}
   if(rGK==1&&!(abs(P.x-rGo[0].x)<23.4&&P.z>rGo[0].z&&P.z<rGo[0].w&&P.y<rGo[0].y+26.))D*=.05;
   D+=m;if(D<1e-5)continue;vec4 s=textureLod(rN,(P.xz+640.5)/1281.,0.);float sv=mix(s.b,1.,smoothstep(3.,34.,up)),sk=mix(s.a,1.,smoothstep(4.,30.,up));vec3 lit=amb*sk;
   if(sv>.01){vec3 gb=rGobo(P);float sh=1.;if(smOn>.5){vec4 x=sM*vec4(P,1.);x.xyz/=x.w;if(x.x>0.&&x.x<1.&&x.y>0.&&x.y<1.&&x.z<1.)sh=step(x.z-.0006,unpackRGBAToDepth(textureLod(sm,x.xy,0.)));}lit+=sunL*sv*gb*sh*ph*mix(den.w,1.,m/max(D,1e-5));}
   if(rGK!=1||P.x>-380.||P.z>-120.){vec3 l=textureLod(rE,(P.xz+640.5)/1281.,0.).rgb;lit+=l*l*24.*lampK*.11*mix(1.,.2,smoothstep(3.,14.,up));}
   // headlamps, and the coloured light that a car made of glass sheds round itself
   for(int k=0;k<5;k++){vec3 o=P-cP[k].xyz;float l=length(o);if(l>46.)continue;vec3 n=o/max(l,.01);float cn=dot(n,cD[k].xyz);if(cn>.80)lit+=vec3(1.,.93,.80)*smoothstep(.90,.985,cn)*26./(6.+l*l)*cP[k].w*(1.+.6*hg(dot(r,n),.5));
    if(l<9.){float an=atan(o.z,o.x),pt=.45+.9*pow(n3(vec2(an*3.2+7.*float(k),l*.7-t*.3)),2.)*2.;lit+=cC[k]*pt*3.2/(1.6+l*l*.9);}}
   float A=exp(-D*dt);S+=T_*(1.-A)*lit;T_*=A;if(T_<.02)break;}
  gl_FragColor=vec4(S,T_);}`;airM.needsUpdate=true}
const airB=lens9({t:tx9(),px:v2(),z:tx9()},`uniform sampler2D t,z;uniform vec2 px;void main(){vec4 s=vec4(0.);float w=0.,d=texture2D(z,u).r,a=1./(1.0001-d);for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 q=u+vec2(i,j)*px;float e=1./(1.0001-texture2D(z,q).r),k=exp(-abs(e-a)/(a*.12+1e-3))*(i==0&&j==0?1.6:1.);s+=texture2D(t,q)*k;w+=k;}gl_FragColor=s/w;}`)
const airJ=lens9({t:tx9(),a:tx9()},`uniform sampler2D t,a;void main(){vec4 c=texture2D(t,u),f=texture2D(a,u);gl_FragColor=vec4(min(c.rgb*f.a+f.rgb,vec3(200.)),c.a);}`)
const airC=new T.Color
function airPass(q,F,w,h){let B=trk?.(),k=B&&B.air9;if(!k||!RW.ready||campL||$('quality').value==='fast')return q.lit.texture;if(!airReady)airBuild()
 let W=w>>1,H=h>>1;if(!q.a0||q.a0.width!==W||q.a0.height!==H){for(let n of ['a0','a1','a2'])q[n]?.dispose();q.a0=new T.WebGLRenderTarget(W,H,HALF);q.a1=new T.WebGLRenderTarget(W,H,HALF);q.a2=new T.WebGLRenderTarget(w,h,HALF)}
 let U=airM.uniforms;U.z.value=hdr.depthTexture;U.iv.value.copy(gM1);U.eye.value.copy(cam.position);U.rE.value=rU.rE.value;U.rN.value=rU.rN.value;U.rH.value=rU.rH.value;U.rF.value=rU.rF.value;U.nz.value=gNz;U.rGK.value=RSU.rGK.value;U.rGo.value=RSU.rGo.value;U.rSD.value.copy(lightDir);U.t.value=worldTime%1000;U.j.value=TA.n*5.588;U.lampK.value=RSU.rLampK.value
 let sm=sun.castShadow&&sun.shadow.map;U.smOn.value=sm?1:0;if(sm){U.sm.value=sm.texture;U.sM.value.copy(sun.shadow.matrix)}U.sunL.value.copy(sun.color).multiplyScalar(sun.intensity*k.sun);U.amb.value.copy(skyU.skyB.value).multiplyScalar(skyU.panoK.value*k.amb);if(k.tint)U.amb.value.multiply(airC.set(k.tint));U.den.value.set(k.haze,k.high,k.mist,k.rays??1)
 let L=cars.filter(c=>c.g.visible&&c.rc).sort((a,b)=>a.p.distanceToSquared(cam.position)-b.p.distanceToSquared(cam.position));for(let i=0;i<5;i++){let c=L[i],P=U.cP.value[i],D=U.cD.value[i],C=U.cC.value[i];if(!c){P.set(0,-900,0,0);D.set(0,0,1,0);C.set(0,0,0);continue}let f=forward(c),y=-Math.sin(c.pitch||0)*0-.10;P.set(c.p.x+f.x*1.9,c.p.y+.62,c.p.z+f.z*1.9,k.head);D.set(f.x,y,f.z,Math.min(1,Math.abs(c.v)/16));airC.set(tintOf(c));C.set(airC.r,airC.g,airC.b).multiplyScalar(k.glass*(c.firing?2:1))}
 F(airM,q.a0);airB.uniforms.t.value=q.a0.texture;airB.uniforms.z.value=hdr.depthTexture;airB.uniforms.px.value.set(1/W,1/H);F(airB,q.a1);airJ.uniforms.t.value=q.lit.texture;airJ.uniforms.a.value=q.a1.texture;F(airJ,q.a2);return q.a2.texture}
TRK.abbey.air9={haze:.0075,high:60,mist:0,sun:.55,amb:.10,head:.5,glass:.5}
TRK.bamboo.air9={haze:.0070,high:28,mist:.0605,rays:.75,sun:.80,amb:.13,head:.6,glass:.45,tint:'#e4ffd8'}
