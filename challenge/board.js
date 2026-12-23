(async()=>{
const el=id=>document.getElementById(id);
const get=async name=>{const r=await fetch('/challenge/'+name+'.json'); if(!r.ok)throw Error();return r.json()};
let quick,full,key;
try{[quick,full,key]=await Promise.all(['quick','questions','scoring'].map(get))}
catch{el('ticket').textContent='Could not load the questions. Refresh or download the kit.';return}
const ids=Object.keys(quick);
let i=0,score=0,picks=[],misses=[];
function line(tag,t){let p=document.createElement(tag);p.textContent=t;el('ticket').append(p)}
function render(){
 el('ticket').replaceChildren();el('answers').replaceChildren();picks=[];
 if(i===ids.length){
  el('progress').textContent='Complete';
  line('h3',score+'/12 · '+(score>9?'You beat NetConfig 4B':score===9?'You tied NetConfig 4B':'NetConfig 4B scored 9'));
  for(const k of misses)line('p',quick[k].site+' · '+key[k].why);
  el('next').textContent='Play again';el('hint').textContent='';return
 }
 const q=quick[ids[i]];
 el('progress').textContent='Ticket '+(i+1)+' of 12';
 line('h3',q.site);line('p',q.incident);line('p',Object.entries(q.readings).map(([a,b])=>a+' · '+b).join('   /   '));
 q.evidence.forEach(v=>line('p',v));line('p',q.question);
 el('hint').textContent='Select '+q.select;el('next').disabled=true;el('next').textContent='Lock answer';
 for(const [letter,v] of Object.entries(q.options)){
  let b=document.createElement('button');b.textContent=letter+' · '+v;b.setAttribute('aria-pressed','false');
  b.onclick=()=>{
   if(picks.includes(letter))picks=picks.filter(x=>x!==letter);
   else if(picks.length<q.select)picks.push(letter);
   b.setAttribute('aria-pressed',String(picks.includes(letter)));el('next').disabled=picks.length!==q.select;
   el('hint').textContent=picks.length+' of '+q.select+' selected'
  };el('answers').append(b)
 }
}
el('next').onclick=()=>{
 if(i===ids.length){i=0;score=0;misses=[]}
 else{if(picks.sort().join('')===key[ids[i]].correct)score++;else misses.push(ids[i]);i++}
 render();el('play').scrollIntoView()
};
render();
el('copy').onclick=async()=>{try{await navigator.clipboard.writeText(el('prompt').innerText);el('copy').textContent='Copied'}catch{el('copy').textContent='Select the prompt above to copy'}};
el('entry').oninput=()=>{el('send').hidden=true;el('score').textContent=''};
el('entry').onsubmit=async e=>{
 e.preventDefault();el('send').hidden=true;
 try{
  let model=el('model').value.trim(),file=el('file').files[0];
  if(!/^[A-Za-z0-9][A-Za-z0-9 ._+\/-]{0,47}$/.test(model))throw Error('Use letters, digits, spaces or . _ + / - in the name.');
  if(file.size>100000)throw Error('Use just the answer object, under 100 KB.');
  const a=JSON.parse(await file.text());
  const track=Object.keys(a).length===12?'quick':'full', qs=track==='quick'?quick:full, keys=Object.keys(qs);
  if(keys.length!==Object.keys(a).length||keys.some(k=>!Object.hasOwn(a,k)))throw Error('Answer IDs must match exactly the 12 or 108 supplied questions.');
  let hits=0,bad=0;
  const answers=keys.map(k=>{
   let raw=typeof a[k]==='string'?a[k].toUpperCase().replace(/\s/g,''):'', v=raw.replaceAll(',','').split('').sort();
   if(!/^[A-D](,?[A-D])*$/.test(raw)||v.length!==qs[k].select||new Set(v).size!==v.length||v.some(c=>!Object.hasOwn(qs[k].options,c))){bad++;return 'X'}
   if(v.join('')===key[k].correct)hits++;
   return v.join('')
  });
  el('score').textContent=hits+'/'+keys.length+' correct · '+bad+' invalid answers. '+(bad===keys.length?'Check the answer format.':'');
  if(bad===keys.length)return;
  let body=['NetConfig challenge v1',track,model,answers.join('.'),'','Runtime and decoding method: ','One lesson from a missed ticket: '].join('\n');
  el('send').href='https://github.com/aag1091-alt/slm/issues/new?'+new URLSearchParams({title:'[Challenge] '+model+' · '+track,body});
  el('send').hidden=false
 }catch(err){el('score').textContent=err instanceof SyntaxError?'Invalid JSON. Save only the answer object.':err.message}
}
})();
