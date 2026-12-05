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
