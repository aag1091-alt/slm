// NetConfig public v1. Empty OAuth scope set. Only bounded aggregate counters persist.
const RULES=[["festival-0-diagnose","AB",4],["festival-7-diagnose","BC",4],["festival-42-diagnose","BD",4],["festival-0-respond","C",3],["festival-7-respond","C",3],["festival-42-respond","B",3],["festival-0-verify","AC",4],["festival-7-verify","CD",4],["festival-42-verify","BC",4],["warehouse-0-diagnose","B",3],["warehouse-7-diagnose","C",3],["warehouse-42-diagnose","A",3],["warehouse-0-respond","AB",3],["warehouse-7-respond","BC",3],["warehouse-42-respond","BC",3],["warehouse-0-verify","BC",4],["warehouse-7-verify","AC",4],["warehouse-42-verify","BD",4],["arena-0-diagnose","A",3],["arena-7-diagnose","B",3],["arena-42-diagnose","B",3],["arena-0-respond","B",4],["arena-7-respond","A",4],["arena-42-respond","B",4],["arena-0-verify","AB",4],["arena-7-verify","AD",4],["arena-42-verify","CD",4],["hotel-0-diagnose","BC",4],["hotel-7-diagnose","BD",4],["hotel-42-diagnose","AB",4],["hotel-0-respond","C",3],["hotel-7-respond","C",3],["hotel-42-respond","B",3],["hotel-0-verify","B",3],["hotel-7-verify","A",3],["hotel-42-verify","A",3],["ferry-0-diagnose","AC",4],["ferry-7-diagnose","CD",4],["ferry-42-diagnose","AD",4],["ferry-0-respond","A",3],["ferry-7-respond","B",3],["ferry-42-respond","C",3],["ferry-0-verify","B",3],["ferry-7-verify","A",3],["ferry-42-verify","A",3],["museum-0-diagnose","BC",4],["museum-7-diagnose","BD",4],["museum-42-diagnose","AB",4],["museum-0-respond","A",3],["museum-7-respond","B",3],["museum-42-respond","C",3],["museum-0-verify","BC",4],["museum-7-verify","AC",4],["museum-42-verify","CD",4],["campus-0-diagnose","AB",4],["campus-7-diagnose","BC",4],["campus-42-diagnose","BD",4],["campus-0-respond","B",3],["campus-7-respond","A",3],["campus-42-respond","A",3],["campus-0-verify","AC",4],["campus-7-verify","CD",4],["campus-42-verify","BC",4],["studio-0-diagnose","B",3],["studio-7-diagnose","C",3],["studio-42-diagnose","A",3],["studio-0-respond","C",4],["studio-7-respond","C",4],["studio-42-respond","C",4],["studio-0-verify","BC",4],["studio-7-verify","AC",4],["studio-42-verify","BD",4],["market-0-diagnose","AB",4],["market-7-diagnose","BC",4],["market-42-diagnose","BD",4],["market-0-respond","C",3],["market-7-respond","C",3],["market-42-respond","B",3],["market-0-verify","A",3],["market-7-verify","C",3],["market-42-verify","C",3],["train-0-diagnose","AB",4],["train-7-diagnose","BC",4],["train-42-diagnose","BD",4],["train-0-respond","C",3],["train-7-respond","C",3],["train-42-respond","B",3],["train-0-verify","B",3],["train-7-verify","A",3],["train-42-verify","A",3],["expo-0-diagnose","AB",4],["expo-7-diagnose","BC",4],["expo-42-diagnose","BD",4],["expo-0-respond","B",3],["expo-7-respond","A",3],["expo-42-respond","A",3],["expo-0-verify","AC",4],["expo-7-verify","CD",4],["expo-42-verify","BC",4],["library-0-diagnose","AB",4],["library-7-diagnose","BC",4],["library-42-diagnose","BD",4],["library-0-respond","A",3],["library-7-respond","B",3],["library-42-respond","C",3],["library-0-verify","C",3],["library-7-verify","B",3],["library-42-verify","B",3]];
function result(x){return ContentService.createTextOutput(JSON.stringify(x)).setMimeType(ContentService.MimeType.JSON)}
function period(track,now){
 const d=Math.floor(now/86400000);
 return track==='daily'?d:track==='duel'?d-(d+3)%7:0;
}
function slots(track,now){
 const day=period(track,now);
 if(track==='full')return RULES;
 if(track==='quick')return RULES.filter(r=>r[0].endsWith('-0-verify'));
 const items=[],n=track==='daily'?day:Math.floor(day/7)*4;
 for(let j=0;j<(track==='daily'?1:4);j++){
  const slot=(n+j)%36;
  for(let i=0;i<3;i++)items.push(RULES[(slot%12)*9+i*3+Math.floor(slot/12)]);
 }
 return items
}
function inspect(x,now){
 if(!x||Object.keys(x).sort().join()!=='answers,kind,track,v'||x.v!==1||
   !['human','agent'].includes(x.kind)||!['quick','full','daily','duel'].includes(x.track)||
   !x.answers||typeof x.answers!=='object'||Array.isArray(x.answers))return null;
 const rs=slots(x.track,now);
 if(Object.keys(x.answers).length!==rs.length)return null;
 let score=0,letters=[];
 for(const [id,target,count] of rs){
  let a=x.answers[id];
  if(typeof a!=='string'||a.length!==target.length||!/^[ABCD]+$/.test(a)||new Set(a).size!==a.length||(count===3&&a.includes('D')))return null;
  a=a.split('').sort().join('');
  letters.push(a);
  if(a===target)score++;
 }
 return {score,total:rs.length,key:x.track+'_'+x.kind,period:period(x.track,now),letters}
}
function loadBoard(now){
 const board=JSON.parse(PropertiesService.getScriptProperties().getProperty('counts')||'{}');
 for(const k of Object.keys(board))if(board[k].period!==period(k.split('_')[0],now))delete board[k];
 return board;
}
function doGet(){
 const now=Date.now();
 return result({v:1,board:loadBoard(now),daily:slots('daily',now).map(r=>r[0]),duel:slots('duel',now).map(r=>r[0])})
}
function doPost(e){
 const now=Date.now(),fail=error=>result({ok:false,error});
 if(!e||!e.postData||e.postData.length>6000||e.postData.contents.length>6000)return fail('size');
 let r;
 try{r=inspect(JSON.parse(e.postData.contents),now)}catch(_){}
 if(!r)return fail('invalid');
 const lock=LockService.getScriptLock();
 if(!lock.tryLock(2500))return fail('busy');
 try{
  const cache=CacheService.getScriptCache(),bucket='limit'+Math.floor(now/60000);
  const count=Number(cache.get(bucket)||0);
  if(count>=30)return fail('busy');
  // Short-lived digest of canonical public choices only. No client identifier.
  const hash=Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,[r.key,r.period,...r.letters].join('|')));
  const board=loadBoard(now),row=board[r.key]||{period:r.period,count:0,sum:0,best:0,total:r.total};
  const repeat=!!cache.get(hash)&&row.count>0;
  if(!repeat){
   row.count++;row.sum+=r.score;row.best=Math.max(row.best,r.score);board[r.key]=row;
   PropertiesService.getScriptProperties().setProperty('counts',JSON.stringify(board));
   cache.put(hash,'1',60);cache.put(bucket,String(count+1),120);
  }
  return result({ok:true,score:r.score,total:r.total,repeat,board})
 }finally{lock.releaseLock()}
}
