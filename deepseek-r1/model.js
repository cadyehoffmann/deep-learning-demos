// Pure categorical mathematics. Sampled outcomes and advantages are held fixed.
export const CANDIDATES = Object.freeze([
  {text:'17', label:'Direct · 17', color:'#227a67'},
  {text:'16', label:'Direct · 16', color:'#c45b54'},
  {text:'3 + 8 = 11; 11 + 6 = 17', label:'With working · 17', color:'#426ec4'},
  {text:'3 + 8 = 11; 11 + 6 = 18', label:'With working · 18', color:'#aa6dba'}
].map(Object.freeze));
export const INITIAL = Object.freeze([0,0,0,0]);
export const DEFAULTS = Object.freeze({group:4, rate:0.65, beta:0.04, example:'sample'});
export function logSoftmax(z) {const m=Math.max(...z), n=Math.log(z.reduce((s,v)=>s+Math.exp(v-m),0));return z.map(v=>v-m-n);}
export const softmax=z=>logSoftmax(z).map(Math.exp);
export function verify(text) {const final=text.trim().match(/(?:^|=)\s*(-?\d+)$/);return final && Number(final[1])===17 ? 1:0;}
export function random(state) {const next=(Math.imul(1664525,state>>>0)+1013904223)>>>0;return {state:next,value:next/4294967296};}
export function sample(p,size,seed,example='sample') {
  const allowed=p.map((v,j)=>example==='sample'||verify(CANDIDATES[j].text)===(example==='correct'?1:0)?v:0);
  const total=allowed.reduce((a,b)=>a+b,0), weights=allowed.map(v=>v/total), outcomes=[];let state=seed;
  for(let i=0;i<size;i++){const r=random(state);state=r.state;let c=0,j=0;for(;j<weights.length-1;j++){c+=weights[j];if(r.value<c)break;}outcomes.push(j);}
  return {outcomes,state};
}
export function statistics(rewards) {
  const mean=rewards.reduce((a,b)=>a+b,0)/rewards.length;
  const std=Math.sqrt(rewards.reduce((s,r)=>s+(r-mean)**2,0)/rewards.length);
  return {mean,std,advantages:rewards.map(r=>std<1e-12?0:(r-mean)/std)};
}
export function objective(z,ref,outcomes,advantages,beta=0) {
  const lp=logSoftmax(z), lr=logSoftmax(ref), p=lp.map(Math.exp);
  const pg=-outcomes.reduce((s,j,i)=>s+advantages[i]*lp[j],0)/outcomes.length;
  const kl=p.reduce((s,v,j)=>s+v*(lp[j]-lr[j]),0);
  const avg=advantages.reduce((a,b)=>a+b,0)/outcomes.length;
  const pgGradient=p.map((v,j)=>v*avg-outcomes.reduce((s,k,i)=>s+(k===j?advantages[i]:0),0)/outcomes.length);
  const klGradient=p.map((v,j)=>v*(lp[j]-lr[j]-kl));
  return {pg,kl,loss:pg+beta*kl,pgGradient,klGradient,gradient:pgGradient.map((v,j)=>v+beta*klGradient[j])};
}
export function metrics(z,ref) {
  const p=softmax(z), lp=logSoftmax(z),lr=logSoftmax(ref);
  return {p,expected:p.reduce((s,v,j)=>s+v*verify(CANDIDATES[j].text),0),kl:p.reduce((s,v,j)=>s+v*(lp[j]-lr[j]),0)};
}
export function update(z,ref,outcomes,rewards,rate,beta) {
  const stats=statistics(rewards), loss=objective(z,ref,outcomes,stats.advantages,beta);
  const after=z.map((v,j)=>v-rate*loss.gradient[j]);
  return {stats,loss,after,beforeMetrics:metrics(z,ref),afterMetrics:metrics(after,ref)};
}
