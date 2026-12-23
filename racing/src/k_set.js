// ================================================================ settings: one switch for all sound, and columns you can walk between
function musicShow(){let on=!memory.opts.mute;for(let b of document.querySelectorAll('.mus')){b.innerHTML='<i>♪</i>Sound '+(on?'on':'off');b.setAttribute('aria-pressed',on);b.classList.toggle('off',!on)}}
function musicFlip(){if(memory.opts.mute){memory.opts.mute=0;if(!(+$('musicVol').value>0)&&!(+$('fxVol').value>0))for(let [k,v] of [['musicVol',70],['fxVol',60]]){$(k).value=memory.opts[k]=v;$(k+'N').textContent=v+'%'}}else memory.opts.mute=1;remember();musicShow();startSound();mixSound()}
$('fxVol').addEventListener('input',()=>{memory.opts.mute=0;musicShow();mixSound()})
{let st=document.createElement('style');st.textContent='#panel input[type=range].grab{outline:3px solid #ffd27a!important;outline-offset:5px;border-radius:8px}#panel #oRow button{min-width:0}';document.head.append(st)}
const grabOff=()=>{for(let e of document.querySelectorAll('#panel .grab'))e.classList.remove('grab')}
// left and right: first along the row you are in, then over to the next column at about the same height
function panelMove(dx,dy,L,c){let sec=[...$('panel').querySelectorAll('section')],s=c.closest('section'),box=e=>e.getBoundingClientRect(),a=box(c),my=b=>(b.top+b.bottom)/2;grabOff()
 if(dy){let M=s?L.filter(e=>s.contains(e)):[],best=null,bd=1e9;for(let e of M){let b=box(e),d=(my(b)-my(a))*dy;if(d>8&&d+Math.abs(b.left-a.left)*.2<bd){bd=d+Math.abs(b.left-a.left)*.2;best=e}}
  if(!best){let i=s?sec.indexOf(s):-1,n=dy>0?i+1:-1;if(!s)best=dy>0?L.find(e=>sec[0].contains(e)):null;else if(dy<0)best=$('panelDone');else if(sec[n]&&box(sec[n]).top>a.bottom)best=L.find(e=>sec[n].contains(e))}return best}
 if(!s)return dx>0?L.find(e=>sec[0].contains(e)):null
 let row=L.filter(e=>s.contains(e)&&e!==c&&Math.abs(my(box(e))-my(a))<14&&(box(e).left-a.left)*dx>4).sort((p,q)=>(box(p).left-box(q).left)*dx)[0];if(row)return row
 let t=sec[sec.indexOf(s)+dx];if(!t)return null;let M=L.filter(e=>t.contains(e));if(dx<0){let r=Math.max(...M.map(e=>box(e).left));M=M.filter(e=>!M.some(q=>q!==e&&Math.abs(my(box(q))-my(box(e)))<14&&box(q).left>box(e).left))}
 return M.sort((p,q)=>Math.abs(my(box(p))-my(a))-Math.abs(my(box(q))-my(a)))[0]}
$('panel').addEventListener('pointerdown',e=>{grabOff();if(e.target.type==='range')e.target.classList.add('grab')});$('panel').addEventListener('focusout',grabOff)
// the keyboard follows the same rules as the controller here
addEventListener('keydown',e=>{if($('panel').hidden||navRoot()!==$('panel'))return;let d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.code],c=document.activeElement;if(d){e.preventDefault();e.stopImmediatePropagation();navMove(...d)}else if((e.code==='Enter'||e.code==='Space')&&$('panel').contains(c)&&(c.type==='range'||c.tagName==='SELECT')){e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)navPress()}},true)
