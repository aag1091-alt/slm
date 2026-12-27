(() => {
  const $=s=>document.querySelector(s);
  const menu=$('#menu'),toggle=$('#toggle');
  toggle.onclick=()=>{
    const active=menu.classList.toggle('open');
    toggle.setAttribute('aria-expanded',String(active));
    toggle.textContent=active?'Close':'Menu';
  };
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && menu.classList.contains('open')){toggle.click();toggle.focus();}
  });
  const roles=[...document.querySelectorAll('.branches a')];
  function showRole(active){
    roles.forEach(a=>{
      const selected=a===active;
      document.querySelector(a.hash).hidden=!selected;
      if(selected)a.setAttribute('aria-current','true');
      else a.removeAttribute('aria-current');
    });
  }
  if(roles.length){
    showRole(roles.find(a=>a.hash===location.hash)||roles[0]);
    roles.forEach(a=>a.onclick=e=>{e.preventDefault();showRole(a);});
  }
  const choices=[...document.querySelectorAll('[data-pick]')];
  function choose(current){
    for(const a of choices){
      const shown=a===current;
      document.getElementById(a.dataset.pick).hidden=!shown;
      if(shown)a.setAttribute('aria-current','true');
      else a.removeAttribute('aria-current');
    }
  }
  choices.forEach(a=>a.onclick=e=>{
    if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;
    e.preventDefault();
    if(location.hash!==a.hash) history.pushState(null,'',a.hash);
    choose(a);
  });
  function update(){
    const target=document.getElementById(location.hash.slice(1));
    const active=choices.find(a=>a.hash===location.hash);
    if(choices.length && (active || !target || !choices.some(a=>a.hasAttribute('aria-current')))) choose(active || choices[0]);
    if(location.pathname==='/' && ['stateful','yang','netconfeval','openenv','step1'].includes(location.hash.slice(1))){
      location.replace('/benchmarks/'+location.hash);return;
    }
    const id=location.hash.slice(1);
    const legacy={'mini-progress':'mini-progress','balance-06':'mini-progress','mini-title':'mini-progress','marker-05':'marker-05','incident-comparison':'incident-comparison','incident-title':'incident-comparison'};
    if(location.pathname==='/' && Object.hasOwn(legacy,id)){
      location.replace('/research/#'+legacy[id]);return;
    }
    if(target && active)active.parentElement.scrollIntoView();
    if(!target && id && choices.length){
      const shared=['direct-nl-v1','mix20','mix42','mix82','switch-language','persist-v1','six14','mini-systems','smol-six14'];
      const old=location.pathname==='/models/'?
        {'mini-v12':'mini','mini-systems':'mini','six14':'mini','families':'inkling'}:
        {'stateful':'step1','yang':'step1','scratch':'step1','netconfeval':'step1','schema':'step1','mini-tasks':'mini-v12','mini-tasks-v2':'mini-v12','drafts':'mini-v12','incidents':'openenv','recovery':'openenv'};
      const alias=Object.hasOwn(old,id)?old[id]:shared.includes(id)?(location.pathname==='/models/'?'mini':'mini-v12'):null;
      if(alias && document.getElementById(alias))location.replace('#'+alias);
    }
  }
  document.documentElement.classList.add('js');
  document.addEventListener('click',e=>{const a=e.target.closest('a');if(a?.hash && a.href===location.href && !a.dataset.pick)update();});
  update();window.addEventListener('hashchange',update);
})();
