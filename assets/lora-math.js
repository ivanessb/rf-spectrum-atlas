/* SX1261/2 Rev 1.1 §6.1.4. No assumptions about firmware defaults. */
(function(root){
'use strict';
const BW=[7812.5,10416.6666666667,15625,20833.3333333333,31250,41666.6666666667,62500,125000,250000,500000];
function airtime({sf,bw,cr,bytes,preamble,crc,explicit,ldro='auto'}){
 if(!Number.isInteger(sf)||sf<5||sf>12||!BW.includes(bw)||!Number.isInteger(cr)||cr<5||cr>8||!Number.isInteger(bytes)||bytes<0||bytes>255||!Number.isInteger(preamble)||preamble<1||preamble>65535||typeof crc!=='boolean'||typeof explicit!=='boolean'||!['auto','on','off'].includes(ldro))throw new RangeError('Invalid SX126x parameters');
 const ts=2**sf/bw,low=sf<=6;
 if(low&&ldro==='on')throw new RangeError('SF5/6 use the separate low-SF formula; LDRO-on not modelled.');
 const de=!low&&(ldro==='on'||(ldro==='auto'&&ts>=0.016384-1e-12));
 const numerator=Math.max(0,8*bytes+(crc?16:0)-4*sf+(low?0:8)+(explicit?20:0));
 const payloadSymbols=8+Math.ceil(numerator/(4*(sf-(de?2:0))))*cr;
 const preambleSymbols=preamble+(low?6.25:4.25),seconds=(preambleSymbols+payloadSymbols)*ts;
 return {seconds,symbolMs:ts*1000,payloadSymbols,preambleSymbols,ldro:de,nominalBps:sf/ts*4/cr,goodputBps:bytes*8/seconds};
}
function footprint({center,bw,lower,upper,ppm}){
 if(![center,bw,lower,upper,ppm].every(Number.isFinite)||center<=0||bw<=0||lower<=0||upper<=lower||ppm<0||ppm>1000)throw new RangeError('Invalid band geometry');
 const drift=center*ppm/1e6,lo=center-bw/2,hi=center+bw/2,margin=Math.min(lo-lower,upper-hi)-drift;
 return {lo,hi,drift,margin,fits:margin>=-1e-7};
}
function budget({seconds,duty,windowSeconds,txCount}){
 if(![seconds,duty,windowSeconds,txCount].every(Number.isFinite)||seconds<=0||duty<0||duty>100||windowSeconds<=0||!Number.isInteger(txCount)||txCount<1)throw new RangeError('Invalid airtime budget');
 const allowed=windowSeconds*duty/100;
 const ratio=allowed/seconds;
 const packets=Math.floor(ratio+Number.EPSILON*Math.max(1,ratio)*2);
 return {allowed,packets,exchanges:Math.floor(packets/txCount),usedSeconds:seconds*txCount};
}
const api={BW,airtime,footprint,budget};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.LoRaMath=api;
})(typeof globalThis!=='undefined'?globalThis:this);
