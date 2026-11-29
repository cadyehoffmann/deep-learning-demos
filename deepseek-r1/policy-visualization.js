import {INITIAL,softmax} from './model.js';
// Shared presentation for the live policy and the stored single-round update.
export const CATEGORY_LABELS=['Direct — correct','Direct — incorrect','Scratchpad — correct','Scratchpad — incorrect'];
const initialProbabilities=softmax(INITIAL);
const whale='<img class="policy-whale" src="assets/deepseek-whale.svg" alt="" aria-hidden="true" width="24" height="21" draggable="false">';
const samples='<div class="sample-strip"><div class="sample-indicators" aria-label="Sampled responses"></div><span class="sample-count"></span><small class="sample-scale"></small><span class="sample-new-count"></span></div>';
export function policyRows(paired=false){return CATEGORY_LABELS.map((label,j)=>`<div class="candidate"><div class="answer"><span>${label}</span></div>${paired?`<div class="policy-pair"><div class="track before-track"><div class="fill before-fill" id="update-before-fill-${j}"></div></div><div class="track"><div class="fill" id="update-fill-${j}">${whale}</div></div></div><div class="probability-summary"><span class="before-probability" id="update-before-${j}"></span><strong class="after-probability" id="update-after-${j}"></strong><span class="probability-change" id="update-change-${j}"></span></div>`:`<div class="track"><div class="fill" id="fill-${j}">${whale}</div><i class="marker" style="left:${(100*initialProbabilities[j]).toFixed(1)}%" title="Starting probability: ${(100*initialProbabilities[j]).toFixed(1)}%"></i></div><div class="probability-summary"><strong class="probability" id="prob-${j}"></strong><span class="initial-probability">Initially ${(100*initialProbabilities[j]).toFixed(1)}%</span><span class="probability-change" id="change-${j}"></span></div>`}${samples}</div>`).join('');}
export function renderSampleHistory(container,rounds,current,highlight){
 const completed=rounds.filter(r=>r.committed&&r.number<=current.number),totals=[0,0,0,0],historical=[[],[],[],[]],fresh=[[],[],[],[]];
 for(const round of completed)round.outcomes.forEach((category,i)=>{totals[category]++;if(!(highlight&&round===current))historical[category].push({round:round.number,index:i});});
 if(highlight)current.outcomes.forEach((category,i)=>fresh[category].push({round:current.number,index:i}));
 container.querySelectorAll('.candidate').forEach((row,category)=>{
  const strip=row.querySelector('.sample-strip'),list=row.querySelector('.sample-indicators'),visible=totals.some(Boolean)||highlight;
  strip.hidden=false;strip.style.visibility=visible?'visible':'hidden';strip.setAttribute('aria-hidden',String(!visible));row.dataset.sampleTotal=totals[category];row.dataset.newSamples=fresh[category].length;
  const key=JSON.stringify([historical[category],fresh[category]]);
  if(list.dataset.group!==key){list.dataset.group=key;list.replaceChildren(...[...fresh[category].map(r=>({...r,fresh:true})),...historical[category]].map(r=>{const e=document.createElement('span');e.className='sample-indicator '+(r.fresh?'current-sample':'historical');if(r.fresh)e.style.opacity='1';e.dataset.samples=1;e.dataset.sampleId=r.index+1;e.dataset.round=r.round;e.dataset.correctness=category%2===0?'correct':'incorrect';e.setAttribute('aria-hidden','true');return e;}));}
  row.querySelector('.sample-count').textContent=visible?`${totals[category].toLocaleString()} total`:'';row.querySelector('.sample-new-count').textContent=highlight?`+${fresh[category].length} this round`:'';row.querySelector('.sample-scale').textContent='';strip.setAttribute('aria-label',`${totals[category]} cumulative completed-round samples${highlight?`, ${fresh[category].length} samples in this round`:''}`);
 });
}
