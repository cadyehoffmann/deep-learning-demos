// Presentation metrics and plots only. Existing verifiers remain the source of truth.
import {verdict} from './tinygpt.js';
export const pct=v=>v===null?'Unavailable':(v*100).toFixed(1)+'%';
export function strategyMetrics(rows){
 const n=rows.length,d={n:0,correct:0},s={n:0,correct:0};let tokens=0;
 for(const row of rows){const v=verdict(row[0],row[1]),group=v.scratch?s:d;group.n++;group.correct+=Number(v.strict);tokens+=v.length;}
 const fraction=g=>g.n?g.correct/g.n:null;
 return {n,accuracy:n?(d.correct+s.correct)/n:null,directUsage:n?d.n/n:0,scratchUsage:n?s.n/n:0,directAccuracy:fraction(d),scratchAccuracy:fraction(s),directCount:d.n,scratchCount:s.n,meanLength:n?tokens/n:null};
}
// Persistent plot layers: checkpoints change data, not the surrounding SVG/axes.
const plots=new WeakMap();let plotId=0;
const NS='http://www.w3.org/2000/svg';
function element(tag,attrs={},text){const e=document.createElementNS(NS,tag);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,v);if(text!==undefined)e.textContent=text;return e;}
export function setGraphReveal(svg,update=200){
 const plot=plots.get(svg);if(!plot)return;plot.reveal=update;
 plot.clip.setAttribute('width',Math.max(0,Math.min(plot.right-plot.left+10,plot.x(update)-plot.left+5+(update>=200?5:0))));
 for(const point of plot.data.querySelectorAll('circle')){const visible=Number(point.dataset.step)<=update+1e-8?'visible':'hidden';if(point.style.visibility!==visible)point.style.visibility=visible;}
 svg.dataset.visualUpdate=String(update); // Presentation only; point values remain recorded measurements.
}
export function drawRecordedGraph(svg,frames,series,{max=1,unit='%',label='Completed optimizer updates',height=300,axisTitle=null,reveal=200}={}){
 const width=Math.max(240,svg.clientWidth),left=48,right=width-18,top=30,bottom=height-47,x=s=>left+s/200*(right-left),y=v=>bottom-v/max*(bottom-top),signature=JSON.stringify([width,height,max,unit,label,axisTitle]);let plot=plots.get(svg);
 if(!plot||plot.signature!==signature){
  const id='recorded-plot-'+ ++plotId,defs=element('defs'),clip=element('rect',{x:left-5,y:top-6,height:bottom-top+12,width:right-left+10}),path=element('clipPath',{id,clipPathUnits:'userSpaceOnUse'});path.append(clip);defs.append(path);
  const axes=element('g',{'data-layer':'axes'}),data=element('g',{'data-layer':'curves'});svg.replaceChildren(defs,axes,data);svg.setAttribute('viewBox',`0 0 ${width} ${height}`);
  for(let i=0;i<=4;i++){const v=max*i/4;axes.append(element('line',{x1:left,x2:right,y1:y(v),y2:y(v),class:'r-grid'}),element('text',{x:40,y:y(v)+4,'text-anchor':'end'},unit==='%'?Math.round(v*100)+'%':v.toFixed(unit==='nats/token'?2:1)));}
  for(const v of [0,50,100,150,200])axes.append(element('text',{x:x(v),y:height-24,'text-anchor':'middle'},v));axes.append(element('text',{x:width/2,y:height-4,'text-anchor':'middle'},label),element('text',{x:left,y:16},axisTitle??(unit==='%'?'True final-answer accuracy · %':unit)));
  plot={signature,data,clip,clipId:id,left,right,x,series:new Map(),reveal};plots.set(svg,plot);
 }
 const live=new Set();
 for(const item of series){
  live.add(item.key);let group=plot.series.get(item.key);
  if(!group){group={node:element('g',{'data-curve':item.key}),paths:new Map(),points:new Map()};plot.series.set(item.key,group);}plot.data.append(group.node);
  let segment=[];const segments=[];
  for(const frame of item.frames??frames){const value=item.value(frame);if(value===null||!Number.isFinite(value)){if(segment.length)segments.push(segment);segment=[];}else segment.push([x(frame.step),y(value),frame.step,value]);}if(segment.length)segments.push(segment);
  const pointKeys=new Set();segments.forEach((points,i)=>{
   let line=group.paths.get(i);if(!line){line=element('polyline',{'data-series':item.key,class:'r-series'});group.paths.set(i,line);}
   line.setAttribute('clip-path',`url(#${plot.clipId})`);line.setAttribute('points',points.map(p=>p.slice(0,2).join(',')).join(' '));line.setAttribute('stroke',item.color);line.setAttribute('stroke-dasharray',item.dash??(item.dashed?'8 5':'none'));line.style.strokeWidth=item.width??(item.dashed?2.8:3.5);line.style.opacity=item.opacity??1;group.node.append(line);
   for(const p of points){const key=String(p[2]);pointKeys.add(key);let point=group.points.get(key);if(!point){point=element('circle',{'data-series':item.key,'data-step':p[2]});point.append(element('title'));group.points.set(key,point);}point.setAttribute('data-value',p[3]);point.setAttribute('cx',p[0]);point.setAttribute('cy',p[1]);point.setAttribute('r',item.markerRadius??1.8);point.setAttribute('fill',item.color);point.style.opacity=item.opacity??1;point.querySelector('title').textContent=`${item.label}: ${unit==='%'?pct(p[3]):p[3].toFixed(3)} at update ${p[2]}`;group.node.append(point);}
  });
  for(const [key,line]of group.paths)if(key>=segments.length){line.remove();group.paths.delete(key);}
  for(const [key,point]of group.points)if(!pointKeys.has(key)){point.remove();group.points.delete(key);}
 }
 for(const[key,group]of plot.series)if(!live.has(key)){group.node.remove();plot.series.delete(key);}
 setGraphReveal(svg,reveal);
}
// One pausable reveal clock per training controller; it never interpolates measurements.
export class RecordedGraphClock{
 constructor(draw,finished=()=>{}){Object.assign(this,{draw,finished,value:0,target:0,from:0,elapsed:0,duration:1800,last:0,handle:0,running:false});}
 get pending(){return Math.abs(this.value-this.target)>1e-8;}
 get remaining(){return Math.max(0,this.duration-this.elapsed);}
 pause(){cancelAnimationFrame(this.handle);this.handle=0;this.last=0;this.running=false;}
 jump(step){this.pause();this.value=this.target=this.from=step;this.elapsed=this.duration;this.draw(step);}
 to(step,{animate=true,paused=false,duration=1800}={}){this.pause();this.duration=duration;this.from=this.value;this.target=step;this.elapsed=0;if(!animate||matchMedia('(prefers-reduced-motion: reduce)').matches||!this.pending){this.jump(step);this.finished();}else if(!paused)this.resume();}
 resume(){if(this.running||!this.pending)return;if(matchMedia('(prefers-reduced-motion: reduce)').matches){this.jump(this.target);this.finished();return;}this.running=true;this.last=0;this.handle=requestAnimationFrame(t=>this.tick(t));}
 tick(time){if(!this.running)return;if(this.last)this.elapsed+=time-this.last;this.last=time;const p=Math.min(1,this.elapsed/this.duration);this.value=this.from+(this.target-this.from)*p;this.draw(this.value);if(p===1){this.value=this.target;this.running=false;this.handle=0;this.finished();}else this.handle=requestAnimationFrame(t=>this.tick(t));}
}

// Focus once, after the initial response and training layout have been rendered.
// Native scrolling remains user-controlled; this never runs on checkpoint updates.
export async function focusTrainingPlayback(toolbar){
 await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
 if(!toolbar.getClientRects().length)return;
 const top=Math.max(0,scrollY+toolbar.getBoundingClientRect().top-16);
 if(matchMedia('(prefers-reduced-motion: reduce)').matches){scrollTo({top,behavior:'instant'});return;}
 await new Promise(resolve=>{
  const start=performance.now();let last=scrollY,still=0,done=false;
  const finish=()=>{if(done)return;done=true;for(const type of events)window.removeEventListener(type,finish);resolve();};
  const events=['wheel','touchstart','pointerdown','keydown'];
  for(const type of events)window.addEventListener(type,finish,{once:true,passive:true});
  scrollTo({top,behavior:'smooth'});
  function settled(now){if(done)return;const current=scrollY;still=Math.abs(current-last)<.5?still+1:0;last=current;if(now-start>120&&still>=3||now-start>2000)finish();else requestAnimationFrame(settled);}
  requestAnimationFrame(settled);
 });
}

// Endpoint shortcuts reflect measured checkpoint state, never the last clicked button.
export function selectTrainingEndpoints(before,after,step,position,playing,finalStep,started=true){
 // The initial display is checkpoint zero, independent of a stale presentation cursor.
 if(!started){step=0;position=0;}
 before.setAttribute('aria-pressed',String(!playing&&step===0&&position===0));
 after.setAttribute('aria-pressed',String(!playing&&step===finalStep&&position===finalStep));
}
