let queue=Promise.resolve();const versions=new WeakMap(),pendingMath=new Map();
export const mathStatus={errors:[],renders:0};
export function typeset(element,latex){
 if(!window.MathJax?.tex2chtmlPromise){pendingMath.set(element,latex);return Promise.resolve();}
 pendingMath.delete(element);
 const fallback=element.dataset.mathFallback||element.textContent,token=(versions.get(element)||0)+1;versions.set(element,token);
 queue=queue.catch(()=>{}).then(async()=>{
  if(token!==versions.get(element)||!element.isConnected)return;
  const mj=window.MathJax;if(mj?.startup?.promise)await mj.startup.promise;
  if(token!==versions.get(element)||!element.isConnected)return;
  // Render offscreen at the destination width; expose only the finished result.
  const staging=document.createElement(element.tagName==='SPAN'||element.classList.contains('inline-math')?'span':'div'),style=getComputedStyle(element);
  staging.style.cssText=`position:fixed;left:-10000px;top:0;visibility:hidden;pointer-events:none;width:${element.clientWidth||600}px;font-size:${style.fontSize};line-height:${style.lineHeight}`;
  staging.textContent=latex;document.body.append(staging);
  try{
   if(mj?.tex2chtmlPromise){
    const source=latex,pattern=/\\\(([\s\S]*?)\\\)|\\\[([\s\S]*?)\\\]/g;let end=0;
    staging.replaceChildren();
    for(const part of source.matchAll(pattern)){
     staging.append(document.createTextNode(source.slice(end,part.index)));
     const display=part[2]!==undefined,metrics=mj.getMetricsFor?.(staging,display)||{};
     const math=await mj.tex2chtmlPromise(part[1]??part[2],{...metrics,display});
     staging.append(math);end=part.index+part[0].length;mathStatus.renders++;
    }
    staging.append(document.createTextNode(source.slice(end)));staging.classList.add('tex2jax_ignore');
    // Standalone conversion needs the CHTML stylesheet refreshed for newly used glyphs.
    mj.startup.document.clear();mj.startup.document.updateDocument();
   }
   if(token!==versions.get(element)){return;}
   staging.removeAttribute('style');element.replaceChildren(staging);
  }finally{if(staging.parentElement===document.body)staging.remove();}
 }).catch(e=>{mathStatus.errors.push(String(e));if(token===versions.get(element))element.textContent=fallback;});
 return queue;
}
export function typesetStatic(){const root=document.querySelector('#technical');mathify(root);for(const el of root.querySelectorAll('.reference-equation')){typeset(el,el.dataset.latex);}}

// Local, memoized notation: keep readable text in place until offscreen typesetting finishes.
const inlineKeys=new WeakMap(),pendingInline=new Map();
export function inlineMath(element,latex,fallback=latex){
 const key=latex+'|'+Boolean(window.MathJax?.typesetPromise);
 if(inlineKeys.get(element)===key&&element.dataset.latex===latex)return;
 inlineKeys.set(element,key);element.dataset.latex=latex;element.dataset.mathFallback=fallback;element.setAttribute('aria-label',fallback);element.classList.add('inline-math');element.textContent=fallback;
 if(!window.MathJax?.typesetPromise){pendingInline.set(element,{latex,fallback});return;}
 pendingInline.delete(element);return typeset(element,'\\('+latex+'\\)');
}
const greek={β:'\\beta',λ:'\\lambda',η:'\\eta',μ:'\\mu',σ:'\\sigma',π:'\\pi',θ:'\\theta',ε:'\\varepsilon'};
export function notation(text){return text.replace(/[βλημσπθε]/g,c=>greek[c]).replace(/ᵢ/g,'_i').replace(/ⱼ/g,'_j').replace(/₃/g,'_3').replace(/×/g,'\\times ').replace(/−/g,'-').replace(/⁻⁴/g,'^{-4}').replace(/⁻³/g,'^{-3}');}
// Only explicit mathematical fragments are converted; recorded completions and source paths stay literal.
const fragments=/(?:3\s*×\s*10[⁻][⁴³]|10[⁻][⁴³]|[βλημσπθε](?:\s*=\s*[+−-]?\d+(?:\.\d+)?(?:[⁻][⁴³])?(?:\s*×\s*10[⁻][⁴³])?)?|\bG\b(?:\s*=\s*\d+)?|(?:Correctness reward|Reward|Final reward|Length penalty|Advantage|correction)\s*=\s*[+−-]?\d+(?:\.\d+)?|\bk3\b|[rA][ᵢ]|[μσ]\s*=\s*[+−-]?\d+(?:\.\d+)?)/g;
export function mathify(root){
 if(!root)return;
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),nodes=[];
 while(walker.nextNode()){const n=walker.currentNode;if(!n.parentElement.closest('mjx-container,.inline-math,[data-latex],script,style,code,pre,.r-output,.response-text,svg,option'))nodes.push(n);}
 for(const node of nodes){const text=node.nodeValue;fragments.lastIndex=0;const matches=[...text.matchAll(fragments)];if(!matches.length)continue;const parts=document.createDocumentFragment();let offset=0;
  for(const m of matches){
   parts.append(text.slice(offset,m.index));const assignment=/^(Correctness reward|Reward|Final reward|Length penalty|Advantage|correction)\s*(=.*)$/.exec(m[0]);
   if(assignment)parts.append(assignment[1]+' ');
   const source=assignment?assignment[2]:m[0],span=document.createElement('span');parts.append(span);inlineMath(span,notation(source).replace(/^k3$/,'k_3'),source);offset=m.index+m[0].length;
  }
  parts.append(text.slice(offset));node.replaceWith(parts);
 }
}

document.getElementById('mathjax-loader')?.addEventListener('load',()=>{for(const [el,latex] of pendingMath){if(el.isConnected)typeset(el,latex);else pendingMath.delete(el);}for(const [el,v] of pendingInline){if(el.isConnected)inlineMath(el,v.latex,v.fallback);else pendingInline.delete(el);}});
export function mathText(element,text){if(element.dataset.mathText===text)return;element.dataset.mathText=text;element.textContent=text;mathify(element);}

export function renderMath(root){mathify(root);for(const el of root.querySelectorAll('[data-latex]')){if(el.classList.contains('inline-math'))inlineMath(el,el.dataset.latex,el.dataset.mathFallback||el.dataset.latex);else typeset(el,el.dataset.latex);}}
