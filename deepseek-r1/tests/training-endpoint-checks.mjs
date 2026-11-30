import assert from 'node:assert/strict';
import {selectTrainingEndpoints} from '../reasoning/recorded-labs-core.js';
const button=()=>({setAttribute(name,value){this[name]=value;}}),before=button(),after=button();
function check(step,position,playing,started,expected){selectTrainingEndpoints(before,after,step,position,playing,200,started);assert.deepEqual([before['aria-pressed']==='true',after['aria-pressed']==='true'],expected);}
check(0,0,false,false,[true,false]);
check(200,137,false,false,[true,false]); // Initial/reset display overrides residual visual cursor.
check(0,0,true,false,[false,false]);
check(0,3,false,true,[false,false]); // Paused between baseline and first evaluation.
check(50,57,false,true,[false,false]);
check(50,57,true,true,[false,false]);
check(0,0,false,true,[true,false]);
check(200,200,false,true,[false,true]);
check(200,200,true,true,[false,false]);
console.log('PASS initial/reset checkpoint, stale cursor guard, automatic playback, intermediate pause, and manual endpoint selection');
