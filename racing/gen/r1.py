import t,sys,time
g=sys.argv[1] if len(sys.argv)>1 else 'derby';T=int(sys.argv[2]) if len(sys.argv)>2 else 400;ID=sys.argv[3] if len(sys.argv)>3 else 'canyon'
JS="""async([g,T])=>{grade=g;gradeSet=true;for(let c of cars)c.g.visible=true;launch();render=()=>{};count=0;garage=false;run=true;let P=A.rc,log=[],n0=performance.now(),st={ret:0,wreck:0};let r0=rReturn,where={};rReturn=(c,w)=>{let q=c.rc;let k=(w||(c.wreck?'wreck':'stuck'))+'@'+(q.path?rRoad(q.path).name:'')+Math.round(q.i/20)*20;where[k]=(where[k]||0)+1;r0(c,w)};let vmax=0,wet=0,air=0;
 RC.done=true; // the computer drives the player's car too
 let marks={};window.STEP=async(sec)=>{let k=0;for(;k<sec*60;k++){frameDt=1/60;update(1/120);update(1/120);for(let c of cars){vmax=Math.max(vmax,c.v);if(c.wet>.3)wet+=1/60;if(c.air)air+=1/60;if(!isFinite(c.p.x+c.p.y+c.v)){return 'NaN '+c.k}}if(performance.now()-n1>30000)break}return k/60};let n1=performance.now();let total=0;
 while(total<T&&performance.now()-n0<88000){n1=performance.now();let s=await STEP(20);if(typeof s==='string')return s;total+=s;if(cars.every(c=>c.rc.fin))break;await new Promise(r=>setTimeout(r,0));if(total%40<20)log.push(Math.round(RC.t)+'s: '+RC.order.map(c=>c.k+':'+Math.round(c.rc.total)).join(' '))}
 return {total,ms:Math.round((performance.now()-n0)/total/60*100)/100+' per frame',log,where,vmax,wet,air,fin:cars.map(c=>[c.k,c.skin,+c.rc.fin.toFixed(1),+c.rc.best.toFixed(1),+c.stress.toFixed(2)].join('/'))}}"""
def f(p):
    p.evaluate("()=>{render=()=>{}}")
    p.wait_for_function("RW.ready",timeout=60000,polling=300)
    if ID!='canyon':print(p.evaluate('id=>loadRealm(realms.findIndex(x=>x.id===id))',ID))
    r=p.evaluate(JS,[g,T]);
    if isinstance(r,str):print(r);return
    for l in r.pop('log'):print(l)
    for k,v in r.items():print(k,v)
t.go(f,480,270)
