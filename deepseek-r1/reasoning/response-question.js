import {inlineMath} from '../math.js';
import {verdict} from './tinygpt.js';
// One question header for curated and recorded-training cards in all four tabs.
export function renderQuestion(element,prompt){
 const heading=document.createElement('h3');heading.className='r-question-heading';
 const answer=document.createElement('span');answer.className='r-correct-answer';answer.textContent='Correct answer: '+verdict(prompt,'').answer;
 element.replaceChildren(heading,answer);inlineMath(heading,prompt.slice(0,-1)+'=?',prompt.slice(0,-1).split('+').join(' + ')+' = ?');
}
