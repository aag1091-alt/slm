/* Aggregate counters for the public site and research log. Only the opt-out preference is read. */
(() => {
  'use strict';
  function excluded() {
    try { return localStorage.getItem('exclude-visits') === 'yes'; }
    catch (_) { return false; }
  }
  if (excluded()) return;
  const site = 'https://www.avinashgosavi.com';
  const log = 'https://slm.aag1091.com';
  const endpoint = 'https://script.google.com/macros/s/AKfycby_eHYaKdQnmDRG4olOxmxxPmI38gCLSd9ddVisxyocsoZcGcPeV8uW0AGTvG7VPFb9/exec';
  if (navigator.globalPrivacyControl || navigator.doNotTrack === '1' ||
      window.doNotTrack === '1' || window.top !== window || ![site, log].includes(location.origin)) return;
  const page = document.currentScript.dataset.page;
  const articles = ["agent-memory-glossary", "ai-history-blog-generator", "attractor-memory-engine", "building-a-purpose-built-small-model-the-prework", "building-rena-ai-health-companion-gemini-live", "building-your-website-with-jekyll-and-github-pages", "codex-skills-baking-your-workflow-into-the-tool", "daylog-security-architecture", "doing-the-right-thing-fast", "hobby-project-stack", "i-fell-in-love-with-coding-again", "live-audio-transcription-whisper", "my-sf-ruby-2025-experience-talks-side-quests-community-inspiration", "netconfig-recovery-verification", "paper-tldr-complementary-learning-systems", "paper-tldr-generative-agents", "paper-tldr-hnsw", "paper-tldr-hopfield-1982", "paper-tldr-hopfield-networks-is-all-you-need", "paper-tldr-locomo-long-term-memory-benchmark", "paper-tldr-lost-in-the-middle", "paper-tldr-memgpt", "paper-tldr-memory-as-asset", "paper-tldr-retrieval-augmented-generation", "paper-tldr-sentence-bert", "paper-tldr-six-papers-on-memory", "reviewing-ai-generated-tests-istqb-framework", "teaching-a-small-model-the-yang-schema-and-benchmarking-it", "training-a-model-with-tinker", "vaultmem-encrypted-memory-for-ai-agents", "vaultmem-part-2-multimodal-temporal-backends", "vaultmem-part-3-pii-sanitizer", "vaultmem-your-ai-agent-shouldnt-read-your-diary"];
  const id = page && page.startsWith('post/') ? (articles.includes(page.slice(5)) ? page.slice(5) : 'other-article') : page;
  if (!id) return;
  const automated = navigator.webdriver ||
    /bot\b|spider|crawler|headless|lighthouse|pagespeed|facebookexternalhit|preview|slurp|puppeteer|playwright|curl\//i.test(navigator.userAgent);
  function send(key, action) {
    if (excluded()) return;
    // The optional GA listener mirrors only events that occur after consent.
    if (typeof CustomEvent === 'function' && !automated && action !== 'open')
      document.dispatchEvent(new CustomEvent('netconfig-count',{detail:{key,action}}));
    // Simple POST. Never pass a URL, a referrer, a query, form content or a browser ID.
    fetch(endpoint, {method:'POST', mode:'no-cors', credentials:'omit', keepalive:true,
      referrerPolicy:'no-referrer', redirect:'manual', body:key+'|'+action}).catch(() => {});
  }
  let opened = false, engaged = false, touched = false, started = null, elapsed = 0, timer;
  function visible() {return document.visibilityState === 'visible' && !document.prerendering;}
  function engage() {
    if (visible() && opened && !engaged && !automated) {
      engaged = true;
      send(id, 'engaged');
    }
  }
  function update() {
    clearTimeout(timer);
    const now = performance.now();
    if (started !== null) elapsed += now - started;
    started = null;
    if (!visible()) return;
    if (!opened) {opened = true; send(id, automated ? 'bot' : 'open');}
    if (automated || engaged || id === 'hub-dashboard') return;
    started = now;
    if (touched && elapsed >= 20000) engage();
    else if (touched) timer = setTimeout(update, Math.ceil(20000 - elapsed));
  }
  document.addEventListener('visibilitychange', update);
  document.addEventListener('prerenderingchange', update);
  update();
  if (automated) return;
  for (const type of ['pointerdown', 'keydown', 'wheel', 'touchstart']) {
    document.addEventListener(type, e => {
      if (e.isTrusted && visible() && !touched && !e.target?.closest?.('[data-measure-choice]')) {touched = true; update();}
    }, {passive:true, capture:true});
  }
  if (id === 'hub-dashboard') {
    for (const type of ['click','change']) document.addEventListener(type, e => {
      if (e.isTrusted && !e.target.closest('[data-measure-choice]') && e.target.closest(type === 'click' ? 'button' : 'select')) engage();
    }, true);
  }
  const files = new Map([
    [log+'/incident-comparison/NetConfig-benchmark.zip','benchmark-zip'],
    [log+'/incident-comparison/NetConfig-decisions.csv','decisions-csv'],
    [log+'/balance-06/scores.csv','balance-scores'],
    [log+'/marker-05/scores.csv','marker-scores'],
    [log+'/marker-05/paired.csv','marker-pairs'],
    [site+'/assets/netconfig/recovery-audit.csv','paired-audit'],
    [site+'/assets/netconfig/recovery-checklist.txt','checklist']
  ]);
  document.addEventListener('click', async e => {
    if (!e.isTrusted || !visible() || e.defaultPrevented || e.button !== 0) return;
    const a = e.target.closest('a[href]');
    if (!a) return;
    const u = new URL(a.href, location.href);
    const file = files.get(u.href);
    if (!file) {
      if (u.origin === 'https://huggingface.co') {
        if (u.pathname === '/spaces/aag1091/netconfig-openenv') send('environment','outbound');
        else if (u.pathname.startsWith('/datasets/aag1091/netconfig-')) send('dataset','outbound');
        else if (/^\/aag1091(\/netconfig-|\/?$)/i.test(u.pathname)) send('models','outbound');
      } else if (u.origin === 'https://github.com' && u.pathname.startsWith('/aag1091-alt/netconfig-')) {
        send('github','outbound');
      }
      return;
    }
    send(file,'click');
    // Preserve modified clicks and plain text previews. One request supplies the actual download.
    if (e.metaKey || e.ctrlKey || e.altKey || e.shiftKey || a.target === '_blank' ||
        file === 'checklist' || !('download' in a) || !URL.createObjectURL) return;
    e.preventDefault();
    try {
      const response = await fetch(u.href,{credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',signal:AbortSignal.timeout(15000)});
      if (response.status !== 200 || /html/i.test(response.headers.get('Content-Type')||'')) throw Error();
      const data = await response.blob();
      if (!data.size) throw Error();
      const link = document.createElement('a');
      link.href = URL.createObjectURL(data);
      link.download = u.pathname.split('/').pop();
      document.body.appendChild(link); link.click(); link.remove();
      setTimeout(()=>URL.revokeObjectURL(link.href),60000);
      send(file,'received');
    } catch (_) {location.assign(u.href);}
  });
})();
