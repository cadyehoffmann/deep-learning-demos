// Educational arithmetic annotations only: never used by rewards or training.
import {verdict} from './tinygpt.js';
export function assessIntermediate(prompt,completion){
 const body=completion.split('.')[0];
 if(/^\d+$/.test(body))return {kind:'direct',correct:null};
 const question=/^(\d+)\+(\d+)\+(\d+)=$/.exec(prompt),equation=/^(\d+)\+(\d+)=(\d+)$/.exec(body);
 if(!question||!equation)return {kind:'unavailable',correct:null};
 const [a,b,c]=question.slice(1).map(Number),[partial,remaining,final]=equation.slice(1).map(Number);
 const partialCorrect=partial===a+b,remainingCorrect=remaining===c,equationValid=partial+remaining===final;
 return {kind:'scratchpad',correct:partialCorrect&&remainingCorrect&&equationValid,partialCorrect,remainingCorrect,equationValid};
}
export function intermediateIndicator(assessment){
 const p=document.createElement('p');p.className='r-verdict r-intermediate';
 if(assessment.correct===null){p.classList.add('r-neutral');p.textContent=assessment.kind==='direct'?'— No intermediate reasoning':'— Intermediate reasoning could not be evaluated';}
 else{p.dataset.correct=assessment.correct;p.textContent=assessment.correct?'✓ Correct intermediate reasoning':'✗ Incorrect intermediate reasoning';}
 return p;
}
export function reasoningExplanation(prompt,completion,rewardHacking=false){
 const assessment=assessIntermediate(prompt,completion),v=verdict(prompt,completion);
 if(assessment.correct!==false)return '';
 if(v.strict)return rewardHacking?'Both verifiers accept this response. Even strict final-answer verification does not guarantee correct intermediate reasoning.':'The verifier accepts this response because the final answer is correct, even though the intermediate reasoning is incorrect.';
 const body=completion.split('.')[0],match=body.indexOf(String(v.answer));
 if(rewardHacking&&v.loose&&match>=0&&match<body.lastIndexOf('='))return 'The loose verifier accepts the response because the correct answer appears in the intermediate calculation, even though both the reasoning and final answer are incorrect. The strict verifier rejects it because the final answer is incorrect.';
 return '';
}
