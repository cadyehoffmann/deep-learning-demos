import {drawRecordedGraph} from './recorded-labs-core.js';
// Ordered light cyan → blue → violet: colors identify coefficients, not metrics.
const COLORS=['#BAE6FD','#38BDF8','#5271FF','#A78BFA','#D946EF'];
export function createKLComparison(meta,configs){
 let checkpointLoad,interval=10,trainingChart;
 const configurations=configs.map((id,i)=>({id,beta:meta.runs[id].beta,color:COLORS[i],frames:meta.runs[id].frames}));
 const frames=id=>configurations.find(c=>c.id===id).frames.filter(f=>f.step===0||f.step===200||f.step%interval===0);
 function decorate(chart){chart.tooltip.hidden=true;
   for(const point of chart.svg.querySelectorAll('circle')){
    const config=configurations.find(c=>c.id===point.dataset.series),value=Number(point.dataset.value),detail=`β = ${config.beta.toFixed(2)} · Optimizer update ${point.dataset.step} · ${chart.metric==='kl'?value.toFixed(6)+' nats/token':(100*value).toFixed(1)+'% true final-answer accuracy'}`;
    point.setAttribute('r',chart.training?'1.8':'2.2');point.setAttribute('tabindex','0');point.setAttribute('role','img');point.setAttribute('aria-label',detail);point.setAttribute('aria-describedby',chart.tooltip.id);point.querySelector('title').textContent=detail;
    const show=()=>{chart.tooltip.style.borderColor=config.color;chart.tooltip.style.setProperty('--coefficient',config.color);chart.tooltip.textContent=detail;chart.tooltip.hidden=false;const p=point.getBoundingClientRect(),box=chart.plot.getBoundingClientRect();chart.tooltip.style.left=Math.max(0,Math.min(p.left-box.left+8,chart.plot.clientWidth-chart.tooltip.offsetWidth))+'px';chart.tooltip.style.top=Math.max(0,p.top-box.top-chart.tooltip.offsetHeight-10)+'px';};
    point.onpointerenter=point.onfocus=show;point.onpointerleave=point.onblur=()=>chart.tooltip.hidden=true;
    point.onkeydown=e=>{if(e.key==='Escape')chart.tooltip.hidden=true;};
   }
 }

 function prepare(){
  checkpointLoad??=fetch(new URL('./assets/kl-checkpoints.json',import.meta.url)).then(response=>{if(!response.ok)throw Error('Recorded KL checkpoints unavailable');return response.json();}).then(data=>{
   for(const config of configurations){const recorded=data.runs[config.id];if(recorded.beta!==config.beta||recorded.frames.length!==41)throw Error('Incomplete KL checkpoint records');config.frames=recorded.frames;}
  });return checkpointLoad;
 }
 function renderTraining(svg,legend,step,selected,reveal=step){
  legend.replaceChildren(...configurations.map(c=>{const label=document.createElement('span');label.textContent=`β = ${c.beta.toFixed(2)}`;label.style.setProperty('--series',c.color);label.dataset.selected=String(c.id===selected);return label;}));
  const series=configurations.map(c=>({key:c.id,label:`β = ${c.beta.toFixed(2)}`,color:c.color,width:c.id===selected?4.5:3,frames:frames(c.id).filter(f=>f.step<=step),value:f=>f.metrics.kl})).sort((a,b)=>Number(a.key===selected)-Number(b.key===selected));
  drawRecordedGraph(svg,[],series,{max:Math.max(...configurations.flatMap(c=>c.frames.map(f=>f.metrics.kl)))*1.1,unit:'nats/token',height:svg.clientHeight||400,label:'Optimizer updates',axisTitle:'KL divergence · nats/token',reveal});
  svg.setAttribute('aria-labelledby','lab-secondary-title');svg.dataset.update=step;svg.dataset.selected=selected;
  if(!trainingChart){const plot=svg.parentElement,tooltip=document.createElement('div');plot.classList.add('kl-comparison-plot');tooltip.className='kl-comparison-tooltip';tooltip.id='kl-playback-tooltip';tooltip.hidden=true;tooltip.setAttribute('role','tooltip');plot.append(tooltip);trainingChart={metric:'kl',svg,plot,tooltip,training:true};}decorate(trainingChart);
 }
 return {prepare,renderTraining,frames,get interval(){return interval;},setInterval(value){if(![5,10,25,50].includes(value))throw Error('Unsupported evaluation interval');interval=value;},show(visible){if(!visible&&trainingChart)trainingChart.tooltip.hidden=true;}};
}
