'use strict';
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
(async()=>{
const handlers={},scope='https://example.invalid/rf-spectrum-atlas/',store=new Map(),deleted=[],requests=[];let claimed=0,passed=0;
const caches={open:async key=>{if(!store.has(key))store.set(key,new Map());const data=store.get(key);return {addAll:async urls=>{for(const r of urls){assert.equal(r.cache,'reload');data.set(r.url,{url:r.url,cached:true})}},match:async u=>data.get(u)}},keys:async()=>[...store.keys()],delete:async key=>{deleted.push(key);return store.delete(key)}};
const self={registration:{scope},clients:{claim:async()=>{claimed++}},addEventListener:(name,fn)=>handlers[name]=fn};
vm.runInNewContext(fs.readFileSync(require('node:path').join(__dirname,'../sw.js'),'utf8'),{self,caches,URL,Request,fetch:async r=>{requests.push(r.url);return {url:r.url,cached:false}}});
async function life(name){let p;handlers[name]({waitUntil:v=>p=v});await p;}
async function fetchEvent(url,method='GET'){let p;handlers.fetch({request:{url,method},respondWith:v=>p=v});return p?await p:undefined;}
function ok(name,cond){assert.ok(cond,name);passed++;console.log('PASS',name)}
await life('install');const keys=await caches.keys();ok('versioned cache',keys.length===1&&keys[0].startsWith('rf-atlas:'+scope+':'));ok('search precached',store.get(keys[0]).has(scope+'search.html'));
store.set('rf-atlas:'+scope+':old',new Map());store.set('unrelated-app',new Map());await life('activate');ok('remove only old site cache',deleted.length===1&&deleted[0].endsWith(':old')&&store.has('unrelated-app')&&claimed===1);
ok('home alias from cache',(await fetchEvent(scope)).cached);ok('query URL uses cached page',(await fetchEvent(scope+'search.html?q=ft8')).cached);ok('nested detail cached',(await fetchEvent(scope+'bands/2m.html')).cached);ok('external request untouched',await fetchEvent('https://else.invalid/index.html')===undefined);ok('outside scope untouched',await fetchEvent('https://example.invalid/another/index.html')===undefined);ok('non-GET untouched',await fetchEvent(scope+'search.html','POST')===undefined);ok('unknown path untouched',await fetchEvent(scope+'missing.html')===undefined);store.get(keys[0]).delete(scope+'search.html');ok('missing cached item falls back to network',!(await fetchEvent(scope+'search.html')).cached&&requests.length===1);console.log(`${passed} simulated service worker tests passed.`);
})().catch(e=>{console.error(e);process.exitCode=1});
