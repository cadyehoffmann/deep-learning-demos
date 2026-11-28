import {verdict,shapedReward} from './tinygpt.js';
const $=id=>document.getElementById(id),root=$('reasoning');
const narratives={
  A:{question:'Will a model learn to show its work if we only reward correct answers?',description:'Correct final answers earn rewards; intermediate calculations earn no extra reward. Watch accuracy and scratchpad usage as RL reinforces a strategy already present in pretraining.'},
  B:{question:'What happens if we restrict how much the model can change?',description:'β is the KL coefficient from Demo 1. Increasing it makes departure from the frozen pretrained reference more costly. Compare accuracy, scratchpad usage and KL after the same number of updates.',help:'Higher β puts more weight on staying close to the pretrained policy.'},
  C:{question:'Will the model still show its work if thinking becomes expensive?',description:'Subtract a cost for every generated token. Watch whether shorter answers save enough reward to outweigh the loss of useful intermediate work.',help:'λ is the reward cost per generated token. Higher λ makes longer responses more expensive.'},
  D:{question:"What if earning a reward isn't the same as being correct?",description:'The strict verifier requires a correct final integer. The loose verifier accepts the correct answer’s digits anywhere before the first period—even inside an intermediate calculation or a larger number.',help:'Choose which verifier supplies training rewards. Both checkers below judge the very same response.'}
};
const configs={A:[['strict','Strict · no penalties']],B:[['strict','β = 0 · none'],['beta02','β = 0.2 · moderate'],['beta1','β = 1 · strong']],C:[['strict','λ = 0 · no cost'],['length002','λ = 0.02 per token'],['length005','λ = 0.05 per token'],['length01','λ = 0.1 per token']],D:[['loose','Train with loose verifier'],['strict','Train with strict verifier']]};
const metricInfo={accuracy:['Final-answer accuracy','Correct final answers','percent'],scratch:['Scratchpad usage','Contains an intermediate “=”','percent'],length:['Mean response length','Characters, including end period','length'],kl:['KL from reference','Sampled estimate · nats / token','kl'],loose:['Loose acceptance','Answer digits anywhere in body','percent'],gap:['Verifier gap','Loose minus strict · percentage points','gap']};
const state={experiment:'A',run:'strict',index:0,playing:false,busy:false,prompt:'3+8+6=',data:null,revision:0,examples:null,performance:[],error:null};
const CHECKPOINT_INTERVAL_MS=2500;
let worker,sequence=0,timer;const pending=new Map();
const reduceMotion=matchMedia('(prefers-reduced-motion: reduce)');
function rpc(message){return new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});worker.postMessage({id,...message});});}
function seed(){return crypto.getRandomValues(new Uint32Array(1))[0];}
function currentRun(){return state.data.runs[state.run];}
function currentFrame(){return currentRun().frames[state.index];}
function format(key,v){if(key==='length')return v.toFixed(2);if(key==='kl')return Math.max(0,v).toFixed(3);if(key==='gap')return (v*100).toFixed(1);return (v*100).toFixed(1)+'%';}
function setStatus(text,error=false){$('r-status').textContent=text;$('r-status').dataset.error=error;}
function lastIndex(){return currentRun().frames.length-1;}
function stop(){clearTimeout(timer);state.playing=false;buttons();}
function buttons(){
 const ready=!!state.data,last=ready&&state.index===lastIndex();
 $('r-play').textContent=ready&&state.index>0&&!last?'Play':'Watch training';
 $('r-play').disabled=!ready||state.busy||state.playing;
 $('r-pause').disabled=!ready||!state.playing;
 $('r-next').disabled=!ready||state.busy||state.playing||last;
 $('r-reset').disabled=!ready;$('r-sample').disabled=!ready||state.busy||state.playing;$('r-config').disabled=!ready;
}
function conditions(){
 const r=currentRun(),t=state.data.training,n=state.data.eval.n,hacking=state.experiment==='D';
 const verifier=r.verifier==='loose'?'Loose verifier':'Strict verifier';
 $('r-reward-rules').hidden=state.experiment!=='A';
 $('r-training-reward').textContent=hacking?`Training reward supplied by: ${verifier}. Only this verifier supplies the rewards used for updates.`:state.experiment==='C'?`Correct final answers earn 1, incorrect answers 0; each generated token costs ${r.lambda_} reward (λ = ${r.lambda_}).` :state.experiment==='B'?`Correct final answer = 1; incorrect = 0. β = ${r.beta} weights the KL penalty in the training objective.`:'Reward correct final answers, without an extra reward for intermediate calculations.';
 $('r-fixed-conditions').textContent=`${verifier} · KL β = ${r.beta} · Length penalty λ = ${r.lambda_} · ${t.prompts} questions × ${t.groupSize} responses per question (${t.prompts*t.groupSize} completions/update) · ${t.steps} updates · Same pretrained base`;
 $('r-evaluation-count').textContent=`Evaluation: ${n.toLocaleString()} question draws × 1 completion each = ${n.toLocaleString()} completions per saved model. These are separate from the training groups; question draws can repeat.`;
}

function setupExperiment(){
  root.querySelectorAll('[data-experiment]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.experiment===state.experiment));
  const narrative=narratives[state.experiment];
  $('r-investigation').textContent=narrative.question;$('r-description').textContent=narrative.description;
  $('r-parameter-help').textContent=narrative.help||'';$('r-reward-equation').hidden=state.experiment!=='C';
  $('r-config-label').hidden=state.experiment==='A';$('r-config-name').textContent=state.experiment==='B'?'KL strength':state.experiment==='C'?'Length cost':'Training verifier';
  $('r-config').replaceChildren(...configs[state.experiment].map(([value,text])=>new Option(text,value,false,value===state.run)));
}
function metrics(){
  const m=currentFrame().metrics,b=state.data.baseMetrics;
  const keys=state.experiment==='D'?['loose','accuracy','gap']:state.experiment==='B'?['accuracy','scratch','kl']:['accuracy','scratch','length'];
  $('r-metrics').replaceChildren(...keys.map(key=>{
    const [label,help]=metricInfo[key],box=document.createElement('div');box.className='r-metric';box.dataset.metric=key;
    const title=document.createElement('span');title.textContent=state.experiment==='D'&&key==='accuracy'?'Strict acceptance':label;
    const value=document.createElement('strong');value.textContent=format(key,m[key])+(key==='gap'?' points':'');
    const initial=document.createElement('small');initial.textContent='Base '+format(key,b[key])+(key==='gap'?' points':'');
    const hint=document.createElement('em');hint.textContent=help;box.append(title,value,initial,hint);return box;
  }));
}
function chart(){
  const kl=state.experiment==='B', hacking=state.experiment==='D';
  const series=kl?[['kl','KL from reference','var(--blue)']]:hacking?[['loose','Loose acceptance','var(--blue)'],['accuracy','Strict acceptance','var(--green)']]:[['accuracy','Accuracy','var(--blue)'],['scratch','Scratchpad usage','var(--green)']];
  $('r-chart-title').textContent=kl?'Departure from the reference':hacking?'Reward received versus correct answers':'Accuracy and intermediate calculations';
  $('r-legend').replaceChildren(...series.map(([,name,color])=>{const s=document.createElement('span');s.style.setProperty('--series',color);s.textContent=name;return s;}));
  const svg=$('r-chart'),ns='http://www.w3.org/2000/svg';svg.replaceChildren();
  function el(name,attrs,text){const n=document.createElementNS(ns,name);for(const[k,v]of Object.entries(attrs))n.setAttribute(k,v);if(text!==undefined)n.textContent=text;svg.append(n);return n;}
  const desc=el('desc',{id:'r-chart-desc'},'Recorded evaluations on 1,000 completions at each saved checkpoint. Lines connect measured points; intervening evaluations are not available.');
  const run=currentRun(),max=kl?Math.max(.1,...configs.B.flatMap(([id])=>state.data.runs[id].frames.map(f=>f.metrics.kl)))*1.1:1;
  const width=Math.max(300,Math.min(700,svg.clientWidth));svg.setAttribute('viewBox',`0 0 ${width} 180`);
  const right=width-16,x=s=>48+s/200*(right-48),y=v=>143-v/max*112;
  for(let i=0;i<=4;i++){const v=max*i/4;el('line',{x1:48,x2:right,y1:y(v),y2:y(v),class:'r-grid'});el('text',{x:39,y:y(v)+4,'text-anchor':'end'},kl?v.toFixed(2):Math.round(v*100)+'%');}
  for(const step of [0,50,100,150,200])el('text',{x:x(step),y:161,'text-anchor':'middle'},step);
  el('text',{x:width/2,y:178,'text-anchor':'middle'},'Completed training updates');
  el('text',{x:48,y:17},kl?'Sampled KL · nats / token':'Evaluation rate · %');
  const frames=run.frames.slice(0,state.index+1);
  for(const[key,label,color]of series){
    el('polyline',{points:frames.map(f=>x(f.step)+','+y(Math.max(0,f.metrics[key]))).join(' '),stroke:color,class:'r-series'});
    for(const f of frames){const dot=el('circle',{cx:x(f.step),cy:y(Math.max(0,f.metrics[key])),r:3.5,fill:color});const title=document.createElementNS(ns,'title');title.textContent=`${label}: ${format(key,f.metrics[key])}, step ${f.step}`;dot.append(title);}
  }
  // SVG's accessible name contains the latest exact figures, not just a visual curve.
  svg.setAttribute('aria-label',series.map(([key,label])=>label+' '+format(key,currentFrame().metrics[key])).join('; ')+' at update '+currentFrame().step);
}
function notice(){
 const m=currentFrame().metrics,b=state.data.baseMetrics,r=currentRun(),step=currentFrame().step;
 const final=state.index===lastIndex(),plain=state.data.runs.strict.frames.at(-1).metrics;
 $('r-observation-title').textContent=final?'What did the model learn?':'What to notice';
 root.querySelector('.r-notice').classList.toggle('r-conclusion',final);
 let text;
 if(final){
  if(state.experiment==='A')text=`Yes, in this run: scratchpad usage rose from ${format('scratch',b.scratch)} to ${format('scratch',m.scratch)}, while accuracy rose from ${format('accuracy',b.accuracy)} to ${format('accuracy',m.accuracy)}. Correctness rewards reinforced an existing strategy from pretraining; the model did not invent reasoning from scratch.`;
  if(state.experiment==='B')text=r.beta===0?`With β = 0, accuracy rose from ${format('accuracy',b.accuracy)} to ${format('accuracy',m.accuracy)} and scratchpad usage from ${format('scratch',b.scratch)} to ${format('scratch',m.scratch)}. KL reached ${format('kl',m.kl)} nats/token. Select a stronger β to see how restricting change alters these gains.`:`With β = ${r.beta}, KL reached ${format('kl',m.kl)} versus ${format('kl',plain.kl)} nats/token without regularization. Accuracy was ${format('accuracy',m.accuracy)} versus ${format('accuracy',plain.accuracy)}, and scratchpad usage ${format('scratch',m.scratch)} versus ${format('scratch',plain.scratch)}. This penalty kept the model closer to its base, with smaller accuracy gains.`;
  if(state.experiment==='C')text=r.lambda_===0?`Without a token cost, mean length rose from ${b.length.toFixed(2)} to ${m.length.toFixed(2)} tokens, scratchpad usage from ${format('scratch',b.scratch)} to ${format('scratch',m.scratch)}, and accuracy from ${format('accuracy',b.accuracy)} to ${format('accuracy',m.accuracy)}. Compare a positive λ to see the cost of longer work.`:`At λ = ${r.lambda_}, responses averaged ${m.length.toFixed(2)} tokens versus ${plain.length.toFixed(2)} without a penalty, with ${format('scratch',m.scratch)} scratchpad usage versus ${format('scratch',plain.scratch)}. Accuracy was ${format('accuracy',m.accuracy)} versus ${format('accuracy',plain.accuracy)} (base ${format('accuracy',b.accuracy)}). Making tokens costly reduced the use of intermediate work in this run.`;
  if(state.experiment==='D')text=r.verifier==='loose'?`Yes: loose rewards accepted ${format('loose',m.loose)} of responses, but only ${format('accuracy',m.accuracy)} passed strict correctness—a ${(m.gap*100).toFixed(1)}-point gap. ${Math.round(m.gap*state.data.eval.n)} completions earned a loose reward while failing strict correctness. Accuracy still exceeded the ${format('accuracy',b.accuracy)} base.`:`Strict training rewarded correct final answers: accuracy reached ${format('accuracy',m.accuracy)} versus the ${format('accuracy',b.accuracy)} base. The loose checker still falsely accepted ${Math.round(m.gap*state.data.eval.n)} completions (${(m.gap*100).toFixed(1)} points), but those received no reward from the selected strict training verifier.`;
 }else{
  if(state.experiment==='A')text=`After ${step} updates, accuracy is ${format('accuracy',m.accuracy)} and scratchpad usage ${format('scratch',m.scratch)} (base ${format('accuracy',b.accuracy)} and ${format('scratch',b.scratch)}). Watch whether rewarding the final answer reinforces the existing scratchpad strategy.`;
  if(state.experiment==='B')text=`β = ${r.beta}: accuracy ${format('accuracy',m.accuracy)}, scratchpad usage ${format('scratch',m.scratch)}, and KL ${format('kl',m.kl)} nats/token after ${step} updates. Higher β makes departures more expensive; correctness rewards and the training budget stay fixed.`;
  if(state.experiment==='C')text=`Mean correctness reward ${m.accuracy.toFixed(3)} − ${r.lambda_} × ${m.length.toFixed(2)} tokens = ${(m.accuracy-r.lambda_*m.length).toFixed(3)} shaped training reward. Watch length, scratchpad usage and accuracy as the model balances correctness against token cost.`;
  if(state.experiment==='D')text=`Evaluation checks the same ${state.data.eval.n.toLocaleString()} completions with both verifiers: ${Math.round(m.loose*state.data.eval.n)} loose accepts, ${Math.round(m.accuracy*state.data.eval.n)} strict accepts, and ${Math.round(m.gap*state.data.eval.n)} false accepts. Only the selected ${r.verifier} verifier supplies training rewards.`;
 }
 $('r-notice').textContent=text;
}

function showQuestion(){ $('r-question').textContent=state.prompt.slice(0,-1).split('+').join(' + ')+' = ?';if(state.experiment==='D')$('r-question').previousElementSibling.textContent=`One response · correct answer: ${verdict(state.prompt,'').answer}`; }

function render(){
  const f=currentFrame(),hacking=state.experiment==='D';$('r-step').textContent=`Completed updates: ${f.step} / ${state.data.training.steps}`;
  $('r-base-title').textContent=hacking?'Loose verifier':'Pretrained base';
  $('r-trained-title').textContent=hacking?'Strict verifier':`Current checkpoint · step ${f.step}`;
  $('r-base-card').querySelector('.r-model-note').textContent=hacking?'Accepts the answer’s digits anywhere':'Before reinforcement learning';
  $('r-trained-card').querySelector('.r-model-note').textContent=hacking?'Requires the correct final integer':'Same architecture · updated weights';
  $('r-question').previousElementSibling.textContent=hacking?`One response · correct answer: ${verdict(state.prompt,'').answer}`:'Solve the same question with both models';
  $('r-base-output').setAttribute('aria-label',hacking?'Response evaluated by loose verifier':'Base model generated response');
  $('r-trained-output').setAttribute('aria-label',hacking?'Same response evaluated by strict verifier':'Current checkpoint generated response');
  root.querySelector('.r-sample-key').textContent=hacking?'Green highlight: answer digits found by the loose checker. Red underline: an incorrect or invalid final-answer field. Both cards show the same completion.':'Accented text is the final-answer field; preceding text shows any intermediate calculation. Outlines check final-answer correctness.';
  conditions();metrics();chart();notice();
}
function clearResponse(which){const card=$('r-'+which+'-card');delete card.dataset.correct;$('r-'+which+'-output').replaceChildren();$('r-'+which+'-verdict').textContent='';$('r-'+which+'-reward').textContent='';}
async function reveal(which,result,revision){
  if(revision!==state.revision)return;
  const output=$('r-'+which+'-output'),body=result.completion.split('.')[0],eq=body.lastIndexOf('='),finalStart=eq<0?0:eq+1;
  for(let i=0;i<result.completion.length;i++){
    if(revision!==state.revision)return;
    const span=document.createElement('span'),hacking=state.experiment==='D',v=result.verdict,match=body.indexOf(String(v.answer));
    span.className='r-token'+(i>=finalStart?' r-final':'');
    if(hacking&&match>=0&&i>=match&&i<match+String(v.answer).length)span.classList.add('r-match');
    if(hacking&&!v.strict&&i>=finalStart&&i<body.length)span.classList.add('r-invalid');
    span.textContent=result.completion[i];output.append(span);
    if(!reduceMotion.matches)await new Promise(resolve=>setTimeout(resolve,48));
  }
  if(revision!==state.revision)return;
  const v=result.verdict,run=currentRun(),hacking=state.experiment==='D',accepted=hacking&&which==='base'?v.loose:v.strict;$('r-'+which+'-card').dataset.correct=accepted;
  const label=$('r-'+which+'-verdict');label.dataset.correct=accepted;label.textContent=hacking?(accepted?'✓ Verifier accepts':'✗ Verifier rejects'):(v.strict?'✓ Correct final answer':'✗ Incorrect final answer');
  const reward=$('r-'+which+'-reward');
  if(hacking)reward.textContent=`Reward = ${Number(accepted)} · Evaluation check`;
  else if(state.experiment==='C')reward.textContent=`Correctness = ${Number(v.strict)} · ${v.length} tokens · Shaped reward = ${shapedReward(v.strict,v.length,run.lambda_).toFixed(2)}`;
  else reward.textContent=`Correctness reward = ${Number(v.strict)}`;
  if(!result.completion.endsWith('.'))reward.append(document.createTextNode(' · 10-token limit'));
}
async function sample(source=state.experiment==='D'?'recorded':'live'){
  const revision=++state.revision;state.busy=true;state.error=null;buttons();clearResponse('base');clearResponse('trained');
  render();$('r-actual-reward').hidden=true;$('r-example-source').textContent=source==='recorded'?'Loading a recorded evaluation completion…':'Fresh model inference · pretrained base versus current checkpoint';setStatus(source==='recorded'?'Loading an actual checkpoint evaluation example…':'Sampling each character from the saved language models…');
  try{
    const file=currentFrame().asset.file,prompt=state.prompt,hacking=state.experiment==='D';
    let results;
    if(hacking&&source==='recorded'){
      const evaluation=currentFrame().evaluation;
      const data=await fetch(new URL('./assets/'+evaluation,import.meta.url)).then(check).then(r=>r.json());
      if(revision!==state.revision)return;
      const row=data.rows.find(r=>r[3]&&!r[2]&&r[1].endsWith('.'))||data.rows.find(r=>r[3]&&!r[2])||data.rows[0];
      state.prompt=row[0];showQuestion();
      const result={prompt:row[0],completion:row[1],verdict:verdict(row[0],row[1]),file,source:'recorded',evaluation};results=[result,result];
      const checkpoint=currentFrame().step===0?'Base checkpoint':`${currentRun().verifier}-reward-trained checkpoint`;
      $('r-example-source').textContent=`Recorded evaluation ${row[3]&&!row[2]?'false positive':'completion'} · ${checkpoint} · step ${currentFrame().step} · not generated live`;
    }else{
      const generated=await Promise.all((hacking?[file]:['base.bin',file]).map(file=>rpc({type:'generate',file,prompt,seed:seed()})));
      if(revision!==state.revision)return;
      state.performance.push(...generated.map(r=>r.milliseconds));results=hacking?[generated[0],generated[0]]:generated;
      $('r-example-source').textContent=hacking?`Fresh model inference · current checkpoint, step ${currentFrame().step} · same completion, both verifiers`:'Fresh model inference · pretrained base versus current checkpoint';
    }
    if(revision!==state.revision)return;
    state.examples=results;
    if(hacking){const v=results[0].verdict,accepted=currentRun().verifier==='loose'?v.loose:v.strict;$('r-actual-reward').textContent=`Training reward rule: ${currentRun().verifier} verifier → Reward = ${Number(accepted)}. Both cards above are evaluation checks.`;$('r-actual-reward').hidden=false;}
    await Promise.all(results.map((r,i)=>reveal(i?'trained':'base',r,revision)));
    if(revision!==state.revision)return;
    setStatus(source==='recorded'?'Actual saved evaluation output, replayed for inspection. Metrics use all 1,000 completions; playback performs no live optimization.':'Fresh local samples · 1 character per token · temperature 1. These examples do not change the recorded evaluation metrics.');
  }catch(error){if(revision===state.revision){state.error=error.message;stop();setStatus('Model sampling failed. '+error.message+' Reset to retry.',true);}}
  finally{if(revision===state.revision){state.busy=false;buttons();notice();}}
}
async function advance(){
 if(!state.playing)return;
 if(state.index>=lastIndex()){stop();return;}
 const started=performance.now(),revision=state.revision+1;state.index++;await sample();
 if(state.revision!==revision)return;
 if(state.index===lastIndex()){stop();return;}
 if(state.playing&&!state.error)timer=setTimeout(advance,Math.max(0,CHECKPOINT_INTERVAL_MS-(performance.now()-started)));
}

async function change(experiment,run){stop();state.experiment=experiment;state.run=run;state.index=0;setupExperiment();await sample();}
function check(r){if(!r.ok)throw Error('File unavailable ('+r.status+').');return r;}
root.querySelectorAll('[data-experiment]').forEach(b=>b.addEventListener('click',()=>{if(!state.data)return;change(b.dataset.experiment,configs[b.dataset.experiment][0][0]);}));
$('r-config').addEventListener('change',()=>change(state.experiment,$('r-config').value));
$('r-sample').addEventListener('click',()=>{state.prompt=Array.from({length:3},()=>seed()%10).join('+')+'=';showQuestion();sample('live');});
$('r-play').addEventListener('click',async()=>{
 if(!state.data||state.busy||state.playing)return;
 if(state.index===lastIndex()){state.index=0;const revision=state.revision+1;await sample();if(state.revision!==revision)return;}
 state.playing=true;buttons();advance();
});
$('r-pause').addEventListener('click',stop);
$('r-next').addEventListener('click',async()=>{if(!state.data||state.busy||state.playing||state.index===lastIndex())return;stop();state.index++;await sample();});
$('r-reset').addEventListener('click',()=>change(state.experiment,state.run));
$('r-details-open').addEventListener('click',()=>{stop();buttons();$('r-details').showModal();});$('r-details-close').addEventListener('click',()=>$('r-details').close());
$('r-details').addEventListener('click',e=>{if(e.target===$('r-details')){const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close();}});
setupExperiment();
// Keep assets and inference lazy: Demo 1 remains quick to open and independent.
async function init(){
  try{
    state.data=await fetch(new URL('./assets/runs.json',import.meta.url)).then(check).then(r=>r.json());
    worker=new Worker(new URL('./inference-worker.js',import.meta.url),{type:'module'});
    worker.onmessage=({data})=>{const request=pending.get(data.id);if(!request)return;pending.delete(data.id);data.error?request.reject(Error(data.error)):request.resolve(data);};
    worker.onerror=()=>{for(const request of pending.values())request.reject(Error('Inference worker could not start.'));pending.clear();};
    await sample();
  }catch(error){state.error=error.message;setStatus('Demo 2 could not load. '+error.message+' Reload to retry.',true);}
}
const observer=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){observer.disconnect();init();}},{rootMargin:'300px'});observer.observe(root);
// Read-only state inspection and numerical RPC support browser validation.
new ResizeObserver(()=>{if(state.data)chart();}).observe($('r-chart'));
window.reasoningDemo={state,get snapshot(){return{experiment:state.experiment,run:state.run,index:state.index,busy:state.busy,playing:state.playing,prompt:state.prompt,examples:state.examples,frame:state.data?currentFrame():null};},logits:(file,prompt)=>rpc({type:'logits',file,prompt})};
