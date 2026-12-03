const assert=require("node:assert/strict"), fs=require("node:fs"),path=require("node:path"),{spawnSync}=require("node:child_process");
const a=require("./pmr-adapter.js"),e=require("../eme/pmr-adapter.js");
const py=spawnSync("python3",["-B","-c",'import operators,json; print(json.dumps(operators.score_events("golden-rotation/2")))'],
                   {cwd:path.join(__dirname,"search"),encoding:"utf8"});
assert.equal(py.status,0,py.stderr);assert.deepEqual(a.events(0,32),JSON.parse(py.stdout));
assert.deepEqual(a.events(1,32),a.events(4097,32));
const pref={style:"felt",activity:"argument",mode:"hum",form:"eme"};
assert.deepEqual(a.next(444,2,[],pref),e.next(444,2,[],pref));
const p=a.next(444,0,[],{...pref,form:"emoc"});
assert.equal(p.form,"emoc");assert.equal(p.notes.filter(x=>x[4]==="lead").length,4);
assert.throws(()=>a.next(444,10001,[],{...pref,form:"emoc"}));
assert.ok(fs.readFileSync(path.join(__dirname,"EMOC-PMR-Reading-Room.html"),"utf8").includes('value="emoc"'));
console.log("Q4096 JS↔Python first 32 events, period, PMR passthrough and resource cap verified.");
