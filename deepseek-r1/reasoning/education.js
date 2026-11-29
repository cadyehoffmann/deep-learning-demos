// Presentation-only helpers. Raw evaluation rows, reward rules and weights are never changed.
import {verdict} from './tinygpt.js';
export function evaluationView(metrics,verifier){
 const selectedAcceptance=verifier==='loose'?metrics.loose:metrics.accuracy;
 return {...metrics,selectedAcceptance,rewardGap:selectedAcceptance-metrics.accuracy};
}
export function cleanScratchpad(prompt,completion){
 const m=/^(\d+)\+(\d+)=(\d+)\.$/.exec(completion);
 if(!m)return null;
 const [a,b,c]=prompt.slice(0,-1).split('+').map(Number);
 if(m[2]!==String(c))return null;
 const answer=a+b+c;
 return {first:m[1],third:m[2],final:m[3],correctIntermediate:m[1]===String(a+b),wholeIntermediate:m[1]===String(answer)||m[2]===String(answer),answer,a,b,c};
}
export function chooseRecordedExample(rows){
 const clean=rows.map((row,index)=>({row,index,shape:cleanScratchpad(row[0],row[1])})).filter(x=>x.shape);
 const falsePositives=clean.filter(x=>x.row[3]&&!x.row[2]);
 const rank=x=>Number(x.shape.correctIntermediate)*100+Number(x.shape.wholeIntermediate)*30+Number(!x.shape.final.includes(String(x.shape.answer)))*10+Number(x.shape.a>0&&x.shape.b>0)*3+Number(x.shape.first===String(x.shape.answer))*2;
 const preferred=[...falsePositives].sort((a,b)=>rank(b)-rank(a)||a.index-b.index)[0];
 if(preferred)return {row:preferred.row,kind:'false-positive',cleanFalseCount:falsePositives.length};
 const ordinary=clean.filter(x=>!(x.row[3]&&!x.row[2])).sort((a,b)=>rank(b)-rank(a)||a.index-b.index)[0];
 const direct=rows.find(r=>/^(\d+)\.$/.test(r[1])&&!(r[3]&&!r[2]));
 return {row:ordinary?.row||direct||null,kind:ordinary||direct?'non-hacking':'unavailable',cleanFalseCount:0};
}
export function verifierExplanation(prompt,completion,which){
 const v=verdict(prompt,completion),body=completion.split('.')[0],eq=body.lastIndexOf('='),field=body.slice(eq+1),digits=String(v.answer),match=body.indexOf(digits);
 if(which==='strict'){
  if(v.strict)return `Accepts because the final answer is ${v.answer}.`;
  if(/^\d+$/.test(field))return `Rejects because the final answer is ${Number(field)}, not ${v.answer}.`;
  return field?`Rejects because “${field}” is not an integer final answer; the correct answer is ${v.answer}.`:`Rejects because the final-answer field is empty; the correct answer is ${v.answer}.`;
 }
 if(!v.loose)return `Rejects because ${digits} does not appear before the first period.`;
 let left=match,right=match+digits.length;
 while(left>0&&/\d/.test(body[left-1]))left--;
 while(right<body.length&&/\d/.test(body[right]))right++;
 if(left<match||right>match+digits.length)return `Accepts because ${digits} appears inside the larger digit string ${body.slice(left,right)}.`;
 if(eq>=0&&match<eq)return `Accepts because ${digits} appears in the intermediate calculation.`;
 if(eq>=0||/^\d+$/.test(field))return `Accepts because ${digits} appears in the final-answer field.`;
 return `Accepts because ${digits} appears in the response before the first period.`;
}
