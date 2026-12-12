const $ = id => document.getElementById(id);
const storage = {
  get(k, fallback=null) { try { return JSON.parse(localStorage.getItem('ride-durable:'+k)) ?? fallback; } catch { return fallback; } },
  set(k, v) { try { localStorage.setItem('ride-durable:'+k, JSON.stringify(v)); } catch { $('notice').textContent='Browser storage is unavailable. This run may not reconnect after a refresh.'; } }
};
const token = storage.get('token') || crypto.randomUUID()+crypto.randomUUID();
storage.set('token', token);
let runId=storage.get('runId'), current=null, config=null, busy=false, gameReady=false;
let snapshot=storage.get('snapshot', {chapter:1,checkpoint:70,fuel:85,failures:0});
let boot=storage.get('boot'), recoveries=storage.get('recoveries',0), delivered=null;
const labels={memory:'Remembering your journey.',director:'Shaping your next chapter.',review:'Finding the right challenge.',approval:'This station waits for you.',commit:'Remembering your choice.',completed:'Saved. Your journey continues.',declined:'Enough for today.',failed:'This run needs attention.'};
const descriptions={memory:'Recall the challenges you accepted on earlier journeys.',director:'The director is preparing your next challenge.',review:'Review the proposal, then leave the decision to you.',approval:'You can leave or restart the worker. The same proposal will wait for your decision.',commit:'Write one receipt. Retrying will not create duplicate reward records.',completed:'The same run has finished. Your challenge has been sent to the game.',declined:'No reward was issued. You can set off again whenever you like.',failed:'Check the worker logs and settings, then start a new run.'};
function notice(s){$('notice').textContent=s;}
async function api(path, options={}){
  const r=await fetch('/api/'+path,{...options,headers:{'Content-Type':'application/json','X-Journey-Token':token,...options.headers},signal:AbortSignal.timeout(8000)});
  if(!r.ok){const e=await r.json().catch(()=>({}));throw new Error(typeof e.detail==='string'?e.detail:`Request failed (${r.status})`);}
  return r.json();
}
function showSnapshot(){ $('snapshot').textContent=`Chapter ${snapshot.chapter} · Station ${Math.round(snapshot.checkpoint)} · Fuel ${Math.round(snapshot.fuel)}%`; }
function sendGame(message){if(gameReady)$('game').contentWindow.postMessage(message,location.origin);}
function render(run){
  current=run; $('runId').textContent=run.id; $('runId').title=run.id;
  $('stageTitle').textContent=labels[run.stage]||'Recovering your journey.';
  $('stageDescription').textContent=descriptions[run.stage]||'Reading the saved run state.';
  for(const li of document.querySelectorAll('#steps li')){
    const done=run.done.includes(li.dataset.step), active=run.stage===li.dataset.step;
    li.className=done?'done':active?'active':'';li.querySelector('span').textContent=done?'✓':active?'◦':'';
  }
  $('challenge').hidden=!run.challenge;
  if(run.challenge){
    $('challengeTitle').textContent=run.challenge.title;$('narrative').textContent=run.challenge.narrative;
    $('objective').textContent=run.challenge.objective;$('pace').textContent=run.challenge.pace==='gentle'?'Gentle pace':'Steady pace';
    $('bonus').textContent=`Supply +${run.challenge.fuel_bonus}`;
  }
  const waiting=run.stage==='approval';$('approvalActions').hidden=!waiting;
  $('newRun').hidden=!['completed','declined','failed'].includes(run.stage);
  $('newRun').textContent='Start another journey →';
  $('receiptId').textContent=run.receipt?.id||'—';
  $('receiptNode').classList.toggle('recorded',!!run.receipt);
  $('events').textContent=(run.events||[]).join('\n')||'Diagrid stores activity results. Open its console to inspect the execution history.';
  if(run.error)notice(run.error);
  if(run.receipt && gameReady && delivered!==run.receipt.id)sendGame({type:'ride:challenge',receipt:run.receipt});
}
async function start(){
  if(busy)return;busy=true;$('newRun').disabled=true;notice('');
  let pending=storage.get('pending');
  if(!pending){pending={id:'ride-'+crypto.randomUUID(),snapshot:{...snapshot},fault:config?.demo_controls?$('fault').value:'none'};storage.set('pending',pending);}
  runId=pending.id;storage.set('runId',runId);
  try{const run=await api('runs',{method:'POST',body:JSON.stringify(pending)});storage.set('pending',null);delivered=null;render(run);}
  catch(e){notice('Run ID saved. The same request will retry when the connection returns. '+e.message);}
  finally{busy=false;$('newRun').disabled=false;}
}
async function decide(approved){
  $('approve').disabled=$('decline').disabled=true;
  try{render(await api(`runs/${runId}/decision`,{method:'POST',body:JSON.stringify({approved})}));notice(approved?'Decision submitted. Continuing your journey.':'Rest selected. Take your time.');}
  catch(e){notice(e.message+'. You can retry the decision without creating duplicate receipts.');}
  finally{$('approve').disabled=$('decline').disabled=false;}
}
async function poll(){
  try{
    config=await api('health');$('connectionDot').classList.remove('offline');$('connection').textContent='Worker online';
    $('bootId').textContent=config.boot_id;
    if(boot && boot!==config.boot_id){recoveries++;storage.set('recoveries',recoveries);notice('New worker detected. Recovering the same run.');}
    boot=config.boot_id;storage.set('boot',boot);$('recoveries').textContent=recoveries;
    $('engineBadge').textContent=config.engine==='diagrid'?'Diagrid':'Local rehearsal';
    $('crash').disabled=!config.demo_controls;$('fault').disabled=!config.demo_controls;
    const statuses={'enabled':'Enabled','not connected':'Not connected','scripted preview':'Scripted preview','local SQLite':'Local SQLite','gateway configured':'Gateway configured'};
    for(const [k,v] of Object.entries(config.services))$(k+'State').textContent=statuses[v]||v;
    $('truthLabel').textContent=(config.engine==='diagrid'?'Diagrid engine':'SQLite rehearsal')+' · '+(config.services.neo4j==='enabled'?'Neo4j connected':'Local memory')+' · '+(config.services.crewai==='enabled'?'CrewAI live model':'Scripted challenges');
    $('memoryDescription').textContent=config.services.neo4j==='enabled'?'Neo4j · Rider → Station → Challenge → Receipt':'Local memory · Rider → Station → Challenge → Receipt';
    if(storage.get('pending')&&!busy)await start();
    else if(runId&&!busy){
      try{render(await api('runs/'+runId));}
      catch(e){notice('Worker online, but the run could not be read: '+e.message);$('newRun').hidden=false;}
    }
  }catch(e){$('connectionDot').classList.add('offline');$('connection').textContent='Offline · waiting for the worker';$('crash').disabled=true;}
  finally{setTimeout(poll,1400);}
}
window.addEventListener('message',e=>{
  if(e.origin!==location.origin||e.source!==$('game').contentWindow)return;
  const m=e.data;
  if(m?.type==='ride:show-recovery'){document.querySelector('.lab').scrollIntoView({behavior:'smooth',block:'start'});notice('Start a director run, interrupt the worker, then restart it. Diagrid resumes the same workflow; Neo4j records the receipt.');}
  if(m?.type==='ride:ready'){gameReady=true;if(current)render(current);}
  if(m?.type==='ride:snapshot'){
    snapshot=m.snapshot;storage.set('snapshot',snapshot);showSnapshot();
    if(m.stationChanged && $('auto').checked && (!current||['completed','declined','failed'].includes(current.stage))&&!busy)start();
  }
  if(m?.type==='ride:applied'){delivered=m.id;notice(m.message);}
});
$('game').addEventListener('load',()=>{gameReady=true;delivered=null;if(current)render(current);});
$('newRun').onclick=start;$('approve').onclick=()=>decide(true);$('decline').onclick=()=>decide(false);
$('focusGame').onclick=()=>{$('game').focus();sendGame({type:'ride:focus'});};
$('crash').onclick=async()=>{try{await api('demo/crash',{method:'POST',headers:{'X-Demo-Action':'crash-worker'}});notice('Crash requested. Restart the original command in your terminal; this page will recover the run.');}catch(e){notice(e.message);}};
$('export').onclick=()=>{
  const report={exported_at:new Date().toISOString(),engine:config?.engine,providers:config?.providers,services:config?.services,observed_restarts:recoveries,boot_id:boot,run:current,
    note:'Local preview evidence is not Diagrid cloud verification. Restart count is browser-observed, not a cryptographic execution proof.'};
  const a=document.createElement('a'),url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));a.href=url;a.download=`the-ride-${runId||'status'}.json`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
showSnapshot();poll();
