/* UI adapter for the pure numeric RFMath engine. */
(()=>{'use strict';
 const format=v=>v===Infinity?'∞':v===0?'0':Math.abs(v)<0.0001||Math.abs(v)>=1e8?v.toExponential(6):Number(v.toPrecision(8)).toLocaleString('en-US',{maximumFractionDigits:10});
 const cards=[...document.querySelectorAll('.rf-card')];
 for(const card of cards){
  const inputs=[...card.querySelectorAll('input')],outputs=[...card.querySelectorAll('[data-output]')],err=card.querySelector('.rf-error'),status=card.querySelector('.rf-status');
  let result=null;
  function update(){status.textContent='';try{result=RFMath.calculate(card.dataset.calc,inputs.map(i=>i.value.trim()===''?NaN:i.valueAsNumber));outputs.forEach(o=>o.textContent=format(result[o.dataset.output]));err.hidden=true;err.textContent='';}catch(e){result=null;outputs.forEach(o=>o.textContent='—');err.hidden=false;err.textContent=e.message;}}
  inputs.forEach(i=>i.addEventListener('input',update));card.querySelector('.rf-reset').addEventListener('click',()=>{inputs.forEach(i=>i.value=i.dataset.default);update()});
  card.querySelector('.rf-copy').addEventListener('click',async()=>{if(!result){status.textContent='Correct invalid inputs first.';return;}const text=[card.querySelector('h2').textContent,...inputs.map(i=>i.parentElement.textContent.trim()+': '+i.value),...outputs.map(o=>o.parentElement.innerText.replace(/\n/g,' '))].join('\n');try{await navigator.clipboard.writeText(text);status.textContent='Copied.';}catch{status.textContent='Clipboard unavailable. Select and copy the displayed results.';}});update();
 }
 const query=document.querySelector('#rf-search'),group=document.querySelector('#rf-group');
 if(query&&group){const groups=[...document.querySelectorAll('.rf-group')];function filter(){let q=query.value.trim().toLowerCase(),n=0;cards.forEach(c=>{const show=(!group.value||c.dataset.group===group.value)&&c.textContent.toLowerCase().includes(q);c.hidden=!show;if(show)n++;});groups.forEach(g=>g.hidden=!g.querySelector('.rf-card:not([hidden])'));document.querySelector('#rf-count').textContent=n+' / '+cards.length+' calculators';}query.addEventListener('input',filter);group.addEventListener('change',filter);filter();
 document.querySelectorAll('.ham-jump a').forEach(a=>a.addEventListener('click',()=>{query.value='';group.value='';filter()}));}
})();

/* Laboratory presentation: numerical engine and input order stay unchanged. */
(()=>{'use strict';
 const NS='http://www.w3.org/2000/svg';
 const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text)n.textContent=text;return n};
 for(const card of document.querySelectorAll('.rf-card')){
  const fields=card.querySelector('.rf-fields'),results=card.querySelector('.rf-results'),actions=card.querySelector('.rf-actions');
  const bench=el('div','rf-bench'),input=el('div','rf-input-bank'),output=el('div','rf-output-bank');
  fields.before(bench);input.append(el('div','rf-bank-title','Input parameters'),fields,actions);output.append(el('div','rf-bank-title','Calculated results'),results,card.querySelector('.rf-error'));bench.append(input,output);
  card.querySelector('.rf-formula b').textContent='Calculation model';
  const id=card.dataset.calc;
  if(!['cascade','link','coax','quarter','lmatch','pad'].includes(id))continue;
  const figure=el('figure','rf-schematic'),svg=document.createElementNS(NS,'svg');svg.setAttribute('viewBox','0 0 640 174');svg.setAttribute('role','img');svg.setAttribute('aria-label','Idealized '+card.querySelector('h2').textContent+' diagram');figure.append(svg,el('figcaption','','Idealized schematic · not to scale'));bench.before(figure);
  const inputs=[...fields.querySelectorAll('input')];
  const draw=()=>{
   const v=inputs.map(i=>i.valueAsNumber);let r;try{r=RFMath.calculate(id,v)}catch{svg.replaceChildren();return}
   const f=n=>Number(n.toPrecision(4)).toString(),val=(k,u)=>f(r[k])+' '+u;
   svg.replaceChildren();
   function node(tag,attrs={},text){const n=document.createElementNS(NS,tag);for(const [k,x] of Object.entries(attrs))n.setAttribute(k,x);if(text!==undefined)n.textContent=text;svg.append(n);return n}
   const wire=(x1,y1,x2,y2)=>node('line',{x1,y1,x2,y2,stroke:'currentColor','stroke-width':1.5});
   const label=(x,y,s,cls='')=>node('text',{x,y,'text-anchor':'middle',class:cls,fill:'currentColor','font-size':12},s);
   const dot=(x,y)=>node('circle',{cx:x,cy:y,r:3,fill:'currentColor'});
   const box=(x,y,w,h,title,sub)=>{node('rect',{x,y,width:w,height:h,fill:'var(--panel2)',stroke:'var(--line)','stroke-width':1.5});label(x+w/2,y+22,title,'rf-diagram-label');label(x+w/2,y+42,sub)};
   const resistor=(x,y,w)=>{wire(x-12,y,x,y);node('rect',{x,y:y-6,width:w,height:12,fill:'none',stroke:'currentColor'});wire(x+w,y,x+w+12,y)};
   const ground=(x,y)=>{wire(x,y,x,y+7);wire(x-10,y+7,x+10,y+7);wire(x-6,y+11,x+6,y+11);wire(x-3,y+15,x+3,y+15)};
   const shunt=(x,y,kind)=>{wire(x,y,x,y+16);if(kind==='R'){node('rect',{x:x-6,y:y+16,width:12,height:32,fill:'none',stroke:'currentColor'});wire(x,y+48,x,y+56)}else{wire(x-12,y+30,x+12,y+30);wire(x-12,y+36,x+12,y+36);wire(x,y+16,x,y+30);wire(x,y+36,x,y+56)}ground(x,y+56);dot(x,y)};
   if(id==='cascade'){wire(15,76,625,76);for(let i=0;i<3;i++)box(35+i*200,48,170,56,'Stage '+(i+1),'G '+f(v[2*i])+' dB / NF '+f(v[2*i+1])+' dB');label(320,135,'Total gain '+val('gain','dB')+'   ·   Noise figure '+val('nf','dB'))}
   if(id==='link'||id==='coax'||id==='quarter'){wire(20,76,620,76);if(id==='link'){box(25,48,135,56,'Transmitter',f(v[0])+' dBm');box(200,48,240,56,'Propagation + losses',f(v[4]+v[3])+' dB');box(480,48,135,56,'Receiver',val('rx','dBm'));label(320,135,'Antenna gains '+f(v[1])+' / '+f(v[2])+' dBi   ·   Margin '+val('margin','dB'))}else if(id==='coax'){box(25,48,135,56,'Input',f(v[0])+' dBm');box(200,48,240,56,'Coax + connectors',val('loss','dB'));box(480,48,135,56,'Output',val('output','dBm'));label(320,135,'Delivered power '+val('delivered','%'))}else{box(25,48,135,56,'Source',f(v[1])+' Ω');box(200,48,240,56,'λ / 4 section',val('z','Ω'));box(480,48,135,56,'Load',f(v[2])+' Ω');label(320,135,'Physical length '+val('length','m'))}}
   if(id==='lmatch'){const x=v[1]>v[2]?155:485;wire(45,53,270,53);wire(370,53,595,53);let path='M270 53';for(let i=0;i<5;i++)path+=' q10 -22 20 0';node('path',{d:path,stroke:'currentColor',fill:'none','stroke-width':1.5});shunt(x,53,'C');label(82,35,'Source '+f(v[1])+' Ω');label(558,35,'Load '+f(v[2])+' Ω');label(320,27,'L = '+val('seriesL','nH'));label(x+(x<320?70:-70),95,'C = '+val('shuntC','pF'));label(320,158,'Low-pass topology · shunt on higher resistance side')}
   if(id==='pad'){wire(18,46,95,46);resistor(107,46,90);wire(209,46,302,46);shunt(65,46,'R');shunt(255,46,'R');label(152,29,val('piSeries','Ω'));label(65,139,val('piShunt','Ω'));label(255,139,val('piShunt','Ω'));label(160,166,'Pi network');wire(338,46,353,46);resistor(365,46,75);wire(452,46,495,46);resistor(507,46,75);wire(594,46,622,46);shunt(475,46,'R');label(402,29,val('tSeries','Ω'));label(544,29,val('tSeries','Ω'));label(475,139,val('tShunt','Ω'));label(480,166,'T network')}
  };
  fields.addEventListener('input',draw);card.querySelector('.rf-reset').addEventListener('click',draw);draw();
 }
})();
