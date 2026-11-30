// Presentation clock only: elapsed time never enters the numerical model.
export class Playback {
 constructor({advance,frame,changed,stage,mode,lastStage=6,holdStages=[],endHolds={},durations=[900,2200,1700,2500,2400,2400,1300]}){Object.assign(this,{advance,frame,changed,stage,mode,lastStage,holdStages,endHolds,durations});this.holding=false;this.holdElapsed=0;this.speed=1;this.playing=false;this.animating=false;this.progress=1;this.handle=0;this.last=0;}
 duration(){return this.durationOverride??this.durations[this.stage()];}
 cancel(){cancelAnimationFrame(this.handle);this.handle=0;this.last=0;}
 pause(){this.cancel();this.playing=false;this.animating=false;this.changed();}
 show(animate=false,{duration=null}={}){this.cancel();this.durationOverride=duration;this.holding=false;this.holdElapsed=0;this.progress=animate?0:1;this.frame(this.progress);this.animating=animate;if(animate)this.schedule();this.changed();}
 resume(){this.cancel();this.animating=true;this.last=0;this.changed();this.schedule();}
 step(){this.pause();this.advance();this.show(true);}
 play(){if(this.playing){this.pause();return;}this.cancel();const continueHold=this.holding;if(this.progress===1&&!continueHold)this.advance();this.playing=true;this.animating=true;if(this.progress===1&&!continueHold)this.progress=0;this.last=0;this.changed();this.schedule();}
 schedule(){this.handle=requestAnimationFrame(t=>this.tick(t));}
 tick(t){if(!this.animating)return;const elapsed=this.last?(t-this.last)*this.speed:0,wasComplete=this.progress>=1;if(!wasComplete)this.progress=Math.min(1,this.progress+elapsed/this.duration());this.last=t;this.frame(this.progress);
  if(this.progress>=1){
   if(!this.playing||this.holdStages.includes(this.stage())||(this.mode()==='round'&&this.stage()===this.lastStage)){this.pause();return;}
   const hold=this.endHolds[this.stage()]||0;
   if(hold){this.holding=true;if(wasComplete)this.holdElapsed+=elapsed;if(this.holdElapsed<hold){this.schedule();return;}}
   this.holding=false;this.holdElapsed=0;this.progress=0;this.last=0;this.advance();this.frame(0);this.changed();
  }
  this.schedule();
 }
}
