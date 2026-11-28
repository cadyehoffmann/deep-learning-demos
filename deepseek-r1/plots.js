import {metrics,INITIAL} from './model.js';
const ns='http://www.w3.org/2000/svg';
function el(tag,attrs={},text){const e=document.createElementNS(ns,tag);for(const [k,v]of Object.entries(attrs))e.setAttribute(k,v);if(text!==undefined)e.textContent=text;return e;}
function chart(id,series,max=1){
 const svg=document.getElementById(id);svg.replaceChildren();const w=560,h=230,L=38,R=12,T=10,B=27,iw=w-L-R,ih=h-T-B,n=series[0].values.length;
 svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
 for(let i=0;i<=2;i++){const y=T+ih*(1-i/2);svg.append(el('line',{x1:L,x2:w-R,y1:y,y2:y,stroke:'#e0e6eb'}),el('text',{x:L-6,y:y+4,'text-anchor':'end',class:'axis'},(max*i/2).toFixed(max>1?1:2)));}
 svg.append(el('text',{x:L,y:h-6,class:'axis'},'0'),el('text',{x:w-R,y:h-6,'text-anchor':'end',class:'axis'},`${Math.max(0,n-1)} rounds`));
 for(const s of series){const points=s.values.map((v,i)=>v===null?null:`${L+(n===1?0:i/(n-1))*iw},${T+ih*(1-v/max)}`).filter(v=>v!==null);svg.append(el('polyline',{points:points.join(' '),fill:'none',stroke:s.color,'stroke-width':s.width||2,'stroke-dasharray':s.dashed?'4 4':'none'}));const valid=s.values.map((v,i)=>({v,i})).filter(x=>x.v!==null);if(valid.length===1){const {v,i}=valid[0];svg.append(el('circle',{cx:L+(n===1?0:i/(n-1))*iw,cy:T+ih*(1-v/max),r:3,fill:s.color}));}}
}
export function plot(history,reference){
 const base=metrics(INITIAL,reference), records=[base,...history.map(r=>r.afterMetrics)];
 chart('reward-chart',[
  {color:'#227a67',width:3,values:records.map(m=>m.expected)},
  {color:'#a47832',dashed:true,values:[null,...history.map(r=>r.stats.mean)]}
 ]);
}
