import {policyRows} from './policy-visualization.js';
import {typeset,inlineMath} from './math.js';
const pct=n=>(100*n).toFixed(1)+'%';
export function createPolicyUpdate({onGeometry,changeText}){
 const node=document.getElementById('update-node'),$=id=>node.querySelector('#'+id);let signature;
 node.innerHTML=`<h3>Use the advantages to update the policy</h3><div class="update-components"><section class="policy-gradient-component"><h4>Policy-gradient signal</h4><p>The policy-gradient loss uses the advantages to determine how the policy should change based on the sampled responses.</p><div id="update-pg-equation" class="update-math"></div><p><span class="positive">Positive advantages reward increasing the probability of a sampled response.</span><br><span class="negative">Negative advantages reward decreasing the probability of a sampled response.</span></p><p>The magnitude of the advantage determines the strength of its individual contribution to the learning signal.</p></section><section class="kl-component"><h4>KL regularization</h4><p>KL divergence measures how much the current policy differs from the original reference policy.</p><div class="selected-kl"><span>Selected KL coefficient</span><strong id="update-beta"></strong></div><div id="update-kl-equation" class="update-math"></div><p>The selected coefficient determines how strongly deviations from the reference policy are penalized. A larger β places more emphasis on staying close to the original policy.</p><p id="update-zero-kl" hidden>No KL penalty is applied because β = 0.</p></section></div><div class="update-down" aria-hidden="true">↓</div><section class="combined-update"><h4>Combining the losses and updating the policy</h4><p>The total loss combines the reward-based learning signal with the penalty for deviating from the reference policy.</p><div id="update-combined-equation" class="update-math"></div><div class="update-operations"><section><h5>Update the logits</h5><div id="update-logits-equation" class="update-math"></div><p>Gradient descent computes the gradient of the total loss with respect to each logit and updates the logits in the direction that minimizes the loss.</p><p id="update-learning-rate"></p></section><section><h5>Compute the updated probabilities</h5><div id="update-softmax-equation" class="update-math"></div><p>Softmax converts the updated logits into probabilities that sum to 1. These probabilities determine how likely each response is to be sampled next.</p></section></div></section><p id="update-description">The net probability change depends on the complete group, the four-logit policy parameterization, and KL regularization. An individual advantage does not guarantee a particular net probability change.</p><div class="update-down" aria-hidden="true">↓</div><h4 id="update-visualization-title">Visualizing the policy update</h4><div class="update-policy-key"><span>Previous probability</span><span>Updated probability</span><small>Four response categories; multiple sampled responses can belong to the same category.</small></div><div id="update-policy-bars"></div><p id="feedback">The next group is sampled from these updated probabilities.</p>`;
 $('update-policy-bars').innerHTML=policyRows(true);
 const phase=(p,start,end)=>{const t=Math.max(0,Math.min(1,(p-start)/(end-start)));return t*t*(3-2*t);};
 const gradients=node.querySelector('.policy-gradient-component'),kl=node.querySelector('.kl-component'),combined=node.querySelector('.combined-update'),operations=[...node.querySelectorAll('.update-operations>section')],arrows=[...node.querySelectorAll('.update-down')];
 const show=(element,active,p,start,end)=>{
  const visible=active&&p>start;element.style.opacity=active?phase(p,start,end):0;
  element.style.visibility=visible?'visible':'hidden';element.inert=!visible;element.setAttribute('aria-hidden',String(!visible||element.classList.contains('update-down')));
 };
 function reveal(s,p){
  const active=s>=5,t=s>5?1:p;
  show(gradients,active,t,0,.10);
  show(kl,active,t,.14,.24);
  show(arrows[0],active,t,.28,.38);show(combined,active,t,.28,.38);
  show(operations[0],active,t,.42,.52);show(operations[1],active,t,.56,.66);
  show($('update-description'),active,t,.66,.70);
  for(const element of [arrows[1],$('update-visualization-title'),node.querySelector('.update-policy-key')])show(element,active,t,.70,.78);
  show($('update-policy-bars'),active,t,.75,.82);
  for(const element of node.querySelectorAll('.policy-pair>.track:not(.before-track),.after-probability,.probability-change'))show(element,active,t,.84,.88);
  show($('feedback'),active,t,.96,1);
  return active?phase(t,.84,.96):0;
 }
 const math=(id,latex)=>{const e=$(id);e.dataset.latex=latex;return typeset(e,latex).then(onGeometry);};
 math('update-pg-equation',String.raw`\(\mathcal L_{\mathrm{PG}}(z)=-\frac1G\sum_{i=1}^{G}A_i\log p_z(c_i)\)`);
 math('update-kl-equation',String.raw`\(\mathcal L_{\mathrm{KL}}(z)=\beta\sum_{k=1}^{4}p_z(k)\log\frac{p_z(k)}{p_{\mathrm{ref}}(k)}\)`);
 math('update-combined-equation',String.raw`\(\mathcal L=\mathcal L_{\mathrm{PG}}+\mathcal L_{\mathrm{KL}}\)`);
 math('update-logits-equation',String.raw`\(z'_k=z_k-\eta\frac{\partial\mathcal L}{\partial z_k}\)`);
 math('update-softmax-equation',String.raw`\(p'=\operatorname{softmax}(z')\)`);
 function begin(){node.scrollTop=0;}
 function follow(p,moving){
  if(!moving||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  // Keep the existing card-local follow aligned with the probability reveal.
  const t=Math.max(0,Math.min(1,(p-.70)/.12)),smooth=t*t*(3-2*t),heading=$('update-visualization-title'),max=node.scrollHeight-node.clientHeight;
  const target=Math.min(max,Math.max(0,heading.offsetTop-16));node.scrollTop=target*smooth;
 }
 function prepare(r){
  const key=JSON.stringify([r.number,r.params.beta,r.params.rate]);if(signature===key)return;signature=key;
  $('update-zero-kl').hidden=r.params.beta!==0;
  inlineMath($('update-beta'),`\\beta=${r.params.beta}`,`β = ${r.params.beta}`);
  $('update-learning-rate').textContent='Learning rate: ';const rate=document.createElement('span');$('update-learning-rate').append(rate);inlineMath(rate,`\\eta=${r.params.rate}`,`η = ${r.params.rate}`);onGeometry();
 }
 function frame(r,blend){
  const before=r.beforeMetrics.p,after=r.afterMetrics?.p||before;
  for(let j=0;j<4;j++){
   $('update-before-fill-'+j).style.width=pct(before[j]);$('update-fill-'+j).style.width=pct(before[j]+(after[j]-before[j])*blend);
   $('update-before-'+j).textContent='Before '+pct(before[j]);$('update-after-'+j).textContent='After '+pct(after[j]);
   const delta=100*(after[j]-before[j]),e=$('update-change-'+j),unchanged=Math.abs(delta)<1e-12;
   const text=unchanged?changeText(0):Math.abs(delta)>=.05?changeText(delta):`${delta>0?'↑ +':'↓ −'}${Math.abs(delta).toPrecision(2)} percentage points`;
   e.textContent=text+' this round';e.className='probability-change '+(unchanged?'neutral':delta>0?'positive':'negative');
  }
 }
 return {prepare,frame,begin,follow,reveal};
}
