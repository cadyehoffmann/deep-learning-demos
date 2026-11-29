import {allFrames} from './evaluation-checkpoints.js';
export const EXAMPLE_DISCLOSURE='Examples are genuine model-generated responses selected to illustrate the concept. No generated arithmetic has been corrected.';
export function renderExampleSources(element,records,meta,{title='Current curated example',status}={}){
 element.replaceChildren();const heading=document.createElement('h4');heading.textContent=title;element.append(heading);
 const note=document.createElement('p');note.textContent='Curated examples are not representative frequency estimates. Visually omitted termination periods remain included in token counts. Original completions below retain their termination tokens and generated arithmetic exactly.';element.append(note);
 if(status){const review=document.createElement('p');review.textContent='Internal review status: '+status;element.append(review);}
 for(const record of records){
  const name=record.run,config=meta.runs[name],frame=name==='base'?{asset:meta.base}:allFrames(name).find(f=>f.step===record.step),article=document.createElement('article');article.className='example-source';
  const p=document.createElement('p');p.textContent=`Training configuration: ${name==='base'?'pretrained base':name} · Optimizer checkpoint: ${record.step} reinforcement-learning updates · Source evaluation file: ${record.evaluation} · Record index (zero-based): ${record.rowIndex} · Original token count: ${record.tokens??record.completion.length}.`;
  const training=document.createElement('p');training.textContent=config?`β = ${config.beta} · λ = ${config.lambda_} · ${config.verifier} verifier · AdamW · Learning rate: 3 × 10⁻⁴ · Seed ${meta.training.seed} · ${meta.training.prompts} questions × G = ${meta.training.groupSize} responses/update · ${meta.training.steps} optimizer updates.`:`Pretraining: AdamW · Learning rate: 10⁻³ · ${meta.training.pretrainSteps} optimizer updates · ${meta.training.pretrainExamples} examples · Seed 0.`;
  const weights=document.createElement('p');weights.textContent=`Checkpoint weights: ${frame.asset.file} · SHA-256: ${frame.asset.sha256}${record.evaluationSha256?' · Evaluation SHA-256: '+record.evaluationSha256:''}`;
  const label=document.createElement('p');label.textContent='Original completion (including any termination period):';const raw=document.createElement('code');raw.className='original-completion';raw.textContent=record.completion;
  article.append(p,training,weights,label,raw);element.append(article);
 }
}
