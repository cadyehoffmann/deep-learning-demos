import {INITIAL,softmax} from './model.js';
// Shared presentation for the live policy and the stored single-round update.
export const CATEGORY_LABELS=['Direct — correct','Direct — incorrect','Scratchpad — correct','Scratchpad — incorrect'];
const initialProbabilities=softmax(INITIAL);
const whale='<img class="policy-whale" src="assets/deepseek-whale.svg" alt="" aria-hidden="true" width="24" height="21" draggable="false">';
const samples='<div class="sample-strip"><div class="sample-indicators" aria-label="Sampled responses"></div><span class="sample-count"></span><small class="sample-scale"></small><span class="sample-new-count"></span></div>';
export function policyRows(paired=false){return CATEGORY_LABELS.map((label,j)=>`<div class="candidate"><div class="answer"><span>${label}</span></div>${paired?`<div class="policy-pair"><div class="track before-track"><div class="fill before-fill" id="update-before-fill-${j}"></div></div><div class="track"><div class="fill" id="update-fill-${j}">${whale}</div></div></div><div class="probability-summary"><span class="before-probability" id="update-before-${j}"></span><strong class="after-probability" id="update-after-${j}"></strong><span class="probability-change" id="update-change-${j}"></span></div>`:`<div class="track"><div class="fill" id="fill-${j}">${whale}</div><i class="marker" style="left:${(100*initialProbabilities[j]).toFixed(1)}%" title="Starting probability: ${(100*initialProbabilities[j]).toFixed(1)}%"></i></div><div class="probability-summary"><strong class="probability" id="prob-${j}"></strong><span class="initial-probability">Initially ${(100*initialProbabilities[j]).toFixed(1)}%</span><span class="probability-change" id="change-${j}"></span></div>`}${samples}</div>`).join('');}
// Geometry is presentation-only. Counts and identities always come from round snapshots.
const sampleLayouts=new WeakMap();
const sampleResize=new ResizeObserver(entries=>{for(const {target} of entries)layoutSampleHistory(target);});
function marker(sample,fresh,category){const e=document.createElement('span');e.className='sample-indicator '+(fresh?'current-sample':'historical');e.dataset.samples=1;e.dataset.sampleId=sample.index+1;e.dataset.round=sample.round;e.dataset.correctness=category%2===0?'correct':'incorrect';e.setAttribute('aria-hidden','true');return e;}
function layoutSampleHistory(list){
 const data=sampleLayouts.get(list),available=list.clientWidth;if(!data||(!available&&(data.history.length||data.fresh.length)))return;
 const {history,fresh,category}=data,style=getComputedStyle(list),base=Number(style.getPropertyValue('--sample-base-width')),gap=Number(style.getPropertyValue('--sample-base-gap')),minimum=3,minGap=1,n=history.length+fresh.length;
 const needed=(w,g,count)=>count?w*count+g*(count-1):0;
 const compact=history.length>0&&needed(minimum,minGap,n)>available;
 let width=base,spacing=gap,rows=1,freshWidth=0;
 if(compact){
  const separator=fresh.length?8:0,historyMinimum=Math.min(36,available/3),budget=Math.max(minimum,available-historyMinimum-separator);
  rows=Math.max(1,Math.ceil(needed(minimum,minGap,fresh.length)/budget));
  const columns=Math.max(1,Math.ceil(fresh.length/rows));freshWidth=Math.min(budget,needed(base,gap,columns));
  const t=Math.max(0,Math.min(1,(needed(base,gap,columns)-freshWidth)/Math.max(1,needed(base,gap,columns)-needed(minimum,minGap,columns))));
  width=base-(base-minimum)*t;spacing=gap-(gap-minGap)*t;
 }else if(n){
  const t=Math.max(0,Math.min(1,(needed(base,gap,n)-available)/Math.max(1,needed(base,gap,n)-needed(minimum,minGap,n))));
  width=base-(base-minimum)*t;spacing=gap-(gap-minGap)*t;
  // Current-group samples always remain individual, even in an unusually narrow container.
  if(!history.length&&needed(minimum,minGap,n)>available){rows=Math.ceil(needed(minimum,minGap,n)/available);width=minimum;spacing=minGap;}
 }
 const mode=compact?'compact':width<base-.01?'compressed':'individual',key=JSON.stringify([data.key,compact]);
 if(list.dataset.layoutKey!==key){
  list.dataset.layoutKey=key;list.replaceChildren();
  const past=document.createElement('div');past.className='history-samples';
  if(compact){const strip=document.createElement('span');strip.className='sample-history';strip.dataset.samples=history.length;strip.dataset.correctness=category%2===0?'correct':'incorrect';strip.setAttribute('aria-hidden','true');past.append(strip);}else past.append(...history.map(r=>marker(r,false,category)));
  const recent=document.createElement('div');recent.className='fresh-samples';recent.append(...fresh.map(r=>marker(r,true,category)));past.hidden=!history.length;recent.hidden=!fresh.length;list.append(past,recent);
 }
 list.dataset.representation=mode;list.style.setProperty('--sample-width',width+'px');list.style.setProperty('--sample-gap',spacing+'px');list.style.setProperty('--sample-rows',rows);list.style.setProperty('--fresh-width',freshWidth+'px');
 list.closest('.candidate').style.setProperty('--sample-rows',rows);
 const strip=list.closest('.sample-strip');strip.dataset.representation=mode;strip.style.setProperty('--sample-rows',rows);strip.querySelector('.sample-scale').textContent=compact?'Compact sample history':'';
}
export function renderSampleHistory(container,rounds,current,highlight){
 const completed=rounds.filter(r=>r.committed&&r.number<=current.number),totals=[0,0,0,0],historical=[[],[],[],[]],fresh=[[],[],[],[]];
 for(const round of completed)round.outcomes.forEach((category,i)=>{totals[category]++;if(!(highlight&&round===current))historical[category].push({round:round.number,index:i});});
 if(highlight)current.outcomes.forEach((category,i)=>fresh[category].push({round:current.number,index:i}));
 container.querySelectorAll('.candidate').forEach((row,category)=>{
  const strip=row.querySelector('.sample-strip'),list=row.querySelector('.sample-indicators'),visible=totals.some(Boolean)||highlight;
  strip.hidden=false;strip.style.visibility=visible?'visible':'hidden';strip.setAttribute('aria-hidden',String(!visible));row.dataset.sampleTotal=totals[category];row.dataset.newSamples=fresh[category].length;
  const key=JSON.stringify([historical[category],fresh[category]]);
  if(!sampleLayouts.has(list))sampleResize.observe(list);
  sampleLayouts.set(list,{history:historical[category],fresh:fresh[category],category,key});
  row.querySelector('.sample-count').textContent=visible?`${totals[category].toLocaleString()} total`:'';row.querySelector('.sample-new-count').textContent=highlight?`+${fresh[category].length} this round`:'';strip.setAttribute('aria-label',`${totals[category]} cumulative completed-round samples${highlight?`, ${fresh[category].length} samples in this round${current.committed?' (included in total)':' (not yet completed)'}`:''}`);
  layoutSampleHistory(list);
 });
}
