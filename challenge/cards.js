// Everything on the card is safe to show before another player tries the ticket.
window.scorecard = (root, label, results, baseline, path, subtitle) => {
  const key=path.startsWith('/duel/')?'duel':path.startsWith('/daily/')?'daily':path.endsWith('#agent')?'agent':'solo';
  const count=action=>document.dispatchEvent(new CustomEvent('netconfig-count',{detail:{key,action}}));
  const hits = results.filter(Boolean).length, total = results.length;
  const score = hits + '/' + total, url = 'https://slm.aag1091.com' + path;
  const grid = results.map((ok,i)=>(i && i%12===0?'\n':'')+(ok?'🟩':'⬜')).join('');
  const text = ['NetConfig · '+label, subtitle, score+' · 4B reference '+baseline+'/'+total,grid,'Try it free '+url].join('\n');
  const canvas = document.createElement('canvas');
  canvas.width=1200;canvas.height=720;
  canvas.setAttribute('role','img');
  canvas.setAttribute('aria-label',label+' '+score+' compared with '+baseline+' of '+total);
  const c=canvas.getContext('2d');
  const bg=c.createLinearGradient(0,0,1200,720);
  bg.addColorStop(0,'#151630');bg.addColorStop(1,'#393273');
  c.fillStyle=bg;c.fillRect(0,0,1200,720);
  function type(s,x,y,size,color='#fff',max=1060){
    c.font='bold '+size+'px DM, Arial, sans-serif';c.fillStyle=color;c.fillText(s,x,y,max);
  }
  type('NetConfig   /   '+label,66,92,40,'#93f1cd');
  type(subtitle,66,173,46);
  type(score,58,360,144,'#fff',530);
  type('CORRECT',69,413,24,'#c5c0ff');
  type('NetConfig 4B   '+baseline+' / '+total,68,493,35);
  const cols=total===3?3:total===12?4:12, size=total===3?110:total===12?84:33;
  results.forEach((ok,i)=>{
    const x=910-cols*size/2+i%cols*size,y=360-Math.ceil(total/cols)*size/2+Math.floor(i/cols)*size;
    c.fillStyle=ok?'#7aebbd':'#77749c';c.fillRect(x,y,size-6,size-6);
    if(total<108)type(ok?'✓':'×',x+size*.22,y+size*.65,size*.53,'#171833');
  });
  c.fillStyle='#757298';c.fillRect(66,563,1068,2);
  type(url.slice(8).split('#')[0],66,637,31,'#fff',785);
  type('PRACTICE',950,637,25,'#c5c0ff');
  const box=document.createElement('div');box.className='sharebox';
  const actions=document.createElement('div');actions.className='actions';
  const status=document.createElement('p');status.setAttribute('role','status');status.className='fine';
  function button(name,fn){
    const b=document.createElement('button');b.type='button';b.className='secondary';b.textContent=name;b.onclick=fn;actions.append(b);
  }
  button('Copy result',async()=>{
    try{await navigator.clipboard.writeText(text);count("cardCopy");status.textContent='Copied score and challenge link.'}
    catch{const t=document.createElement('textarea');t.readOnly=true;t.value=text;status.replaceChildren(t);t.select()}
  });
  const a=document.createElement('a');a.download='netconfig-'+total+'-score.png';a.href=canvas.toDataURL('image/png');
  a.className='ln primary';a.textContent='Save PNG ↓';a.onclick=()=>count("cardSave");actions.append(a);
  if(navigator.share)button('Share',async()=>{
    try{await navigator.share({title:'NetConfig',text});count('cardShare')}catch(e){if(e.name!=='AbortError')status.textContent='Use Copy result or Save PNG instead.'}
  });
  box.append(canvas,actions,status);root.replaceChildren(box);
};
