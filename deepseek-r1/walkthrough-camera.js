// One presentation-only camera, driven by the existing pausable playback clock.
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x);};
const between=(a,b,t)=>a+(b-a)*t;
export class WalkthroughCamera{
 constructor({flow,toolbar,round,enabled,reduced}){Object.assign(this,{flow,toolbar,round,enabled,reduced});this.scale=1;this.offset=0;this.plan=null;this.step=0;this.key=null;this.dirty=true;this.returnPlan=null;this.last=-1;this.stationary=false;}
 reset(){this.stationary=false;this.plan=null;this.key=null;this.returnPlan=null;this.last=-1;this.dirty=true;this.setScale(1);this.flow.removeAttribute('data-viewport-fit');}
 setScale(scale,offset=0){this.scale=scale;this.offset=offset;this.flow.style.transform=`translateY(${offset}px) scale(${scale})`;}
 local(element){const r=element.getBoundingClientRect(),base=this.flow.getBoundingClientRect(),s=this.scale;return {top:(r.top-base.top)/s,bottom:(r.bottom-base.top)/s,left:(r.left-base.left)/s,right:(r.right-base.left)/s,width:r.width/s,height:r.height/s};}
 bounds(step){
  const $=id=>document.getElementById(id);
  if(step===1){const a=this.local($('sampling-heading')),b=this.local($('responses'));return {...a,bottom:b.bottom,height:b.bottom-a.top};}
  return this.local($(['question-node',null,'verifier','comparison-node','update-node'][step]));
 }
 fit(step){
  const $=id=>document.getElementById(id),active=this.bounds(step),feedback=step===4?this.flow.querySelector('.feedback-path')?.getBBox():null,tail=feedback?Math.max(0,feedback.y+feedback.height-active.bottom):0,box={...active,bottom:active.bottom+tail,height:active.height+tail},bar=this.toolbar.getBoundingClientRect().height,pad=16,space=Math.max(120,innerHeight-bar-2*pad),width=innerWidth-2*pad,previous=step?this.bounds(step-1):null;
  const role=['','sampling','reward','statistics','update'][step],paths=role?[...this.flow.querySelectorAll(`path[data-role="${role}"]`)]:[],incoming=paths.map(p=>p.getBBox()).filter(r=>r.y<=box.top+1),start=previous?previous.bottom-32:box.top;
  const connectorTop=incoming.length?Math.max(previous?.bottom??box.top,Math.min(...incoming.map(r=>r.y))):box.top;
  const wanted=Math.max(0,box.top-Math.min(start,connectorTop));
  const target=$(['question-node','group-node','verifier','comparison-node','update-node'][step]);
  const fonts=[...target.querySelectorAll('h3,p,code,strong,small,.reward-label,.advantage,.equation')].filter(e=>e.textContent.trim()&&getComputedStyle(e).visibility!=='hidden').map(e=>parseFloat(getComputedStyle(e).fontSize));
  const minimum=Math.max(.88,Math.min(1,14/Math.min(20,...fonts))),contextBudget=Math.min(wanted,space*.12),withContext=Math.min(1,width/box.width,(space-contextBudget)/box.height),onlyActive=Math.min(1,width/box.width,space/box.height);
  let scale=withContext>=minimum?withContext:onlyActive>=minimum?onlyActive:1;
  // Retain the entire preceding box when only a very small fit reduction is needed.
  const together=previous?Math.min(1,width/Math.max(box.width,previous.width),space/(box.bottom-previous.top)):0;
  if(together>=Math.max(minimum,.97))scale=together;
  const fallback=scale*box.height>space+.5;
  const spare=Math.max(0,space-box.height*scale),wholePrevious=previous?(box.top-previous.top)*scale:0;
  const context=fallback?Math.min(32,wanted):wholePrevious<=spare?wholePrevious:Math.min(wanted*scale,spare);
  const base=this.flow.getBoundingClientRect().top+scrollY-this.offset,roundTop=this.round.getBoundingClientRect().top+scrollY+this.round.clientTop+parseFloat(getComputedStyle(this.round).paddingTop);
  // Gently favor the current view while keeping the whole active box in bounds.
  const lower=base+box.bottom*scale-(innerHeight-pad),upper=base+box.top*scale-bar-pad-context;
  const to=Math.max(roundTop,fallback?upper:clamp(between((lower+upper)/2,scrollY,.15),lower,upper)),center=bar+pad+space/2;
  return {box,scale,minimum,to,base,center,fallback,previousCenter:previous?(previous.top+previous.bottom)/2:null,dock:roundTop,via:incoming.length?Math.max(...incoming.map(r=>r.y+r.height/2)):box.top};
 }
 visibleTogether(){const base=this.flow.getBoundingClientRect(),bar=this.toolbar.getBoundingClientRect();return [1,2].every(step=>{const box=this.bounds(step);return base.top+box.top*this.scale>=Math.max(0,bar.bottom)&&base.top+box.bottom*this.scale<=innerHeight&&base.left+box.left*this.scale>=0&&base.left+box.right*this.scale<=innerWidth;});}
 begin(step,key){this.stationary=step===2&&this.visibleTogether();if(!this.stationary)window.scrollTo({top:scrollY,behavior:'instant'});this.step=step;this.key=key;this.plan=null;this.returnPlan=null;this.last=-1;this.dirty=true;}
 invalidate(){this.dirty=true;}
 frame(step,key,p,transition,moving){
  if(!this.enabled()||this.returnPlan)return;if(step!==this.step||key!==this.key)this.begin(step,key);
  if(!moving)return;
  if(this.stationary){
   // Keep the settled view unchanged when both sampling and verification already fit.
   // A subsequent viewport resize can still use the existing immediate readable fit.
   if(this.plan&&this.dirty&&!this.visibleTogether()){const fit=this.fit(step);this.setScale(fit.scale);window.scrollTo({top:fit.to,behavior:'instant'});}
   this.plan={finished:true,stationary:true};this.dirty=false;this.last=p;this.flow.dataset.viewportFit='fit';return;
  }
  if(!this.plan||this.dirty){
   const fit=this.fit(step),previous=this.plan;
   const changed=!previous||Math.abs(fit.to-previous.to)>.5||Math.abs(fit.scale-previous.scale)>.001||Math.abs(fit.box.height-previous.box.height)>.5||Math.abs(fit.center-previous.center)>.5;
   if(changed){this.plan={...fit,from:scrollY,fromScale:this.scale,fromOffset:this.offset,start:previous?p:0,end:previous?Math.min(1,p+.12):1,retarget:!!previous,finished:false};this.last=-1;}
   this.dirty=false;this.flow.dataset.viewportFit=fit.fallback?'scroll':'fit';
  }
  const plan=this.plan;if(p<=this.last)return;this.last=p;if(plan.finished)return;
  let t=plan.retarget?clamp((p-plan.start)/Math.max(.001,plan.end-plan.start)):transition;
  if(this.reduced())t=1;
  const fromFocus=(plan.from+plan.center-plan.base-plan.fromOffset)/plan.fromScale,toFocus=(plan.to+plan.center-plan.base)/plan.scale,focused=Math.min(plan.fromScale,plan.scale),distance=plan.previousCenter===null?Math.abs(toFocus-fromFocus):Math.abs((plan.box.top+plan.box.bottom)/2-plan.previousCenter),overview=focused*(1-.88*(1-clamp((innerHeight-this.toolbar.getBoundingClientRect().height)/Math.max(1,distance+plan.box.height),.50,.65)));
  let scale,focus;
  // Fixed focus coordinates throughout all phases prevent origin/scroll jumps.
  // The overview is temporary; the resting fit still enforces readable text.
  const out=500/1750,panEnd=1100/1750;
  if(step===1){scale=between(plan.fromScale,plan.scale,ease(t));focus=between(fromFocus,toFocus,ease(t));}
  else if(t<out){scale=between(plan.fromScale,overview,ease(t/out));focus=fromFocus;}
  else if(t<panEnd){scale=overview;focus=between(fromFocus,toFocus,ease((t-out)/(panEnd-out)));}
  else{scale=between(overview,plan.scale,ease((t-panEnd)/(1-panEnd)));focus=toFocus;}
  // Pan exclusively in flow coordinates. Native scrolling is handed back once
  // at rest, rather than racing the compositor on every animation frame.
  const desired=plan.base+focus*scale-plan.center;
  this.setScale(scale,scrollY-desired);
  if(t===1){this.setScale(plan.scale);window.scrollTo({top:plan.to,behavior:'instant'});plan.finished=true;}
 }
 returnAlong(p,path,moving){
  if(!this.enabled()||!moving||p<.66)return;
  if(!this.returnPlan||this.dirty){const previous=this.returnPlan,base=this.flow.getBoundingClientRect().top+scrollY-this.offset,q=this.local(document.getElementById('question-node')),a=path.getPointAtLength(previous?path.getTotalLength()*ease((p-.66)/.34):0),b=path.getPointAtLength(path.getTotalLength());this.returnPlan={from:scrollY,to:base+q.top-this.toolbar.getBoundingClientRect().height-28,scale:this.scale,startY:a.y,endY:b.y,last:-1};this.dirty=false;}
  const plan=this.returnPlan;if(p<=plan.last)return;plan.last=p;
  if(this.reduced()){if(p===1){this.setScale(1);window.scrollTo({top:plan.to,behavior:'instant'});}return;}
  const t=ease((p-.66)/.34),point=path.getPointAtLength(path.getTotalLength()*t),fraction=clamp((plan.startY-point.y)/Math.max(1,plan.startY-plan.endY));this.setScale(between(plan.scale,1,fraction));window.scrollTo({top:between(plan.from,plan.to,fraction),behavior:'instant'});
 }
 resize(moving){this.invalidate();if(!moving&&this.enabled()&&this.plan?.finished&&!this.returnPlan){const fit=this.fit(this.step);this.setScale(fit.scale);window.scrollTo({top:fit.to,behavior:'instant'});this.plan=null;}}
 enter(){const fit=this.fit(1);this.setScale(fit.scale);window.scrollTo({top:fit.to,behavior:this.reduced()?'instant':'smooth'});}
 ready(){this.reset();const target=document.getElementById('question-node');window.scrollTo({top:scrollY+target.getBoundingClientRect().top-this.toolbar.getBoundingClientRect().height-28,behavior:'instant'});}
}
