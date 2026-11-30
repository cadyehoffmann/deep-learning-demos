// Presentation-only clock checks. No experimental measurements are interpolated here.
import assert from 'node:assert/strict';
import {RecordedGraphClock} from '../reasoning/recorded-labs-core.js';
globalThis.requestAnimationFrame=()=>1;globalThis.cancelAnimationFrame=()=>{};globalThis.matchMedia=()=>({matches:false});
const drawn=[];let finished=0;const clock=new RecordedGraphClock(x=>drawn.push(x),()=>finished++);
clock.to(200,{duration:50000});clock.tick(100);
for(let n=1;n<=20;n++){clock.tick(100+250*n);assert.ok(Math.abs(clock.value-n)<1e-10);}
clock.pause();const frozen={value:clock.value,elapsed:clock.elapsed};clock.tick(10000);assert.equal(clock.value,frozen.value);
clock.resume();clock.tick(20000);assert.equal(clock.value,frozen.value);clock.tick(20250);assert.ok(Math.abs(clock.value-frozen.value-1)<1e-10);
clock.tick(20250+clock.remaining);assert.equal(clock.value,200);assert.equal(clock.running,false);assert.equal(finished,1);
clock.jump(25);assert.equal(clock.value,25);assert.equal(clock.target,25);assert.equal(clock.running,false);assert.equal(drawn.at(-1),25);
clock.to(200,{duration:43750,paused:true});assert.equal(clock.value,25);assert.equal(clock.running,false);assert.equal(clock.pending,true);
console.log('PASS constant velocity across checkpoints, pause/resume without restart, final completion, and precise manual jumps');
