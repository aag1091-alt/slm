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
  const root=$('.explorer');
  const tabs=[...document.querySelectorAll('[data-suite]')];
  function select(id){
    tabs.forEach(btn=>{
      const selected=btn.dataset.suite===id;
      btn.setAttribute('aria-pressed',String(selected));
      const panel=document.getElementById(btn.dataset.suite);
      panel.hidden=!selected;
      btn.setAttribute('aria-controls',panel.id);
    });
  }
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
  function update(){
    if(location.pathname==='/' && ['stateful','yang','netconfeval','openenv','step1'].includes(location.hash.slice(1))){
      location.replace('/benchmarks/'+location.hash);return;
    }
    const id=location.hash.slice(1);
    const legacy={'mini-progress':'mini-progress','balance-06':'mini-progress','mini-title':'mini-progress','marker-05':'marker-05','incident-comparison':'incident-comparison','incident-title':'incident-comparison'};
    if(location.pathname==='/' && Object.hasOwn(legacy,id)){
      location.replace('/research/#'+legacy[id]);return;
    }
    if(root && tabs.some(b=>b.dataset.suite===id)){
      select(id);root.scrollIntoView();
    }else if(root)select('stateful');
  }
  if(root){
    tabs.forEach(btn=>btn.onclick=()=>{
      select(btn.dataset.suite);
      history.replaceState(null,'','#'+btn.dataset.suite);
    });
    $('.view').onclick=()=>{
      const table=root.classList.toggle('as-table');
      $('.view span').textContent=table?'Chart view':'Table view';
      $('.view').setAttribute('aria-pressed',String(table));
    };
  }
  document.documentElement.classList.add('js');
  update();window.addEventListener('hashchange',update);
})();
