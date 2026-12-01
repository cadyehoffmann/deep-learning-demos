import {statistics} from './model.js';
import {typeset,mathify,mathText} from './math.js';
const NS='http://www.w3.org/2000/svg',fmt=x=>Number(x).toFixed(3),signed=x=>(x>=0?'+':'−')+Math.abs(x).toFixed(3);
const phase=(p,a,b)=>{const t=Math.max(0,Math.min(1,(p-a)/(b-a)));return t*t*(3-2*t);};
const color=a=>a>1e-12?'var(--green)':a< -1e-12?'var(--red)':'var(--muted)';
function el(tag,attrs={},text){const e=document.createElementNS(NS,tag);for(const [k,v]of Object.entries(attrs)){e.setAttribute(k,v);if(k==='fill')e.style.fill=v;}if(text!==undefined)e.textContent=text;return e;}
function plot(svg,width,height,label){svg.replaceChildren();svg.setAttribute('viewBox',`0 0 ${width} ${height}`);svg.setAttribute('height',height);svg.setAttribute('aria-label',label);}
// Clip only actual text collisions, in SVG coordinates, without restarting dash phase.
function meanMarker(svg){
 const x=Number(svg.dataset.meanX),start=26,end=Number(svg.dataset.meanEnd),padding=2;
 if(!Number.isFinite(x)||!Number.isFinite(end))return;
 const gaps=[...svg.querySelectorAll('text')].map(t=>t.getBBox()).filter(b=>b.width>0&&x>=b.x-1&&x<=b.x+b.width+1&&b.y-padding<end&&b.y+b.height+padding>start).map(b=>[Math.max(start,b.y-padding),Math.min(end,b.y+b.height+padding)]).sort((a,b)=>a[0]-b[0]);
 const merged=[];for(const gap of gaps){const last=merged.at(-1);if(last&&gap[0]<=last[1])last[1]=Math.max(last[1],gap[1]);else merged.push([...gap]);}
 const key=JSON.stringify([x,end,merged]);if(svg.dataset.meanLayout===key)return;svg.dataset.meanLayout=key;
 svg.querySelectorAll('.mean-marker').forEach(e=>e.remove());let from=start;const segments=[];for(const [a,b]of merged){if(a>from)segments.push([from,a]);from=Math.max(from,b);}if(from<end)segments.push([from,end]);
 const fragment=document.createDocumentFragment();for(const [y1,y2]of segments)fragment.append(el('line',{x1:x,x2:x,y1,y2,class:'mean-marker','stroke-dasharray':'5 4','stroke-dashoffset':(y1-start)%9}));svg.prepend(fragment);
}
function distribution(svg,rewards,stats){
 const zeros=rewards.filter(r=>r===0).length,ones=rewards.length-zeros,stack=Math.max(zeros,ones),gap=stack>16?6:9,base=35+Math.max(1,stack)*gap,width=Math.max(240,svg.clientWidth||460),left=28,right=width-28,x=r=>left+(right-left)*r,arrowY=base+43;
 plot(svg,width,base+125,'Actual reward distribution, one dot per response');
 svg.dataset.meanX=x(stats.mean);svg.dataset.meanEnd=arrowY;delete svg.dataset.meanLayout;
 svg.append(el('text',{x:Math.max(70,Math.min(width-65,x(stats.mean))),y:17,'text-anchor':'middle',class:'mean-label'},'Mean '+fmt(stats.mean)));
 const counts=[0,0];rewards.forEach((reward,i)=>{const dot=el('circle',{cx:x(reward),cy:base-9-counts[reward]++*gap,r:stack>16?2.6:3.6,fill:reward?'var(--green)':'var(--red)','data-sample':i+1,'data-reward':reward,tabindex:0});dot.append(el('title',{},`Response ${i+1}: reward ${reward}`));svg.append(dot);});
 svg.append(el('line',{x1:left,x2:right,y1:base,y2:base,class:'plot-axis'}));
 for(const r of [0,.25,.5,.75,1])svg.append(el('line',{x1:x(r),x2:x(r),y1:base,y2:base+5,class:'plot-axis'}),el('text',{x:x(r),y:base+23,'text-anchor':'middle'},String(r)));
 function arrow(to,y,positive){const from=x(stats.mean),end=x(to),c=positive?'var(--green)':'var(--red)',direction=end>=from?1:-1;svg.append(el('line',{x1:from,x2:end,y1:y,y2:y,stroke:c,'stroke-width':2,class:'deviation-arrow','data-distance':Math.abs(to-stats.mean)}));if(Math.abs(end-from)>3){const head=Math.min(6,Math.abs(end-from)*.6),wing=Math.min(4,head*.75);svg.append(el('path',{d:`M${end-direction*head} ${y-wing}L${end} ${y}L${end-direction*head} ${y+wing}`,fill:'none',stroke:c,'stroke-width':2}));}}
 const below=zeros?el('text',{x:left,y:base+65,fill:'var(--red)',class:'deviation-label'},'Below mean: '+fmt(stats.mean)):null,above=ones?el('text',{x:right,y:base+65,'text-anchor':'end',fill:'var(--green)',class:'deviation-label'},'Above mean: '+fmt(1-stats.mean)):null;
 // Identical rewards have zero deviation: retain the value without a false arrow.
 if(stats.std>=1e-12){if(zeros)arrow(0,arrowY,false);if(ones)arrow(1,arrowY,true);}
 if(below)svg.append(below);if(above)svg.append(above);
 // Anchor labels beneath their own side, staggering only when measured text collides.
 if(below&&above&&left+below.getComputedTextLength()+12>right-above.getComputedTextLength())above.setAttribute('y',base+94);
 meanMarker(svg);
}
function learningSignal(svg,stats){
 const max=Math.max(1,...stats.advantages.map(Math.abs)),width=Math.max(260,svg.clientWidth||460),oldLeft=width<380?40:108,oldRight=width-80;
 let height=84+stats.advantages.length*25;
 plot(svg,width,height,'Relative advantage of every sampled response');svg.dataset.axisMin=-max;svg.dataset.axisMax=max;
 const labels=stats.advantages.map((_,i)=>el('text',{x:5,y:0,class:'advantage-response-label'},(width<380?'#':'Response ')+(i+1)));svg.append(...labels);
 const canvas=document.createElement('canvas').getContext('2d');canvas.font=getComputedStyle(labels[0]).font;
 const labelRight=5+Math.max(...labels.map(label=>label.getComputedTextLength()||canvas.measureText(label.textContent).width));
 const inset=Math.max(18,labelRight+18-oldLeft),left=oldLeft+inset,right=oldRight-inset,zero=(left+right)/2,unit=(right-left)/2/max;
 svg.dataset.plotLeft=left;svg.dataset.plotRight=right;svg.dataset.zero=zero;
 const discourage=el('text',{x:(left+zero)/2,y:18,'text-anchor':'middle',fill:'var(--red)'},'Discourage ←'),encourage=el('text',{x:(zero+right)/2,y:18,'text-anchor':'middle',fill:'var(--green)'},'Encourage →');svg.append(discourage,encourage);
 // Keep the original typography readable when the two centered headings need two rows.
 const extra=(discourage.getComputedTextLength()+encourage.getComputedTextLength())/2+8>(right-left)/2?18:0;
 if(extra){encourage.setAttribute('y',42);height+=extra;svg.setAttribute('viewBox',`0 0 ${width} ${height}`);svg.setAttribute('height',height);}
 svg.append(el('line',{x1:zero,x2:zero,y1:57+extra,y2:height-12,class:'mean-marker','stroke-dasharray':'4 4'}),el('text',{x:zero,y:48+extra,'text-anchor':'middle',class:'advantage-axis-label'},'0'));
 stats.advantages.forEach((a,i)=>{const y=74+extra+i*25,rect=el('rect',{x:a<0?zero+a*unit:zero,y:y-9,width:Math.abs(a)*unit,height:16,rx:3,fill:color(a),'data-zero':zero,'data-sample':i+1,'data-advantage':a});rect.append(el('title',{},`Response ${i+1}: advantage ${signed(a)}`));labels[i].setAttribute('y',y+4);svg.append(rect,el('text',{x:width-4,y:y+4,'text-anchor':'end',fill:color(a)},signed(a)));});
}

export function createGroupComparison({onGeometry,onExplore,onLayoutChange=()=>{},interpret}){
 const node=document.getElementById('comparison-node'),$=id=>node.querySelector('#'+id);let key,round,currentStats,observedWidth,explored=false,explorerInitialized=false;
 $('equation').innerHTML=`<div class="comparison-pair comparison-upper"><div id="statistics-equation" class="statistics-equation"><section id="mean-calculation"><h4>Mean reward</h4><p>The mean is the average reward across all sampled responses. It establishes a baseline against which each response is compared.</p><div class="calculation-equations"><div id="mean-general" class="comparison-math"></div><div id="mean-worked" class="comparison-math worked-math"></div></div></section><section id="spread-calculation"><h4>Standard deviation</h4><p>The standard deviation measures how spread out the rewards are around the group mean.</p><div class="calculation-equations"><div id="spread-general" class="comparison-math"></div><div id="spread-worked" class="comparison-math worked-math"></div></div></section><p id="group-deviations"></p></div><figure id="reward-distribution" class="comparison-visual"><h4>Visualizing the reward distribution</h4><svg role="img"></svg><figcaption>Distances from the mean are the deviations used to calculate the standard deviation.</figcaption></figure></div><div class="comparison-pair comparison-lower"><div id="advantage-equation" class="advantage-equation"><h4>Group-relative advantages</h4><p>The advantage tells us how much better or worse an individual response performed relative to its group, measured in standard deviations.</p><div id="advantage-general" class="comparison-math"></div><p class="zero-variance-rule"></p><div id="individual-advantages" class="individual-advantages"></div></div><figure id="learning-signal" class="comparison-visual"><h4>Visualizing the learning signal</h4><svg role="img"></svg><figcaption>The sign gives the direction; the magnitude gives the relative strength of the policy-gradient signal.</figcaption></figure></div>`;
 // Existing summary nodes become the full-width footer, below both comparison rows.
 node.querySelector(':scope>#group-statistics')?.remove();
 const footer=document.createElement('div');footer.className='comparison-footer';footer.append(document.getElementById('group-insight'));footer.insertAdjacentHTML('beforeend','<p class="policy-transition">Next, we use these advantages to update the policy.</p><button id="explore-composition" type="button" aria-expanded="false" aria-controls="composition-explorer">Explore group composition</button><div id="composition-explorer" hidden><h4>Explore group composition</h4><p>Change the group size and number of correct responses to see how group composition affects the advantages. This exploration does not affect the actual training process.</p><div class="composition-controls"><label>Group size <output id="hypothetical-size-value"></output><input id="hypothetical-size" type="range" min="2" max="32"></label><label>Correct responses <output id="hypothetical-correct-value"></output><input id="hypothetical-correct" type="range" min="0"></label></div><div class="composition-results"><svg id="hypothetical-distribution" role="img"></svg><div><div id="hypothetical-statistics"></div><p id="hypothetical-correct-advantage"></p><p id="hypothetical-incorrect-advantage"></p><div id="hypothetical-interpretation"></div></div></div></div>');node.append(footer);
 function math(id,latex){const e=$(id);if(e.dataset.latex===latex)return;e.dataset.latex=latex;e.dataset.ready='false';typeset(e,latex).then(()=>{e.dataset.ready='true';onGeometry();});}
 math('mean-general',String.raw`\(\mu_r=\frac1G\sum_{i=1}^{G}r_i\)`);
 math('spread-general',String.raw`\(\sigma_r=\sqrt{\frac1G\sum_{i=1}^{G}(r_i-\mu_r)^2}\)`);
 math('advantage-general',String.raw`\(A_i=\frac{r_i-\mu_r}{\sigma_r}\)`);
 const rule=node.querySelector('.zero-variance-rule');rule.textContent='Numerically zero spread gives no relative signal.';typeset(rule,String.raw`If \(\sigma_r<10^{-12}\), use \(A_i=0\). Displayed values are rounded; calculations use full precision.`);
 function prepare(r,stats){
  round=r;currentStats=stats;const signature=JSON.stringify([r.number,r.rewards]);if(key===signature)return;key=signature;explored=false;explorerInitialized=false;$('composition-explorer').hidden=true;const rewards=r.rewards,G=rewards.length;if(!G)return;
  node.dataset.groupSize=G;node.classList.toggle('large-comparison',G>8);const ones=rewards.filter(x=>x===1).length,zeros=G-ones,terms=G<=8?rewards.join('+'):`${zeros}\\cdot0+${ones}\\cdot1`;
  math('mean-worked',`\\(\\mu_r=\\frac{${terms}}{${G}}\\approx${fmt(stats.mean)}\\)`);
  math('spread-worked',`\\(\\sigma_r=\\sqrt{\\frac{${zeros}(0-${fmt(stats.mean)})^2+${ones}(1-${fmt(stats.mean)})^2}{${G}}}\\)\\[\\approx\\sqrt{${(stats.std**2).toFixed(4)}}\\approx${fmt(stats.std)}\\]`);
  $('group-deviations').textContent=stats.std<1e-12?`All ${G} rewards are ${rewards[0]}. Every deviation is zero.`:`Incorrect rewards are ${fmt(stats.mean)} below the mean. Correct rewards are ${fmt(1-stats.mean)} above it.`;
  const items=rewards.map((reward,i)=>{const item=document.createElement('div');item.className='individual-advantage';item.dataset.sampleId=i+1;item.dataset.advantage=stats.advantages[i];item.style.color=color(stats.advantages[i]);const equation=document.createElement('div');equation.className='individual-equation';const a=stats.advantages[i],latex=stats.std<1e-12?`\\(A_{${i+1}}=0\\)`:`\\(A_{${i+1}}=\\frac{${reward}-${fmt(stats.mean)}}{${fmt(stats.std)}}\\approx${signed(a).replace('−','-')}\\)`;equation.dataset.latex=latex;typeset(equation,latex).then(onGeometry);const label=document.createElement('span');label.className='relative-signal-label';label.textContent=a>1e-12?'↑ Encourage':a< -1e-12?'↓ Discourage':'No relative learning signal';item.append(equation,label);return item;});
  const columns=[];
  for(const [sign,title] of [['negative','Negative advantages'],['positive','Positive advantages'],['neutral','Zero advantages']]){
   const members=items.filter(e=>{const a=Number(e.dataset.advantage);return sign==='negative'?a< -1e-12:sign==='positive'?a>1e-12:Math.abs(a)<=1e-12;});if(!members.length)continue;
   const section=document.createElement('section'),heading=document.createElement('h5'),list=document.createElement('div');section.className='advantage-sign-column '+sign;section.dataset.sign=sign;heading.textContent=title;list.className='sign-advantages';list.append(...members);section.append(heading,list);columns.push(section);
  }
  $('individual-advantages').replaceChildren(...columns);
  distribution($('reward-distribution').querySelector('svg'),rewards,stats);learningSignal($('learning-signal').querySelector('svg'),stats);interpret($('group-insight'),r,stats);$('composition-explorer').hidden=true;$('explore-composition').setAttribute('aria-expanded','false');$('explore-composition').textContent='Explore group composition';mathify($('group-insight'));onGeometry();
 }
 function reveal(element,shown,opacity){element.style.opacity=opacity;element.style.visibility=shown?'visible':'hidden';element.inert=!shown;element.setAttribute('aria-hidden',String(!shown));}
 function frame(s,p){
  const active=s>=4,done=s>4,t=done?1:p;if(!active){explored=false;$('composition-explorer').hidden=true;$('explore-composition').setAttribute('aria-expanded','false');$('explore-composition').textContent='Explore group composition';}
  reveal($('mean-calculation'),active,phase(t,.16,.29));reveal($('spread-calculation'),active&&t>=.31,phase(t,.31,.47));reveal($('reward-distribution'),active&&t>=.31,phase(t,.31,.47));
  reveal($('group-deviations'),active&&t>=.31,phase(t,.31,.47));
  reveal(node.querySelector('.comparison-lower'),active&&t>=.48,phase(t,.48,.72));reveal(footer,active&&(t>=.8||explored),explored?1:phase(t,.8,.97));
  if(active)meanMarker($('reward-distribution').querySelector('svg'));
  $('reward-distribution').querySelectorAll('circle').forEach((dot,i)=>dot.style.opacity=phase(t,.32+i/Math.max(1,round?.rewards.length)*.04,.43+i/Math.max(1,round?.rewards.length)*.04));
  $('learning-signal').querySelectorAll('rect').forEach((bar,i)=>{bar.setAttribute('transform',`translate(${bar.dataset.zero} 0) scale(${phase(t,.52+i/Math.max(1,round?.rewards.length)*.06,.7+i/Math.max(1,round?.rewards.length)*.06)} 1) translate(${-Number(bar.dataset.zero)} 0)`);});
 }
 function hypothetical(){const G=Number($('hypothetical-size').value),correct=Math.min(G,Number($('hypothetical-correct').value));$('hypothetical-correct').max=G;$('hypothetical-correct').value=correct;$('hypothetical-size-value').textContent=G;$('hypothetical-correct-value').textContent=correct;const rewards=Array.from({length:G},(_,i)=>i<correct?1:0),stats=statistics(rewards);distribution($('hypothetical-distribution'),rewards,stats);mathText($('hypothetical-statistics'),`μ = ${fmt(stats.mean)} · σ = ${fmt(stats.std)}`);for(const [value,id,label]of [[1,'hypothetical-correct-advantage','correct'],[0,'hypothetical-incorrect-advantage','incorrect']]){const i=rewards.indexOf(value);mathText($(id),i<0?`No ${label} responses in this group.`:`Advantage per ${label} response: ${signed(stats.advantages[i])}`);$(id).style.color=i<0?'var(--muted)':color(stats.advantages[i]);} interpret($('hypothetical-interpretation'),{rewards},stats);}
 $('explore-composition').onclick=()=>{
  const panel=$('composition-explorer'),button=$('explore-composition'),open=panel.hidden;
  onExplore();panel.hidden=!open;button.setAttribute('aria-expanded',String(open));button.textContent=open?'Hide group composition':'Explore group composition';
  if(open&&round){
   explored=true;footer.style.opacity='1';
   if(!explorerInitialized){$('hypothetical-size').value=round.rewards.length;$('hypothetical-correct').max=round.rewards.length;$('hypothetical-correct').value=round.rewards.filter(x=>x===1).length;explorerInitialized=true;}
   hypothetical();
  }
  onGeometry();
  requestAnimationFrame(()=>onLayoutChange(button,open));
 };
 for(const id of ['hypothetical-size','hypothetical-correct'])$(id).oninput=()=>{hypothetical();onGeometry();};
 new ResizeObserver(entries=>{const width=entries[0].contentRect.width;if(width===observedWidth)return;observedWidth=width;if(round?.rewards.length){distribution($('reward-distribution').querySelector('svg'),round.rewards,currentStats);learningSignal($('learning-signal').querySelector('svg'),currentStats);if(!$('composition-explorer').hidden)hypothetical();onGeometry();}}).observe(node);
 return {prepare,frame};
}
