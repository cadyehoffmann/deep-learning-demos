// Presentation-only summaries of existing group statistics and advantages.
const signed=x=>(x<0?'−':'+')+Math.abs(x).toFixed(3);
export const GROUP_TAKEAWAY='The same reward can produce different advantages depending on how the other responses in the group perform.';
export function groupStatements({rewards},stats){
 if(stats.std<1e-12)return [{tone:'neutral',text:`All ${rewards.length} responses receive reward ${rewards[0]}, so every group-relative advantage is zero. There is no relative reward-based learning signal within the group. KL regularization may still affect the policy.`}];
 const correct=rewards.filter(r=>r===1).length,incorrect=rewards.length-correct,aCorrect=stats.advantages[rewards.indexOf(1)],aIncorrect=stats.advantages[rewards.indexOf(0)];
 if(correct>incorrect)return [
  {tone:'negative',text:`${incorrect===1?'The incorrect response':'Each incorrect response'} receives a strong negative advantage (${signed(aIncorrect)}) and is therefore strongly discouraged.`},
  {tone:'positive',text:`Each correct response receives a smaller positive advantage (${signed(aCorrect)}) and is therefore encouraged less strongly.`}
 ];
 if(incorrect>correct)return [
  {tone:'positive',text:`${correct===1?'The correct response':'Each correct response'} receives a strong positive advantage (${signed(aCorrect)}) and is therefore strongly encouraged.`},
  {tone:'negative',text:`Each incorrect response receives a smaller negative advantage (${signed(aIncorrect)}) and is therefore discouraged less strongly.`}
 ];
 return [
  {tone:'negative',text:`Each incorrect response receives a negative advantage (${signed(aIncorrect)}) and is discouraged.`},
  {tone:'positive',text:`Each correct response receives a positive advantage (${signed(aCorrect)}) and is encouraged.`},
  {tone:'neutral',text:'The positive and negative advantages have equal magnitudes.'}
 ];
}
export function interpretGroup(round,stats){return groupStatements(round,stats).map(s=>s.text).join(' ')+' '+GROUP_TAKEAWAY;}
export function renderGroupInterpretation(element,round,stats){
 const statements=groupStatements(round,stats).map(({tone,text})=>{const p=document.createElement('p');p.className='interpretation-statement '+tone;p.textContent=text;return p;});
 const takeaway=document.createElement('p'),strong=document.createElement('strong');takeaway.className='interpretation-takeaway';strong.textContent=GROUP_TAKEAWAY;takeaway.append(strong);element.replaceChildren(...statements,takeaway);
}
