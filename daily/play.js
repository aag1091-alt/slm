(async()=>{
const el=id=>document.getElementById(id);
const iso=t=>new Date(t).toISOString().slice(0,10);
const now=iso(Date.now()), requested=new URLSearchParams(location.search).get('day');
const duel=!!el('round');
const chosen=/^20\d\d-\d\d-\d\d$/.test(requested)&&requested<=now&&Number.isFinite(Date.parse(requested))&&iso(requested)===requested?requested:now;
const day=duel?iso(Date.parse(chosen)-((new Date(chosen).getUTCDay()+6)%7)*86400000):chosen;
const route=duel?'/duel/':'/daily/';
const epoch=Date.parse(day), n=Math.floor(epoch/86400000)%36;
el('date').textContent=day+' UTC';
el('previous').href=route+'?day='+iso(epoch-(duel?7:1)*86400000);
const load=async file=>{const r=await fetch('/challenge/'+file+'.json');if(!r.ok)throw Error();return r.json()};
let q,key,quick;
try{[q,key,quick]=await Promise.all(['questions','scoring','quick'].map(load))}
catch{el('ticket').textContent='Could not load today’s incident. Please refresh.';return}
const week=Math.floor(epoch/604800000);
const ids=Array.from({length:duel?4:1},(_,j)=>{
 const slot=duel?(week*4+j)%36:n;
 const site=Object.keys(quick)[slot%12].split('-')[0];
 return ['diagnose','respond','verify'].map(s=>site+'-'+[0,7,42][Math.floor(slot/12)]+'-'+s)
}).flat();
const aiHit=id=>key[id].net===key[id].correct;
const choices={},results=[],button=el('next');
const event=action=>document.dispatchEvent(new CustomEvent('netconfig-count',{detail:{action,key:duel?'duel':'daily'}}));
function add(parent,tag,text){
 const e=document.createElement(tag);e.textContent=text;parent.append(e);return e
}
function present(i){
 const k=ids[i],item=q[k],ticket=el('ticket'),answers=el('answers'),fb=el('feedback');
 ticket.replaceChildren();answers.replaceChildren();fb.replaceChildren();
 [...el('steps').children].forEach((s,j)=>s.className=j===i%3?'current':j<i%3?(results[i-i%3+j]?'right':'wrong'):'');
 add(ticket,'h2',item.site);add(ticket,'p',item.incident);
 const gauges=add(ticket,'div','');gauges.className='gauges';
 for(const [label,value] of Object.entries(item.readings)){
  const cell=add(gauges,'div','');add(cell,'small',label);add(cell,'strong',value)
 }
 item.evidence.forEach(line=>add(ticket,'p',line));
 add(ticket,'h3',item.question);
 const picks=new Set();
 button.disabled=true;button.textContent='Lock answer';
 el('hint').textContent='Select '+item.select;
 for(const [letter,desc] of Object.entries(item.options)){
  const b=add(answers,'button',letter+' · '+desc);b.setAttribute('aria-pressed','false');
  b.onclick=()=>{
   if(picks.has(letter))picks.delete(letter);
   else if(picks.size<item.select)picks.add(letter);
   else if(item.select===1){picks.clear();picks.add(letter)}
   for(const opt of answers.children)opt.setAttribute('aria-pressed',String(picks.has(opt.textContent[0])));
   button.disabled=picks.size!==item.select;
   el('hint').textContent=picks.size+' of '+item.select+' selected';
  }
 }
 button.onclick=()=>{
  if(duel)el('round').textContent='Site '+(1+Math.floor(i/3))+' / 4';
  if(!i)event(duel?'duelStart':'dailyStart');
  choices[k]=[...picks].sort().join('');
  const ref=key[k], ok=[...picks].sort().join('')===ref.correct;
  results.push(ok);
  for(const b of answers.children){b.disabled=true;b.className=ref.correct.includes(b.textContent[0])?'right':picks.has(b.textContent[0])?'wrong':''}
  el('steps').children[i%3].className=ok?'right':'wrong';
  el('hint').textContent='';
  add(fb,'strong',(ok?'Correct':'Missed')+' · '+ref.correct.split('').join(' + '));
  add(fb,'p',ref.why);
  if(duel){
   el('human').textContent='You · '+results.filter(Boolean).length;
   el('ai').textContent='NetConfig 4B · '+ids.slice(0,i+1).filter(aiHit).length;
   add(fb,'p','4B chose '+ref.net.split('').join(' + ')+(aiHit(k)?' · Correct':' · Missed'));
  }
  if(i<ids.length-1){
   button.textContent=i%3===2?'Next site →':i%3===0?'Next · Respond →':'Next · Verify →';
   button.onclick=()=>{present(i+1);if(duel)el('round').textContent='Site '+(1+Math.floor((i+1)/3))+' / 4';el('steps').scrollIntoView();answers.firstChild.focus({preventScroll:true})}
  }else{
   button.hidden=true;event(duel?'duelFinish':'dailyFinish');
   const total=results.filter(Boolean).length, base=ids.filter(id=>key[id].net===key[id].correct).length;
   if(duel){
    add(fb,'h2',(total===base?'Draw':total>base?'You win':'4B wins')+' · You '+total+' / 12 · AI '+base+' / 12');
    ['Diagnose','Respond','Verify'].forEach((name,j)=>{
     const count=arr=>arr.filter((hit,p)=>p%3===j&&hit).length;
     add(fb,'p',name+' · You '+count(results)+'/4 · AI '+count(ids.map(aiHit))+'/4')
    });
    window.scorecard(el('result'),'Human vs AI',results,base,route+'?day='+day,'Week of '+day);
    if(day===iso(Date.now()-((new Date().getUTCDay()+6)%7)*86400000))window.offerScore(el('result'),'duel','human',choices,total);
    else add(el('result'),'p','Archived match · Only the current week accepts scores.');
    fb.scrollIntoView({block:'start'});return
   }
   add(fb,'h2',total+'/3 · '+(total===base?'Tied with':total>base?'Ahead of':'Behind')+' NetConfig 4B ('+base+'/3)');
   window.scorecard(el('result'),'Daily incident',results,base,'/daily/?day='+day,item.site+' · '+day);
   if(day===iso(Date.now()))window.offerScore(el('result'),'daily','human',choices,total);
   else add(el('result'),'p','Archived puzzle · Only today’s puzzle accepts scores.');
  }
  fb.scrollIntoView({block:'nearest'})
 }
}
present(0);
})();
