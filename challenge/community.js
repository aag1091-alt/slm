(() => {
 const api='https://script.google.com/macros/s/AKfycbyc7ajzbPSUsRLH83rwmiFx1HiiB3HCs0paXsG8_2zdrVzr2C_i5_lAEbStNZnqZMDT/exec';
 const get=id=>document.getElementById(id);
 const target=get('communityRows');
 const titles={duel:'Weekly match',daily:'Daily puzzle',quick:'Recovery',full:'Full benchmark'};
 const options={credentials:'omit',referrerPolicy:'no-referrer',cache:'no-store'};
 function add(parent,tag,text){
  const node=document.createElement(tag);node.textContent=text;parent.append(node);return node
 }
 function render(board){
  if(!target)return;
  target.replaceChildren();
  for(const [track,title] of Object.entries(titles)){
   const panel=add(target,'div','');panel.className='communityRow';
   add(panel,'strong',title);
   for(const kind of ['human','agent']){
    const row=board[track+'_'+kind];
    const cell=add(panel,'div','');
    add(cell,'small',kind==='human'?'People':'Agents');
    add(cell,'b',row?'Best '+row.best+'/'+row.total:'No scores yet');
    if(row)add(cell,'small',row.count+' submitted · Avg '+(row.sum/row.count).toFixed(1));
   }
  }
 }
 if(target)get('loadCommunity').onclick=async function(){
  this.disabled=true;const note=get('boardStatus');note.textContent='Loading scores…';
  try{
   const response=await fetch(api,{...options,signal:AbortSignal.timeout(18000)});
   const data=await response.json();
   if(data.v!==1||!data.board)throw Error();
   render(data.board);note.textContent='Updated just now.';this.textContent='Refresh scores'
  }catch{note.textContent='Could not load the board. Try again later. Local play still works.'}
  finally{this.disabled=false}
 };
 window.offerScore=(root,track,kind,answers,expected)=>{
  const box=add(root,'section','');box.className='box desk';
  add(box,'h3','Join the '+titles[track].toLowerCase()+' board');
  const info=add(box,'p','Optional. Send only ticket IDs, selected letters, track, format version and player type ('+kind+') to Google Apps Script. Google receives your connection IP. We store grouped scores and briefly cache a digest to limit repeats. No name or account. Published totals cannot be individually withdrawn.');
  info.className='fine';
  const button=add(box,'button','Submit anonymously');button.type='button';button.className='primary';
  const status=add(box,'p','');status.setAttribute('role','status');
  const link=add(box,'a','View community scores →');link.href='/challenge/#community';
  button.onclick=async()=>{
   if(button.disabled)return;
   button.disabled=true;status.textContent='Checking answers…';
   try{
    const response=await fetch(api,{...options,method:'POST',headers:{'Content-Type':'text/plain;charset=UTF-8'},body:JSON.stringify({v:1,kind,track,answers}),signal:AbortSignal.timeout(20000)});
    const data=await response.json();
    if(!data.ok){
     status.textContent=data.error==='busy'?'The board is busy. Try again in a minute.':'Answers did not match the current round. Reload to play the latest round.';
     button.disabled=false;return
    }
    if(data.score!==expected)throw Error();
    status.textContent=(data.repeat?'Identical entry recently counted. ':'Submitted. ')+data.score+'/'+data.total+' · '+data.board[track+'_'+kind].count+' entries in this group.';
    button.textContent=data.repeat?'Already counted':'Score recorded';
    render(data.board);
    if(!data.repeat)document.dispatchEvent(new CustomEvent('netconfig-count',{detail:{action:'submitted',key:track+'-'+kind}}))
   }catch{status.textContent='Could not confirm receipt. Check the board before retrying. Your local result is unchanged.';button.disabled=false}
  }
 };
})();
