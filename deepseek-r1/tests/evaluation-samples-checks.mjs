import assert from 'node:assert/strict';
import fs from 'node:fs';
import {EvaluationSamples} from '../reasoning/evaluation-samples.js';
const rows=JSON.parse(fs.readFileSync(new URL('../reasoning/assets/loose-200.eval.json',import.meta.url))).rows;
let draws=[],calls=0;
Object.defineProperty(globalThis,'crypto',{configurable:true,value:{getRandomValues:a=>{calls++;assert.ok(draws.length,'Unexpected random draw');a[0]=draws.shift();return a;}}});
const samples=new EvaluationSamples();draws=[972];assert.equal(samples.select('loose-200',rows),972);const count=calls;assert.equal(samples.select('loose-200',rows),972);assert.equal(calls,count);
draws=[0];assert.equal(samples.select('loose-200',rows,{falsePositives:true}),31);assert.equal(rows[31][3],1);assert.equal(rows[31][2],0);assert.equal(samples.select('loose-200',rows),972);
samples.reset();draws=[4294967295,5];assert.equal(samples.select('loose-200',rows),5);assert.equal(draws.length,0,'Modulo-biased tail must be rejected');
for(let i=0;i<rows.length;i++){samples.reset();draws=[i];assert.equal(samples.select('loose-200',rows),i);}
const pool=rows.flatMap((r,i)=>r[3]&&!r[2]?[i]:[]);assert.equal(pool.length,122);for(let i=0;i<pool.length;i++){samples.reset();draws=[i];assert.equal(samples.select('loose-200',rows,{falsePositives:true}),pool[i]);}
const noFP=rows.filter(r=>r[2]===r[3]).slice(0,5);assert.ok(noFP.length);draws=[];assert.equal(samples.select('no-false-positives',noFP,{falsePositives:true}),null);assert.equal(draws.length,0);
console.log('PASS stable session choices, fresh resets, independent filter caches, all 1000 unfiltered rows reachable, unbiased rejection sampling, genuine false positives, and empty pools');
