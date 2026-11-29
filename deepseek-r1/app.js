import {WalkthroughCamera} from './walkthrough-camera.js';
import {Training} from './training.js';
import {CANDIDATES,verify,statistics,metrics,INITIAL} from './model.js';
import {Playback} from './playback.js';
import {typeset,typesetStatic,mathStatus} from './math.js';
const $=id=>document.getElementById(id),fmt=n=>Number(n).toFixed(3),pct=n=>(100*n).toFixed(1)+'%',signed=(n,d=2)=>(n>=0?'+':'−')+Math.abs(n).toFixed(d);
const narrowMath=matchMedia('(max-width: 480px)'),reducedMotion=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
const themeRgb=name=>getComputedStyle(document.documentElement).getPropertyValue(name).trim().replace('#','').match(/.{2}/g).map(v=>parseInt(v,16));
const outlinePalette={neutral:themeRgb('--neutral-outline'),positive:themeRgb('--green'),negative:themeRgb('--red')};
export const training=new Training();
const initialMetrics=metrics(INITIAL,training.reference),LEARNING_RATE=.3;
$('learning-rate-value').textContent='η = '+LEARNING_RATE;
let selected=0,progress=1,activity='idle',batchHandle=0,generation=0;
let responseRound=null,poolRound=null;
const CAMERA_MS=1750,ENTRY_MS=650; // 500 ms out, 600 ms pan, 650 ms in.
const camera=new WalkthroughCamera({flow:$('flow-space'),toolbar:document.querySelector('#round-view .walk-toolbar'),round:$('round-view'),enabled:()=>activity==='watch',reduced:reducedMotion});
const mathReady=new WeakMap();
const phase=(p,start=0,end=1)=>{const t=Math.max(0,Math.min(1,(p-start)/(end-start)));return t*t*(3-2*t);};
function reveal(element,shown){element.classList.toggle('stage-pending',!shown);element.setAttribute('aria-hidden',String(!shown));element.inert=!shown;}
// Both equation slots live in the existing calculation node throughout a round.
$('equation').innerHTML='<div id="statistics-equation" class="statistics-equation"></div><div id="advantage-equation" class="advantage-equation"></div>';
function prepareMath(id,latex){const element=$(id),key=latex+'|'+Boolean(window.MathJax?.typesetPromise);if(element.dataset.mathKey===key)return;element.dataset.mathKey=key;mathReady.delete(element);typeset(element,latex).then(()=>{if(element.dataset.mathKey!==key)return;mathReady.set(element,{stage:stage(),progress:computationProgress(progress)});camera.invalidate();requestAnimationFrame(drawConnections);});}
function mathOpacity(id,p,start,end){const ready=mathReady.get($(id));if(!ready)return 0;const begin=ready.stage===stage()?Math.max(start,Math.min(.8,ready.progress)):start;return phase(p,begin,Math.max(end,begin+.18));}
const stage=()=>training.cursor.stage;
const walkthroughStep=()=>stage()===0?0:stage()<=2?stage():stage()<=4?3:4;
function cameraDuration(s=stage()){return s===1?ENTRY_MS:s===2&&camera.stationary?0:CAMERA_MS;}
function computationProgress(p,s=stage()){
 if(s===0)return p;const duration=playback.durations[s],cameraTime=cameraDuration(s);return Math.max(0,Math.min(1,(p*duration-cameraTime)/(duration-cameraTime)));
}
function advanceWalkthrough(){
 if(activity!=='watch'||walkthroughStep()===4)return;
 const next=walkthroughStep()+1,target=[0,1,2,4,5][next];
 while(stage()<target)training.next();
 camera.begin(walkthroughStep(),training.current);playback.durations[2]=2300+(camera.stationary?0:CAMERA_MS);renderRound();
}
const playback=new Playback({advance:advanceWalkthrough,frame:animate,changed:playbackChanged,stage,mode:()=>'round',lastStage:5,durations:[900,3050,4050,2500,6750,7750,1300]});
window.deepseek={training,playback,mathStatus,camera,get activity(){return activity;},get walkthroughStep(){return walkthroughStep();}};
$('policy-bars').innerHTML=CANDIDATES.map((c,j)=>`<div class="candidate"><div class="answer"><span>${j<2?'Direct':'Scratchpad'} — ${j%2===0?'correct':'incorrect'}</span></div><div class="track"><div class="fill" id="fill-${j}"><img class="policy-whale" src="assets/deepseek-whale.svg" alt="" aria-hidden="true" width="24" height="21" draggable="false"></div><i class="marker" style="left:${pct(initialMetrics.p[j])}" title="Starting probability: ${pct(initialMetrics.p[j])}"></i></div><div class="probability-summary"><strong class="probability" id="prob-${j}"></strong><span class="initial-probability">Initially ${pct(initialMetrics.p[j])}</span><span class="probability-change" id="change-${j}"></span></div><div class="sample-strip"><div class="sample-indicators" aria-label="Sampled responses"></div><span class="sample-count"></span><small class="sample-scale"></small><span class="sample-new-count"></span></div></div>`).join('');
function changeText(delta){return (Math.abs(delta)<.05?'±0.0':(delta>0?'↑ +':'↓ −')+Math.abs(delta).toFixed(1))+' percentage points';}
// Keep the actual probability result in the existing update node.
const updateValues=document.createElement('p');updateValues.id='update-values';
$('update-description').after(updateValues);
function groupInsight(r,stats){
 if(stats.std<1e-12)return `All ${r.rewards.length} rewards are ${r.rewards[0]}. Every advantage is zero: no relative learning signal. KL can still influence the update.`;
 const low=Math.min(...r.rewards),high=Math.max(...r.rewards),aLow=stats.advantages[r.rewards.indexOf(low)],aHigh=stats.advantages[r.rewards.indexOf(high)];
 const lowCount=r.rewards.filter(v=>v===low).length,highCount=r.rewards.filter(v=>v===high).length;
 const binary=low===0&&high===1;
 const counts=binary?`${highCount} correct and ${lowCount} incorrect`:`${highCount} highest and ${lowCount} lowest rewards`;
 const lowGap=(stats.mean-low).toFixed(2),highGap=(high-stats.mean).toFixed(2);
 const contrast=Math.abs(aLow)>Math.abs(aHigh)+1e-9?`The larger downward gap gives ${binary?'each incorrect response':'the lower reward'} a stronger negative advantage (${signed(aLow)} versus ${signed(aHigh)}).`:Math.abs(aHigh)>Math.abs(aLow)+1e-9?`The larger upward gap gives ${binary?'each correct response':'the higher reward'} a stronger positive advantage (${signed(aHigh)} versus ${signed(aLow)}).`:`Equal gaps give equally sized advantages (${signed(aLow)} and ${signed(aHigh)}).`;
 return `${counts}: the ${binary?'incorrect':'lower'} reward is ${lowGap} below average; the ${binary?'correct':'higher'} reward is ${highGap} above. ${contrast}`;
}
function configure(){
 training.configure({group:Number($('group').value),rate:LEARNING_RATE,beta:Number($('beta').value),example:'sample'});
 for(const id of ['group','beta'])$(id+'-value').textContent=$(id).value;
}
function controls(){
 const busy=activity!=='idle',open=!$('round-view').hidden,done=walkthroughStep()===4&&progress===1&&!playback.animating;
 $('relative').classList.toggle('walkthrough-open',open);
 for(const id of ['watch','train','group','beta'])$(id).disabled=busy;
 $('math-details').disabled=activity==='batch';
 $('round-controls').hidden=false;reveal($('round-controls'),open);
 $('play').disabled=!open||activity==='batch'||playback.playing||done;
 $('pause').disabled=!open||!playback.animating;
 $('next').disabled=!open||activity==='batch'||walkthroughStep()===4;
 $('reset-round').disabled=!open||activity==='batch';
 $('watch').setAttribute('aria-expanded',String(open));
 $('walk-step').textContent=`Step ${walkthroughStep()}/4`;
 $('walk-stages').querySelectorAll('li').forEach(e=>{const active=Number(e.dataset.walkStage)===walkthroughStep();e.classList.toggle('active',active);if(active)e.setAttribute('aria-current','step');else e.removeAttribute('aria-current');});
}
// Derive counts from unique sampled round records, never playback events or probabilities.
function renderSampleIndicators(r,shown){
 const highlight=activity==='watch'&&shown,totals=[0,0,0,0];
 for(const round of training.rounds)if(round.committed)for(const category of round.outcomes)totals[category]++;
 const fresh=Array.from({length:4},(_,j)=>highlight?r.outcomes.flatMap((k,i)=>k===j?[i]:[]):[]);
 const historical=totals.map((n,j)=>n-(highlight&&r.committed?fresh[j].length:0));
 const scale=Math.max(1,Math.ceil(Math.max(...historical)/24));
 document.querySelectorAll('#policy-bars .candidate').forEach((row,category)=>{
  const strip=row.querySelector('.sample-strip'),list=row.querySelector('.sample-indicators'),indices=fresh[category];
  strip.hidden=false;strip.style.visibility=totals.some(Boolean)||highlight?'visible':'hidden';strip.setAttribute('aria-hidden',String(!(totals.some(Boolean)||highlight)));
  row.dataset.sampleTotal=totals[category];row.dataset.newSamples=indices.length;
  const key=[historical[category],scale,highlight?r.number:0,indices.join(',')].join(':');
  if(list.dataset.group!==key){
   list.dataset.group=key;
   const old=document.createElement('span');old.className='sample-history';old.dataset.samples=historical[category];old.dataset.scale=scale;old.dataset.correctness=category%2===0?'correct':'incorrect';old.style.width=(historical[category]/scale*10)+'px';old.title=`${historical[category]} historical samples. Shared scale: one full mark = ${scale} sample${scale===1?'':'s'}; partial marks preserve proportions.`;
   const current=indices.map(i=>{const e=document.createElement('span');e.className='sample-indicator current-sample';e.dataset.sampleId=i+1;e.dataset.samples=1;e.dataset.correctness=category%2===0?'correct':'incorrect';e.setAttribute('aria-hidden','true');return e;});
   list.replaceChildren(...current,...(historical[category]?[old]:[]));
  }
  row.querySelector('.sample-count').textContent=totals.some(Boolean)||highlight?`${totals[category].toLocaleString()} total`:'';
  row.querySelector('.sample-new-count').textContent=highlight?`+${indices.length} this round`:'';
  row.querySelector('.sample-scale').textContent='';
  strip.setAttribute('aria-label',`${totals[category]} cumulative completed-round samples${highlight?`, ${indices.length} samples in this round`:''}`);
 });
}

function displayPolicy(target,before=target,blend=1){
 for(let j=0;j<4;j++){
  $('fill-'+j).style.width=pct(before.p[j]+(target.p[j]-before.p[j])*blend);
  // Numeric readouts always report computed policies, not interpolated training data.
  $('prob-'+j).textContent=pct(target.p[j]);
  const delta=100*(target.p[j]-initialMetrics.p[j]),e=$('change-'+j);
  e.textContent=changeText(delta);
  e.className='probability-change '+(Math.abs(delta)<.05?'neutral':delta>0?'positive':'negative');
 }
 $('completed').textContent=training.history.length;
 $('expected-correctness').textContent=pct(target.expected);
 $('kl-value').textContent=fmt(target.kl);
}
function playbackChanged(){
 $('play').textContent='Play';
 $('play').setAttribute('aria-pressed',String(playback.playing));
 if(activity==='watch'&&stage()===5&&playback.progress===1&&!playback.animating){
  activity='idle';renderSampleIndicators(training.current,false);displayPolicy(metrics(training.logits,training.reference));
  $('training-status').textContent='Round complete. Its update is stored once. Reset round replays this group without retraining; Watch 1 round starts a fresh group.';
 }
 controls();
}
function layoutSamples(){
 const grid=$('responses'),width=$('group-node').clientWidth;if(!width)return;
 const group=training.current.params.group,large=group<=4,gap=large?12:8,minWidth=large?156:122;
 const available=large?Math.min(width,group*264+(group-1)*gap):width;
 const capacity=Math.max(1,Math.floor((available+gap)/(minWidth+gap)));
 const desired=large?group:group<=8?group:group<=16?Math.ceil(group/2):capacity;
 const rows=Math.ceil(group/Math.min(desired,capacity)),columns=Math.ceil(group/rows);
 const cardWidth=(available-(columns-1)*gap)/columns;
 grid.dataset.density=large?'large':'compact';grid.dataset.columns=columns;
 grid.style.maxWidth=`${available}px`;grid.style.setProperty('--sample-columns',columns*2);grid.style.setProperty('--sample-gap',gap+'px');
 if(large){
  const narrow=cardWidth<220;
  grid.style.setProperty('--sample-height',(narrow?306:280)+'px');grid.style.setProperty('--sample-answer-size',(narrow?20:22)+'px');
  grid.style.setProperty('--sample-choice-height','92px');grid.style.setProperty('--sample-text-height','64px');
  grid.style.setProperty('--sample-advantage-size',(narrow?20:21)+'px');grid.style.setProperty('--sample-advantage-height',(narrow?56:30)+'px');
 }else{
  const answer=Math.min(17,Math.max(14,Math.floor((cardWidth-20)/(11*.61))));
  const label=Math.min(16,answer),value=answer+1,advantage=answer,cue=Math.min(16,Math.max(14,answer-1));
  const textHeight=Math.ceil(answer*2.8)+2,choice=24+textHeight,rewardHeight=Math.ceil(label*1.4)+Math.ceil(value*1.4),advantageHeight=Math.ceil(advantage*1.4)*2,cueHeight=Math.ceil(cue*1.4)*2;
  grid.style.setProperty('--sample-height',(choice+rewardHeight+advantageHeight+cueHeight+37)+'px');
  for(const [name,size]of Object.entries({'answer-size':answer,'text-height':textHeight,'choice-height':choice,'label-size':label,'value-size':value,'reward-height':rewardHeight,'advantage-size':advantage,'advantage-height':advantageHeight,'cue-size':cue,'cue-height':cueHeight}))grid.style.setProperty('--sample-'+name,size+'px');
 }
 const cards=[...grid.children];let index=0;
 const perRow=Math.floor(group/rows),extra=group%rows;
 for(let row=0;row<rows;row++){
  const count=perRow+(row<extra?1:0),offset=columns-count;
  for(let column=0;column<count;column++,index++){
   cards[index].style.gridColumn=`${offset+column*2+1} / span 2`;cards[index].style.gridRow=row+1;
  }
 }
 for(let i=0;i<cards.length;i++){
  const cue=cards[i].querySelector('.advantage-cue'),adv=training.current.stats?.advantages[i];
  if(stage()>=4&&adv!==undefined)cue.textContent=adv>1e-12?(group>8?'↑ Encourage':'↑ Encourage this response'):adv< -1e-12?(group>8?'↓ Discourage':'↓ Discourage this response'):'No relative learning signal';
 }
}
function reserveGeometry(){
 const width=$('reward-pool').clientWidth;if(!width)return;const columns=Math.max(1,Math.floor((width+5)/35)),rows=Math.ceil(training.current.params.group/columns);$('reward-pool').style.height=`${rows*30+(rows-1)*5}px`;
}
function renderRound(p=0){
 const r=training.current,s=stage(),stats=r.stats||statistics(r.rewards.length?r.rewards:[0]);
 $('flow-space').dataset.stage=s;controls();renderSampleIndicators(r,s>=1);$('round-label').textContent=`Inside round ${r.number}`;
 for(const id of ['group-node','verifier','comparison-node','update-node'])$(id).hidden=false;
 reveal($('group-node'),s>=0);reveal($('verifier'),s>=2);reveal($('comparison-node'),s>=3);reveal($('update-node'),s>=5);
 $('comparison-title').textContent='Group comparison';
 $('feedback').textContent='The next group is sampled from these updated probabilities.';
 $('update-description').textContent=stats.std<1e-12?'All advantages are zero: no relative learning signal.\nKL can still influence the update.':'↑ Positive advantages encourage responses.\n↓ Negative advantages discourage responses.';
 if(s>=5&&r.committed){const j=r.outcomes[Math.min(selected,r.outcomes.length-1)],delta=100*(r.afterMetrics.p[j]-r.beforeMetrics.p[j]);$('update-values').textContent=`Response ${Math.min(selected,r.outcomes.length-1)+1}: ${pct(r.beforeMetrics.p[j])} → ${pct(r.afterMetrics.p[j])} (${changeText(delta)} this round).`;}else $('update-values').textContent='';
 renderResponses(r,s,stats);layoutSamples();renderCalculation(r,s,stats);reserveGeometry();drawConnections(false);animate(p);requestAnimationFrame(drawConnections);
}
function watchRound(){
 if(activity!=='idle')return;
 playback.pause();camera.reset();training.live();
 // A completed group is never optimized again. Advance to a fresh unsampled round.
 while(training.current.committed)training.next();
 configure();activity='watch';selected=0;$('round-view').hidden=false;
 $('training-status').textContent='Ready: Play runs four stages; Step reveals one stage at a time.';
 renderRound(1);playback.show(false);controls();
 drawConnections();camera.enter();
}
function trainBatch(){
 if(activity!=='idle')return;
 playback.pause();camera.reset();configure();activity='batch';$('round-view').hidden=true;controls();
 renderSampleIndicators(training.current,false);const token=++generation;let count=0,start=0,from=metrics(training.logits,training.reference),to=from;
 const duration=reducedMotion()?35:140;
 function tick(time){
  if(token!==generation||activity!=='batch')return;
  if(!start){
   from=metrics(training.logits,training.reference);
   training.fastForward(1);renderSampleIndicators(training.current,true);renderResponses(training.current,5,training.current.stats);to=metrics(training.logits,training.reference);count++;start=time;
   $('training-status').textContent=`Training… ${count} of 25 rounds. Each round samples a fresh group from the latest policy, computes relative advantages, and updates it again.`;
  }
  const t=Math.min(1,(time-start)/duration);displayPolicy(to,from,1-(1-t)**3);
  if(t===1){
   if(count===25){batchHandle=0;activity='idle';controls();$('training-status').textContent='25 rounds complete. Each fresh group used the latest policy; relative advantages guided the next update.';$('notice').textContent='The model learns which answers earn rewards. The bars can fluctuate from round to round; a stronger KL penalty discourages moving far from the dashed starting marks.';return;}
   start=0;
  }
  batchHandle=requestAnimationFrame(tick);
 }
 batchHandle=requestAnimationFrame(tick);
}
function reset(){
 generation++;cancelAnimationFrame(batchHandle);batchHandle=0;
 activity='idle';playback.pause();camera.reset();training.reset();configure();selected=0;progress=1;
 $('round-view').hidden=true;displayPolicy(metrics(training.logits,training.reference));controls();
 $('training-status').textContent='Ready. Train directly, or watch how one round works.';
 // Invalidate pending math renders and remove future stage contents as well as hiding the view.
 renderRound(1);
 $('notice').textContent='Correct direct answers and correct scratchpad answers earn the same reward. Learning changes their chances, without prescribing a reasoning strategy.';
}
$('watch').addEventListener('click',watchRound);$('train').addEventListener('click',trainBatch);$('reset').addEventListener('click',reset);
$('play').addEventListener('click',()=>{if(activity==='watch'&&!playback.playing)playback.play();});
$('pause').addEventListener('click',()=>playback.pause());
$('reset-round').addEventListener('click',()=>{
 if($('round-view').hidden||activity==='batch')return;
 playback.pause();camera.reset();training.cursor.stage=0;activity='watch';selected=0;progress=1;renderRound(1);playback.show(false);camera.ready();
 displayPolicy(training.current.beforeMetrics);
 $('training-status').textContent=training.current.committed?'Replay ready: bars illustrate this round’s starting policy. Learned logits, RNG and completed updates are retained; replay adds no optimizer update.':'Round rewound. The same sampled group will replay; the policy and RNG are unchanged.';controls();
});
$('next').addEventListener('click',()=>{if(activity==='watch'&&walkthroughStep()<4)playback.step();});
for(const id of ['group','beta']){
 $(id).addEventListener('input',()=>{$(id+'-value').textContent=$(id).value;if(id==='group')renderSampleIndicators(training.current,false);});
 $(id).addEventListener('change',()=>{if(activity==='idle'){configure();if(id==='group')renderSampleIndicators(training.current,false);}});
}
$('math-details').addEventListener('click',()=>{if(activity==='batch')return;playback.pause();$('technical').showModal();typesetStatic();});
$('technical').querySelector('.close-dialog').addEventListener('click',()=>$('technical').close());
$('technical').addEventListener('click',e=>{const r=$('technical').getBoundingClientRect();if(e.target===$('technical')&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))$('technical').close();});
$('mathjax-loader').addEventListener('load',()=>{if(!$('round-view').hidden)renderCalculation(training.current,stage(),training.current.stats||statistics([0]));});
function renderResponses(r,s,stats){
 const responses=$('responses');
 if(responseRound!==r||responses.children.length!==r.params.group){
  responseRound=r;
  responses.innerHTML=Array.from({length:r.params.group},(_,i)=>`<div class="response-row"><button class="response-choice" data-index="${i}" disabled><small></small><code class="response-text"></code></button><div class="reward"><span class="reward-label"></span><b class="reward-value"></b></div><span class="advantage neutral"></span><span class="advantage-cue neutral"></span></div>`).join('');
  for(const button of responses.querySelectorAll('.response-choice'))button.addEventListener('click',()=>{playback.pause();selected=Number(button.dataset.index);renderRound(progress);});
 }
 for(const [i,row] of [...responses.children].entries()){
  if(s===0){row.style.removeProperty('--series');row.dataset.correctness='pending';row.querySelector('.response-text').textContent='';continue;}
  const j=r.outcomes[i],text=CANDIDATES[j].text.replace('; ','\n'),truth=verify(CANDIDATES[j].text),adv=stats.advantages[i]||0;
  row.dataset.sampleId=i+1;row.dataset.category=j;row.dataset.correctness=s>=2?(truth?'correct':'incorrect'):'pending';row.classList.toggle('selected',s>=4&&selected===i);
  const button=row.querySelector('.response-choice');button.disabled=s<4;button.setAttribute('aria-label',`Inspect advantage for response ${i+1} (${j<2?'Direct':'Scratchpad'}): ${CANDIDATES[j].text}`);
  button.querySelector('small').textContent=`Response ${i+1}`;
  const code=row.querySelector('.response-text');code.dataset.text=text;if(s>=2)code.textContent=text;
  const label=row.querySelector('.reward-label');label.textContent=s<2?'':truth?'✓ Correct':'✗ Incorrect';label.className='reward-label '+(truth?'positive':'negative');
  row.querySelector('.reward-value').textContent=s<2?'':`Reward = ${r.rewards[i]}`;
  const advantage=row.querySelector('.advantage');advantage.textContent=s>=4?'Advantage = '+signed(adv):'';advantage.className='advantage '+(s>=4?(adv>0?'positive':adv<0?'negative':'neutral'):'neutral');
  const cue=row.querySelector('.advantage-cue');cue.textContent=s<4?'':adv>1e-12?(r.params.group>8?'↑ Encourage':'↑ Encourage this response'):adv< -1e-12?(r.params.group>8?'↓ Discourage':'↓ Discourage this response'):'No relative learning signal';cue.title='Advantage contribution only; KL and normalization can affect the net probability change.';cue.className='advantage-cue '+(adv>1e-12?'positive':adv< -1e-12?'negative':'neutral');
 }
}
function renderCalculation(r,s,stats){
 const q=String.raw;
 if(s>=1){
  const statisticsEquation=q`\[\mu_r=\frac1G\sum_i r_i=\frac{${r.rewards.reduce((a,b)=>a+b,0)}}{${r.params.group}}\approx${fmt(stats.mean)}\]\[\sigma_r=\sqrt{\frac1G\sum_i(r_i-\mu_r)^2}${narrowMath.matches?'\\]\\[\\sigma_r':''}\approx\sqrt{${(stats.std**2).toFixed(4)}}\approx${fmt(stats.std)}\]`;
  const i=Math.min(selected,r.outcomes.length-1);
  const advantageEquation=stats.std<1e-12?q`\[\sigma_r=0\quad\Longrightarrow\quad A_i=0\ \forall i\]`:narrowMath.matches?q`\[A_{${i+1}}=\frac{r_{${i+1}}-\mu_r}{\sigma_r}\]\[\frac{${fmt(r.rewards[i])}-${fmt(stats.mean)}}{${fmt(stats.std)}}\approx${signed(stats.advantages[i],3)}\]`:q`\[A_{${i+1}}=\frac{r_{${i+1}}-\mu_r}{\sigma_r}\approx\frac{${fmt(r.rewards[i])}-${fmt(stats.mean)}}{${fmt(stats.std)}}\approx${signed(stats.advantages[i],3)}\]`;
  prepareMath('statistics-equation',statisticsEquation);prepareMath('advantage-equation',advantageEquation);
 }else{
  prepareMath('statistics-equation','');prepareMath('advantage-equation','');
 }
 reveal($('statistics-equation'),s>=3);reveal($('advantage-equation'),s>=4);
 $('group-insight').textContent=s>=4?groupInsight(r,stats):'';
 for(const id of ['group-insight'])reveal($(id),s>=4);
 $('group-statistics').textContent=s>=4?`μ = ${fmt(stats.mean)} · σ = ${fmt(stats.std)}`:'';
 if(poolRound!==r&&s>=1){poolRound=r;$('reward-pool').innerHTML=r.rewards.map(v=>`<span class="reward-token" style="--series:${v>=.5?'var(--green)':'var(--red)'}">${v}</span>`).join('');}
 if(s===0){poolRound=null;$('reward-pool').replaceChildren();}
 const stories=[
  r.number===1?'Start with one question and four possible answers. The policy gives each answer a chance of being chosen.':'Start another round with the probabilities learned so far.',
  'Generate several answers using the current policy. More probable answers are more likely to appear.',
  'Check the final answer. Correct answers receive a reward of 1; incorrect answers receive 0.',
  'Find the average reward (μ) and the spread of rewards (standard deviation, σ). These let us compare each response with its group.',
  'Positive advantage: better than the group average. Negative advantage: worse than average. Zero advantage: no relative learning signal.',
  'Relative advantages guide a gradient-based update to logits. Softmax converts the updated logits into the next response probabilities.',
  'Sample again using the updated policy.'
 ];
 const notices=[
  'The bars are chances, not a fixed sequence of answers. Both direct answers and scratchpad answers can be correct.',
  r.params.example==='sample'?'The same answer may be drawn more than once; every draw counts.':`This controlled ${r.params.example} group samples only ${r.params.example} answers to show what happens when rewards are identical.`,
  'Only the final answer earns a reward. Showing a scratchpad earns no extra credit.',
  stats.std<1e-12?'Every reward is the same, so there is no relative winner.':`The average reward is ${fmt(stats.mean)}. The standard deviation (${fmt(stats.std)}) measures how spread out the rewards are.`,
  'Encourage and discourage describe the advantage’s reward-gradient contribution, not a guaranteed net probability change after KL and normalization.',
  'Positive advantages encourage sampled answers; negative ones discourage them. Counts and the KL penalty also matter, so watch the actual bar changes.',
  'Updated probabilities determine which responses are likely in the next group. Individual changes reflect sampling, normalization, and KL—not correctness alone.'
 ];
 $('stage-story').textContent=s===4?'Compare group rewards, calculate the mean and standard deviation, then use them to find each response’s relative advantage.':stories[s];
 $('notice').textContent=notices[s];
}
function animate(p){
 progress=p;const r=training.current,s=stage(),content=computationProgress(p,s),visual=reducedMotion()?1:content;
 if(activity==='watch')camera.frame(walkthroughStep(),r,p,(cameraDuration(s)?Math.min(1,p*playback.durations[s]/cameraDuration(s)):1),playback.animating&&!(s===5&&content>=.66));
 $('question-node').style.opacity=1;
 for(const [i,row] of [...$('responses').children].entries()){
  const delay=i/Math.max(1,r.params.group)*.24,arrival=s===1?phase(visual,delay,.58+delay):1;
  row.style.opacity=s<1?0:arrival;row.style.transform=`translateY(${s===1?(1-arrival)*6:0}px)`;
  const badge=document.querySelector(`#policy-bars .sample-indicator[data-sample-id="${i+1}"]`);if(badge)badge.style.opacity=arrival;
  const code=row.querySelector('.response-text');if(s===1){const t=phase(visual,.04+delay,.66+delay);code.textContent=code.dataset.text?.slice(0,Math.ceil(code.dataset.text.length*t))||'';}
  const verification=s<2?0:s===2?phase(visual,.08+delay,.42+delay):1;
  const start=outlinePalette.neutral,end=r.outcomes[i]===undefined?start:verify(CANDIDATES[r.outcomes[i]].text)?outlinePalette.positive:outlinePalette.negative;
  row.style.borderColor=`rgb(${start.map((v,k)=>Math.round(v+(end[k]-v)*verification)).join(',')})`;
  const reward=row.querySelector('.reward');reward.style.visibility=s<2?'hidden':'visible';reward.style.opacity=verification;reward.setAttribute('aria-hidden',String(s<2));
  const advantage=row.querySelector('.advantage');advantage.style.visibility=s<4?'hidden':'visible';advantage.style.opacity=s<4?0:s===4?phase(visual,.55+delay*.4,.78+delay*.4):1;advantage.setAttribute('aria-hidden',String(s<4));
  const cue=row.querySelector('.advantage-cue');cue.style.visibility=s<4?'hidden':'visible';cue.style.opacity=s===4?phase(visual,.68+delay*.3,.9+delay*.3):1;cue.setAttribute('aria-hidden',String(s<4));
  row.style.setProperty('--attention',s===4?Math.sin(Math.PI*phase(visual,.15+delay,.9)):0);
 }
 // Frame the destination during the camera move; computed values wait for settling.
 $('verifier').style.opacity=1;
 $('comparison-node').style.opacity=1;
 $('group-statistics').style.opacity=s===4?phase(visual,.16,.48):1;
 if(s===4)$('reward-pool').querySelectorAll('.reward-token').forEach((e,i)=>{
  const source=$('verifier');if(!source)return;
  const a=source.getBoundingClientRect(),pool=$('reward-pool').getBoundingClientRect();
  const scale=camera.scale,left=pool.left+(e.offsetLeft-$('reward-pool').offsetLeft)*scale,top=pool.top+(e.offsetTop-$('reward-pool').offsetTop)*scale;
  const t=phase(visual,.04+i/r.params.group*.16,.48+i/r.params.group*.16);
  e.style.translate=`${((a.left+a.width/2-left)/scale-e.offsetWidth/2)*(1-t)}px ${((a.bottom-top)/scale-e.offsetHeight/2)*(1-t)}px`;e.style.opacity=phase(visual,0,.12);
 });else $('reward-pool').querySelectorAll('.reward-token').forEach(e=>{e.style.translate='0px 0px';e.style.opacity=1;});
 $('statistics-equation').style.opacity=s===4?mathOpacity('statistics-equation',visual,.16,.48):s>3&&mathReady.has($('statistics-equation'))?1:0;
 $('advantage-equation').style.opacity=s===4?mathOpacity('advantage-equation',visual,.5,.82):s>4&&mathReady.has($('advantage-equation'))?1:0;
 // Mean, then spread: retain both when the individual advantages arrive.
 const equations=$('statistics-equation').querySelectorAll('mjx-container[display="true"]');
 equations.forEach((e,i)=>{e.style.opacity=s===4?phase(visual,.12+i*.12,.32+i*.12):1;});
 $('update-node').style.opacity=1;
 $('comparison-node').style.setProperty('--attention',s===4?Math.sin(Math.PI*visual):0);
 $('update-node').style.setProperty('--attention',s===5?Math.sin(Math.PI*visual):0);
 const after=s>=5&&r.committed;
 if(activity==='watch')displayPolicy(after?r.afterMetrics:r.beforeMetrics,r.beforeMetrics,s===5?phase(visual,.15,.52):1);
 $('update-values').style.opacity=s===5?phase(visual,.15,.3):1;
 for(const id of ['group-insight'])$(id).style.opacity=s===4?phase(visual,.72,.95):1;
 $('connections').querySelectorAll('.signal').forEach(e=>{
  const path=e.previousElementSibling,role=path.dataset.role;
  const t=phase(visual,role==='advantage'?0:.02,role==='advantage'?.6:role==='update'?.45:.72);
  const point=path.getPointAtLength(path.getTotalLength()*t);e.setAttribute('cx',point.x);e.setAttribute('cy',point.y);e.style.opacity=visual<.95?Math.sin(Math.PI*t):0;
 });
 $('connections').querySelectorAll('.feedback-path').forEach(path=>{const length=path.getTotalLength();path.style.strokeDasharray=length;path.style.strokeDashoffset=length*(1-phase(visual,.66,1));camera.returnAlong(content,path,playback.animating);});
}
function drawConnections(paint=true){
 if($('round-view').hidden)return;layoutSamples();reserveGeometry();
 const svg=$('connections'),base=$('flow-space').getBoundingClientRect(),s=stage();
 const scale=camera.scale,width=base.width/scale,height=base.height/scale;svg.setAttribute('viewBox',`0 0 ${width} ${height}`);
 svg.innerHTML='<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10Z" fill="var(--connector)"/></marker></defs>';
 const point=(e,bottom)=>{const r=e.getBoundingClientRect();return{x:(r.left-base.left+r.width/2)/scale,y:((bottom?r.bottom:r.top)-base.top)/scale};};
 function path(d,active=false,feedback=false,role='',arrow=true){
  const ns='http://www.w3.org/2000/svg',e=document.createElementNS(ns,'path');e.setAttribute('d',d);e.dataset.role=role;e.setAttribute('class',feedback?'feedback-path':active?'connection active':'connection');if(arrow)e.setAttribute('marker-end','url(#arrow)');svg.append(e);
  if(active){const dot=document.createElementNS(ns,'circle');dot.setAttribute('r','3.5');dot.setAttribute('class','signal');svg.append(dot);}
 }
 const cards=[...$('responses').children],rows=[];
 for(const card of cards){let row=rows.find(r=>r.top===card.offsetTop);if(!row){row={top:card.offsetTop,cards:[]};rows.push(row);}row.cards.push(card);}
 const rect=$('responses').getBoundingClientRect(),left=(rect.left-base.left)/scale-10,right=(Math.max(rect.right,$('verifier').getBoundingClientRect().right)-base.left)/scale+10;
 // One shared rail per direction, with short row buses entirely outside card bounds.
 function distribute(source,active,role){
  const origin=point(source,true),first=point(rows[0].cards[0],false),last=point(rows.at(-1).cards[0],false);
  if(rows.length>1)path(`M${origin.x} ${origin.y}V${origin.y+10}H${left}V${last.y-18}`,active,false,role,false);
  for(const row of rows){
   const anchors=row.cards.map(c=>point(c,false)),y=anchors[0].y-18;
   if(rows.length===1)path(`M${origin.x} ${origin.y}V${y}`,active,false,role,false);
   path(`M${rows.length===1?Math.min(origin.x,anchors[0].x):left} ${y}H${Math.max(rows.length===1?origin.x:left,anchors.at(-1).x)}`,active,false,role,false);
   for(const a of anchors)path(`M${a.x} ${y}V${a.y}`,active,false,role);
  }
 }
 function compare(active,reverse=false){
  const target=point($(reverse?'comparison-node':'verifier'),false),role=reverse?'advantage':'reward';
  const first=point(rows[0].cards[0],true),last=point(rows.at(-1).cards[0],true),gap=18;
  // A single row joins directly at its center. Only multiple rows need an outside rail.
  if(rows.length>1)path(`M${right} ${reverse?last.y+gap:first.y+gap}V${reverse?first.y+gap:last.y+gap}`,active,false,role,false);
  for(const row of rows){
   const anchors=row.cards.map(c=>point(c,true)),y=anchors[0].y+gap;
   const min=Math.min(anchors[0].x,target.x),max=rows.length>1||reverse?right:Math.max(anchors.at(-1).x,target.x);
   const junction=!reverse&&(rows.length===1||row===rows.at(-1))?target.x:right;
   for(const edge of [min,max])if(Math.abs(edge-junction)>.5)path(reverse?`M${junction} ${y}H${edge}`:`M${edge} ${y}H${junction}`,active,false,role,false);
   for(const a of anchors)path(reverse?`M${a.x} ${y}V${a.y}`:`M${a.x} ${a.y}V${y}`,active,false,role,reverse);
  }
  // Arrowheads terminate on the receiving box, never on a collection bus.
  if(reverse){
   path(`M${target.x} ${target.y}V${target.y-20}H${right}V${last.y+gap}`,active,false,role,false);
  }else path(`M${target.x} ${last.y+gap}V${target.y}`,active,false,role);
 }

 if(s>=1&&rows.length){
  const a=point($('question-node'),true),b=point($('sampling-heading'),false);
  path(`M${a.x} ${a.y}V${b.y}`,s===1,false,'sampling');
  distribute($('sampling-heading'),s===1,'sampling');
 }
 if(s>=2&&s<4&&rows.length)compare(s===2,false);
 if(s===4){const a=point($('verifier'),true),b=point($('comparison-node'),false);path(`M${a.x} ${a.y}V${b.y}`,s===4,false,'statistics');}
 if(s>=4&&rows.length)compare(s===4,true);

 if(s>=5){const a=point($('comparison-node'),true),b=point($('update-node'),false);path(`M${a.x} ${a.y}V${b.y}`,s===5,false,'update');}
 if(s>=5){const a=point($('update-node'),true),b=point($('question-node'),false);path(`M${a.x} ${a.y}V${a.y+18}H${width-7}V${b.y-18}H${b.x}V${b.y}`,false,true);}
 if(paint!==false)animate(progress);
}
new ResizeObserver(()=>{camera.invalidate();requestAnimationFrame(drawConnections);}).observe($('flow-space'));
window.addEventListener('resize',()=>{drawConnections();camera.resize(playback.animating);});
narrowMath.addEventListener('change',()=>{if(!$('round-view').hidden)renderCalculation(training.current,stage(),training.current.stats||statistics([0]));});
configure();displayPolicy(metrics(training.logits,training.reference));controls();

// The lesson link is a navigation action; reduced motion retains an immediate jump.
document.querySelector('.lesson-next').addEventListener('click',event=>{event.preventDefault();$('reasoning').scrollIntoView({behavior:reducedMotion()?'auto':'smooth',block:'start'});$('reasoning-title').setAttribute('tabindex','-1');$('reasoning-title').focus({preventScroll:true});});
