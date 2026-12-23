import t,sys
JS="""async()=>{grade='derby';launch();render=()=>{};count=0;garage=false;run=true;RC.done=true;let c=cars[0];for(let o of cars)if(o.k){o.g.visible=false;o.p.set(0,0,-600)};let r=rRoad(0),p=rAt(r,3440,0);freshen(c,p.x,p.z,rAng(r,3440));c.rc.i=3440;c.rc.total=3440;c.rc.top=3440;c.v=45;c.charge=.3;let L=[r.y.slice(3560,3680).map((v,i)=>i%6?0:v).filter(v=>v).map(v=>v.toFixed(0)).join(' ')];for(let k=0;k<600;k++){update(1/120);for(let o of cars)if(o.k)o.p.set(0,0,-600);if(k%12==0)L.push([c.rc.i,c.p.y.toFixed(1),ground(c.p.x,c.p.z).toFixed(1),'v'+c.v.toFixed(0),'vy'+c.vy.toFixed(1),c.air?'air':'',c.wreck?'W':'',c.pitch.toFixed(2)].join(' '))}return L}"""
def f(p):
    p.evaluate("()=>{render=()=>{}}");p.wait_for_function("RW.ready",timeout=60000,polling=300);print('\n'.join(p.evaluate(JS)))
t.go(f,480,270)
