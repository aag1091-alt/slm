(async()=>{
const el=id=>document.getElementById(id);
const get=async name=>{const r=await fetch('/challenge/'+name+'.json'); if(!r.ok)throw Error();return r.json()};
let quick,full,key;
try{[quick,full,key]=await Promise.all(['quick','questions','scoring'].map(get))}
catch{el('ticket').textContent='Could not load the questions. Refresh or download the kit.';return}
const ids=Object.keys(quick);
const trackEvent=action=>document.dispatchEvent(new CustomEvent('netconfig-count',{detail:{key:'challenge',action}}));
el('bundle').onclick=async()=>{
 const packet=el('prompt').innerText+'\n\n'+JSON.stringify(quick);
 try{
  await navigator.clipboard.writeText(packet);
  el('bundle').textContent='Copied · Paste into your agent';
  trackEvent('packet');
 }catch{
  el('manual').hidden=false;el('packet').value=packet;el('packet').select();
 }
};
let solo={},i=0,score=0,picks=[],misses=[];
function line(tag,t){let p=document.createElement(tag);p.textContent=t;el('ticket').append(p)}
function render(){
 el('ticket').replaceChildren();el('answers').replaceChildren();picks=[];
 if(i===ids.length){
  el('progress').textContent='Complete';
  window.scorecard(el('soloCard'),'Solo practice',ids.map(id=>!misses.includes(id)),9,'/challenge/#play','Recovery checks');
  window.offerScore(el('soloCard'),'quick','human',solo,score);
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
 if(i===ids.length){solo={};i=0;score=0;misses=[];el('soloCard').replaceChildren()}
 else{if(i===0)trackEvent('start');if(i===ids.length-1)trackEvent('finish');solo[ids[i]]=picks.sort().join('');if(solo[ids[i]]===key[ids[i]].correct)score++;else misses.push(ids[i]);i++}
 render();el('play').scrollIntoView()
};
render();
el('copy').onclick=async()=>{try{await navigator.clipboard.writeText(el('prompt').innerText);el('copy').textContent='Copied'}catch{el('copy').textContent='Select the prompt above to copy'}};
let revision=0;
el('entry').oninput=e=>{
 revision++;el('agentCard').replaceChildren();
 if(e.target.id==='file')el('reply').value='';
 if(e.target.id==='reply')el('file').value='';
 el('review').replaceChildren();el('send').hidden=true;el('score').textContent=''};
el('entry').onsubmit=async e=>{
 e.preventDefault();el('agentCard').replaceChildren();const current=++revision;el('review').replaceChildren();el('send').hidden=true;
 try{
  let model=el('model').value.trim(),file=el('file').files[0];
  if(model&&!/^[A-Za-z0-9][A-Za-z0-9 ._+\/-]{0,47}$/.test(model))throw Error('Use letters, digits, spaces or . _ + / - in the name.');
  let text=el('reply').value.trim();
  if(!file&&!text)throw Error('Paste a JSON reply or choose a file.');
  if(file?file.size>100000:text.length>100000)throw Error('Use just the answer object, under 100 KB.');
  if(file)text=await file.text();
  if(current!==revision)return;
  const a=JSON.parse(text.trim().replace(/^```(?:json)?\s*([\s\S]*?)\s*```$/i,'$1'));
  if(!a||typeof a!=='object'||Array.isArray(a))throw Error('Expected one JSON object with ticket IDs.');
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
  trackEvent('scored');
  window.scorecard(el('agentCard'),'Agent practice',keys.map((k,j)=>key[k].correct===answers[j]),keys.filter(k=>key[k].net===key[k].correct).length,'/challenge/#agent',track==='quick'?'Recovery checks':'Full incident benchmark');
  if(!bad)window.offerScore(el('agentCard'),track,'agent',Object.fromEntries(keys.map((k,j)=>[k,answers[j]])),hits);
  else el('score').textContent+=' Correct invalid answers to submit anonymously.';
  if(track==='quick'&&hits<12){
   const review=document.createElement('details');
   const title=document.createElement('summary');
   title.textContent='Review missed tickets ('+(12-hits)+')';review.append(title);
   keys.forEach((k,j)=>{
    if(answers[j]===key[k].correct)return;
    const row=document.createElement('p');
    row.textContent=qs[k].site+' · '+(answers[j]==='X'?'Invalid choice':'Chose '+answers[j])+' · Expected '+key[k].correct+' — '+key[k].why;
    review.append(row);
   });
   el('review').append(review);
  }
  if(!model)return;
  let body=['NetConfig challenge v1',track,model,answers.join('.'),'','Runtime and decoding method: ','One lesson from a missed ticket: '].join('\n');
  el('send').href='https://github.com/aag1091-alt/slm/issues/new?'+new URLSearchParams({title:'[Challenge] '+model+' · '+track,body});
  el('send').hidden=false
 }catch(err){el('score').textContent=err instanceof SyntaxError?'Invalid JSON. Save only the answer object.':err.message}
}
})();
