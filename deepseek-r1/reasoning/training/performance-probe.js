/* Optional TensorFlow.js feasibility probe, not imported by the demonstration.
   Load tf.js 4.22.0 separately, then call probeTraining(spec, buffer, fixture).
   Measures the real TinyGPT forward/backward graph on one recorded on-policy group. */
export async function probeTraining(spec,buffer,fixture,backend='webgl') {
  await tf.setBackend(backend);await tf.ready();
  const w={},vars=[];
  for(const x of spec.weights){const t=tf.tensor(new Float32Array(buffer,x.offset*4,x.length),x.shape);w[x.name]=tf.variable(t);vars.push(w[x.name]);t.dispose();}
  const project=(x,weight)=>tf.matMul(x.reshape([-1,x.shape.at(-1)]),weight,false,true).reshape([...x.shape.slice(0,-1),weight.shape[0]]);
  const dense=(x,key)=>project(x,w[key+'.weight']).add(w[key+'.bias']);
  const norm=(x,key)=>{const {mean,variance}=tf.moments(x,-1,true);return x.sub(mean).mul(variance.add(1e-5).rsqrt()).mul(w[key+'.weight']).add(w[key+'.bias']);};
  function forward(ids){
    const [B,T]=ids.shape;
    let x=tf.gather(w['tok.weight'],ids).add(tf.gather(w['pos.weight'],tf.range(0,T,1,'int32')));
    const causal=tf.tensor2d(Array.from({length:T*T},(_,i)=>i%T>Math.floor(i/T)?-1e9:0),[T,T]);
    for(let b=0;b<2;b++){
      const p=`blocks.${b}.`,h=norm(x,p+'ln1');
      const qkv=project(h,w[p+'attn.in_proj_weight']).add(w[p+'attn.in_proj_bias']);
      const [q,k,v]=tf.split(qkv,3,-1).map(a=>a.reshape([B,T,4,16]).transpose([0,2,1,3]));
      const attention=tf.softmax(tf.matMul(q,k,false,true).div(4).add(causal));
      const a=tf.matMul(attention,v).transpose([0,2,1,3]).reshape([B,T,64]);x=x.add(dense(a,p+'attn.out_proj'));
      const z=dense(norm(x,p+'ln2'),p+'mlp.0'),gelu=z.mul(.5).mul(tf.erf(z.div(Math.SQRT2)).add(1));
      x=x.add(dense(gelu,p+'mlp.2'));
    }
    return project(norm(x,'ln'),w['head.weight']);
  }
  const ids=tf.tensor2d(fixture.ids,[256,16],'int32'),advantages=tf.tensor1d(fixture.advantages);
  const mask=tf.tensor2d(fixture.mask,[256,10]);
  const input=ids.slice([0,0],[256,15]),targets=ids.slice([0,6],[256,10]);
  const objective=()=>tf.tidy(()=>{const logp=tf.logSoftmax(forward(input).slice([0,5,0],[256,10,14]),-1);const selected=logp.mul(tf.oneHot(targets,14)).sum(-1);return selected.mul(mask).sum(1).div(mask.sum(1)).mul(advantages).neg().mean();});
  const parity=tf.tidy(()=>forward(ids.slice([0,0],[1,6])).slice([0,5,0],[1,1,14]).reshape([14]));
  const parityValues=await parity.data();parity.dispose();
  const maxLogitError=Math.max(...parityValues.map((x,i)=>Math.abs(x-fixture.expectedLogits[i])));
  if(maxLogitError>.001)throw Error('TensorFlow.js parity failed: '+maxLogitError);
  const before=tf.memory().numTensors,t=performance.now();
  // Ten real autoregressive-batch forward lengths (not a loop over one cached prediction).
  for(let length=6;length<16;length++){const out=tf.tidy(()=>forward(ids.slice([0,0],[256,length])).slice([0,length-1,0],[256,1,14]));await out.data();out.dispose();}
  const samplingForwardMs=performance.now()-t;
  const optimizer=tf.train.adam(.0003),start=performance.now();
  // One genuine policy-gradient derivative and optimizer update; no KL (experiment A).
  const loss=optimizer.minimize(objective,true,vars);const lossValue=(await loss.data())[0];loss.dispose();
  const gradientUpdateMs=performance.now()-start;
  const warmStart=performance.now();
  for(let length=6;length<16;length++){const out=tf.tidy(()=>forward(ids.slice([0,0],[256,length])).slice([0,length-1,0],[256,1,14]));await out.data();out.dispose();}
  const warmForwardMs=performance.now()-warmStart,warmGradientStart=performance.now();
  const warmLoss=optimizer.minimize(objective,true,vars);await warmLoss.data();warmLoss.dispose();
  const warmGradientMs=performance.now()-warmGradientStart;
  const result={backend:tf.getBackend(),maxLogitError,samplingForwardMs,gradientUpdateMs,warmForwardMs,warmGradientMs,loss:lossValue,expectedLoss:fixture.expectedLoss,tensorsBefore:before,tensorsAfter:tf.memory().numTensors};
  tf.disposeVariables();ids.dispose();advantages.dispose();mask.dispose();input.dispose();targets.dispose();optimizer.dispose();return result;
}
