import {verdict} from './tinygpt.js';
// Presentation-only randomness. This never touches model/training random state.
function randomIndex(n){
 const draw=new Uint32Array(1),limit=4294967296-4294967296%n;
 do{crypto.getRandomValues(draw);}while(draw[0]>=limit);
 return draw[0]%n;
}
export class EvaluationSamples{
 constructor(){this.reset();}
 reset(){this.choices=new Map();}
 select(file,rows,{falsePositives=false}={}){
  const key=file+'|'+(falsePositives?'false-positive':'unfiltered');
  if(!this.choices.has(key)){
   const pool=falsePositives?rows.flatMap((row,i)=>{const v=verdict(row[0],row[1]);return v.loose&&!v.strict?[i]:[];}):null;
   this.choices.set(key,falsePositives?(pool.length?pool[randomIndex(pool.length)]:null):randomIndex(rows.length));
  }
  return this.choices.get(key);
 }
}
