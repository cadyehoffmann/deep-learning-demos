import {drawRecordedGraph} from './recorded-labs-core.js';
// Ordered light cyan → blue → violet: colors identify coefficients, not metrics.
const COLORS=['#BAE6FD','#38BDF8','#5271FF','#A78BFA','#D946EF'];
export function createKLComparison(meta,configs){
 const section=document.createElement('section');section.id='lab-kl-comparisons';section.hidden=true;
 section.innerHTML=`<h3>Comparing KL Regularization Strengths</h3><p class="kl-comparison-question">How does regularization strength affect the model's ability to learn?</p><p>Compare how different KL coefficients affect policy divergence and final-answer accuracy throughout training.</p><p class="lab-caption">Click a coefficient in either legend to show or hide it in both graphs. Hover over or focus a checkpoint for its measured value.</p>`;
 const hidden=new Set(),charts=[];let checkpointLoad,interval=10,trainingChart;
 const configurations=configs.map((id,i)=>({id,beta:meta.runs[id].beta,color:COLORS[i],frames:meta.runs[id].frames}));
 const frames=id=>configurations.find(c=>c.id===id).frames.filter(f=>f.step===0||f.step===200||f.step%interval===0);
 for(const [metric,title,unit] of [['kl','KL divergence over training','nats/token'],['accuracy','True final-answer accuracy over training','%']]){
  const figure=document.createElement('figure');figure.className='kl-comparison-figure';
  const heading=document.createElement('h4');heading.id=`kl-compare-${metric}-title`;heading.textContent=title;
  const legend=document.createElement('div');legend.className='kl-comparison-legend';legend.setAttribute('role','group');legend.setAttribute('aria-label',title+' — toggle coefficients');
  const plot=document.createElement('div');plot.className='kl-comparison-plot';
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.id=`kl-compare-${metric}`;svg.classList.add('kl-comparison-chart');svg.setAttribute('role','group');svg.setAttribute('aria-labelledby',heading.id);
  const tooltip=document.createElement('div');tooltip.className='kl-comparison-tooltip';tooltip.hidden=true;tooltip.setAttribute('role','tooltip');tooltip.id=`kl-compare-${metric}-tooltip`;
  plot.append(svg,tooltip);figure.append(heading,legend,plot);section.append(figure);

  const buttons=configurations.map(c=>{const button=document.createElement('button');button.type='button';button.dataset.run=c.id;button.style.setProperty('--coefficient',c.color);button.textContent=`β = ${c.beta.toFixed(2)}`;button.setAttribute('aria-pressed','true');button.onclick=()=>{hidden.has(c.id)?hidden.delete(c.id):hidden.add(c.id);render();};legend.append(button);return button;});
  charts.push({metric,unit,svg,plot,tooltip,buttons});
 }
 function render(){
  if(section.hidden)return;
  for(const chart of charts){
   chart.tooltip.hidden=true;
   chart.buttons.forEach(b=>b.setAttribute('aria-pressed',String(!hidden.has(b.dataset.run))));
   const series=configurations.filter(c=>!hidden.has(c.id)).map(c=>({key:c.id,label:`β = ${c.beta.toFixed(2)}`,color:c.color,frames:frames(c.id),value:f=>f.metrics[chart.metric]}));
   drawRecordedGraph(chart.svg,[],series,{max:chart.metric==='accuracy'?1:Math.max(...configurations.flatMap(c=>c.frames.map(f=>f.metrics.kl)))*1.1,unit:chart.unit,height:chart.svg.clientHeight||400,label:'Optimizer updates',axisTitle:chart.metric==='kl'?'KL divergence · nats/token':'True final-answer accuracy · %'});
   decorate(chart);
  }
 }
 function decorate(chart){chart.tooltip.hidden=true;
   for(const point of chart.svg.querySelectorAll('circle')){
    const config=configurations.find(c=>c.id===point.dataset.series),value=Number(point.dataset.value),detail=`β = ${config.beta.toFixed(2)} · Optimizer update ${point.dataset.step} · ${chart.metric==='kl'?value.toFixed(6)+' nats/token':(100*value).toFixed(1)+'% true final-answer accuracy'}`;
    point.setAttribute('r',chart.training?'1.8':'2.2');point.setAttribute('tabindex','0');point.setAttribute('role','img');point.setAttribute('aria-label',detail);point.setAttribute('aria-describedby',chart.tooltip.id);point.querySelector('title').textContent=detail;
    const show=()=>{chart.tooltip.style.borderColor=config.color;chart.tooltip.style.setProperty('--coefficient',config.color);chart.tooltip.textContent=detail;chart.tooltip.hidden=false;const p=point.getBoundingClientRect(),box=chart.plot.getBoundingClientRect();chart.tooltip.style.left=Math.max(0,Math.min(p.left-box.left+8,chart.plot.clientWidth-chart.tooltip.offsetWidth))+'px';chart.tooltip.style.top=Math.max(0,p.top-box.top-chart.tooltip.offsetHeight-10)+'px';};
    point.onpointerenter=point.onfocus=show;point.onpointerleave=point.onblur=()=>chart.tooltip.hidden=true;
    point.onkeydown=e=>{if(e.key==='Escape')chart.tooltip.hidden=true;};
   }
 }

 const observer=new ResizeObserver(()=>render());for(const {svg} of charts)observer.observe(svg);
 function prepare(){
  checkpointLoad??=fetch(new URL('./assets/kl-checkpoints.json',import.meta.url)).then(response=>{if(!response.ok)throw Error('Recorded KL checkpoints unavailable');return response.json();}).then(data=>{
   for(const config of configurations){const recorded=data.runs[config.id];if(recorded.beta!==config.beta||recorded.frames.length!==41)throw Error('Incomplete KL checkpoint records');config.frames=recorded.frames;}
  });return checkpointLoad;
 }
 function renderTraining(svg,legend,step,selected,reveal=step){
  // Playback comparison is independent of the optional full-comparison legend toggles.
  legend.replaceChildren(...configurations.map(c=>{const label=document.createElement('span');label.textContent=`β = ${c.beta.toFixed(2)}`;label.style.setProperty('--series',c.color);label.dataset.selected=String(c.id===selected);return label;}));
  const series=configurations.map(c=>({key:c.id,label:`β = ${c.beta.toFixed(2)}`,color:c.color,width:c.id===selected?4.5:3,frames:frames(c.id).filter(f=>f.step<=step),value:f=>f.metrics.kl})).sort((a,b)=>Number(a.key===selected)-Number(b.key===selected));
  drawRecordedGraph(svg,[],series,{max:Math.max(...configurations.flatMap(c=>c.frames.map(f=>f.metrics.kl)))*1.1,unit:'nats/token',height:svg.clientHeight||400,label:'Optimizer updates',axisTitle:'KL divergence · nats/token',reveal});
  svg.setAttribute('aria-labelledby','lab-secondary-title');svg.dataset.update=step;svg.dataset.selected=selected;
  if(!trainingChart){const plot=svg.parentElement,tooltip=document.createElement('div');plot.classList.add('kl-comparison-plot');tooltip.className='kl-comparison-tooltip';tooltip.id='kl-playback-tooltip';tooltip.hidden=true;tooltip.setAttribute('role','tooltip');plot.append(tooltip);trainingChart={metric:'kl',svg,plot,tooltip,training:true};}decorate(trainingChart);
 }
 return {section,prepare,renderTraining,frames,get interval(){return interval;},setInterval(value){if(![5,10,25,50].includes(value))throw Error('Unsupported evaluation interval');interval=value;render();},show(visible){section.hidden=!visible;if(!visible&&trainingChart)trainingChart.tooltip.hidden=true;if(visible)render();}};
}
