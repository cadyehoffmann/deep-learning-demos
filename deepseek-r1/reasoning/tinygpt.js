// Dependency-free inference for the completed HW5.1 TinyGPT. No response templates.
export const VOCAB = '0123456789+=._';
export const encode = s => Array.from(s, c => VOCAB.indexOf(c));
export function verdict(prompt, completion) {
  const answer = prompt.slice(0,-1).split('+').reduce((a,x)=>a+Number(x),0);
  const body = completion.split('.')[0], final = body.split('=').at(-1);
  return {answer, strict: /^\d+$/.test(final) && Number(final)===answer,
    loose: body.includes(String(answer)), scratch: body.includes('='), length: completion.length};
}
export const shapedReward = (correct, length, lambda) => Number(correct)-lambda*length;
export function randomGenerator(seed) {
  let a=seed>>>0;
  return ()=>{a+=0x6D2B79F5;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296;};
}
function linear(x, w, b, outSize) {
  const out = new Float64Array(outSize), n=x.length;
  for(let j=0;j<outSize;j++){let v=b?b[j]:0;const o=j*n;for(let i=0;i<n;i++)v+=w[o+i]*x[i];out[j]=v;}return out;
}
function norm(x,w,b) {
  let mean=0,v=0;for(const z of x)mean+=z;mean/=x.length;
  for(const z of x)v+=(z-mean)**2;v=1/Math.sqrt(v/x.length+1e-5);
  return Float64Array.from(x,(z,i)=>(z-mean)*v*w[i]+b[i]);
}
function erf(x) {
  const s=x<0?-1:1;x=Math.abs(x);const t=1/(1+.3275911*x);
  return s*(1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t*Math.exp(-x*x));
}
export function softmax(logits, excludePad=false) {
  const max=Math.max(...logits.slice(0,excludePad?13:14));const p=Float64Array.from(logits,(v,i)=>excludePad&&i===13?0:Math.exp(v-max));
  const sum=p.reduce((a,b)=>a+b,0);return p.map(x=>x/sum);
}
export function k3(referenceLogP, policyLogP) {const d=referenceLogP-policyLogP;return Math.expm1(d)-d;}
export class TinyGPT {
  constructor(spec,buffer) {
    if(buffer.byteLength!==102912*4 || spec.parameters!==102912)throw Error('Incompatible TinyGPT checkpoint');
    this.w={};for(const x of spec.weights)this.w[x.name]=new Float32Array(buffer,x.offset*4,x.length);
    this.reset();
  }
  reset(){this.position=0;this.cache=[{k:[],v:[]},{k:[],v:[]}];}
  token(id) {
    if(this.position>=16||id<0||id>13)throw Error('Invalid TinyGPT context');
    const w=this.w,t=this.position++;
    let x=Float64Array.from({length:64},(_,i)=>w['tok.weight'][id*64+i]+w['pos.weight'][t*64+i]);
    for(let b=0;b<2;b++) {
      const p=`blocks.${b}.`, h=norm(x,w[p+'ln1.weight'],w[p+'ln1.bias']);
      const qkv=linear(h,w[p+'attn.in_proj_weight'],w[p+'attn.in_proj_bias'],192);
      const q=qkv.slice(0,64), cache=this.cache[b];cache.k.push(qkv.slice(64,128));cache.v.push(qkv.slice(128));
      const attended=new Float64Array(64);
      for(let head=0;head<4;head++) {
        const scores=cache.k.map(k=>{let z=0;for(let i=0;i<16;i++)z+=q[head*16+i]*k[head*16+i];return z/4;});
        const max=Math.max(...scores),e=scores.map(s=>Math.exp(s-max)),sum=e.reduce((a,b)=>a+b,0);
        for(let j=0;j<cache.v.length;j++)for(let i=0;i<16;i++)attended[head*16+i]+=e[j]/sum*cache.v[j][head*16+i];
      }
      const a=linear(attended,w[p+'attn.out_proj.weight'],w[p+'attn.out_proj.bias'],64);x=x.map((v,i)=>v+a[i]);
      const z=linear(norm(x,w[p+'ln2.weight'],w[p+'ln2.bias']),w[p+'mlp.0.weight'],w[p+'mlp.0.bias'],256);
      const gelu=z.map(v=>.5*v*(1+erf(v/Math.SQRT2)));
      const m=linear(gelu,w[p+'mlp.2.weight'],w[p+'mlp.2.bias'],64);x=x.map((v,i)=>v+m[i]);
    }
    return linear(norm(x,w['ln.weight'],w['ln.bias']),w['head.weight'],null,14);
  }
  logits(prefix){this.reset();let out;for(const id of encode(prefix))out=this.token(id);return out;}
  generate(prompt,random=Math.random,onToken=()=>{}) {
    let logits=this.logits(prompt),completion='';const trace=[];
    for(let t=0;t<10;t++) {
      const p=softmax(logits,true);let r=random(),id=12;
      for(let i=0;i<13;i++){r-=p[i];if(r<0){id=i;break;}}
      completion+=VOCAB[id];trace.push({id,probability:p[id]});onToken(VOCAB[id],t);
      if(id===12)break;
      if(t<9)logits=this.token(id);
    }
    return {completion,trace};
  }
}
