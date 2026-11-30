import {renderGroupInterpretation} from './group-interpretation.js';
import {policyRows,renderSampleHistory} from './policy-visualization.js';
import {createPolicyUpdate} from './policy-update.js';
import {createGroupComparison} from './group-comparison.js';
import {WalkthroughCamera} from './walkthrough-camera.js';
import {Training} from './training.js';
import {CANDIDATES,verify,statistics,metrics,INITIAL,DEFAULTS} from './model.js';
import {Playback} from './playback.js';
import {renderMath,mathStatus,mathify,mathText,inlineMath} from './math.js';
const $=id=>document.getElementById(id),fmt=n=>Number(n).toFixed(3),pct=n=>(100*n).toFixed(1)+'%',signed=(n,d=2)=>(n>=0?'+':'−')+Math.abs(n).toFixed(d);
const narrowMath=matchMedia('(max-width: 480px)'),reducedMotion=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
const themeRgb=name=>getComputedStyle(document.documentElement).getPropertyValue(name).trim().replace('#','').match(/.{2}/g).map(v=>parseInt(v,16));
const outlinePalette={neutral:themeRgb('--neutral-outline'),positive:themeRgb('--green'),negative:themeRgb('--red')};
export const training=new Training();
const initialMetrics=metrics(INITIAL,training.reference),LEARNING_RATE=.3;
mathText($('learning-rate-value'),'η = '+LEARNING_RATE);
for(const element of [document.querySelector('.training-panel .question h3'),$('question-node').querySelector('strong')])inlineMath(element,'3+8+6=?','3 + 8 + 6 = ?');
let selected=0,progress=1,activity='idle',batchHandle=0,generation=0;
let responseRound=null,poolRound=null;
const CAMERA_MS=1750,UPDATE_MS=18000; // 500 ms out, 600 ms pan, 650 ms in.
const camera=new WalkthroughCamera({flow:$('flow-space'),toolbar:document.querySelector('#round-view .walk-toolbar'),round:$('round-view'),enabled:()=>activity==='watch',reduced:reducedMotion});
const toolbar=document.querySelector('.walk-toolbar'),toolbarSlot=document.createElement('div');toolbarSlot.id='walk-toolbar-slot';toolbar.before(toolbarSlot);toolbarSlot.append(toolbar);
new ResizeObserver(()=>{const height=toolbar.getBoundingClientRect().height;$('round-view').style.setProperty('--walk-toolbar-height',height+'px');if(toolbar.classList.contains('returning-toolbar'))toolbarSlot.style.height=height+'px';camera.invalidate();}).observe(toolbar);
const phase=(p,start=0,end=1)=>{const t=Math.max(0,Math.min(1,(p-start)/(end-start)));return t*t*(3-2*t);};
function reveal(element,shown){element.classList.toggle('stage-pending',!shown);element.setAttribute('aria-hidden',String(!shown));element.inert=!shown;}
// The complete comparison stays anchored inside the existing calculation node.
const groupComparison=createGroupComparison({onGeometry:()=>{camera.invalidate();requestAnimationFrame(drawConnections);},onExplore:()=>playback.pause(),onLayoutChange:(button,expanded)=>{drawConnections(false);camera.reflowComparison(button,expanded);drawConnections();},interpret:renderGroupInterpretation});
const stage=()=>training.cursor.stage;
const walkthroughStep=()=>stage()===0?0:stage()<=2?stage():stage()<=4?3:stage()===5?4:5;
function cameraDuration(s=stage()){return s===0||s===6||s<=2&&camera.stationary?0:CAMERA_MS;}
function computationProgress(p,s=stage()){
 if(s===0)return p;const duration=playback.duration(),cameraTime=cameraDuration(s);if(duration<=cameraTime)return p;return Math.max(0,Math.min(1,(p*duration-cameraTime)/(duration-cameraTime)));
}
function advanceWalkthrough(){
 if(activity!=='watch'||walkthroughStep()===5)return;
 playback.durationOverride=null;
 const next=walkthroughStep()+1,target=[0,1,2,4,5,6][next];
 while(stage()<target)training.next();
 if(next===5){camera.returnPlan=null;camera.invalidate();}else{if(next===4){policyUpdate.begin();playback.durations[5]=UPDATE_MS;}camera.begin(walkthroughStep(),training.current);}playback.durations[2]=2300+(camera.stationary?0:CAMERA_MS);renderRound();
}
const playback=new Playback({advance:advanceWalkthrough,frame:animate,changed:playbackChanged,stage,mode:()=>'round',lastStage:6,endHolds:{5:5000},durations:[900,3050,4050,2500,13750,UPDATE_MS,3000]});
window.deepseek={training,playback,mathStatus,camera,get activity(){return activity;},get walkthroughStep(){return walkthroughStep();}};
$('policy-bars').innerHTML=policyRows();
function changeText(delta){return (Math.abs(delta)<.05?'±0.0':(delta>0?'↑ +':'↓ −')+Math.abs(delta).toFixed(1))+' percentage points';}
const policyUpdate=createPolicyUpdate({onGeometry:()=>{camera.invalidate();requestAnimationFrame(drawConnections);},changeText});
function configure(){
 training.configure({group:Number($('group').value),rate:LEARNING_RATE,beta:Number($('beta').value),example:'sample'});
 for(const id of ['group','beta'])$(id+'-value').textContent=$(id).value;
}
function syncToolbar(){
 const height=toolbar.getBoundingClientRect().height,relative=$('relative').getBoundingClientRect(),question=document.querySelector('.training-panel .question').getBoundingClientRect();
 const returning=!$('round-view').hidden&&walkthroughStep()===5&&relative.bottom>height&&question.top<=height+64&&(activity==='watch'||$('reasoning').getBoundingClientRect().top>=innerHeight);
 if(returning&&!toolbar.classList.contains('returning-toolbar'))toolbarSlot.style.height=height+'px';
 toolbar.classList.toggle('returning-toolbar',returning);toolbarSlot.classList.toggle('returning-slot',returning);if(!returning)toolbarSlot.style.height='auto';
}
window.addEventListener('scroll',()=>{syncToolbar();camera.clip();},{passive:true});
// Walk up from the walkthrough and suspend every following layout sibling.
// Preserve prior visibility/inert state so finishing or exiting restores the article.
const suspendedContent=new Map();
function isolateWalkthrough(active){
 if(active&&!suspendedContent.size){
  for(let node=$('round-view');node&&node!==document.body;node=node.parentElement){
   for(let tail=node.nextElementSibling;tail;tail=tail.nextElementSibling){
    if(['SCRIPT','LINK','STYLE'].includes(tail.tagName))continue;
    suspendedContent.set(tail,{hidden:tail.hidden,inert:tail.inert});tail.hidden=true;tail.inert=true;
   }
  }
  camera.invalidate();
 }else if(!active&&suspendedContent.size){
  for(const [element,state] of suspendedContent){element.hidden=state.hidden;element.inert=state.inert;}
  suspendedContent.clear();camera.invalidate();
 }
}
function controls(){
 const busy=activity!=='idle',open=!$('round-view').hidden,done=activity==='idle'&&walkthroughStep()===5&&progress===1&&!playback.animating;
 $('relative').classList.toggle('walkthrough-open',open);
 // Supporting article content belongs outside the active walkthrough, including pauses.
 isolateWalkthrough(open&&activity==='watch');
 for(const link of document.querySelectorAll('#collection-overview .overview-link')){
  const unavailable=$(link.hash.slice(1)).closest('section').hidden;
  link.setAttribute('aria-disabled',String(unavailable));link.tabIndex=unavailable?-1:0;
 }
 syncToolbar();
 for(const id of ['watch','train','group','beta'])$(id).disabled=busy;
 $('math-details').disabled=busy;
 $('round-controls').hidden=false;reveal($('round-controls'),open);
 $('play').disabled=!open||activity==='batch';
 $('play').textContent=done?'Replay round':playback.playing?'Pause':playback.progress<1&&!playback.animating?'Resume playback':'▶ Play automatically';
 $('play').setAttribute('aria-pressed',String(playback.playing));
 $('previous').disabled=!open||activity==='batch'||walkthroughStep()<=1||playback.playing||playback.animating;
 $('next').disabled=!open||activity==='batch'||playback.playing||playback.animating||done;
 $('next').textContent=walkthroughStep()===0?'Start step-by-step →':walkthroughStep()===5?'Finish round →':walkthroughStep()===4&&playback.progress<1?'Finish policy update →':'Next step →';
 $('playback-or').style.visibility=walkthroughStep()===0?'visible':'hidden';
 $('playback-or').setAttribute('aria-hidden',String(walkthroughStep()!==0));
 $('reset-round').disabled=!open||activity==='batch';
 $('watch').setAttribute('aria-expanded',String(open));
 $('walk-step').textContent=walkthroughStep()===0?'Ready · 5 steps':`Step ${walkthroughStep()}/5`;
 $('walk-stages').querySelectorAll('li').forEach(e=>{const active=Number(e.dataset.walkStage)===walkthroughStep();e.classList.toggle('active',active);if(active)e.setAttribute('aria-current','step');else e.removeAttribute('aria-current');});
}
// Derive counts from unique sampled round records, never playback events or probabilities.
function renderSampleIndicators(r,shown){
 const highlight=shown&&(activity==='watch'||activity==='idle'&&stage()>=5&&!$('round-view').hidden);
 for(const id of ['policy-bars','update-policy-bars'])renderSampleHistory($(id),training.rounds,r,highlight);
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
 if(activity==='watch'&&stage()===6&&playback.progress===1&&!playback.animating){
  activity='idle';renderSampleIndicators(training.current,true);displayPolicy(metrics(training.logits,training.reference));
  $('training-status').textContent='Round complete. The next group will be sampled from these updated probabilities. Its update is stored once. Reset round replays this group without retraining; Watch 1 round starts a fresh group.';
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
 for(const id of ['group-node','verifier'])$(id).hidden=false;
 $('comparison-node').hidden=s<4;$('update-node').hidden=s<5;
 reveal($('group-node'),s>=0);reveal($('verifier'),s>=2);reveal($('comparison-node'),s>=4);reveal($('update-node'),s>=5);
 $('comparison-title').textContent='Group comparison';
 policyUpdate.prepare(r);
 renderResponses(r,s,stats);mathify($('responses'));layoutSamples();renderCalculation(r,s,stats);reserveGeometry();drawConnections(false);animate(p);requestAnimationFrame(drawConnections);
}
function watchRound(){
 if(activity!=='idle')return;window.removeEventListener('pageshow',initialPageParameters);
 playback.pause();camera.reset();training.live();
 // A completed group is never optimized again. Advance to a fresh unsampled round.
 while(training.current.committed)training.next();
 configure();activity='watch';selected=0;$('round-view').hidden=false;
 $('training-status').textContent='Choose automatic playback or start step-by-step. Both follow the same five stages.';
 renderRound(1);playback.show(false);controls();
 drawConnections();camera.enter();
}
function trainBatch(){
 if(activity!=='idle')return;window.removeEventListener('pageshow',initialPageParameters);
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
$('play').addEventListener('click',()=>{
 if($('round-view').hidden||activity==='batch')return;
 if(playback.playing){playback.pause();return;}
 if(activity==='idle'&&walkthroughStep()===5)resetRound();
 if(activity==='watch'){camera.guide();if(walkthroughStep()===0)camera.focus();playback.play();}
});
function resetRound(){
 if($('round-view').hidden||activity==='batch')return;
 playback.pause();camera.reset();training.cursor.stage=0;activity='watch';selected=0;progress=1;renderRound(1);playback.show(false);camera.ready();
 displayPolicy(training.current.beforeMetrics);
 $('training-status').textContent=training.current.committed?'Replay ready: bars illustrate this round’s starting policy. Learned logits, RNG and completed updates are retained; replay adds no optimizer update.':'Round rewound. The same sampled group will replay; the policy and RNG are unchanged.';controls();
}
$('reset-round').addEventListener('click',resetRound);
$('previous').addEventListener('click',()=>{
 if($('previous').disabled)return;
 playback.pause();activity='watch';camera.guide();
 const target=[0,1,2,4,5,6][walkthroughStep()-1];
 while(stage()>target)training.previous();
 camera.begin(walkthroughStep(),training.current,{reverse:true});
 renderRound();playback.show(true,{duration:camera.stationary?1:CAMERA_MS});
});
$('next').addEventListener('click',()=>{
 if(activity!=='watch'||$('next').disabled)return;
 playback.pause();camera.guide();if(walkthroughStep()===0)camera.focus();
 if(walkthroughStep()===4&&playback.progress<1){playback.resume();}
 else if(walkthroughStep()<5)playback.step();
 else if(playback.progress<1)playback.resume();
});
for(const id of ['group','beta']){
 $(id).addEventListener('input',()=>{window.removeEventListener('pageshow',initialPageParameters);$(id+'-value').textContent=$(id).value;if(id==='group')renderSampleIndicators(training.current,false);});
 $(id).addEventListener('change',()=>{if(activity==='idle'){configure();if(id==='group')renderSampleIndicators(training.current,false);}});
}
$('math-details').addEventListener('click',()=>{if(activity!=='idle')return;playback.pause();$('technical').showModal();renderMath($('technical'));});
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
 groupComparison.prepare(r,stats);
 if(poolRound!==r&&s>=1){poolRound=r;$('reward-pool').innerHTML=r.rewards.map((v,i)=>`<span class="reward-token" data-sample="${i+1}" data-reward="${v}" aria-label="Response ${i+1}: reward ${v}" style="--series:${v>=.5?'var(--green)':'var(--red)'}">${v}</span>`).join('');}
 if(s===0){poolRound=null;$('reward-pool').replaceChildren();}
 const stories=[
  r.number===1?'Start with one question and four possible answers. The policy gives each answer a chance of being chosen.':'Start another round with the probabilities learned so far.',
  'Generate several answers using the current policy. More probable answers are more likely to appear.',
  'Check the final answer. Correct answers receive a reward of 1; incorrect answers receive 0.',
  'Find the average reward (μ) and the spread of rewards (standard deviation, σ). These let us compare each response with its group.',
  'Positive advantage: better than the group average. Negative advantage: worse than average. Zero advantage: no relative learning signal.',
  'Relative advantages guide a gradient-based update to logits. Softmax converts the updated logits into the next response probabilities.',
  'The next group will be sampled from these updated probabilities.'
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
 $('stage-story').textContent=s===4?'Compare group rewards, calculate the mean and standard deviation, then use them to find each response’s relative advantage.':stories[s];mathify($('stage-story'));mathify($('group-insight'));
 $('notice').textContent=notices[s];
}
function animate(p){
 camera.clip();
 progress=p;const r=training.current,s=stage(),content=computationProgress(p,s),visual=reducedMotion()||camera.reverse?1:s===4?.2*phase(Math.min(1,p*playback.duration()/CAMERA_MS),.25,1)+.8*content:content;
 if(activity==='watch'&&s!==6)camera.frame(walkthroughStep(),r,p,(cameraDuration(s)?Math.min(1,p*playback.duration()/cameraDuration(s)):1),playback.animating);
 $('question-node').style.opacity=1;
 for(const [i,row] of [...$('responses').children].entries()){
  const delay=i/Math.max(1,r.params.group)*.24,arrival=s===1?phase(visual,delay,.58+delay):1;
  row.style.opacity=s<1?0:arrival;row.style.transform=`translateY(${s===1?(1-arrival)*6:0}px)`;
  const badge=document.querySelector(`#policy-bars .sample-indicator.current-sample[data-round="${r.number}"][data-sample-id="${i+1}"]`);if(badge)badge.style.opacity=arrival;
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
 $('verifier').style.opacity=s>=2?1:0;
 $('comparison-node').style.opacity=s>=4?1:0;

 if(s===4)$('reward-pool').querySelectorAll('.reward-token').forEach((e,i)=>{
  const source=$('verifier');if(!source)return;
  const a=source.getBoundingClientRect(),pool=$('reward-pool').getBoundingClientRect();
  const scale=camera.scale,left=pool.left+(e.offsetLeft-$('reward-pool').offsetLeft)*scale,top=pool.top+(e.offsetTop-$('reward-pool').offsetTop)*scale;
  const t=phase(visual,.01+i/r.params.group*.04,.12+i/r.params.group*.04);
  e.style.translate=`${((a.left+a.width/2-left)/scale-e.offsetWidth/2)*(1-t)}px ${((a.bottom-top)/scale-e.offsetHeight/2)*(1-t)}px`;e.style.opacity=phase(visual,0,.12);
 });else $('reward-pool').querySelectorAll('.reward-token').forEach(e=>{e.style.translate='0px 0px';e.style.opacity=1;});
 groupComparison.frame(s,visual);
 if(s===4)camera.followComparison(content,playback.animating);
 $('update-node').style.opacity=s>=5?1:0;
 $('comparison-node').style.setProperty('--attention',s===4?Math.sin(Math.PI*visual):0);
 $('update-node').style.setProperty('--attention',s===5?Math.sin(Math.PI*visual):0);
 const policyBlend=policyUpdate.reveal(s,visual),after=s>=5&&r.committed&&(s>5||policyBlend>0);
 if(activity==='watch'){displayPolicy(after?r.afterMetrics:r.beforeMetrics,r.beforeMetrics,s===5?policyBlend:1);$('completed').textContent=training.history.length-(r.committed&&s<5?1:0);}
 policyUpdate.frame(r,policyBlend);
 if(s===5&&!camera.userControlled)policyUpdate.follow(content,playback.animating);

 $('connections').querySelectorAll('.signal').forEach(e=>{
  const path=e.previousElementSibling,role=path.dataset.role;
  const t=phase(visual,role==='advantage'?0:.02,role==='advantage'?.6:role==='update'?.45:.72);
  const point=path.getPointAtLength(path.getTotalLength()*t);e.setAttribute('cx',point.x);e.setAttribute('cy',point.y);e.style.opacity=visual<.95?Math.sin(Math.PI*t):0;
 });
 $('connections').querySelectorAll('.feedback-path').forEach(path=>{const length=path.getTotalLength();path.style.strokeDasharray=length;path.style.strokeDashoffset=length*(1-(s===6?phase(visual,0,.8):0));if(s===6)camera.returnAlong(content,path,playback.animating);});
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
 if(s>=5){const a=point($('update-node'),true),b=point($('question-node'),false),rail=Math.max(width-7,(Math.max($('comparison-node').getBoundingClientRect().right,$('update-node').getBoundingClientRect().right)-base.left)/scale+10);path(`M${a.x} ${a.y}V${a.y+18}H${rail}V${b.y-18}H${b.x}V${b.y}`,false,true);}
 if(paint!==false)animate(progress);
}
new ResizeObserver(()=>{camera.invalidate();requestAnimationFrame(drawConnections);}).observe($('flow-space'));
window.addEventListener('resize',()=>{drawConnections();camera.resize(playback.animating);});
narrowMath.addEventListener('change',()=>{if(!$('round-view').hidden)renderCalculation(training.current,stage(),training.current.stats||statistics([0]));});
function initialPageParameters(event){
 if(event?.persisted||activity!=='idle')return;
 // Explicitly override browser-restored form values on a fresh page load.
 for(const id of ['group','beta'])$(id).value=String(DEFAULTS[id]);
 configure();
}
initialPageParameters();window.addEventListener('pageshow',initialPageParameters,{once:true});
displayPolicy(metrics(training.logits,training.reference));controls();
for(const selector of ['#relative .parameters','#technical'])mathify(document.querySelector(selector));

// Overview links move to the lesson heading without changing either training state.
for(const link of document.querySelectorAll('#collection-overview .overview-link'))link.addEventListener('click',event=>{
 event.preventDefault();if(link.getAttribute('aria-disabled')==='true')return;
 const heading=$(link.hash.slice(1));heading.scrollIntoView({behavior:reducedMotion()?'auto':'smooth',block:'start'});heading.setAttribute('tabindex','-1');heading.focus({preventScroll:true});
});
