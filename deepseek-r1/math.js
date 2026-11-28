let queue=Promise.resolve();const versions=new WeakMap();
export const mathStatus={errors:[],renders:0};
export function typeset(element,latex){
 const token=(versions.get(element)||0)+1;versions.set(element,token);
 queue=queue.catch(()=>{}).then(async()=>{
  if(token!==versions.get(element))return;
  const mj=window.MathJax;if(mj?.startup?.promise)await mj.startup.promise;
  if(token!==versions.get(element))return;
  // Render offscreen at the destination width; expose only the finished result.
  const staging=document.createElement('div'),style=getComputedStyle(element);
  staging.style.cssText=`position:fixed;left:-10000px;top:0;visibility:hidden;pointer-events:none;width:${element.clientWidth||600}px;font-size:${style.fontSize};line-height:${style.lineHeight}`;
  staging.textContent=latex;document.body.append(staging);
  try{
   if(mj?.typesetPromise){await mj.typesetPromise([staging]);mathStatus.renders++;}
   if(token!==versions.get(element)){mj?.typesetClear?.([staging]);return;}
   mj?.typesetClear?.([element]);staging.removeAttribute('style');element.replaceChildren(staging);
  }finally{if(staging.parentElement===document.body)staging.remove();}
 }).catch(e=>{mathStatus.errors.push(String(e));if(token===versions.get(element))element.textContent=latex;});
 return queue;
}
export function typesetStatic(){const mj=window.MathJax;if(mj?.startup?.promise)mj.startup.promise.then(()=>mj.typesetPromise([document.querySelector('#technical')])).catch(e=>mathStatus.errors.push(String(e)));}
