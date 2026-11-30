// Run with node tests/playback-hold-checks.mjs. No model or recorded data is involved.
import assert from 'node:assert/strict';
import {Playback} from '../playback.js';
globalThis.requestAnimationFrame=()=>1;globalThis.cancelAnimationFrame=()=>{};
let stage=5,advances=0;
const clock=new Playback({advance:()=>{stage++;advances++;},frame:()=>{},changed:()=>{},stage:()=>stage,mode:()=>'round',endHolds:{5:2500},durations:[1,1,1,1,1,1000,1000]});
clock.playing=true;clock.animating=true;clock.progress=.99;clock.last=100;clock.tick(110);
assert.equal(clock.holding,true);clock.tick(2000);assert.equal(clock.holdElapsed,1890);
clock.pause();clock.play();clock.tick(10000);assert.equal(stage,5);assert.equal(clock.holdElapsed,1890);
clock.tick(10609);assert.equal(stage,5);clock.tick(10610);assert.equal(stage,6);assert.equal(advances,1);
clock.tick(14110);clock.tick(15110);assert.equal(clock.playing,false);assert.equal(advances,1);
stage=5;clock.show(false);clock.progress=.99;clock.animating=true;clock.last=100;clock.tick(110);
assert.equal(stage,5);assert.equal(clock.playing,false);assert.equal(clock.animating,false);
console.log('PASS exact automatic inspection delay, pause/resume, one return, and indefinite manual inspection');
