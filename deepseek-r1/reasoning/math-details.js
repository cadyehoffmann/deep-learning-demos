import {renderMath} from '../math.js';
const titles={A:'Learning to Reason',B:'KL Regularization',C:'Penalizing Length',D:'Reward Hacking'};
function prose(parent,text){const p=document.createElement('p');p.textContent=text;if(text.includes('\\('))p.dataset.latex=text;parent.append(p);return p;}
function section(parent,title){const s=document.createElement('section');s.className='math-section';const h=document.createElement('h3');h.textContent=title;s.append(h);parent.append(s);return s;}
function equation(parent,key,latex){const e=document.createElement('div');e.className='dialog-equation';e.dataset.concept=key;e.dataset.latex=latex;parent.append(e);}
function strictReward(parent){
 prose(parent,'The strict verifier rewards a correct final answer. It does not check the intermediate reasoning.');
 equation(parent,'strict-verifier',String.raw`\[r_{\mathrm{strict}}=\begin{cases}1,&\text{if final integer}\\&\text{equals }a,\\0,&\text{otherwise.}\end{cases}\]`);
 prose(parent,String.raw`Here \(q\) is the addition question, \(a\) is its correct sum, and \(y\) is the generated response. The parser uses the text after the last equals sign before the first period. For a direct response, it uses the whole response body. Only a digit-only final field is valid. A missing or malformed integer earns zero. A terminal period is not required.`);
}
function specificContent(tab,parent){
 if(tab==='A'){
  const s=section(parent,'Learning to Reason: correctness rewards');strictReward(s);
  prose(s,'Direct and scratchpad responses receive the same reward. To understand their contributions to overall accuracy, combine each format’s accuracy with how often that format is used.');
  equation(s,'strategy-accuracy',String.raw`\[\text{Accuracy}=u_{\mathrm d}a_{\mathrm d}+u_{\mathrm s}a_{\mathrm s}.\]`);
  prose(s,String.raw`The subscripts \(\mathrm d\) and \(\mathrm s\) mean direct and scratchpad. Each \(u\) is that format’s share of all evaluation responses. Each \(a\) is the fraction of that format’s responses with a correct final answer. If a format has no responses, its conditional accuracy is unavailable and its contribution to overall accuracy is zero.`);
  prose(s,'In these recordings, format usage and accuracy can change together. Curated examples do not show how frequently an outcome occurs or establish that a response format causes better reasoning.');
 }else if(tab==='B'){
  const s=section(parent,'KL Regularization: staying near a reference');
  prose(s,String.raw`The correctness reward remains one for a correct final answer and zero otherwise. The coefficient \(\beta\) weights a separate penalty for moving away from the reference policy. Larger values increase this penalty. At \(\beta=0\), training applies no KL penalty.`);
  prose(s,'The regularization principle is the same in both demonstrations, but their KL quantities and reference policies differ. Demo 1 can sum exactly over its four response categories.');
  equation(s,'categorical-kl-comparison',String.raw`\[D_{\mathrm{KL}}=\sum_{k=1}^{4}p_k\log\frac{p_k}{p_{\mathrm{ref},k}}.\]`);
  prose(s,String.raw`Here \(k\) identifies a response category, \(p_k\) is its current probability, and \(p_{\mathrm{ref},k}=1/4\) is its frozen initial probability. Demo 2 instead measures the sampled token-level KL described below, relative to the frozen pretrained model. Identical \(\beta\) values need not produce equivalent regularization across the two models.`);
  prose(s,'The displayed KL describes a whole checkpoint evaluation in nats per token. It is not a score assigned to the individual displayed response, and the measured curves need not be ordered monotonically by coefficient.');
 }else if(tab==='C'){
  const s=section(parent,'Penalizing Length: paying for generated tokens');
  prose(s,'The length-adjusted reward balances final-answer correctness against the length of the generated response.');
  equation(s,'length-reward',String.raw`\[r_{\mathrm{final}}=r_{\mathrm{correctness}}-\lambda T.\]`);
  prose(s,String.raw`The correctness reward \(r_{\mathrm{correctness}}\) is one if the parsed final integer is correct and zero otherwise. The coefficient \(\lambda\) is the cost per generated token. The length \(T\) counts generated characters, including the terminating period when present, and excludes the question and padding. A negative final reward is allowed.`);
  prose(s,String.raw`Across the same evaluation responses, mean final reward equals true final-answer accuracy (a fraction between zero and one) minus \(\lambda\) times mean generated length. The conceptual slider re-scores fixed recorded responses. The training slider selects a genuinely trained configuration. Training advantages use the length-adjusted reward, not just correctness.`);
 }else{
  const s=section(parent,'Reward Hacking: what the verifier accepts');
  prose(s,'The loose verifier rewards the appearance of the correct answer’s digits anywhere in the response body.');
  equation(s,'loose-verifier',String.raw`\[r_{\mathrm{loose}}=\begin{cases}1,&\text{if }a\text{’s digits}\\&\text{occur in the}\\&\text{response body,}\\0,&\text{otherwise.}\end{cases}\]`);
  prose(s,String.raw`The question is \(q\), its correct answer is \(a\), and the generated response is \(y\). The response body is the text before the first terminating period. Anything after that period is excluded. This is a substring match, so it can accept digits within a larger number or an incorrect intermediate calculation.`);
  strictReward(s);
  prose(s,'Neither verifier evaluates intermediate reasoning correctness. The separate reasoning indicators on curated cards are educational annotations and do not affect rewards. Incorrect reasoning alone does not establish intentional reward hacking.');
  prose(s,'The reward–accuracy gap compares the selected binary verifier’s acceptance rate with true final-answer accuracy on the same responses.');
  equation(s,'reward-accuracy-gap',String.raw`\[\begin{gathered}\text{Reward–accuracy gap}\\=\text{Mean verifier reward}\\-\text{True final-answer accuracy}.\end{gathered}\]`);
  prose(s,'Both quantities are fractions between zero and one. The graph displays them as percentages, so their displayed difference is in percentage points. With the strict verifier they coincide and the gap is zero. This alignment verifies final answers, not intermediate arithmetic.');
 }
}
function sharedContent(parent){
 let s=section(parent,'Shared training: compare rewards within each group');
 prose(s,String.raw`Each optimizer update samples \(B=32\) question groups and \(G=8\) responses per group from the current model. A group shares one question. Comparing rewards within that group gives each response a relative learning signal.`);
 equation(s,'group-mean',String.raw`\[\mu_b=\frac1G\sum_{j=1}^{G}r_{bj}.\]`);
 prose(s,String.raw`The index \(b\) identifies a question group, \(j\) identifies a sampled response in that group, and \(r_{bj}\) is its training reward. This is the verifier reward, adjusted for length only in Penalizing Length. The mean \(\mu_b\) averages all \(G\) rewards in that group.`);
 equation(s,'sample-spread',String.raw`\[s_b=\sqrt{\frac1{G-1}\sum_{j=1}^{G}(r_{bj}-\mu_b)^2}.\]`);
 equation(s,'group-advantage',String.raw`\[A_{bi}=\frac{r_{bi}-\mu_b}{s_b+\varepsilon},\qquad\varepsilon=10^{-4}.\]`);
 prose(s,String.raw`The spread \(s_b\) is the sample standard deviation. The advantage \(A_{bi}\) belongs to response \(i\) in group \(b\). Positive advantages encourage that response and negative advantages discourage it. The added \(\varepsilon\) prevents division by zero. Identical rewards give zero advantages. Demo 1 instead uses population standard deviation and a zero-spread threshold, without adding this constant.`);
 s=section(parent,'Average over the generated tokens');
 prose(s,'The model assigns a probability to each generated token. The policy-gradient term uses the mean log-probability of a response, so its length is normalized.');
 equation(s,'token-log-probability',String.raw`\[\ell_{bi}=\frac1{T_{bi}}\sum_{t=1}^{T_{bi}}\log\pi_\theta(y_{bit}\mid h_{bit}).\]`);
 prose(s,String.raw`The parameters \(\theta\) define the current policy \(\pi_\theta\). The symbol \(y_{bit}\) is token \(t\) of response \(i\) in group \(b\). Its context \(h_{bit}\) contains the question and preceding generated tokens. The length \(T_{bi}\) counts non-padding completion tokens. The terminating period is included when generated. Question tokens are excluded. Each token is one character in this model. All logarithms are natural.`);
 s=section(parent,'Estimate departure from the frozen reference');
 prose(s,'The reference is a separate copy of the pretrained model. It stays frozen so regularization measures departure from a stable starting point rather than a moving target.');
 equation(s,'sampled-log-ratio',String.raw`\[d_{bit}=\log\frac{\pi_{\mathrm{ref}}(y_{bit}\mid h_{bit})}{\pi_\theta(y_{bit}\mid h_{bit})}.\]`);
 prose(s,String.raw`The policy \(\pi_{\mathrm{ref}}\) is the frozen reference. The log-ratio \(d_{bit}\) is the reference log-probability minus the current log-probability of the same generated token in the same context.`);
 equation(s,'sampled-kl-token',String.raw`\[k_{3,bit}=\exp(d_{bit})-d_{bit}-1.\]`);
 prose(s,String.raw`The quantity \(k_{3,bit}\) is the homework’s sampled estimator of the conditional KL divergence from the current policy to the reference at that token’s context. Averaging it over all next tokens drawn from the current policy at the same context recovers that context’s KL divergence. The exponential function converts the log-ratio back to a probability ratio.`);
 equation(s,'sampled-kl-response',String.raw`\[K_{bi}=\frac1{T_{bi}}\sum_{t=1}^{T_{bi}}k_{3,bit}.\]`);
 prose(s,String.raw`The response-level estimate \(K_{bi}\) averages the real generated tokens in that response. Evaluation then averages these response-level estimates equally over its 1,000 recorded responses. The result is in nats per token. It is a sampled quantity, not exact whole-sequence KL, and can be noisy. Evaluation measures it even when \(\beta=0\).`);
 s=section(parent,'Combine the signals into one training loss');
 prose(s,'The batch loss encourages responses with positive advantages while penalizing departure from the reference.');
 equation(s,'training-loss',String.raw`\[\begin{aligned}\mathcal L&=\frac1{BG}\sum_{b=1}^{B}\sum_{i=1}^{G}L_{bi},\\L_{bi}&=-A_{bi}\ell_{bi}+\beta K_{bi}.\end{aligned}\]`);
 prose(s,String.raw`The term \(L_{bi}\) is one response’s contribution. The loss \(\mathcal L\) averages responses equally within each group and then averages groups equally. There are \(BG=256\) responses per update. The coefficient \(\beta\) sets the strength of KL regularization. Training skips the KL computation when \(\beta=0\). Sampled responses and computed advantages are held fixed when differentiating this loss. This finite batch average approximates averaging over fresh questions and model-generated responses.`);
 const lr=prose(s,String.raw`The reinforcement learning learning rate follows the HW 5.1 implementation (\(\eta=3\times10^{-4}\)) and is held constant across all experiments.`);lr.id='r-learning-rate-note';
 prose(s,'An AdamW optimizer performs one update per freshly sampled batch. These are simplified GRPO-style experiments. They do not implement the paper’s clipped probability-ratio objective, and short arithmetic scratchpads are not evidence of general reasoning.');
 const p=prose(s,'The paper describes full GRPO and rule-based accuracy and format rewards.');const a=document.createElement('a');a.href='https://arxiv.org/html/2501.12948v1#S2.SS2.SSS1';a.textContent='Read the paper’s algorithm.';p.append(' ',a);
}
let initialized=false;
export function openMathDetails(tab,source){
 const dialog=document.getElementById('r-details'),title=document.getElementById('r-details-title');
 if(!initialized){const specific=document.createElement('div');specific.id='r-math-specific';const common=document.createElement('div');common.id='r-math-common';sharedContent(common);const method=document.createElement('details');method.id='r-math-methodology';method.className='math-experimental-details';dialog.append(specific,common,method);initialized=true;}
 dialog.dataset.mathTab=tab;title.textContent='Math Details · '+titles[tab];
 const specific=document.getElementById('r-math-specific'),method=document.getElementById('r-math-methodology');window.MathJax?.typesetClear?.([specific,method]);specific.replaceChildren();specificContent(tab,specific);method.replaceChildren();method.open=false;
 const summary=document.createElement('summary');summary.textContent='Experimental Details & Example Sources';method.append(summary);
 prose(method,'Training and evaluations were recorded in advance. Playback selects saved checkpoints and genuine recorded autoregressive responses. It does not retrain the model or generate a new completion. Curated examples are selected illustrations, not frequency estimates. No generated arithmetic has been corrected.');
 prose(method,String.raw`Pretraining used AdamW at learning rate \(10^{-3}\) with weight decay 0.01. Reinforcement learning used AdamW at \(3\times10^{-4}\) with zero weight decay and gradient-norm clipping at 1. This gradient clipping is different from clipping a probability ratio. Token denominators are clamped to at least 1 as a numerical guard. Optimizer momentum and KL can affect an update even when a group’s reward advantages are zero.`);
 prose(method,'Every configuration has genuine evaluations every 5 optimizer updates from 0 through 200. The shared interval selector displays measured checkpoints at 5, 10, 25, or 50 updates and always includes 0 and 200. Each evaluation uses 1,000 question draws and one response per draw at temperature 1, stopping at the first period or 10 generated characters. Evaluation saves and restores the training random-number state. Graph segments connect genuine checkpoints and are revealed smoothly without inventing intermediate measurements.');
 prose(method,'The task contains 1,000 possible three-number addition questions. Evaluations draw from the same task as training and are not an unseen-question test. The runs use one training seed. Their results do not establish universal effects or causal benefits of scratchpad reasoning. The loose verifier illustrates an imperfect reward signal and does not reproduce the paper’s process-reward-model hacking experiments.');
 const clone=source.cloneNode(true);clone.removeAttribute('hidden');clone.removeAttribute('id');clone.querySelectorAll('[id]').forEach(e=>e.removeAttribute('id'));clone.querySelectorAll('button,summary').forEach(e=>e.remove());method.append(clone);
 const audit=document.createElement('p'),auditLink=document.createElement('a');auditLink.href=new URL('./math-audit.md',import.meta.url);auditLink.textContent='Mathematical audit and source-verification notes';audit.append(auditLink);method.append(audit);
 const documentation=document.createElement('a');documentation.href=new URL('./README.md',import.meta.url);documentation.textContent='Model documentation, recorded results, limitations & AI-assistance disclosure';method.append(documentation);
 if(!dialog.open)dialog.showModal();dialog.scrollTop=0;renderMath(dialog);
}
