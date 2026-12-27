// Run from repository root. In-memory Apps Script test doubles, no live submissions.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const cache=new Map();let saved;
const context={
 ContentService:{MimeType:{JSON:'JSON'},createTextOutput:s=>({setMimeType:()=>JSON.parse(s)})},
 PropertiesService:{getScriptProperties:()=>({getProperty:()=>saved,setProperty:(_,s)=>saved=s})},
 LockService:{getScriptLock:()=>({tryLock:()=>true,releaseLock(){}})},
 CacheService:{getScriptCache:()=>({get:k=>cache.get(k),put:(k,v)=>cache.set(k,v)})},
 Utilities:{DigestAlgorithm:{SHA_256:1},computeDigest:(_,s)=>crypto.createHash('sha256').update(s).digest('base64'),base64EncodeWebSafe:x=>x}
};
vm.runInNewContext(fs.readFileSync('tools/scores.gs','utf8'),context);
const post=contents=>context.doPost({postData:{contents,length:contents.length}});
module.exports={post,get:context.doGet};
if(require.main===module){
 const q=require('../challenge/questions.json'),key=require('../challenge/scoring.json'),quick=require('../challenge/quick.json');
 const ids=Object.keys(q),sites=Object.keys(quick).map(i=>i.split('-')[0]);
 const group=n=>['diagnose','respond','verify'].map(s=>sites[n%12]+'-'+[0,7,42][Math.floor(n/12)]+'-'+s);
 for(let day=20800;day<21100;day++){
  const monday=day-(day+3)%7;
  assert.deepEqual(Array.from(context.slots('daily',day*86400000),r=>r[0]),group(day%36));
  assert.deepEqual(Array.from(context.slots('duel',day*86400000),r=>r[0]),[0,1,2,3].flatMap(i=>group((Math.floor(monday/7)*4+i)%36)));
 }
 for(const [id,correct,count] of context.slots('full',0)){
  assert.equal(correct,key[id].correct);assert.equal(count,Object.keys(q[id].options).length);assert.equal(correct.length,q[id].select)
 }
 for(const track of ['quick','full','duel','daily']){
  const list=track==='quick'?Object.keys(quick):track==='full'?ids:context.doGet()[track];
  const answers=Object.fromEntries(list.map(id=>[id,key[id].net]));
  for(const kind of ['agent','human']){
   const req={v:1,kind,track,answers},send=obj=>post(JSON.stringify(obj));
   const a=send(req);assert(a.ok);assert.equal(a.score,list.filter(id=>key[id].correct===answers[id]).length);
   assert.equal(send(req).repeat,true);assert.equal(send(req).board[track+'_'+kind].count,1);
   for(const bad of [{score:999},{kind:'bot'},{track:'../'},{name:'test'},{answers:{...answers,[list[0]]:'AA'}},{answers:{}}])
    assert.equal(send({...req,...bad}).ok,false)
  }
 }
 assert(!saved.includes('festival'));assert(!saved.includes('answers'));assert(!post('x'.repeat(6100)).ok);
 cache.set('limit'+Math.floor(Date.now()/60000),'30');
 assert.equal(post(JSON.stringify({v:1,track:'quick',kind:'agent',answers:Object.fromEntries(Object.keys(quick).map(k=>[k,key[k].correct]))})).error,'busy');
 console.log('All tracks, 300 calendar days, scores, validation, aggregate storage, repeat suppression and throttling passed');
}
