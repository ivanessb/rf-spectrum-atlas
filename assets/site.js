(()=>{'use strict';
const src=document.currentScript?.src,status=document.getElementById('offline-status');
const show=s=>{if(status)status.textContent=s};
if(!src||!['http:','https:'].includes(location.protocol)||!isSecureContext||!('serviceWorker' in navigator)){show('Offline cache requires HTTPS or localhost.');return;}
const base=new URL('../',src),workerURL=new URL('sw.js',base).href;
show('Preparing offline library…');
navigator.serviceWorker.register(workerURL,{updateViaCache:'none'}).then(reg=>{
 const report=()=>{
  if(reg.waiting){show('New offline edition ready. Close all Atlas tabs and reopen to update.');return;}
  if(reg.installing){show('Preparing offline library…');return;}
  if(reg.active?.state==='activated'){show('Offline snapshot installed (storage may be evicted).');return;}
  show('Offline cache not ready. You can still browse online.');
 };
 const watch=()=>{reg.installing?.addEventListener('statechange',report);reg.waiting?.addEventListener('statechange',report);reg.active?.addEventListener('statechange',report);report()};
 reg.addEventListener('updatefound',watch);navigator.serviceWorker.addEventListener('controllerchange',report);watch();
}).catch(()=>show('Offline cache unavailable. You can still browse online.'));
})();

/* Reference article navigation. No RF content is modified. */
(()=>{'use strict';
 const main=document.getElementById('main-content');
 const groups={bands:['Frequency bands','index.html','Frequency bands'],allocations:['National allocations','national.html','National allocation'],modes:['Operating modes','amateur.html','Operating modes'],lora:['LoRa engineering','lora.html','LoRa engineering'],'tools-rf':['RF calculators','calculators.html','RF calculators'],signals:['SDR signals','sdr.html','SDR signals']};
 const pattern=/\/(bands|allocations|modes|lora|tools-rf|signals)\/([^/]+\.html)$/;
 const canonical=document.querySelector('link[rel="canonical"]');
 const match=location.pathname.match(pattern)||canonical?.getAttribute('href')?.match(pattern);
 if(!main||!match)return;
 const [,dir,file]=match,group=groups[dir],current=dir+'/'+file;
 const navItem=[...document.querySelectorAll('.top nav a')].find(a=>a.getAttribute('href')==='../'+group[1]);
 navItem?.setAttribute('aria-current','location');
 const make=(tag,cls,text)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el};
 const link=(href,text)=>{const a=make('a','',text);a.href=href;return a};
 const wrap=make('div','doc-layout'),sidebar=make('aside','doc-sidebar'),toc=make('aside','doc-toc');
 const small=window.matchMedia?.('(max-width: 850px)').matches;
 const details=(title)=>{const d=make('details','doc-disclosure');d.open=!small;d.append(make('summary','',title));return d};
 const section=details(group[0]),contents=details('On this page');
 const home=link('../'+group[1],'← Section overview');home.className='doc-overview';section.append(home);
 const search=make('input','doc-filter');search.type='search';search.placeholder='Filter articles';search.setAttribute('aria-label','Filter section articles');search.hidden=true;
 const status=make('p','doc-list-status','Loading article index…');status.setAttribute('role','status');
 const list=make('ul','doc-links');list.setAttribute('aria-label',group[0]);section.append(search,status,list);sidebar.append(section);
 const headings=[...main.querySelectorAll('h2,h3')];
 const used=new Set([...document.querySelectorAll('[id]')].map(e=>e.id));
 const tocList=make('ol','doc-heading-links');let n=0,sub=0;
 for(const h of headings){
  if(!h.id){const base='section-'+(h.textContent.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')||'heading');let id=base,k=2;while(used.has(id))id=base+'-'+k++;h.id=id;used.add(id)}
  if(h.tagName==='H2'){n++;sub=0}else{sub++}
  const item=make('li',h.tagName==='H3'?'doc-subheading':'');
  item.append(link('#'+h.id,(h.tagName==='H3'&&n?n+'.'+sub+'. ':h.tagName==='H2'?n+'. ':'')+h.textContent.trim()));tocList.append(item);
 }
 contents.append(tocList);toc.append(contents);toc.hidden=!headings.length;
 main.classList.add('doc-main');main.before(wrap);wrap.append(sidebar,main,toc);
 function populate(){
  if(!Array.isArray(window.ATLAS_SEARCH)){status.textContent='Article index unavailable. Use the section overview.';return}
  const rows=window.ATLAS_SEARCH.filter(row=>row.category===group[2]&&row.path.startsWith(dir+'/')&&/^[a-z0-9-]+\/[^/]+\.html$/i.test(row.path)).sort((a,b)=>a.title.localeCompare(b.title,'en',{numeric:true}));
  const items=rows.map(row=>{const li=make('li'),a=link('../'+row.path,row.title);if(row.path===current)a.setAttribute('aria-current','page');li.append(a);list.append(li);return{li,title:row.title.toLowerCase()}});
  function filter(){const q=search.value.trim().toLowerCase();let count=0;for(const item of items){item.li.hidden=!item.title.includes(q);if(!item.li.hidden)count++}status.textContent=count+' of '+rows.length+' articles'}
  search.hidden=false;search.addEventListener('input',filter);filter();
  const at=rows.findIndex(row=>row.path===current),pager=make('nav','doc-pager');pager.setAttribute('aria-label','Article navigation');
  if(at>0)pager.append(link('../'+rows[at-1].path,'← '+rows[at-1].title));
  if(at>=0&&at<rows.length-1)pager.append(link('../'+rows[at+1].path,rows[at+1].title+' →'));
  if(pager.childElementCount)main.append(pager);
 }
 if(Array.isArray(window.ATLAS_SEARCH))populate();else{const script=make('script');script.src='../assets/search-index.js';script.onload=populate;script.onerror=()=>{status.textContent='Article index unavailable. Use the section overview.'};document.head.append(script)}
})();

/* Keyboard-accessible scroll regions and compact mobile filters. */
(()=>{'use strict';
 const containers=document.querySelectorAll('.table-scroll,.ham-table-scroll,#entries,#plot');
 for(const el of containers){
  el.tabIndex=0;el.setAttribute('role','region');
  const title=el.id==='entries'?'Frequency catalogue':el.id==='plot'?'Scrollable spectrum chart':el.closest('section')?.querySelector('h2')?.textContent.trim();
  el.setAttribute('aria-label',title||'Scrollable data table');
 }
 for(const th of document.querySelectorAll('thead th:not([scope])'))if(!th.hasAttribute('colspan')&&!th.hasAttribute('rowspan'))th.scope='col';
 const filters=document.querySelector('.workspace>.filters');
 if(!filters)return;
 const head=filters.querySelector('.filter-head');if(!head)return;
 const body=document.createElement('div');body.id='service-filter-body';
 while(head.nextSibling)body.append(head.nextSibling);filters.append(body);
 const button=document.createElement('button');button.type='button';button.className='filter-toggle';button.setAttribute('aria-controls',body.id);head.append(button);
 const media=window.matchMedia('(max-width: 850px)');
 const set=open=>{body.hidden=!open;button.setAttribute('aria-expanded',String(open));button.textContent=open?'Hide filters':'Show filters'};
 const sync=()=>set(!media.matches);sync();button.addEventListener('click',()=>set(body.hidden));
 if(media.addEventListener)media.addEventListener('change',sync);else media.addListener(sync);
})();
