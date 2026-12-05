/* Pure RF models, SI conversions at the boundary. No DOM dependencies. */
(function(root){'use strict';
const C=299792458,K=1.380649e-23, db=x=>10*Math.log10(x), lin=x=>10**(x/10), wl=f=>C/(f*1e6), omega=f=>2*Math.PI*f*1e6;
const need=(ok,msg='Check input range.')=>{if(!ok)throw new RangeError(msg)};
const pos=(...v)=>need(v.every(x=>x>0),'Values must be positive.');
const nonneg=(...v)=>need(v.every(x=>x>=0),'Values cannot be negative.');
const reflection=g=>{need(g>=0&&g<=1);return {gamma:g,vswr:g===1?Infinity:(1+g)/(1-g),returnLoss:g===0?Infinity:-20*Math.log10(g),reflected:100*g*g,mismatch:g===1?Infinity:-10*Math.log10(1-g*g)}};
const models={
 power:(p,g,l,r)=>{nonneg(l);pos(r);const e=p+g-l;return {eirp:e,eirpMw:lin(e),erp:e-2.15,erpMw:lin(e-2.15),maxTxMw:lin(db(r)+2.15-g+l)}},
 fspl:(f,d)=>{pos(f,d);return {loss:20*Math.log10(4*Math.PI*d*1000/wl(f))}},
 link:(p,g1,g2,l,path,s)=>{nonneg(l,path);let rx=p+g1+g2-l-path;return {rx,margin:rx-s}},
 antenna:f=>{pos(f);let w=wl(f);return {wavelength:w,half:w/2,quarter:w/4}},
 horizon:(a,b,k)=>{nonneg(a,b);pos(k);return {distance:Math.sqrt(2*6371000*k)*(Math.sqrt(a)+Math.sqrt(b))/1000}},
 fresnel:(f,a,b)=>{pos(f,a,b);const radius=Math.sqrt(wl(f)*1000*a*b/(a+b));return {radius,clearance:0.6*radius}},
 duty:(d,m,ms)=>{need(d>=0&&d<=100,'Duty cycle must be 0–100%.');pos(m,ms);let seconds=d/100*m*60;return {seconds,packets:Math.floor(seconds*1000/ms)}},
 convert:p=>({mw:lin(p),watts:lin(p)/1000}),
 watts:w=>{pos(w);return {dbm:db(w*1000),mw:w*1000}},
 voltage:(p,r)=>{pos(r);let rms=Math.sqrt(lin(p)/1000*r);return {rms,peak:rms*Math.SQRT2,vpp:2*rms*Math.SQRT2}},
 noise:(b,t)=>{pos(b,t);return {dbm:db(K*t*b*1000),watts:K*t*b}},
 sensitivity:(b,nf,snr)=>{pos(b);nonneg(nf);let n=db(K*290*b*1000);return {noise:n+nf,sensitivity:n+nf+snr}},
 cascade:(g1,n1,g2,n2,g3,n3)=>{nonneg(n1,n2,n3);let factor=lin(n1)+(lin(n2)-1)/lin(g1)+(lin(n3)-1)/lin(g1+g2);return {nf:db(factor),gain:g1+g2+g3}},
 vswr:s=>{need(s>=1,'VSWR must be at least 1.');return reflection((s-1)/(s+1))},
 impedance:(r,x,z)=>{nonneg(r);pos(z);return reflection(Math.min(1,Math.hypot(r-z,x)/Math.hypot(r+z,x)))},
 coax:(p,len,loss,extra)=>{nonneg(len,loss,extra);let total=len*loss/100+extra;return {loss:total,output:p-total,delivered:100*lin(-total)}},
 quarter:(f,r1,r2,vf)=>{pos(f,r1,r2,vf);need(vf<=1,'Velocity factor must be ≤1.');return {z:Math.sqrt(r1*r2),length:wl(f)*vf/4}},
 lmatch:(f,r1,r2)=>{pos(f,r1,r2);need(r1!==r2,'Equal resistances require no matching network.');let lo=Math.min(r1,r2),hi=Math.max(r1,r2),q=Math.sqrt(hi/lo-1),xs=q*lo,xp=hi/q;return {q,seriesL:xs/omega(f)*1e9,shuntC:1/(omega(f)*xp)*1e12,seriesC:1/(omega(f)*xs)*1e12,shuntL:xp/omega(f)*1e9}},
 pad:(z,a)=>{pos(z,a);let k=10**(a/20);return {piShunt:z*(k+1)/(k-1),piSeries:z*(k*k-1)/(2*k),tSeries:z*(k-1)/(k+1),tShunt:2*z*k/(k*k-1)}},
 lc:(l,c)=>{pos(l,c);return {mhz:1/(2*Math.PI*Math.sqrt(l*1e-9*c*1e-12))/1e6}},
 reactance:(f,l,c)=>{pos(f,l,c);let xl=omega(f)*l*1e-9,xc=-1/(omega(f)*c*1e-12);return {xl,xc,series:xl+xc}},
 carson:(dev,mod)=>{nonneg(dev);pos(mod);return {bw:2*(dev+mod),index:dev/mod}},
 shannon:(b,s)=>{pos(b);let efficiency=Math.log1p(lin(s))/Math.LN2;return {bps:b*efficiency,efficiency}},
 ppm:(f,p)=>{pos(f);nonneg(p);return {error:f*p,low:f-f*p/1e6,high:f+f*p/1e6}},
 repeater:(rx,offset)=>{pos(rx);need(rx+offset/1000>0,'Calculated TX must be positive.');return {tx:rx+offset/1000}},
 scale:(f1,f2,length)=>{pos(f1,f2,length);return {length:length*f1/f2,ratio:f1/f2}},
 knife:(f,d1,d2,h)=>{pos(f,d1,d2);let radius=Math.sqrt(wl(f)*1000*d1*d2/(d1+d2)),v=Math.SQRT2*h/radius;return {v,loss:v<=-0.78?0:6.9+20*Math.log10(Math.hypot(v-0.1,1)+v-0.1)}}
};
function calculate(id,values){need(Object.hasOwn(models,id),'Unknown calculator.');need(Array.isArray(values)&&values.length===models[id].length&&values.every(Number.isFinite),'Enter all required finite numbers.');let result=models[id](...values);need(Object.values(result).every(v=>Number.isFinite(v)||(id==='vswr'||id==='impedance')&&v===Infinity),'Result outside numerical range.');return result;}
const api={calculate,ids:Object.keys(models)};if(typeof module==='object'&&module.exports)module.exports=api;else root.RFMath=api;
})(typeof globalThis==='object'?globalThis:this);
