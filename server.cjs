#!/usr/bin/env node
/* Shatterdrive multiplayer server. No packages to install: `node server.cjs`, then open the address it prints.
   It serves the game, keeps the list of game servers, checks names, hands out join codes and passes match data between players.
   Settings (environment variables): PORT (8080), ROOMS (how many always-open public servers, 6), MAX_PLAYERS (all connections, 200), GAME (path of the game file) */
const http=require('http'),fs=require('fs'),path=require('path'),crypto=require('crypto'),zlib=require('zlib'),os=require('os')
const {checkName}=require('./name-filter.cjs')
const PORT=+process.env.PORT||8080,STANDING=+(process.env.ROOMS??6),MAXALL=+process.env.MAX_PLAYERS||200,GAME=process.env.GAME||path.join(__dirname,'index.html'),VERSION=1,SEATS=9
const TITLES=['Amber Arena','Rose Cathedral Club','Frostbite League','Garden Party','Neon Nights','Deep End Derby','Foundry Fights','Lantern Lane','Moonshot','Midnight Circus','Kaleidoscope Cup']
// ---- the page
let page=null,packed=null,tag=''
function load(){page=fs.readFileSync(GAME);packed=zlib.gzipSync(page,{level:6});tag='"'+crypto.createHash('sha1').update(page).digest('hex').slice(0,16)+'"'}
try{load()}catch{console.log('No game file at '+GAME+'. The server still runs matches; put index.html beside it to serve the game too.')}
const files=new Map
function surface(n){if(files.has(n))return files.get(n);if(files.size>200)return null;let f=null;try{let raw=fs.readFileSync(path.join(path.dirname(GAME),'ground',n+'.js'));f={raw,gz:zlib.gzipSync(raw,{level:6}),tag:'"'+crypto.createHash('sha1').update(raw).digest('hex').slice(0,16)+'"'}}catch{}files.set(n,f);return f}
const server=http.createServer((q,r)=>{
 let u=q.url.split('?')[0]
 if(u==='/health'){r.writeHead(200,{'content-type':'application/json'});return r.end(JSON.stringify({ok:true,players:clients.size,servers:rooms.size}))}
 if((u==='/'||u==='/index.html')&&page){
  if(q.headers['if-none-match']===tag){r.writeHead(304);return r.end()}
  let gz=/\bgzip\b/.test(q.headers['accept-encoding']||'');r.writeHead(200,{'content-type':'text/html; charset=utf-8','cache-control':'no-cache',etag:tag,vary:'accept-encoding',...(gz?{'content-encoding':'gzip'}:{})});return r.end(q.method==='HEAD'?undefined:gz?packed:page)}
 // ground and wall surfaces, one small file each, fetched by the game when an arena needs them
 let m=/^\/ground\/([a-z_]{2,24})\.js$/.exec(u),f=m&&surface(m[1])
 if(f){if(q.headers['if-none-match']===f.tag){r.writeHead(304);return r.end()}let gz=/\bgzip\b/.test(q.headers['accept-encoding']||'');r.writeHead(200,{'content-type':'text/javascript; charset=utf-8','cache-control':'public, max-age=3600',etag:f.tag,vary:'accept-encoding',...(gz?{'content-encoding':'gzip'}:{})});return r.end(q.method==='HEAD'?undefined:gz?f.gz:f.raw)}
 // songs, streamed from disk so that browsers can seek and loop
 let so=/^\/(music|art)\/([a-z_]{2,24})\.(mp3|jpg)$/.exec(u);if(so){let file=path.join(path.dirname(GAME),so[1],so[2]+'.'+so[3]),st=null;try{st=fs.statSync(file)}catch{}
  if(st){let R=/^bytes=(\d*)-(\d*)$/.exec(q.headers.range||''),a=0,z=st.size-1;if(R&&(R[1]||R[2])){if(R[1]){a=+R[1];if(R[2])z=Math.min(z,+R[2])}else a=Math.max(0,st.size-R[2]);if(a>z){r.writeHead(416,{'content-range':'bytes */'+st.size});return r.end()}}else R=null
   r.writeHead(R?206:200,{'content-type':so[3]==='jpg'?'image/jpeg':'audio/mpeg','accept-ranges':'bytes','content-length':z-a+1,'cache-control':'public, max-age=86400',...(R?{'content-range':'bytes '+a+'-'+z+'/'+st.size}:{})});if(q.method==='HEAD')return r.end();return fs.createReadStream(file,{start:a,end:z}).on('error',()=>r.destroy()).pipe(r)}}
 r.writeHead(404,{'content-type':'text/plain'});r.end('Not found')})
// ---- websocket framing
class Sock{
 constructor(s){this.s=s;this.buf=Buffer.alloc(0);this.parts=[];this.open=true;s.setNoDelay(true);s.on('data',d=>this.feed(d));s.on('close',()=>this.end());s.on('error',()=>this.end())}
 feed(d){
  this.buf=this.buf.length?Buffer.concat([this.buf,d]):d;if(this.buf.length>262144)return this.kill()
  for(;;){let b=this.buf;if(b.length<2)return;let fin=b[0]&128,op=b[0]&15,mask=b[1]&128,n=b[1]&127,o=2
   if(n===126){if(b.length<4)return;n=b.readUInt16BE(2);o=4}else if(n===127)return this.kill()
   if(!mask||n>16384)return this.kill();if(b.length<o+4+n)return
   let k=b.subarray(o,o+4),p=Buffer.from(b.subarray(o+4,o+4+n));for(let i=0;i<n;i++)p[i]^=k[i&3];this.buf=b.subarray(o+4+n)
   if(op===8){this.frame(8,Buffer.alloc(0));return this.kill()}
   if(op===9){this.frame(10,p);continue}
   if(op===10){this.alive=Date.now();continue}
   if(op>2)return this.kill();this.parts.push(p);if(this.parts.length>8)return this.kill()
   if(fin){let m=Buffer.concat(this.parts).toString('utf8');this.parts=[];this.alive=Date.now();try{this.onmessage?.(m)}catch(e){console.error('message',e)}}}}
 frame(op,p){if(!this.open)return;let n=p.length,h=n<126?Buffer.from([128|op,n]):n<65536?Buffer.from([128|op,126,n>>8,n&255]):null;if(h)this.s.write(Buffer.concat([h,p]))}
 send(o){if(this.s.writableLength>1<<20)return this.kill();this.frame(1,Buffer.from(typeof o==='string'?o:JSON.stringify(o)))}
 kill(){this.s.destroy();this.end()}
 end(){if(!this.open)return;this.open=false;this.onclose?.()}
}
server.on('upgrade',(q,s)=>{
 let key=q.headers['sec-websocket-key'];if(q.url.split('?')[0]!=='/ws'||!key||clients.size>=MAXALL){s.end('HTTP/1.1 503 Service Unavailable\r\n\r\n');return}
 s.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: '+crypto.createHash('sha1').update(key+'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64')+'\r\n\r\n')
 join(new Sock(s))})
// ---- game servers
const clients=new Set,rooms=new Map,letters='ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
const code=()=>{for(;;){let c='';for(let b of crypto.randomBytes(5))c+=letters[b%32];if(!rooms.has(c)&&checkName(c+' ok').ok)return c}}
function open(o){let r={code:code(),title:'Server',open:true,realm:-1,grade:'derby',bots:true,max:SEATS,standing:false,phase:'wait',now:0,seats:[],since:Date.now(),...o};rooms.set(r.code,r);return r}
for(let i=0;i<STANDING;i++)open({title:TITLES[i%TITLES.length],realm:i%11,standing:true})
const head=r=>({code:r.code,title:r.title,realm:r.realm,now:r.now,grade:r.grade,bots:r.bots,max:r.max,open:r.open,phase:r.phase,n:r.seats.length,standing:r.standing})
const peer=c=>({id:c.id,name:c.name,car:c.car,look:c.look,at:c.at,away:c.away})
const tell=(r,o,but)=>{let m=JSON.stringify(o);for(let c of r.seats)if(c!==but)c.k.send(m)}
const roster=r=>tell(r,{t:'peers',peers:r.seats.map(peer),room:head(r)})
const host=r=>r.seats.find(c=>!c.away)||r.seats[0]
const list=()=>[...rooms.values()].filter(r=>r.open).sort((a,b)=>b.seats.length-a.seats.length||a.since-b.since).slice(0,60).map(head)
const int=(v,a,b,d)=>Number.isInteger(v)&&v>=a&&v<=b?v:d
function leave(c){let r=c.room;if(!r)return;c.room=null;r.seats=r.seats.filter(x=>x!==c);if(!r.seats.length){if(!r.standing)rooms.delete(r.code);else{r.phase='wait'}}else roster(r)}
function freeCar(r,want,me){let used=new Set(r.seats.filter(c=>c!==me).map(c=>c.car));if(!used.has(want))return want;for(let i=1;i<9;i++)if(!used.has((want+i)%9))return (want+i)%9;return -1}
function enter(c,r){leave(c);c.car=freeCar(r,c.car,c);c.at=Date.now();c.away=false;r.seats.push(c);c.room=r;c.k.send({t:'joined',you:c.id,room:head(r),peers:r.seats.map(peer)});roster(r)}
let ids=0
function join(k){
 let c={k,id:'p'+(++ids).toString(36)+crypto.randomBytes(2).toString('hex'),name:null,car:0,look:0,room:null,at:0,away:false,tokens:120,stamp:Date.now(),tries:0,badAt:0};k.alive=Date.now();clients.add(c)
 k.onclose=()=>{clients.delete(c);leave(c)}
 k.onmessage=raw=>{
  let now=Date.now();c.tokens=Math.min(160,c.tokens+(now-c.stamp)*.08);c.stamp=now;if(c.tokens<1){if(++c.badAt>400)k.kill();return}c.tokens--
  let m;try{m=JSON.parse(raw)}catch{return}if(!m||typeof m!=='object')return
  if(m.t==='hi'){let q=checkName(m.name);if(!q.ok)return k.send({t:'bad',why:q.why})
   if(m.v!==VERSION)return k.send({t:'bad',why:'This page is out of date. Reload it to play online.'})
   let name=q.name,n=2;while([...clients].some(x=>x!==c&&x.name&&x.name.toLowerCase()===name.toLowerCase()))name=q.name.slice(0,11).trim()+' '+n++
   c.name=name;c.car=int(m.car,0,8,0);c.look=int(m.look,0,9,0);if(c.room)roster(c.room);return k.send({t:'hi',id:c.id,name})}
  if(!c.name)return k.send({t:'bad',why:'Enter a name to play online.'})
  let r=c.room
  switch(m.t){
   case 'list':return k.send({t:'list',rooms:list(),online:clients.size})
   case 'new':{if([...rooms.values()].filter(x=>!x.standing).length>=80)return k.send({t:'err',why:'The server is full of games right now. Join one from the list.'})
    let q=checkName(m.title||c.name);enter(c,open({title:q.ok?(m.title?q.name:q.name+'\'s server'):c.name+'\'s server',open:m.open!==false,realm:int(m.realm,-1,10,-1),grade:['rookie','derby','brutal'].includes(m.grade)?m.grade:'derby',bots:m.bots!==false,max:int(m.max,2,SEATS,SEATS)}));return}
   case 'join':{let to=rooms.get(String(m.code||'').toUpperCase().replace(/[^A-Z0-9]/g,''))
    if(!to){if(++c.tries>30)return k.kill();return k.send({t:'err',why:'No server has that code. Check it and try again.'})}
    if(to===r)return;if(to.seats.length>=to.max)return k.send({t:'err',why:'That server is full.'});c.tries=0;return enter(c,to)}
   case 'leave':leave(c);return k.send({t:'left'})
   case 'car':if(!r)return;{let w=int(m.car,0,8,c.car),f=freeCar(r,w,c);if(f===w)c.car=w;c.look=int(m.look,0,9,0);return roster(r)}
   case 'away':if(r&&c.away!==!!m.on){c.away=!!m.on;roster(r)}return
   case 'phase':if(!r||host(r)!==c||!['wait','race'].includes(m.p))return;r.phase=m.p;r.now=int(m.now,0,10,r.now);return tell(r,{t:'room',room:head(r)})
   case 'x':{if(!r||typeof m.k!=='string'||m.k.length>12)return;if(['load','go','end','tick'].includes(m.k)&&host(r)!==c)return;return tell(r,{t:'x',k:m.k,from:c.id,d:m.d},c)}
   case 's':if(r&&Array.isArray(m.d)&&m.d.length<=9)return tell(r,{t:'s',from:c.id,d:m.d},c)}}}
setInterval(()=>{let now=Date.now();for(let c of clients){if(now-c.k.alive>25000)c.k.kill();else c.k.frame(9,Buffer.alloc(0))}},8000).unref?.()
server.listen(PORT,()=>{console.log('\n  Shatterdrive server is running\n\n  On this computer:   http://localhost:'+PORT);for(let l of Object.values(os.networkInterfaces()).flat())if(l&&l.family==='IPv4'&&!l.internal)console.log('  On your network:    http://'+l.address+':'+PORT);console.log('\n  '+STANDING+' public servers open. Press Ctrl+C to stop.\n')})
module.exports={server}
