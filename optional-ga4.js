/* GA4 is optional. Keep the independent daily counter running if the tag is blocked. */
(() => {
  'use strict';
  function excluded() {
    try { return localStorage.getItem('exclude-visits') === 'yes'; }
    catch (_) { return false; }
  }
  if (excluded()) return;
  const id = 'G-VLR5GMVQKW';
  const main = 'https://www.avinashgosavi.com';
  const log = 'https://slm.aag1091.com';
  if (![main, log].includes(location.origin) || window.top !== window ||
      navigator.globalPrivacyControl || navigator.doNotTrack === '1' || window.doNotTrack === '1' ||
      navigator.webdriver || /bot\b|crawler|spider|headless|lighthouse|pagespeed|preview|slurp/i.test(navigator.userAgent)) return;
  const preference = 'optional-ga4-v1';
  const disabled = 'ga-disable-' + id;
  let allowed = false, loaded = false;
  try { allowed = localStorage.getItem(preference) === 'yes'; } catch (_) {}
  window[disabled] = !allowed;
  const clean = location.origin + location.pathname;
  function tag() {window.dataLayer.push(arguments);}
  function start() {
    if (excluded() || !allowed || loaded || document.prerendering || document.visibilityState !== 'visible') return;
    loaded = true;
    window[disabled] = false;
    window.dataLayer = window.dataLayer || [];
    tag('consent','default',{analytics_storage:'denied',ad_storage:'denied',
      ad_user_data:'denied',ad_personalization:'denied'});
    tag('consent','update',{analytics_storage:'granted'});
    tag('js',new Date());
    tag('config',id,{send_page_view:false, allow_google_signals:false,
      allow_ad_personalization_signals:false, cookie_domain:'none', cookie_flags:'SameSite=Lax;Secure',
      cookie_expires:7776000, page_location:clean, page_referrer:''});
    tag('event','page_view',{send_to:id,page_location:clean});
    const script=document.createElement('script');
    script.async=true;
    script.referrerPolicy='no-referrer';
    script.src='https://www.googletagmanager.com/gtag/js?id='+id;
    document.head.appendChild(script);
  }
  const events={duelStart:'nc_duel_start',duelFinish:'nc_duel_finish',cardCopy:'nc_card_copy',cardSave:'nc_card_save',cardShare:'nc_card_share',installCopy:'nc_mcp_install_copy',serverClick:'nc_mcp_download_click',kitClick:'nc_kit_download_click',submitted:'nc_score_submit',dailyStart:'nc_daily_start',dailyFinish:'nc_daily_finish',packet:'nc_challenge_copy',start:'nc_challenge_start',finish:'nc_challenge_finish',scored:'nc_agent_scored',engaged:'nc_engaged', click:'nc_file_click', received:'nc_file_received', outbound:'nc_outbound'};
  document.addEventListener('click',e=>{
    const a=e.target.closest?.('a[href]');
    if(!a||a.origin!==log)return;
    const action=a.pathname==='/mcp/netconfig.py'?'serverClick':a.pathname==='/challenge/NetConfig-Agent-Challenge.zip'?'kitClick':null;
    if(action)document.dispatchEvent(new CustomEvent('netconfig-count',{detail:{key:action==='serverClick'?'mcp':'challenge',action}}));
  });
  document.addEventListener('netconfig-count', e=>{
    if (!allowed || !loaded) return;
    const {key,action}=e.detail;
    if (Object.hasOwn(events,action) && /^[a-z0-9-]{1,90}$/.test(key))
      tag('event',events[action],{send_to:id,content_id:key,page_location:clean});
  });
  document.addEventListener('visibilitychange',start);
  document.addEventListener('prerenderingchange',start);
  function disable() {
    allowed=false;
    window[disabled]=true;
    if (loaded) tag('consent','update',{analytics_storage:'denied'});
    for (const name of ['_ga','_ga_'+id.slice(2)]) {
      for (const domain of ['', '; Domain='+location.hostname.split('.').slice(-2).join('.')])
        document.cookie=name+'=; Path=/; Max-Age=0; Secure; SameSite=Lax'+domain;
    }
  }
  const panel=document.createElement('aside');
  panel.setAttribute('aria-label','Optional Google Analytics');
  panel.setAttribute('data-measure-choice','');
  panel.style.cssText='position:fixed;bottom:12px;right:12px;box-sizing:border-box;width:min(410px,calc(100% - 24px));max-height:45vh;overflow:auto;background:#fff;color:#183340;border:1px solid #b4c7ca;box-shadow:0 4px 20px #1232;border-radius:12px;padding:14px 16px;font:15px/1.45 system-ui,sans-serif;z-index:1000';
  panel.innerHTML='<strong>Allow Google Analytics?</strong><div style="margin:4px 0 10px">I use optional cookies to compare visits with anonymous counts. The anonymous counter works either way. <a style="color:#075b64;text-decoration:underline" href="'+main+'/analytics-privacy/">Privacy details</a></div>';
  const settings=document.createElement('button');
  settings.type='button';
  settings.setAttribute('data-measure-choice','');
  settings.style.cssText='background:transparent;border:0;color:inherit;text-decoration:underline;cursor:pointer;font:inherit;padding:6px';
  settings.onclick=()=>{panel.hidden=false;panel.querySelector('button').focus();};
  function label() {settings.textContent='Google Analytics settings ('+(allowed?'on':'off')+')';}
  function choose(value) {
    try {localStorage.setItem(preference,value?'yes':'no');} catch (_) {}
    panel.hidden=true;
    if (value) {allowed=true;window[disabled]=false;if(loaded)tag('consent','update',{analytics_storage:'granted'});start();}
    else disable();
    label();
  }
  for(const [caption,value] of [['Decline',false],['Allow',true]]) {
    const button=document.createElement('button');
    button.type='button';button.textContent=caption;
    button.style.cssText='color:#074b52;background:#f1f8f7;border:1px solid #458184;border-radius:6px;cursor:pointer;font:600 15px system-ui;padding:9px 18px;margin:2px 8px 2px 0';
    button.onclick=()=>choose(value);
    panel.appendChild(button);
  }
  function show() {
    let saved=null;
    try {saved=localStorage.getItem(preference);} catch (_) {}
    panel.hidden=!!saved;
    label();
    (document.querySelector('.footer-inner')||document.querySelector('footer')||document.body).appendChild(settings);
    document.body.appendChild(panel);
    start();
  }
  window.addEventListener('storage', e=>{
    if(excluded()){disable();panel.hidden=true;settings.hidden=true;return;}
    if(e.key!==preference && e.key!==null)return;
    if(e.newValue!=='yes'){disable();label();panel.hidden=!!e.newValue;}
    else {panel.hidden=true;allowed=true;window[disabled]=false;if(loaded)tag('consent','update',{analytics_storage:'granted'});label();start();}
  });
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',show,{once:true});
  else show();
})();
