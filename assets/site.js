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
