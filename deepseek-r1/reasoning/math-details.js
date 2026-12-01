import {renderMath} from '../math.js';
const titles={A:'Learning to Reason',B:'KL Regularization',C:'Penalizing Length',D:'Reward Hacking'};
function prose(parent,text){const p=document.createElement('p');p.textContent=text;if(text.includes('\\('))p.dataset.latex=text;parent.append(p);return p;}
function section(parent,title){const s=document.createElement('section');s.className='math-section';const h=document.createElement('h3');h.textContent=title;s.append(h);parent.append(s);return s;}
function equation(parent,key,latex){const e=document.createElement('div');e.className='dialog-equation';e.dataset.concept=key;e.dataset.latex=latex;parent.append(e);}
function questionNotation(parent){
 prose(parent,String.raw`Throughout this box, \(q\) is the input question, \(a\) is its ground-truth integer answer, and \(y\) is the generated model response. All logarithms are natural.`);
}
function strictReward(parent){
 prose(parent,String.raw`Let \(F(y)\) be the parsed final integer, or invalid if parsing fails. The parser takes the text after the last equals sign before the first period. A direct response uses the whole response body. Only a digit-only final field is valid. A terminal period is not required. The strict reward \(r_{\mathrm{strict}}(q,y)\) checks final-answer correctness, not intermediate reasoning.`);
 equation(parent,'strict-verifier',String.raw`\[r_{\mathrm{strict}}(q,y)=\begin{cases}1,&F(y)=a,\\0,&\text{otherwise.}\end{cases}\]`);
}
function specificContent(tab,parent){
 questionNotation(parent);
 if(tab==='A'){
  const s=section(parent,'Learning to Reason: correctness rewards');strictReward(s);
  prose(s,'Direct and scratchpad responses receive the same reward. To understand their contributions to overall accuracy, combine each format’s accuracy with how often that format is used.');
  prose(s,String.raw`Subscripts \(\mathrm d\) and \(\mathrm s\) mean direct and scratchpad. For either format, \(u\) is its proportion of all evaluation responses and \(\operatorname{Acc}\) is the accuracy within that format. Overall \(\operatorname{Accuracy}\) is the fraction of all responses with a correct final answer.`);
  equation(s,'strategy-accuracy',String.raw`\[\operatorname{Accuracy}=u_{\mathrm d}\operatorname{Acc}_{\mathrm d}+u_{\mathrm s}\operatorname{Acc}_{\mathrm s}.\]`);
  prose(s,'If a format has no responses, its conditional accuracy is unavailable. Its contribution to the weighted sum is defined as zero.');
  prose(s,'In these recordings, format usage and accuracy can change together. Curated examples do not show how frequently an outcome occurs or establish that a response format causes better reasoning.');
 }else if(tab==='B'){
  const s=section(parent,'KL Regularization: staying near a reference');
  strictReward(s);
  prose(s,String.raw`The coefficient \(\beta\) multiplies KL divergence to form the KL penalty. Larger values place more emphasis on reference-policy regularization. At \(\beta=0\), training applies no KL penalty.`);
  prose(s,'The regularization principle is the same in both demonstrations, but their KL quantities and reference policies differ. Demo 1 can sum exactly over its four response categories.');
  prose(s,String.raw`For this categorical comparison, \(k=1,\ldots,4\) indexes response categories, \(p_k\) is a current probability, and \(p_{\mathrm{ref},k}=1/4\) is its frozen initial reference probability. The symbol \(D_{\mathrm{KL}}\) denotes current-to-reference KL divergence.`);
  equation(s,'categorical-kl-comparison',String.raw`\[D_{\mathrm{KL}}=\sum_{k=1}^{4}p_k\log\frac{p_k}{p_{\mathrm{ref},k}}.\]`);
  prose(s,String.raw`In the main conceptual objective, the general KL penalty is written as \(\beta\) times KL divergence. Demo 2 implements it with the sampled token-level estimator described below, relative to the frozen pretrained model; displayed checkpoint measurements are evaluation estimates, not numerical training-batch losses. Identical \(\beta\) values need not produce equivalent regularization across the two models.`);
  prose(s,'The displayed KL describes a whole checkpoint evaluation in nats per token. It is not a score assigned to the individual displayed response, and the measured curves need not be ordered monotonically by coefficient.');
 }else if(tab==='C'){
  const s=section(parent,'Penalizing Length: paying for generated tokens');
  strictReward(s);
  prose(s,String.raw`The length-adjusted training reward is \(r_{\mathrm{final}}\). Its correctness component is \(r_{\mathrm{correctness}}=r_{\mathrm{strict}}(q,y)\). The coefficient \(\lambda\) is the cost per generated token, and \(T\) is the generated length of \(y\), excluding the question and padding but including the terminating period when present.`);
  equation(s,'length-reward',String.raw`\[r_{\mathrm{final}}=r_{\mathrm{correctness}}-\lambda T.\]`);
  prose(s,'Each token is one character in this model. A negative final reward is allowed.');
  prose(s,String.raw`Across the same evaluation responses, mean final reward equals true final-answer accuracy (a fraction between zero and one) minus \(\lambda\) times mean generated length. The conceptual checkboxes compare length-adjusted rewards for fixed recorded responses. The training radio buttons select a genuinely trained configuration. Training advantages use the length-adjusted reward, not just correctness.`);
 }else{
  const s=section(parent,'Reward Hacking: what the verifier accepts');
  prose(s,String.raw`The response body is the text of \(y\) before its first period, or all of \(y\) if there is no period. The loose reward \(r_{\mathrm{loose}}(q,y)\) checks whether the decimal digits of \(a\) appear anywhere in that body.`);
  equation(s,'loose-verifier',String.raw`\[\begin{gathered}r_{\mathrm{loose}}(q,y)\\=\begin{cases}1,&\text{if digits of }a\\&\text{occur in the body of }y,\\0,&\text{otherwise.}\end{cases}\end{gathered}\]`);
  prose(s,'This is a substring match, so it can accept digits within a larger number or an incorrect intermediate calculation. Anything after the first period is excluded.');
  strictReward(s);
  prose(s,'Neither verifier evaluates intermediate reasoning correctness. The separate reasoning indicators on curated cards are educational annotations and do not affect rewards. Incorrect reasoning alone does not establish intentional reward hacking.');
  prose(s,'The reward–accuracy gap compares the selected binary verifier’s acceptance rate with true final-answer accuracy on the same responses.');
  equation(s,'reward-accuracy-gap',String.raw`\[\begin{gathered}\text{Reward–accuracy gap}\\=\text{Mean verifier reward}\\-\text{True final-answer accuracy}.\end{gathered}\]`);
  prose(s,'Both quantities are fractions between zero and one. The graph displays them as percentages, so their displayed difference is in percentage points. With the strict verifier they coincide and the gap is zero. This alignment verifies final answers, not intermediate arithmetic.');
 }
}
function sharedContent(parent){
 let s=section(parent,'Shared training: compare rewards within each group');
 prose(s,String.raw`Each optimizer update samples \(B=32\) question groups and \(G=8\) responses per group from the current model. Group index \(b=1,\ldots,B\) identifies a shared question. Indices \(i,j=1,\ldots,G\) identify responses in that group. The training reward \(r_{bi}\) is the selected verifier reward, adjusted for length only in Penalizing Length. The group mean reward is \(\mu_b\).`);
 equation(s,'group-mean',String.raw`\[\mu_b=\frac1G\sum_{j=1}^{G}r_{bj}.\]`);
 prose(s,String.raw`The spread \(s_b\) is the sample standard deviation of the group’s rewards, using denominator \(G-1\).`);
 equation(s,'sample-spread',String.raw`\[s_b=\sqrt{\frac1{G-1}\sum_{j=1}^{G}(r_{bj}-\mu_b)^2}.\]`);
 prose(s,String.raw`The group-relative advantage of response \(i\) is \(A_{bi}\). The denominator constant \(\varepsilon=10^{-4}\) prevents division by zero.`);
 equation(s,'group-advantage',String.raw`\[A_{bi}=\frac{r_{bi}-\mu_b}{s_b+\varepsilon},\qquad\varepsilon=10^{-4}.\]`);
 prose(s,'Positive advantages encourage that response and negative advantages discourage it. Identical rewards give zero advantages. Demo 1 instead uses population standard deviation and a zero-spread threshold, without adding this constant.');
 s=section(parent,'Average over the generated tokens');
 prose(s,String.raw`The trainable parameters \(\theta\) define the current policy \(\pi_\theta\). Response \(i\) in group \(b\) has \(T_{bi}\) non-padding completion tokens. Token index \(t=1,\ldots,T_{bi}\) selects token \(y_{bit}\). Its context \(h_{bit}\) contains that group’s question and preceding generated tokens. Thus \(\pi_\theta(y_{bit}\mid h_{bit})\) is its conditional probability. The response’s mean token log-probability is \(\ell_{bi}\).`);
 equation(s,'token-log-probability',String.raw`\[\ell_{bi}=\frac1{T_{bi}}\sum_{t=1}^{T_{bi}}\log\pi_\theta(y_{bit}\mid h_{bit}).\]`);
 prose(s,'This length normalization averages completion tokens within each response. Each token is one character. Question and padding tokens are excluded. A generated terminating period is included.');
 s=section(parent,'Estimate departure from the frozen reference');
 prose(s,String.raw`The reference policy \(\pi_{\mathrm{ref}}\) is a separate frozen copy of the pretrained model. It provides a stable starting point rather than a moving target. The log-ratio \(d_{bit}\) is the reference log-probability minus the current log-probability of the same token in the same context.`);
 equation(s,'sampled-log-ratio',String.raw`\[d_{bit}=\log\frac{\pi_{\mathrm{ref}}(y_{bit}\mid h_{bit})}{\pi_\theta(y_{bit}\mid h_{bit})}.\]`);
 prose(s,String.raw`The token-level sampled KL estimate is \(k_{3,bit}\). The label 3 names the homework’s k3 estimator, not a token index. The function \(\exp\) is the natural exponential, converting the log-ratio to a probability ratio.`);
 equation(s,'sampled-kl-token',String.raw`\[k_{3,bit}=\exp(d_{bit})-d_{bit}-1.\]`);
 prose(s,'At a fixed context, its expectation over next tokens drawn from the current policy equals the conditional current-to-reference KL divergence. This identity follows because the expected reference-to-current probability ratio is 1 and the expected negative log-ratio is current-to-reference KL.');
 prose(s,String.raw`The response-level estimate \(K_{bi}\) is the mean of its token estimates.`);
 equation(s,'sampled-kl-response',String.raw`\[K_{bi}=\frac1{T_{bi}}\sum_{t=1}^{T_{bi}}k_{3,bit}.\]`);
 prose(s,String.raw`Evaluation first averages over generated tokens within each completion, then averages these response-level estimates equally over its 1,000 recorded completions. Nats are information units based on natural logarithms. Nats/token is a token-normalized information measure; completions are weighted equally, rather than pooling all tokens across completions. The result is in nats per token. It is a sampled quantity, not exact whole-sequence KL, and can be noisy. Evaluation measures it even when the KL coefficient \(\beta=0\).`);
 s=section(parent,'Combine the signals into one training loss');
 prose(s,String.raw`The KL coefficient \(\beta\) weights reference-policy regularization. One response contributes loss \(L_{bi}\). The batch loss \(\mathcal L\) averages all response contributions, encouraging positive-advantage responses while penalizing reference-policy departure.`);
 equation(s,'training-loss',String.raw`\[\begin{aligned}L_{bi}&=-A_{bi}\ell_{bi}+\beta K_{bi},\\\mathcal L&=\frac1{BG}\sum_{b=1}^{B}\sum_{i=1}^{G}L_{bi}.\end{aligned}\]`);
 prose(s,String.raw`There are \(BG=256\) responses per update. Responses and groups are weighted equally. Training skips its KL computation when \(\beta=0\). Sampled responses and computed advantages stay fixed when differentiating the loss. This finite batch approximates averaging over fresh questions and model-generated responses.`);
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
 prose(method,'Training and evaluations were recorded in advance. Normal playback uniformly selects genuine recorded autoregressive responses from each saved checkpoint, with fresh choices for each new playback and stable choices when revisiting checkpoints. The optional loose-verifier false-positive filter affects displayed examples only, never aggregate measurements. Filtered examples are not representative frequency estimates. It does not retrain the model or generate a new completion. Curated examples are selected illustrations, not frequency estimates. No generated arithmetic has been corrected.');
 prose(method,String.raw`Pretraining used AdamW at learning rate \(10^{-3}\) with weight decay 0.01. Reinforcement learning used AdamW at \(3\times10^{-4}\) with zero weight decay and gradient-norm clipping at 1. This gradient clipping is different from clipping a probability ratio. Token denominators are clamped to at least 1 as a numerical guard. Optimizer momentum and KL can affect an update even when a group’s reward advantages are zero.`);
 prose(method,'Every configuration has genuine evaluations every 5 optimizer updates from 0 through 200. The shared interval selector displays measured checkpoints at 5, 10, 25, or 50 updates and always includes 0 and 200. Each evaluation uses 1,000 question draws and one response per draw at temperature 1, stopping at the first period or 10 generated characters. Evaluation saves and restores the training random-number state. Graph segments connect genuine checkpoints and are revealed smoothly without inventing intermediate measurements.');
 prose(method,'The task contains 1,000 possible three-number addition questions. Evaluations draw from the same task as training and are not an unseen-question test. The runs use one training seed. Their results do not establish universal effects or causal benefits of scratchpad reasoning. The loose verifier illustrates an imperfect reward signal and does not reproduce the paper’s process-reward-model hacking experiments.');
 const clone=source.cloneNode(true);clone.removeAttribute('hidden');clone.removeAttribute('id');clone.querySelectorAll('[id]').forEach(e=>e.removeAttribute('id'));clone.querySelectorAll('button,summary').forEach(e=>e.remove());method.append(clone);
 const audit=document.createElement('p'),auditLink=document.createElement('a');auditLink.href=new URL('./math-audit.md',import.meta.url);auditLink.textContent='Mathematical audit and source-verification notes';audit.append(auditLink);method.append(audit);
 const documentation=document.createElement('a');documentation.href=new URL('./README.md',import.meta.url);documentation.textContent='Model documentation, recorded results, limitations & AI-assistance disclosure';method.append(documentation);
 if(!dialog.open)dialog.showModal();dialog.scrollTop=0;renderMath(dialog);
}
