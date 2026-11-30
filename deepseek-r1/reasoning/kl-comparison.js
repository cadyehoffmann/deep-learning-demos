import {prepareCheckpoints,allFrames,recordedFrames,evaluationInterval,setEvaluationInterval} from './evaluation-checkpoints.js';
import {drawRecordedGraph} from './recorded-labs-core.js';
import {inlineMath} from '../math.js';
// Colors identify increasing coefficient strength, never correctness or accuracy.
const COLORS=['#BAE6FD','#38BDF8','#5271FF','#A78BFA','#D946EF'];
export function createCoefficientComparison(meta,configs,{metric='kl',symbol='beta',coefficient='beta'}={}){
 const charts=new Map();let compareAll=true;
 const configurations=configs.map((id,i)=>({id,value:meta.runs[id][coefficient],color:COLORS[i],frames:meta.runs[id].frames}));
 const frames=id=>recordedFrames(id),label=c=>`${symbol==='beta'?'β':'λ'} = ${c.value.toFixed(2)}`;
 const trueAccuracyLabel=selected=>`True accuracy (${label(configurations.find(c=>c.id===selected))})`;
 const visible=selected=>configurations.filter(c=>compareAll||c.id===selected);
 const measurement=(key,value)=>key==='accuracy'?`${(100*value).toFixed(1)}%`:`${value.toFixed(6)} ${key==='kl'?'nats/token':'tokens'}`;
 function decorate(svg,key){
  let chart=charts.get(svg);
  if(!chart){const plot=svg.parentElement,tooltip=document.createElement('div');plot.classList.add('kl-comparison-plot');tooltip.className='kl-comparison-tooltip';tooltip.id=`${symbol}-${key}-playback-tooltip`;tooltip.hidden=true;tooltip.setAttribute('role','tooltip');plot.append(tooltip);chart={svg,plot,tooltip};charts.set(svg,chart);}
  chart.tooltip.hidden=true;
  for(const point of svg.querySelectorAll('circle')){
   const c=configurations.find(c=>c.id===point.dataset.series),value=Number(point.dataset.value),title=c?label(c):trueAccuracyLabel(svg.dataset.selected),detail=`${title} · Optimizer update ${point.dataset.step} · ${measurement(key,value)}`;
   point.setAttribute('r',c?'1.8':'1.25');point.setAttribute('tabindex','0');point.setAttribute('role','img');point.setAttribute('aria-label',detail);point.setAttribute('aria-describedby',chart.tooltip.id);point.querySelector('title').textContent=detail;
   const show=()=>{chart.tooltip.style.borderColor=c?.color||'var(--accuracy-pink)';chart.tooltip.replaceChildren();const titleSpan=document.createElement('span');chart.tooltip.append(titleSpan,` · Optimizer update ${point.dataset.step} · ${measurement(key,value)}`);if(c)inlineMath(titleSpan,`\\${symbol}=${c.value.toFixed(2)}`,title);else titleSpan.textContent=title;chart.tooltip.hidden=false;const p=point.getBoundingClientRect(),box=chart.plot.getBoundingClientRect();chart.tooltip.style.left=Math.max(0,Math.min(p.left-box.left+8,chart.plot.clientWidth-chart.tooltip.offsetWidth))+'px';chart.tooltip.style.top=Math.max(0,p.top-box.top-chart.tooltip.offsetHeight-10)+'px';};
   point.onpointerenter=point.onfocus=show;point.onpointerleave=point.onblur=()=>chart.tooltip.hidden=true;point.onkeydown=e=>{if(e.key==='Escape')chart.tooltip.hidden=true;};
  }
 }
 function legend(element,selected,extra=[]){
  window.MathJax?.typesetClear?.([element]);element.replaceChildren(...visible(selected).map(c=>{const e=document.createElement('span');e.style.setProperty('--series',c.color);e.dataset.series=c.id;e.dataset.selected=String(c.id===selected);e.dataset.lineStyle=c.id===selected?'solid':'dashed';e.style.opacity=c.id===selected?1:.78;inlineMath(e,`\\${symbol}=${c.value.toFixed(2)}`,label(c));return e;}),...extra.map(item=>{const e=document.createElement('span');e.textContent=item.label;e.style.setProperty('--series',item.color);e.dataset.series=item.key;e.dataset.lineStyle=item.dashed?'dashed':'solid';return e;}));
 }
 function series(key,step,selected,started=true){
  return visible(selected).map(c=>({key:c.id,label:label(c),color:c.color,width:c.id===selected?3.5:3,dashed:c.id!==selected,opacity:c.id===selected?1:.78,frames:started?frames(c.id).filter(f=>f.step<=step):[],value:f=>f.metrics[key]})).sort((a,b)=>Number(a.key===selected)-Number(b.key===selected));
 }
 async function prepare(){await prepareCheckpoints();for(const c of configurations)c.frames=allFrames(c.id);}
 function renderTraining(svg,element,step,selected,reveal=step){
  legend(element,selected);drawRecordedGraph(svg,[],series(metric,step,selected),{max:Math.max(...configurations.flatMap(c=>c.frames.map(f=>f.metrics[metric])))*(metric==='kl'?1.1:1.12),unit:metric==='kl'?'nats/token':'tokens',height:svg.clientHeight||400,label:'Optimizer updates',axisTitle:metric==='kl'?'KL divergence · nats/token':'Mean generated response length · tokens',reveal});
  svg.setAttribute('aria-labelledby','lab-secondary-title');svg.dataset.update=step;svg.dataset.selected=selected;decorate(svg,metric);
 }
 function renderAccuracy(svg,element,step,selected,reveal=step,started=true){
  // Both selected curves are the same recorded correctness rate. Pink dashes are
  // drawn last over the thin solid coefficient curve, without any data offset.
  const accuracy={key:'overall',label:trueAccuracyLabel(selected),color:'var(--accuracy-pink)',width:2.8,dash:'8 5',dashed:true,markerRadius:1.25,frames:started?frames(selected).filter(f=>f.step<=step):[],value:f=>f.metrics.accuracy};
  legend(element,selected,[accuracy]);drawRecordedGraph(svg,[],[...series('accuracy',step,selected,started),accuracy],{max:1,unit:'%',reveal});
  svg.dataset.update=step;svg.dataset.selected=selected;decorate(svg,'accuracy');
 }
 return {prepare,renderTraining,renderAccuracy,frames,get interval(){return evaluationInterval();},setInterval:setEvaluationInterval,get compareAll(){return compareAll;},setCompare(value){compareAll=Boolean(value);},show(visible){if(!visible)for(const chart of charts.values())chart.tooltip.hidden=true;}};
}
