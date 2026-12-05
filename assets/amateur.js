'use strict';
for(const [input,table,status] of [['hamq','hamlegal','hamcount'],['hamrq','hamrepeaters','hamrcount']]){
 const el=document.getElementById(input), rows=Array.from(document.querySelectorAll('#'+table+' tbody tr')), label=document.getElementById(status);
 if(!el||!label)continue;
 const render=()=>{const q=el.value.trim().toLowerCase().replace(/\s+/g,'');let count=0;for(const row of rows){row.hidden=!row.textContent.toLowerCase().replace(/\s+/g,'').includes(q);if(!row.hidden)count++;}label.textContent=`${count} / ${rows.length} records`;};
 el.addEventListener('input',render);render();
}
