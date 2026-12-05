/* Generated content-versioned static snapshot. No caching of external requests. */
'use strict';
const scope=self.registration.scope,prefix='rf-atlas:'+scope+':',version=prefix+'__VERSION__';
const files=__FILES__;
const urls=new Set(files.map(p=>new URL(p,scope).href));
self.addEventListener('install',event=>event.waitUntil(caches.open(version).then(c=>c.addAll([...urls].map(url=>new Request(url,{cache:'reload'}))))));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith(prefix)&&key!==version)await caches.delete(key);await self.clients.claim()})()));
self.addEventListener('fetch',event=>{if(event.request.method!=='GET')return;const u=new URL(event.request.url);if(!u.href.startsWith(scope))return;u.search='';u.hash='';if(u.href===scope)u.href=new URL('index.html',scope).href;if(!urls.has(u.href))return;event.respondWith((async()=>{const cache=await caches.open(version);return await cache.match(u.href)||fetch(event.request)})())});
