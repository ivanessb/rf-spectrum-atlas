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

/* Shared visual identity, with PNG favicon fallback when scripts are unavailable. */
(()=>{'use strict';
 const brand=document.querySelector('.top .brand'),favicon=document.querySelector('link[rel="icon"]');
 if(brand&&favicon){
  const url=favicon.getAttribute('href').replace(/[^/]+$/,'atlas-mark.svg');
  const logo=document.createElement('img');logo.src=url;logo.alt='';logo.width=32;logo.height=32;logo.className='brand-symbol';
  const name=document.createElement('span');name.className='brand-name';name.textContent='RF Spectrum Atlas';
  brand.replaceChildren(logo,name);brand.setAttribute('aria-label','RF Spectrum Atlas home');
  const icon=document.createElement('link');icon.rel='icon';icon.type='image/svg+xml';icon.href=url;document.head.append(icon);
 }
 const meta=document.querySelector('meta[name="theme-color"]');
 const color=()=>{if(meta)meta.content=document.documentElement.dataset.theme==='light'?'#f4f5f6':'#181a1d'};
 color();new MutationObserver(color).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
})();
