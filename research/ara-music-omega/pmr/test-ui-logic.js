/* Real UI event code with deterministic DOM/Web Audio fakes: not a browser test. */
const assert=require("node:assert/strict"), {readFileSync}=require("node:fs"), vm=require("node:vm");
const element=(value="")=>({value,checked:false,dataset:{},setAttribute(k,v){this[k]=v;}});
const elements={mode:element("instrumental"),activity:element("argument"),style:element("felt"),form:element("free"),
  volume:element("27"),minutes:element("1"),seed:element("444")};
const get=id=>elements[id]??(elements[id]=element());
const calls=[],dom={},range=[];
class Audio {
  currentTime=0;state="suspended";destination={};
  createGain(){return {gain:new Proxy({}, {get(_,name){return (...args)=>calls.push(["gain",name,...args]);}}),
                       connect(){},disconnect(){}};}
  createBuffer(_channels,length,rate){return {duration:length/rate,copyToChannel(data){assert.equal(data.length,length);}};}
  createBufferSource(){return {connect(){},disconnect(){},start(t){calls.push(["start",t]);},
                               stop(t){calls.push(["stop",t]);}};}
  async decodeAudioData(){calls.push(["decode"]);return {duration:25};}
  async resume(){this.state="running";}
  async suspend(){this.state="suspended";}
  async close(){this.state="closed";}
}
const window={AudioContext:Audio,addEventListener:(type,f)=>{dom[type]=f;}};
const document={getElementById:get,hidden:false,addEventListener:(type,f)=>{dom[type]=f;}};
let interval, cleared=false;
const code=readFileSync(__dirname+"/PMR-Reading-Room.html","utf8");
const sandbox=vm.createContext({document,window,setInterval(f){interval=f;return 1;},
  clearInterval(){cleared=true;},setTimeout(f){range.push(f);return 1;}});
vm.runInContext(code.slice(code.indexOf("<script>")+8,code.lastIndexOf("</script>")),sandbox);
const ev=s=>vm.runInContext(s,sandbox);
const state=()=>get("state").dataset.state;
(async()=>{
  assert.equal(state(),"idle");assert.equal(calls.length,0);
  get("mode").value="lyrics";
  await get("start").onclick();
  assert.match(get("state").textContent,/本機/);
  assert.equal(state(),"idle");
  get("clip").onchange({target:{files:[{size:22,arrayBuffer:async()=>new ArrayBuffer(22)}]}});
  await get("start").onclick();
  assert.equal(state(),"playing");assert.equal(get("count").textContent,"1");
  assert.ok(calls.some(x=>x[0]==="decode"));
  await get("pause").onclick();
  assert.equal(state(),"paused");
  assert.equal(ev("ctx.state"),"suspended");
  await get("pause").onclick();
  assert.equal(state(),"playing");
  get("mute").checked=true;get("mute").onchange();
  assert.equal(get("mute")["aria-pressed"],"true");
  assert.ok(calls.some(x=>x[0]==="gain"&&x[1]==="setTargetAtTime"&&x[2]===0));
  get("mode").value="hum";
  await get("mode").onchange();assert.equal(get("count").textContent,"2");
  ev("ctx.currentTime=suggestAt-0.3");interval();
  assert.equal(get("count").textContent,"3");
  get("mode").value="silent";
  await get("mode").onchange();interval();
  assert.equal(get("count").textContent,"3");
  get("mode").value="instrumental";
  await get("mode").onchange();assert.equal(get("count").textContent,"4");
  document.hidden=true;dom.visibilitychange();
  assert.equal(state(),"paused");
  await get("pause").onclick();
  ev("ctx.currentTime=endAt+0.1");interval();
  assert.equal(state(),"done");
  assert.ok(cleared&&range.length===1);
  await range[0]();
  assert.equal(ev("ctx"),null);
  interval();assert.equal(get("count").textContent,"4");
  console.log("DOM/Web Audio fake: manual start, four modes, mute, pause/resume, next phrase, stop and deadline.");
})().catch(e=>{console.error(e);process.exitCode=1;});
