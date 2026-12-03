const test=require("node:test"),assert=require("node:assert/strict");
const a=require("./pmr-adapter.js"),{field,primes}=require("./field.js");
const opt={form:"eme",style:"felt",mode:"instrumental",activity:"argument"};
test("prime provenance, zero and conjugate symmetry",()=>{
 assert.deepEqual(primes(8),[2,3,5,7,11,13,17,19]);
 for(let N=0;N<=32;N++){
  const z=field(0,N);assert.equal(z.re,1-2**(-N));assert.equal(z.im,0);
  const x=field(.317,N),y=field(-.317,N); assert.equal(x.re,y.re);assert.equal(x.im+y.im,0);
 }
});
test("numeric stress: finite tail within analytic bound plus floating allowance",()=>{
 for(let j=-60;j<=60;j++){
  const z=field(j/13,32);
  for(let N of [2,4,8,12,16,20]){
   const x=field(j/13,N);
   assert.ok(Math.hypot(x.re-z.re,x.im-z.im)<=x.tail+1e-13);
  }
 }
});
test("field controls pitch, amplitude, bpm, and finite no-repeat ring",()=>{
 let ring=[],first=null,tempo=new Set(),motifs=new Set();
 for(let i=0;i<170;i++){
  const p=a.next(444,i,ring,opt),lead=p.notes.filter(n=>n[4]==="lead");
  assert.ok(!ring.includes(p.key));assert.equal(p.key,lead.map(n=>n[2]-12).join(","));
  assert.equal(lead.length,4);assert.ok(lead.every(n=>n[3]>=.03&&n[3]<.11));
  tempo.add(p.tempo);motifs.add(p.key);ring=p.recent;
  if(i===86)first=p;
 }
 assert.ok(tempo.size>=4&&motifs.size>=50);
 assert.deepEqual(a.restore(444,86,opt),first);
});
test("artefacts depend on seed and stop outside resource budget",()=>{
 assert.notDeepEqual(a.spec(a.restore(1,0,opt)),a.spec(a.restore(2,0,opt)));
 assert.throws(()=>a.next(1,10001,[],opt));
 assert.throws(()=>field(1,65));
 assert.throws(()=>field(Infinity,16));
});
test("default PMR output not changed",()=>{
 const pref={...opt,form:"free"};
 assert.deepEqual(a.next(444,7,[],pref),require("../pmr/pmr-engine.js").next(444,7,[],pref));
});
