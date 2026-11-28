import {INITIAL,DEFAULTS,softmax,sample,verify,CANDIDATES,statistics,update,metrics} from './model.js';
const copy=x=>JSON.parse(JSON.stringify(x));
export const STAGES=['Question & policy','Generate group','Verify rewards','Group statistics','Relative advantages','Policy update','Feed next round'];
export class Training {
  constructor(seed=42){this.reset(seed);}
  reset(seed=this.seed){this.seed=seed>>>0;this.rng=this.seed;this.logits=[...INITIAL];this.reference=Object.freeze([...INITIAL]);this.config={...DEFAULTS};this.rounds=[];this.history=[];this.cursor={round:0,stage:0};this.createRound();}
  createRound(){this.rounds.push({number:this.rounds.length+1,params:{...this.config},before:[...this.logits],beforeMetrics:metrics(this.logits,this.reference),reached:0,committed:false,outcomes:[],rewards:[],overrides:[]});}
  get current(){return this.rounds[this.cursor.round];}
  configure(patch){this.config={...this.config,...patch};const last=this.rounds.at(-1);if(last.reached===0)last.params={...this.config};}
  next(){
    if(this.cursor.stage===6){this.cursor={round:this.cursor.round+1,stage:0};if(this.cursor.round===this.rounds.length)this.createRound();return;}
    const r=this.current,stage=++this.cursor.stage;
    if(stage<=r.reached)return; // Replay is read-only.
    r.reached=stage;
    if(stage===1){const s=sample(softmax(r.before),r.params.group,this.rng,r.params.example);this.rng=s.state;r.outcomes=s.outcomes;r.rewards=s.outcomes.map(j=>verify(CANDIDATES[j].text));r.overrides=r.outcomes.map(()=>false);}
    if(stage>=3)r.stats=statistics(r.rewards);
    if(stage===5&&!r.committed){
      Object.assign(r,update(r.before,this.reference,r.outcomes,r.rewards,r.params.rate,r.params.beta));
      r.committed=true;this.logits=[...r.after];this.history.push(copy(r));
    }
  }
  previous(){if(this.cursor.stage>0)this.cursor.stage--;else if(this.cursor.round>0)this.cursor={round:this.cursor.round-1,stage:6};}
  inspect(index){if(!this.rounds[index]?.committed)return;this.cursor={round:index,stage:5};}
  live(){this.cursor={round:this.rounds.length-1,stage:this.rounds.at(-1).reached};}
  get editable(){return this.cursor.round===this.rounds.length-1&&!this.current.committed&&this.cursor.stage>=2&&this.cursor.stage<=4;}
  editReward(index,value){if(!this.editable||!Number.isFinite(value)||value<0||value>1)return false;const r=this.current;r.rewards[index]=value;r.overrides[index]=true;r.stats=statistics(r.rewards);return true;}
  fastForward(count){this.live();const goal=this.history.length+count;while(this.history.length<goal)this.next();this.live();}
  snapshot(){return copy({logits:this.logits,reference:this.reference,rng:this.rng,history:this.history,config:this.config});}
}
