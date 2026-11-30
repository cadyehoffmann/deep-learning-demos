// One presentation-only camera, driven by the existing pausable playback clock.
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x);};
const between=(a,b,t)=>a+(b-a)*t;
export class WalkthroughCamera{
 constructor({flow,toolbar,round,enabled,reduced}){Object.assign(this,{flow,toolbar,round,enabled,reduced});this.viewport=document.createElement('div');this.viewport.id='flow-viewport';flow.before(this.viewport);this.viewport.append(flow);this.scale=1;this.offset=0;this.plan=null;this.step=0;this.key=null;this.dirty=true;this.returnPlan=null;this.last=-1;this.stationary=false;
  window.addEventListener('wheel',()=>this.yieldScroll(),{passive:true});
  window.addEventListener('touchmove',()=>this.yieldScroll(),{passive:true});
  window.addEventListener('keydown',event=>{if(['ArrowUp','ArrowDown','PageUp','PageDown','Home','End',' '].includes(event.key)&&!event.target.closest('input,textarea,select,[contenteditable]')&&!(event.key===' '&&event.target.closest('button,a')))this.yieldScroll();},{passive:true});
  window.addEventListener('pointerdown',event=>{if(event.clientX>=document.documentElement.clientWidth-1)this.yieldScroll();},{passive:true});
 }
 reset(){cancelAnimationFrame(this.focusHandle);this.userControlled=false;this.step=0;this.reverse=false;this.stationary=false;this.comparisonPlan=null;this.updatePlan=null;this.plan=null;this.key=null;this.returnPlan=null;this.last=-1;this.dirty=true;this.setScale(1);this.flow.removeAttribute('data-viewport-fit');this.viewport.style.minHeight='';this.clip();}
 setScale(scale,offset=0){this.scale=scale;this.offset=offset;this.flow.style.transform=`translateY(${offset}px) scale(${scale})`;this.clip();}
 clip(){const r=this.viewport.getBoundingClientRect(),toolbar=this.toolbar.getBoundingClientRect(),story=document.getElementById('stage-story').getBoundingClientRect(),top=Math.max(r.top,toolbar.bottom,story.bottom);this.viewport.style.setProperty('--camera-clip-top',Math.max(0,Math.min(r.height,top-r.top))+'px');}
 // User scroll input takes precedence over all camera-follow routines until the
 // reader explicitly resumes guided playback or chooses another step.
 yieldScroll(){
  if(!this.enabled()||this.userControlled)return;
  this.userControlled=true;cancelAnimationFrame(this.focusHandle);
  if(this.offset){
   const to=Math.max(0,scrollY-this.offset),top=this.viewport.getBoundingClientRect().top+scrollY;
   this.viewport.style.minHeight=Math.max(this.viewport.offsetHeight,to+innerHeight-top)+'px';
   this.setScale(this.scale);window.scrollTo({top:to,behavior:'instant'});
  }
  if(this.plan)this.plan.interrupted=true;
  this.clip();
 }
 guide(){this.userControlled=false;this.dirty=true;}
 focus(){
  this.guide();
  const top=this.round.getBoundingClientRect().top+scrollY+this.round.clientTop+parseFloat(getComputedStyle(this.round).paddingTop);
  const target=Math.max(0,top-8),canvasTop=this.viewport.getBoundingClientRect().top+scrollY;
  this.viewport.style.minHeight=Math.max(this.viewport.offsetHeight,target+innerHeight-canvasTop)+'px';
  cancelAnimationFrame(this.focusHandle);
  if(this.reduced()){window.scrollTo({top:target,behavior:'instant'});return;}
  const from=scrollY,start=performance.now();
  const frame=now=>{
   if(this.userControlled||!this.enabled())return;
   const t=clamp((now-start)/500);window.scrollTo({top:between(from,target,ease(t)),behavior:'instant'});
   if(t<1)this.focusHandle=requestAnimationFrame(frame);
  };
  this.focusHandle=requestAnimationFrame(frame);
 }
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
 // Preserve the source scroll range while a reverse render removes later boxes.
 begin(step,key,{reverse=false}={}){this.viewport.style.minHeight=this.viewport.getBoundingClientRect().height+'px';this.reverse=reverse;this.stationary=step<=2&&this.step<=2;if(!this.stationary&&!this.userControlled)window.scrollTo({top:scrollY,behavior:'instant'});this.step=step;this.key=key;this.comparisonPlan=null;this.updatePlan=null;this.plan=null;this.returnPlan=null;this.last=-1;this.dirty=true;}
 invalidate(){this.dirty=true;}
 frame(step,key,p,transition,moving){
  if(!this.enabled()||this.returnPlan)return;if(step!==this.step||key!==this.key)this.begin(step,key);
  if(!moving||this.userControlled||step===4&&this.updatePlan)return;
  if(this.stationary){
   this.plan={finished:true,stationary:true};this.dirty=false;this.last=p;this.flow.dataset.viewportFit='fit';return;
  }
  if(!this.plan||this.dirty){
   const fit=this.fit(step),previous=this.plan;
   const changed=!previous||previous.interrupted||Math.abs(fit.to-previous.to)>.5||Math.abs(fit.scale-previous.scale)>.001||Math.abs(fit.box.height-previous.box.height)>.5||Math.abs(fit.center-previous.center)>.5;
   if(changed){this.comparisonPlan=null;this.plan={...fit,from:scrollY,fromScale:this.scale,fromOffset:this.offset,start:previous?p:0,end:previous?Math.min(1,p+.12):1,retarget:!!previous,finished:false};this.last=-1;}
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
  if(step===1&&!this.reverse){scale=between(plan.fromScale,plan.scale,ease(t));focus=between(fromFocus,toFocus,ease(t));}
  else if(t<out){scale=between(plan.fromScale,overview,ease(t/out));focus=fromFocus;}
  else if(t<panEnd){scale=overview;focus=between(fromFocus,toFocus,ease((t-out)/(panEnd-out)));}
  else{scale=between(overview,plan.scale,ease((t-panEnd)/(1-panEnd)));focus=toFocus;}
  // Pan exclusively in flow coordinates. Native scrolling is handed back once
  // at rest, rather than racing the compositor on every animation frame.
  const desired=plan.base+focus*scale-plan.center;
  this.setScale(scale,scrollY-desired);
  if(t===1){this.setScale(plan.scale);this.viewport.style.minHeight=Math.max(0,plan.to+innerHeight-(this.viewport.getBoundingClientRect().top+scrollY))+'px';window.scrollTo({top:plan.to,behavior:'instant'});plan.finished=true;}
 }
 reflowComparison(anchor,expanded){
  this.invalidate();
  if(!this.enabled()||this.step!==3){anchor.style.scrollMarginTop=(this.toolbar.getBoundingClientRect().height+16)+'px';anchor.scrollIntoView({block:'start',behavior:this.reduced()?'instant':'smooth'});return;}
  const fit=this.fit(3);this.setScale(fit.scale);
  const to=expanded||fit.fallback?Math.max(0,scrollY+anchor.getBoundingClientRect().top-this.toolbar.getBoundingClientRect().height-16):fit.to;
  this.plan={...fit,to,finished:true};this.comparisonPlan=null;this.last=-1;this.dirty=false;this.flow.dataset.viewportFit=fit.fallback?'scroll':'fit';
  window.scrollTo({top:to,behavior:this.reduced()?'instant':'smooth'});
 }
 followComparison(p,moving){
  // Retain the existing entry transition. Tall comparisons then follow their two rows
  // at the readable resting scale rather than shrinking equations beyond legibility.
  if(!this.enabled()||this.userControlled||this.step!==3||!moving||this.reduced()||!this.plan?.finished||!this.plan.fallback)return;
  if(!this.comparisonPlan||this.dirty){const lower=document.querySelector('.comparison-lower'),footer=document.querySelector('.comparison-footer'),pad=16,top=this.plan.to;this.comparisonPlan={top,lower:Math.max(top,scrollY+lower.getBoundingClientRect().bottom-innerHeight+pad),bottom:Math.max(top,scrollY+footer.getBoundingClientRect().bottom-innerHeight+pad),last:-1};this.dirty=false;}
  const plan=this.comparisonPlan;if(p<=plan.last)return;plan.last=p;
  const lower=between(plan.top,plan.lower,ease((p-.44)/.28)),to=p<.8?lower:between(plan.lower,plan.bottom,ease((p-.8)/.17));window.scrollTo({top:to,behavior:'instant'});
 }
 followUpdate(p,moving){
  // Preserve the entry transition, then frame the complete four-category comparison.
  if(!this.enabled()||this.userControlled||this.step!==4||!moving||p<.70||!this.plan?.finished||this.returnPlan)return;
  const heading=document.getElementById('update-visualization-title'),feedback=document.getElementById('feedback'),top=this.local(heading).top,bottom=this.local(feedback).bottom,bar=this.toolbar.getBoundingClientRect().height,pad=16,space=innerHeight-bar-2*pad;
  const height=bottom-top,scale=height<=space?Math.min(1,(innerWidth-2*pad)/this.local(document.getElementById('update-node')).width):1;
  const base=this.flow.getBoundingClientRect().top+scrollY-this.offset,to=Math.max(0,base+top*scale-bar-pad);
  if(!this.updatePlan)this.updatePlan={from:scrollY,scale:this.scale,offset:this.offset,last:-1};
  const plan=this.updatePlan;if(plan.finished||p<=plan.last)return;plan.last=p;
  const t=this.reduced()?1:ease((p-.70)/.14),nextScale=between(plan.scale,scale,t),desired=between(plan.from-plan.offset,to,t);
  this.viewport.style.minHeight=Math.max(this.flow.offsetHeight,to+innerHeight-(this.viewport.getBoundingClientRect().top+scrollY))+'px';
  this.setScale(nextScale,scrollY-desired);
  if(t===1){this.setScale(scale);window.scrollTo({top:to,behavior:'instant'});plan.finished=true;}
 }
 returnAlong(p,path,moving){
  if(!this.enabled()||this.userControlled||!moving)return;
  if(!this.returnPlan||this.dirty){
   const base=this.flow.getBoundingClientRect().top+scrollY-this.offset,q=this.local(document.getElementById('question-node')),bar=this.toolbar.getBoundingClientRect().height,dock=Math.max(0,this.round.getBoundingClientRect().top+scrollY+this.round.clientTop+parseFloat(getComputedStyle(this.round).paddingTop)-8);
   const a=path.getPointAtLength(0),b=path.getPointAtLength(path.getTotalLength());
   this.returnPlan={from:scrollY,to:base+q.top-bar-28,dock,scale:this.scale,startY:a.y,endY:b.y,last:-1};this.dirty=false;
  }
  const plan=this.returnPlan;if(p<=plan.last)return;plan.last=p;
  if(this.reduced()){if(p===1){this.setScale(1);this.viewport.style.minHeight='';window.scrollTo({top:plan.dock,behavior:'instant'});}return;}
  const pathProgress=clamp(p/.8),t=ease(pathProgress),point=path.getPointAtLength(path.getTotalLength()*t),fraction=clamp((plan.startY-point.y)/Math.max(1,plan.startY-plan.endY)),toQuestion=between(plan.from,plan.to,fraction);
  this.setScale(between(plan.scale,1,fraction));window.scrollTo({top:p<.8?toQuestion:between(plan.to,plan.dock,ease((p-.8)/.2)),behavior:'instant'});
  if(p===1)this.viewport.style.minHeight='';
 }
 resize(moving){this.invalidate();if(!moving&&!this.userControlled&&this.enabled()&&this.plan?.finished&&!this.returnPlan&&!this.stationary){if(this.step===4&&this.updatePlan?.finished){this.updatePlan=null;this.followUpdate(1,true);return;}const fit=this.fit(this.step);this.setScale(fit.scale);window.scrollTo({top:fit.to,behavior:'instant'});this.plan=null;}}
 enter(){this.ready();}
 ready(){this.reset();}
}
