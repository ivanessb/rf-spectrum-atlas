(()=>{'use strict';
 const key='rf-theme',root=document.documentElement,button=document.getElementById('theme');
 const media=typeof window.matchMedia==='function'?window.matchMedia('(prefers-color-scheme: light)'):null;
 let mode='auto';
 try{const saved=localStorage.getItem(key);if(['auto','dark','light'].includes(saved))mode=saved}catch{}
 const select=document.createElement('select');select.id='theme';select.setAttribute('aria-label','Color theme');
 for(const [value,label] of [['auto','Auto'],['dark','Dark'],['light','Light']]){const option=document.createElement('option');option.value=value;option.textContent=label;select.append(option)}
 function apply(){root.dataset.theme=mode==='auto'?(media?.matches?'light':'dark'):mode;root.dataset.themeMode=mode;select.value=mode}
 button?.replaceWith(select);apply();
 select.addEventListener('change',()=>{mode=select.value;apply();try{localStorage.setItem(key,mode)}catch{}});
 const follow=()=>{if(mode==='auto')apply()};
 if(media?.addEventListener)media.addEventListener('change',follow);else media?.addListener?.(follow);
})();
