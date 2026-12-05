/* Offline full-text index search. Pure matching logic also used in Node tests. */
(function(root){'use strict';
const normalize=s=>String(s).normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^\p{L}\p{N}.]+/gu,' ').trim();
function search(rows,query,category=''){
 const raw=String(query).trim(),q=normalize(raw),terms=q.split(/\s+/).filter(Boolean);
 const freq=raw.match(/^(\d+(?:\.\d+)?)\s*(hz|khz|mhz|ghz)$/i);
 const hz=freq?Number(freq[1])*({hz:1,khz:1e3,mhz:1e6,ghz:1e9}[freq[2].toLowerCase()]):null;
 return rows.filter(r=>!category||r.category===category).map(r=>{
   if(!raw)return [r,0];
   if(hz!==null)return [r,r.low!==undefined&&hz>=r.low&&hz<=r.high?(r.low===r.high?300:200-Math.log10(Math.max(1,r.high-r.low))):-1];
   if(!terms.length)return [r,-1];
   const title=normalize(r.title),body=r.text,cat=normalize(r.category);
   if(!terms.every(t=>title.includes(t)||body.includes(t)||cat.includes(t)))return [r,-1];
   return [r,(title===q?100: title.includes(q)?50:0)+terms.reduce((n,t)=>n+(title.includes(t)?10:cat.includes(t)?3:1),0)];
 }).filter(([,n])=>n>=0).sort((a,b)=>b[1]-a[1]||a[0].title.localeCompare(b[0].title)||a[0].path.localeCompare(b[0].path)).map(([r])=>r);
}
const api={normalize,search};if(typeof module==='object'&&module.exports){module.exports=api;return;}
const doc=root.document,form=doc.getElementById('global-search-form');if(!form)return;
const input=doc.getElementById('global-query'),category=doc.getElementById('global-category'),results=doc.getElementById('global-results'),count=doc.getElementById('global-count'),more=doc.getElementById('global-more');
const rows=root.ATLAS_SEARCH;let limit=30;
for(const c of [...new Set(rows.map(r=>r.category))].sort()){const o=doc.createElement('option');o.value=c;o.textContent=c;category.append(o)}
const params=new URLSearchParams(location.search);input.value=params.get('q')||'';category.value=params.get('category')||'';if(category.selectedIndex<0)category.selectedIndex=0;
function render(){const matches=search(rows,input.value,category.value);count.textContent=`${matches.length} matching pages · showing ${Math.min(limit,matches.length)}`;results.replaceChildren();for(const r of matches.slice(0,limit)){const a=doc.createElement('a');a.className='search-hit';a.href=r.path;const title=doc.createElement('h2');title.textContent=r.title;const label=doc.createElement('small');label.textContent=r.category;const snippet=doc.createElement('p');snippet.textContent=r.summary;a.append(label,title,snippet);results.append(a)}if(!matches.length){const p=doc.createElement('p');p.textContent='No matches. Try a shorter query or clear the category.';results.append(p)}more.hidden=matches.length<=limit;}
function change(){limit=30;render();try{const url=new URL(location.href);url.search='';if(input.value)url.searchParams.set('q',input.value);if(category.value)url.searchParams.set('category',category.value);history.replaceState(null,'',url)}catch{}}
form.addEventListener('submit',e=>{e.preventDefault();change()});input.addEventListener('input',change);category.addEventListener('change',change);more.addEventListener('click',()=>{limit+=30;render()});render();
})(typeof globalThis==='object'?globalThis:this);
