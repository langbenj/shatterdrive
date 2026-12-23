H='/home/claude/race/src/'
def apply(s):
    # only the desert's own models travel with this build
    import json
    i=s.t.index('const PACK=')+11;d,e=json.JSONDecoder().raw_decode(s.t[i:]);k={q:d[q] for q in ('amber','cars','wheels')};
    for q in ('nave','lantern'):open('/home/claude/race/out/'+q+'.js','w').write('packData(%r,'%q+json.dumps(d[q],separators=(',',':'))+')')
    s.t=s.t[:i]+json.dumps(k,separators=(',',':'))+s.t[i+e:]
    # one more question for every solid surface: how much sun and sky reach this spot
    s.sub("const SR_GL=`",open(H+"light_head.txt").read()+"const SR_GL=`")
    s.sub("Object.assign(s.uniforms,SR);","Object.assign(s.uniforms,SR);for(let k in RSU)s.uniforms[k]??=RSU[k];")
    s.sub("'#include <common>\\n'+SR_GL+","'#include <common>\\n'+SR_GL+RSUN_GL+")
    s.sub("\\n radiance=mirror9(","\\n {float a9=smoothstep(.0,.9,rSun9.y)*.92+.08;iblIrradiance=iblIrradiance*a9+dot(iblIrradiance,vec3(.33))*(1.-a9)*vec3(.62,.34,.19)*smoothstep(.02,.35,rSun9.y);radiance*=mix(a9,1.,.15);}radiance=mirror9(")
    s.sub("float surface(vec2 p){\n vec2 cell=clamp(p+241.,vec2(0.),vec2(481.999));","float surface(vec2 p){\n vec2 cell=clamp(p+640.,vec2(0.),vec2(1279.999));")
    s.sub("if(max(abs(p.x),abs(p.z))>241.||p.y>19.)break;","if(max(abs(p.x),abs(p.z))>640.||p.y>220.)break;")
    s.sub("\nfunction move(c,dt){","\nfunction moveBase(c,dt){");s.sub("\nfunction collide(A,B){","\nfunction collide9(A,B){")
    s.sub("}else if(!c.k){playerDrive(c,dt)}\nelse{\nc.think-=dt","}else if(!c.k){playerDrive(c,dt)}else if(RC.on)raceBrain(c,dt)\nelse{\nc.think-=dt") if s.t.count("}else if(!c.k){playerDrive(c,dt)}\nelse{\nc.think-=dt") else s.sub("else if(!c.k){playerDrive(c,dt)}\nelse{\nc.think-=dt","else if(!c.k){playerDrive(c,dt)}else if(RC.on)raceBrain(c,dt)\nelse{\nc.think-=dt")
    s.sub("c.v=clamp(c.v,-26,(c.k?34:36)*Math.max(1,spec(c).speed))","c.v=clamp(c.v,-26,98)") if s.t.count("c.v=clamp(c.v,-26,(c.k?34:36)*Math.max(1,spec(c).speed))") else None
    s.sub("if(Math.abs(c.p[ax])>238){hitWall(c,ax,dt);if(!c.left)return}","if(Math.abs(c.p[ax])>630){c.p[ax]=Math.sign(c.p[ax])*630;c.v*=.5}")
    s.sub("else if(!A.left||(!demo&&alive.length<=1)){finish();","else if(!RC.on&&(!A.left||(!demo&&alive.length<=1))){finish();")
    s.sub("if(!demo&&!brittle&&","if(!RC.on&&!demo&&!brittle&&")
    s.sub("for(let i=0;i<cars.length;i++)for(let j=i+1;j<cars.length;j++)collide(cars[i],cars[j]);","for(let i=0;i<cars.length;i++)for(let j=i+1;j<cars.length;j++)collide(cars[i],cars[j]);rStep(dt);waterStep(dt);")
    s.sub("distance=Math.min(distance,(240.2+","distance=Math.min(distance,(638+")
    s.sub("clamp((Math.abs(A.v)-14)/22,0,1)*5+(A.firing?4:0)","clamp((Math.abs(A.v)-16)/60,0,1)*22+(A.firing?7:0)")
    s.sub("vec3 panoAt(vec3 D,float l){","vec3 panoAt(vec3 D,float l){",2);s.sub("vec3 e=textureLod(pano,q,l).rgb;return pow(e,vec3(2.8))*12.*panoK;}","vec3 e=textureLod(pano,q,l).rgb,c9=pow(e,vec3(2.8));float w9=smoothstep(.25,.15,D.y)*(1.-smoothstep(.80,.97,dot(normalize(D.xz+1e-5),vec2(-.4819,-.8762))));if(w9>0.&&panoR==0.)c9=mix(c9,pow(textureLod(pano,vec2(q.x,(90.-asin(.26+.02*D.y)*57.2957795)/101.25),max(l,5.)).rgb,vec3(2.8))*.92,w9);return c9*12.*panoK;}",2)
    s.sub("lightDir.set(d.sun[0],L.flood?Math.max(.62,d.sun[1]):d.sun[1],d.sun[2]).normalize();","lightDir.set(d.sun[0],L.flood?Math.max(.62,d.sun[1]):d.sun[1],d.sun[2]).normalize();B9sky=d.sun;if(L.dir)lightDir.set(...L.dir).normalize();")
    s.sub("uniform sampler2D pano;uniform float panoK;","uniform sampler2D pano;uniform float panoK,panoR;",2);s.sub("const skyU={","const skyU={panoR:{value:0},")
    assert "vec2(.5+atan(D.x,-D.z)*.15915494," in s.t;s.t=s.t.replace("vec2(.5+atan(D.x,-D.z)*.15915494,","vec2(fract(.5+atan(D.x,-D.z)*.15915494+panoR),")
    s.sub("look.y-=Math.min(3.15,","look.y-=Math.min(1.5,")
    s.sub('let loss=Math.min(.59,.004+.0035*f+.00029*f*f)/toughness(c)','let loss=.42*Math.min(.59,.004+.0035*f+.00029*f*f)/toughness(c)')
    s.sub('Mouse steers · Shift boost · Space slide · Right button brake','Mouse steers · Shift boost · Space slide · Right button brake · R reset')
    s.sub("WASD drive · Shift boost · Space slide · C look back'","WASD drive · Shift boost · Space slide · C look back · R reset'")
    s.sub('distance=(9.2+Math.max(0,A.v-23)*.11)','distance=(7.7+Math.min(1.5,Math.max(0,A.v-23)*.024))')
    s.sub('cam.position.y=A.p.y+camRise+3.55','cam.position.y=A.p.y+camRise+2.95')
    s.sub('clamp(.42*(1/60)','clamp(.30*(1/60)')
    # a boost that lasts, a quieter wind, and no broken-glass crackle under the tyres
    s.sub('c.charge-dt/(2.25*spec(c).boost)','c.charge-dt/(5.8*spec(c).boost)')
    s.sub('if(active&&!A.air&&speed>3&&t>nextCrunch){','if(false){')
    s.sub('Math.min(.38,speed*.004+(slip?.18:0)+(A.firing?.18:0))','Math.min(.12,speed*.0006+(slip?.012:0)+(A.firing?.07:0))')
    s.sub('hiss.frequency.setTargetAtTime(slip?1550:A.firing?800:340','hiss.frequency.setTargetAtTime(A.firing?620:260')
    s.sub('if(win){if(!c.k){smashScore(win);noteProp(b)}','if(win){rHit(c,b,sp);if(!c.k){smashScore(win);noteProp(b)}')
    # the camera glides over drops instead of flinching at them
    s.sub('look.y+=1.45+clamp((ground(look.x,look.z)-ground(A.p.x,A.p.z))*.6,-1.6,1.6);if(A.air)look.y-=Math.min(1.5,Math.max(0,A.p.y-ground(A.p.x,A.p.z))*.18)','{let up9=A.air?camTip*Math.exp(-frameDt*1.2)-0:clamp((ground(look.x,look.z)-ground(A.p.x,A.p.z))*.6,-1.6,1.6),dn9=A.air?Math.min(1.2,Math.max(0,A.p.y-ground(A.p.x,A.p.z))*.18):0;if(A.air)up9=0;let k9=dv.cut?1:1-Math.exp(-frameDt*4.5);camTip+=clamp((up9-dn9-camTip)*k9,-frameDt*3.2,frameDt*3.2);look.y+=1.45+camTip}')
    s.sub('cam.position.y=Math.max(cam.position.y,ground(cam.position.x,cam.position.z)+1.6)','{let n9=Math.max(0,ground(cam.position.x,cam.position.z)+1.6-cam.position.y);camLift=n9>camLift?camLift+(n9-camLift)*Math.min(1,frameDt*16):camLift+(n9-camLift)*Math.min(1,frameDt*5);cam.position.y+=Math.max(camLift,Math.min(n9,n9-1.2));if(RW.ready&&A.rc&&!A.rc.path&&A.rc.i>RW.info.cave[0]-60&&A.rc.i<RW.info.cave[1]+30){let i9=nearest(rRoad(0),cam.position.x,cam.position.z,A.rc.i,40,40)[0];cam.position.y=Math.min(cam.position.y,rRoofAt(cam.position.x,cam.position.z,i9)-.9)}}')
    s.sub('let camYaw=0,camRise=0,','let camTip=0,camLift=0,camYaw=0,camRise=0,')
    s.sub('A.p.clone().addScaledVector(f,4.3*(1-','A.p.clone().addScaledVector(f,3.4*(1-')
    # the lens goes between the steady picture and the shutter
    s.sub('let P=print10.uniforms;P.t.value=now.texture;','now=wetPass(lensPass(now,F,w,h),F,w,h);let P=print10.uniforms;P.t.value=now.texture;')
    s.sub('calm?0:clamp(.30*(1/60)','calm?0:clamp(.32*(1/60)');s.sub('V*=min(1.,.04/max(length(V),1e-5))','V*=min(1.,.040/max(length(V),1e-5))')
    s.sub('K.t.value=q.lit.texture;K.h.value','K.t.value=airPass(q,F,w,h);K.h.value')
    s.sub("(k==='menu2'?'nave':k)+'.mp3'","(k==='menu2'?'nave':TRK[k]?.song||k)+'.mp3'")
    s.sub("b.quiet<(b.brittle?55:38)","b.quiet<(b.kind==='leap'?12:b.brittle?55:38)")
    s.sub("{b.quiet-=6;continue}","{b.quiet-=b.kind==='leap'?1:6;continue}")
    s.sub("pop('+200','THROUGH THE ROSE WINDOW','#ffb8f0')","pop('+200','THROUGH THE '+b.name.toUpperCase(),'#ffb8f0')")
    # shadows stay as they are in a race: switching them rebuilds every surface at once, which is a pause of seconds
    s.sub("const LADDER=[[2,1,1],[1,1,1],[0,1,1],[0,1,.82],[0,0,.82],[0,0,.68],[0,0,.6]]","const LADDER=PHONE?[[2,1,1],[1,1,1],[0,1,1],[0,1,.82],[0,0,.82],[0,0,.68],[0,0,.6]]:[[2,1,1],[1,1,1],[0,1,1],[0,1,.82],[0,1,.72],[0,1,.62],[0,1,.55]]")
    # settings: no crash tests, columns, and one switch for every sound
    import re as re9
    a=s.t.index('<h3 style="margin-top:12px">For fun</h3><label for=testMode>');b=s.t.index('</label>',a)+8;s.t=s.t[:a]+s.t[b:]
    s.sub("$('testMode').onchange=function(){let mode=this.value;this.value='';launchDemo(mode);mixSound()}","")
    s.sub("M turns the music on or off","M turns all sound on or off")
    s.sub("master.gain.setTargetAtTime(.45*+$('fxVol').value/100,","master.gain.setTargetAtTime(memory.opts?.mute?0:.45*+$('fxVol').value/100,")
    s.sub("setTargetAtTime(FXL*(+$('fxVol').value/100),","setTargetAtTime(memory.opts?.mute?0:FXL*(+$('fxVol').value/100),")
    s.sub("if(dx&&c.type==='range'){let s=","if(dx&&c.type==='range'&&(root.id!=='panel'||c.classList.contains('grab'))){let s=")
    s.sub("if(dx&&c.tagName==='SELECT'){let n=","if(root.id==='panel'&&!go9){let e=panelMove(dx,dy,L,c);if(e){focusOn(e);tone(420,470,.04,.05,'triangle')}return}\n if(dx&&c.tagName==='SELECT'){let n=")
    s.sub("'trophies','panel','levels'].includes(root.id)","'trophies','levels'].includes(root.id)")
    s.sub(", T chats online.",".");s.sub(", up on the D-pad chats online","")
    s.sub("root.id==='trophies'?b+'<b>LB</b><b>RB</b>Next arena':a+b}","root.id==='trophies'?b+'<b>LB</b><b>RB</b>Next arena':root.id==='panel'&&document.activeElement?.type==='range'?'<b class=a>A</b>'+(document.activeElement.classList.contains('grab')?'Done':'Adjust')+b:a+b}")
    s.sub("function navMove(dx,dy){","function navMove(dx,dy,go9){")
    s.sub("else navMove(1,0);return}if(e.type==='range')return;","else navMove(1,0,true);return}if(e.type==='range'){if(root.id==='panel')e.classList.toggle('grab');return}")
    s.sub("if(root.id==='panel')return closeOptions()","if(root.id==='panel'){if(root.querySelector('.grab'))return grabOff();return closeOptions()}")
    s.sub("Last car standing wins. Everyone else gets swept up. Boosting shields your car. Green rings and crystals mend your glass. Knockouts pay more each time, and one rival carries a 2,000 point bounty. First place and winning bets pay the most.","First across the line after the last lap wins. Everyone else gets excuses. Smash the crates of glass to mend your car. Passing and wrecking rivals fills your boost, and so do the blue arrows. Walls cost you health. They always win.")
    s.sub("end:$('again')","end:$('nextRace')")
    for a,b in ((',#again,',',#nextRace,'),(',#again:hover,',',#nextRace:hover,'),('#go,#again{','#go,#nextRace{')):
        assert a in s.t,a;s.t=s.t.replace(a,b)
    js=''.join(open(H+f).read() for f in ('a_world.js','b_water.js','c_race.js','d_decor.js','e_scene.js','f_more.js','g_brief.js','h_places.js','i_air.js','j_wet.js','k_set.js','l_end.js') if __import__('os').path.exists(H+f))
    js=js.replace('/*MAPS*/',open(H+'maps.json').read())
    s.sub("\nresize();loadRealm(",'\n'+js+"\nresize();loadRealm(")
