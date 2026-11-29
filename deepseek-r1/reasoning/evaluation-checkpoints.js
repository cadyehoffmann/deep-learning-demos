// All tabs share a presentation preference and the same immutable recorded trajectories.
const PRESETS=[5,10,25,50],listeners=new Set();let interval=10,loading,records,control;
export function prepareCheckpoints(){
 return loading??=fetch(new URL('./assets/all-checkpoints.json',import.meta.url)).then(r=>{if(!r.ok)throw Error('Recorded experiment checkpoints unavailable');return r.json();}).then(data=>{
  for(const run of Object.values(data.runs))if(run.frames.length!==41||run.frames.some((f,i)=>f.step!==i*5))throw Error('Incomplete five-update evaluation records');
  records=data;return records;
 });
}
export function allFrames(id){if(!records?.runs[id])throw Error('Recorded configuration unavailable: '+id);return records.runs[id].frames;}
export function recordedFrames(id,value=interval){return allFrames(id).filter(f=>f.step===0||f.step===200||f.step%value===0);}
export function evaluationInterval(){return interval;}
export function setEvaluationInterval(value){
 if(!PRESETS.includes(value))throw Error('Unsupported evaluation interval');if(value===interval)return;
 const previous=interval;interval=value;for(const listener of listeners)listener(value,previous);
}
export function onEvaluationInterval(listener){listeners.add(listener);return()=>listeners.delete(listener);}
// Hold the base equally long, then reach update 200 and finish its reveal in about 50 s.
export function initialPlaybackHold(){return 1800;}
export function playbackCadence(){return (50000-initialPlaybackHold())/(200/interval-1+.72);}
export function revealDuration(mode){return mode==='play'?playbackCadence()*.72:Math.min(1800,playbackCadence()*.72);}
export function createIntervalControl(prefix){
 if(control)return control;
 const element=document.createElement('div');element.id=prefix+'-evaluation-interval';element.className='evaluation-interval';element.setAttribute('role','group');element.setAttribute('aria-label','Evaluation interval');
 const label=document.createElement('span');label.textContent='Evaluation interval';element.append(label);
 for(const value of PRESETS){const button=document.createElement('button');button.type='button';button.dataset.evaluationInterval=value;button.textContent=value+' updates';button.onclick=()=>{if(!button.disabled)setEvaluationInterval(value);};element.append(button);}
 control=element;updateIntervalControl(element);return element;
}
export function updateIntervalControl(element,disabled=false){for(const button of element.querySelectorAll('button')){button.disabled=disabled;button.setAttribute('aria-pressed',String(Number(button.dataset.evaluationInterval)===interval));}}

export function mountIntervalControl(after,prefix){const element=createIntervalControl(prefix);element.id=prefix+'-evaluation-interval';after.after(element);return element;}
