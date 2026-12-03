const assert=require("node:assert/strict"), test=require("node:test");
const {next,render,spec,SR,FADE,K}=require("./pmr-engine.js");
let prefs={activity:"argument",style:"felt",mode:"instrumental"};
test("deterministic score and stable mode outputs",()=>{
 const a=next(444,0,[],prefs), b=next(444,0,[],prefs);
 assert.deepEqual(a,b);assert.deepEqual(render(a),render(b));
 assert.deepEqual(Object.keys(spec(a)).sort(),["A","H","I","L","M","R","V","X"]);
});
test("400 passages: rendered melody never equals a recent melody and memory bounded",()=>{
 let ring=[];
 for(let i=0;i<400;i++){
  const p=next(444,i,ring,prefs);
  assert.equal(p.key,p.notes.filter(x=>x[4]==="lead").map(x=>x[2]-12).join(","));
  assert.ok(!ring.includes(p.key)); ring=p.recent;
  assert.ok(ring.length<=K);
 }
});
test("collision repair is deterministic and doesn't change a stable rule",()=>{
 const a=next(1,3,[],prefs), b=next(1,3,[a.key],prefs);
 assert.notEqual(a.key,b.key); assert.equal(a.tempo,b.tempo);
});
test("silence is sample-exact; hum role adds actual samples",()=>{
 const p=next(123,0,[],prefs);
 const silent=render(next(123,0,[],{...prefs,mode:"silent"}));
 const hum=next(123,0,[],{...prefs,mode:"hum"});
 assert.ok(silent.every(x=>x===0));
 assert.equal(hum.notes.filter(n=>n[4]==="hum").length,3);
 assert.ok(render(hum).some((a,i)=>i>SR&&a!==0));
 assert.notDeepEqual(render(p),render(hum));
});
test("bounded sample peak under a two-source overlap",()=>{
 for(const style of ["felt","glass","warm"]){
  const sources=[8,9].map(i=>render(next(123,i,[],{...prefs,style,mode:"hum"})));
  for(const source of sources)assert.ok(source.every(v=>Number.isFinite(v)&&Math.abs(v)<.5));
  const n=Math.round(FADE*SR), [a,b]=sources;
  for(let i=0;i<n;i++)assert.ok(Math.abs(a[a.length-n+i]*Math.cos(i/n*Math.PI/2)+b[i]*Math.sin(i/n*Math.PI/2))<.7);
 }
});
test("settings validated, stress task reduces melodic note density",()=>{
 assert.throws(()=>next(1,0,[],{...prefs,mode:"unknown"}));
 for(const activity of ["clarify","argument","reflect"]){
  const p=next(1,0,[],{...prefs,activity});
  assert.equal(p.notes.filter(n=>n[4]==="lead").length,activity==="argument"?4:8);
  assert.ok(p.seconds>=12&&p.seconds<=16);
 }
});
test("opt-in UTO-inspired recurrence and cadence; no old score transplanted",()=>{
 let recent=[];
 for(let i=0;i<400;i++){
  const p=next(751,i,recent,{...prefs,form:"uto",activity:"clarify"});
  const lead=p.notes.filter(n=>n[4]==="lead").map(n=>n[2]);
  assert.equal(lead[7],62);
  // For transposition by five diatonic scale degrees, the same two motif
  // degrees recur. Semitone deltas may change with scale placement.
  const degrees=[0,2,4,5,7,9,11,12,14,16,17,19,21,23];
  const degree=x=>degrees.indexOf(x-62);
  assert.equal(degree(lead[4])-degree(lead[0]),5);
  assert.equal(degree(lead[5])-degree(lead[1]),5);
  assert.ok(!recent.includes(p.key));
  recent=p.recent;
 }
});
