import {TinyGPT,randomGenerator,verdict} from './tinygpt.js';
const models=new Map();let architecture;
async function load(file) {
  if(models.has(file))return models.get(file);
  architecture??=await fetch(new URL('./assets/architecture.json',import.meta.url)).then(check).then(r=>r.json());
  const buffer=await fetch(new URL('./assets/'+file,import.meta.url)).then(check).then(r=>r.arrayBuffer());
  const model=new TinyGPT(architecture,buffer);models.set(file,model);
  if(models.size>3){const key=[...models.keys()].find(k=>k!=='base.bin'&&k!==file);if(key)models.delete(key);}
  return model;
}
function check(r){if(!r.ok)throw Error('Checkpoint could not be loaded ('+r.status+').');return r;}
self.onmessage=async ({data})=>{
  const {id,type,prompt,file,seed}=data;
  try {
    const t=performance.now(),model=await load(file);
    if(type==='logits'){self.postMessage({id,logits:Array.from(model.logits(prompt))});return;}
    const result=model.generate(prompt,randomGenerator(seed));
    self.postMessage({id,...result,verdict:verdict(prompt,result.completion),milliseconds:performance.now()-t,file,prompt});
  }catch(error){self.postMessage({id,error:error.message});}
};
