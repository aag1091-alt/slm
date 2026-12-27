(()=>{
 const el=id=>document.getElementById(id);
 const update=()=>{
  const path=el('path').value.trim().replace(/^"(.*)"$/,'$1');
  const args=['run','--script',path||'/absolute/path/netconfig.py'];
  if(el('usage').checked)args.push('--share-usage');
  el('config').textContent=JSON.stringify({mcpServers:{netconfig:{command:'uv',args}}},null,2);
  el('copyConfig').textContent='Copy configuration'
 };
 el('usage').checked=false;
 el('usage').onchange=update;
 el('path').oninput=update;update();
 window.addEventListener('pageshow',()=>{el('usage').checked=false;update()});
 for(const [id,target] of [['copyConfig','config'],['copySample','sample'],['copyRun','run']]){
  el(id).onclick=async()=>{
   try{await navigator.clipboard.writeText(el(target).textContent);el(id).textContent='Copied'}
   catch{window.getSelection().selectAllChildren(el(target));el(id).textContent='Selected · Copy manually'}
  }
 }
})();

document.getElementById('copyInstall').onclick=async function(){
 try{await navigator.clipboard.writeText(document.getElementById('install').textContent);this.textContent='Copied';document.dispatchEvent(new CustomEvent('netconfig-count',{detail:{action:'installCopy',key:'mcp'}}))}
 catch{this.textContent='Select and copy the command above'}
};
