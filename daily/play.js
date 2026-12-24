(async()=>{
const el=id=>document.getElementById(id);
const iso=t=>new Date(t).toISOString().slice(0,10);
const now=iso(Date.now()), requested=new URLSearchParams(location.search).get('day');
const day=/^20\d\d-\d\d-\d\d$/.test(requested)&&requested<=now&&Number.isFinite(Date.parse(requested))&&iso(requested)===requested?requested:now;
const epoch=Date.parse(day), n=Math.floor(epoch/86400000)%36;
el('date').textContent=day+' UTC';
el('previous').href='/daily/?day='+iso(epoch-86400000);
const load=async file=>{const r=await fetch('/challenge/'+file+'.json');if(!r.ok)throw Error();return r.json()};
let q,key,quick;
try{[q,key,quick]=await Promise.all(['questions','scoring','quick'].map(load))}
catch{el('ticket').textContent='Could not load today’s incident. Please refresh.';return}
const site=Object.keys(quick)[n%12].split('-')[0];
const ids=['diagnose','respond','verify'].map(s=>site+'-'+[0,7,42][Math.floor(n/12)]+'-'+s);
const results=[],button=el('next');
const event=action=>document.dispatchEvent(new CustomEvent('netconfig-count',{detail:{action,key:'daily'}}));
function add(parent,tag,text){
 const e=document.createElement(tag);e.textContent=text;parent.append(e);return e
}
function present(i){
 const k=ids[i],item=q[k],ticket=el('ticket'),answers=el('answers'),fb=el('feedback');
 ticket.replaceChildren();answers.replaceChildren();fb.replaceChildren();
 [...el('steps').children].forEach((s,j)=>s.className=j===i?'current':j<i?(results[j]?'right':'wrong'):'');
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
  if(!i)event('dailyStart');
  const ref=key[k], ok=[...picks].sort().join('')===ref.correct;
  results.push(ok);
  for(const b of answers.children){b.disabled=true;b.className=ref.correct.includes(b.textContent[0])?'right':picks.has(b.textContent[0])?'wrong':''}
  el('steps').children[i].className=ok?'right':'wrong';
  el('hint').textContent='';
  add(fb,'strong',(ok?'Correct':'Missed')+' · '+ref.correct.split('').join(' + '));
  add(fb,'p',ref.why);
  if(i<2){
   button.textContent=i===0?'Next · Respond →':'Next · Verify →';
   button.onclick=()=>{present(i+1);el('steps').scrollIntoView();answers.firstChild.focus({preventScroll:true})}
  }else{
   button.hidden=true;event('dailyFinish');
   const total=results.filter(Boolean).length, base=ids.filter(id=>key[id].net===key[id].correct).length;
   add(fb,'h2',total+'/3 · '+(total===base?'Tied with':total>base?'Ahead of':'Behind')+' NetConfig 4B ('+base+'/3)');
   window.scorecard(el('result'),'Daily incident',results,base,'/daily/?day='+day,item.site+' · '+day);
  }
  fb.scrollIntoView({block:'nearest'})
 }
}
present(0);
})();
