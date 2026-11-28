// Presentation clock only: elapsed time never enters the numerical model.
export class Playback {
 constructor({advance,frame,changed,stage,mode}){Object.assign(this,{advance,frame,changed,stage,mode});this.speed=1;this.playing=false;this.animating=false;this.progress=1;this.handle=0;this.last=0;}
 duration(){return [900,2200,1700,2500,2400,2400,1300][this.stage()];}
 cancel(){cancelAnimationFrame(this.handle);this.handle=0;this.last=0;}
 pause(){this.cancel();this.playing=false;this.animating=false;this.changed();}
 show(animate=false){this.cancel();this.progress=animate?0:1;this.frame(this.progress);this.animating=animate;if(animate)this.schedule();this.changed();}
 step(){this.pause();this.advance();this.show(true);}
 play(){if(this.playing){this.pause();return;}if(this.progress===1)this.advance();this.playing=true;this.animating=true;if(this.progress===1)this.progress=0;this.last=0;this.changed();this.schedule();}
 schedule(){this.handle=requestAnimationFrame(t=>this.tick(t));}
 tick(t){if(!this.animating)return;if(this.last)this.progress=Math.min(1,this.progress+(t-this.last)*this.speed/this.duration());this.last=t;this.frame(this.progress);
  if(this.progress>=1){if(!this.playing||(this.mode()==='round'&&this.stage()===6)){this.pause();return;}this.progress=0;this.last=0;this.advance();this.frame(0);this.changed();}
  this.schedule();
 }
}
