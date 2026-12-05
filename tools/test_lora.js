const assert=require('node:assert/strict');const {airtime,footprint,budget}=require('../assets/lora-math.js');let n=0;
const p={sf:7,bw:125000,cr:5,bytes:20,preamble:8,crc:true,explicit:true,ldro:'auto'};
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-8,`${a} != ${b}`);function test(name,fn){fn();n++;console.log('PASS',name)}
test('SF7 20B reference',()=>{let a=airtime(p);near(a.symbolMs,1.024);near(a.seconds,.056576);assert.equal(a.payloadSymbols,43)});
test('SF12 20B reference',()=>{let a=airtime({...p,sf:12});near(a.seconds,1.318912);assert.equal(a.ldro,true)});
test('SF5 special framing',()=>{let a=airtime({...p,sf:5});near(a.seconds,.017216);assert.equal(a.preambleSymbols,14.25);assert.equal(a.payloadSymbols,53)});
test('SF6 special framing',()=>{let a=airtime({...p,sf:6});near(a.seconds,.031872);assert.equal(a.payloadSymbols,48)});
test('SF8 narrow CR4/8 32B',()=>near(airtime({...p,sf:8,bw:62500,cr:8,bytes:32}).seconds,.377856));
test('CRC and header change payload timing',()=>{assert.ok(airtime({...p,bytes:21,crc:false,explicit:false}).seconds<airtime({...p,bytes:21}).seconds)});
test('LDRO threshold and override',()=>{assert.equal(airtime({...p,sf:10}).ldro,false);assert.equal(airtime({...p,sf:11}).ldro,true);assert.equal(airtime({...p,sf:12,ldro:'off'}).ldro,false);assert.equal(airtime({...p,sf:7,bw:7812.5}).ldro,true)});
test('Invalid SF, byte count, preamble, CR and LDRO',()=>{for(const bad of [{sf:4},{bytes:256},{bytes:1.5},{bw:0},{cr:4},{preamble:0},{ldro:'bad'},{sf:5,ldro:'on'},{crc:1}])assert.throws(()=>airtime({...p,...bad}),RangeError)});
const m={center:869618000,bw:62500,lower:869400000,upper:869650000,ppm:0};
test('MeshCore nominal upper margin',()=>{const r=footprint(m);near(r.hi,869649250);near(r.margin,750);assert.equal(r.fits,true)});
test('MeshCore 1 ppm exceeds nominal margin',()=>{const r=footprint({...m,ppm:1});near(r.margin,-119.618);assert.equal(r.fits,false)});
test('250k full window has zero nominal margin',()=>{const r=footprint({...m,center:869525000,bw:250000});near(r.margin,0);assert.equal(r.fits,true)});
test('Reject reversed window and negative tolerance',()=>{assert.throws(()=>footprint({...m,lower:900000000}));assert.throws(()=>footprint({...m,ppm:-1}))});
test('Duty budget counts local transmissions',()=>{const b=budget({seconds:.2,duty:10,windowSeconds:3600,txCount:3});assert.equal(b.packets,1800);assert.equal(b.exchanges,600);near(b.usedSeconds,.6)});
test('Zero duty and invalid count',()=>{assert.equal(budget({seconds:.1,duty:0,windowSeconds:3600,txCount:1}).packets,0);assert.throws(()=>budget({seconds:.1,duty:10,windowSeconds:3600,txCount:0}))});
console.log(n+' tests passed');
