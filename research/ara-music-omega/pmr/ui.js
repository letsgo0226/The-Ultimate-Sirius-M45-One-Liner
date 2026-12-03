"use strict";
const $=id=>document.getElementById(id);
let ctx,master,srcs=new Set(),loop,busy=false,runToken=0,endAt=0,suggestAt=0,fadeIn=false,idx=0,recent=[],n=0,seed=444,lyricsBuffer=null,lyricsFile=null,st="idle",err="";
function paint() {
  const map={idle:"尚未播放",playing:"進行中",paused:"已暫停",done:"已停止"};
  $("state").textContent=err || map[st];
  $("state").dataset.state=st;
  $("start").disabled=busy||st==="playing"||st==="paused";
  $("pause").disabled=busy||(st!=="playing"&&st!=="paused");
  $("pause").textContent=st==="paused"?"恢復":"暫停";
  $("stop").disabled=st==="idle"||st==="done";
  $("mute").setAttribute("aria-pressed",$("mute").checked?"true":"false");
  $("minutes").disabled=st==="playing"||st==="paused";
  $("seed").disabled=$("minutes").disabled;
  $("count").textContent=String(n);
  const total=(st==="playing"||st==="paused")?Math.max(0,Math.ceil(endAt-ctx.currentTime)):0;
  $("timer").textContent=Math.floor(total/60)+":"+String(total%60).padStart(2,"0");
}
function preference(){return {mode:$("mode").value,style:$("style").value,form:$("form").value,activity:$("activity").value};}
function level(wait=0.025){
  if(!master)return;
  const value=$("mute").checked?0:Number($("volume").value)/100;
  master.gain.cancelScheduledValues(ctx.currentTime);
  master.gain.setTargetAtTime(value,ctx.currentTime,wait);
}
function silenceSources(delay=0) {
  if(!ctx)return;
  for(const pair of srcs) {
    const t=ctx.currentTime;
    try{
      if(delay){
        pair.g.gain.cancelScheduledValues(t);
        pair.g.gain.setTargetAtTime(0,t,0.012);
      }
      pair.s.stop(t+delay);
    }catch{}
  }
}
function stop() {
  ++runToken;clearInterval(loop);
  const old=ctx, fade=st==="playing"?.055:0;
  silenceSources(fade);
  srcs.clear();ctx=null;master=null;lyricsBuffer=null;
  if(old)setTimeout(()=>{old.close().catch(()=>{});},Math.ceil(1000*fade)+15);
  st="done";busy=false;err="";paint();
}
async function configureLyrics(token) {
  if(!lyricsFile)throw new Error("請先選擇本機的歌詞音樂檔；此檔不會上傳。");
  if(!lyricsBuffer){
    const f=lyricsFile;
    const b=await ctx.decodeAudioData(await f.arrayBuffer());
    if(token!==runToken||f!==lyricsFile)return false;
    if(b.duration>720||b.duration<0.15)throw new Error("請選擇 0.15 秒至 12 分鐘的音檔。");
    lyricsBuffer=b;
  }
  return token===runToken;
}
function connect(buffer,when,overlap,loopIt=false) {
  if(when>=endAt)return;
  const s=ctx.createBufferSource(),g=ctx.createGain();
  s.buffer=buffer;s.loop=loopIt;s.connect(g);g.connect(master);
  const until=Math.min(endAt,loopIt?endAt:when+buffer.duration);
  const fadeEnd=when+Math.min((until-when)/2,overlap),tail=Math.max(fadeEnd,until-(loopIt?.10:PMR.FADE));
  g.gain.setValueAtTime(overlap?0:1,when);
  if(overlap)g.gain.linearRampToValueAtTime(1,fadeEnd);
  if(tail<until){g.gain.setValueAtTime(1,tail);g.gain.linearRampToValueAtTime(0,until);}
  const pair={s,g};srcs.add(pair);
  s.onended=()=>{srcs.delete(pair);s.disconnect();g.disconnect();};
  s.start(when);s.stop(until);
}
function tick(){
  if(st!=="playing"||busy)return;
  if(ctx.currentTime>=endAt){stop();return;}
  const mode=$("mode").value;
  if(ctx.currentTime+1.25>=suggestAt&&suggestAt<endAt){
    const when=Math.max(suggestAt,ctx.currentTime+.075);
    if(mode==="lyrics"){
      if(lyricsBuffer){connect(lyricsBuffer,when,.10,true);n++;}
      suggestAt=endAt;
    }else if(mode==="silent"){suggestAt=endAt;}
    else{
      try {
        const p=PMR.next(seed,idx++,recent,preference());
        recent=p.recent;
        const samples=PMR.render(p);
        const buffer=ctx.createBuffer(1,samples.length,PMR.SR);
        buffer.copyToChannel(samples,0);
        const scheduled=Math.max(when,ctx.currentTime+.035);
        connect(buffer,scheduled,fadeIn?PMR.FADE:.12);
        fadeIn=true;suggestAt=scheduled+buffer.duration-PMR.FADE;n++;
      } catch(e){stop();err=e.message;}
    }
  }
  paint();
}
async function switchMode(){
  if(st!=="playing"&&st!=="paused")return;
  const token=++runToken;
  busy=true;err="";
  silenceSources(st==="playing"?.055:0);fadeIn=false;
  paint();
  try{
    if($("mode").value==="lyrics"&&!await configureLyrics(token))return;
    if(token!==runToken)return;
    suggestAt=ctx.currentTime+.12;
  }catch(e){
    if(token===runToken){err=e.message;suggestAt=endAt;}
  }finally{if(token===runToken){busy=false;paint();tick();}}
}
async function start(){
  let token;
  try{
    const minutes=Number($("minutes").value);
    seed=Number($("seed").value);
    if(!Number.isFinite(minutes)||minutes<1||minutes>40||!Number.isSafeInteger(seed))
      throw new Error("時間請選 1 至 40 分鐘；種子填整數。");
    token=++runToken;err="";busy=true;paint();
    if(!ctx){
      const AC=window.AudioContext||window.webkitAudioContext;
      if(!AC)throw new Error("這個瀏覽器不支援 Web Audio。");
      ctx=new AC();
      master=ctx.createGain();
      master.connect(ctx.destination);level();
    }
    await ctx.resume();
    if(token!==runToken)return;
    if($("mode").value==="lyrics"&&!await configureLyrics(token))return;
    if(token!==runToken)return;
    endAt=ctx.currentTime+minutes*60;
    suggestAt=ctx.currentTime+.12;
    idx=0;recent=[];n=0;fadeIn=false;st="playing";
    clearInterval(loop);loop=setInterval(tick,230);
  }catch(e){err=e.message;}
  finally{if(token===runToken||token===undefined){busy=false;paint();tick();}}
}
async function pause(){
  if(st==="playing"){
    st="paused";paint();
    try{await ctx.suspend();}catch(e){stop();err=e.message;paint();}
  }else if(st==="paused"){
    try{await ctx.resume();if(st!=="paused")return;st="playing";err="";paint();tick();}
    catch(e){err=e.message;paint();}
  }
}
$("start").onclick=start;
$("pause").onclick=pause;
$("stop").onclick=stop;
$("mute").onchange=()=>{level();paint();};
$("volume").oninput=()=>level();
$("mode").onchange=switchMode;
$("clip").onchange=e=>{
  const f=e.target.files[0];
  if(f&&f.size>12_000_000){e.target.value="";err="本機音檔上限 12 MB。";paint();return;}
  lyricsFile=f;lyricsBuffer=null;
  if($("mode").value==="lyrics")switchMode();
};
document.addEventListener("visibilitychange",()=>{if(document.hidden&&st==="playing")pause();});
window.addEventListener("pagehide",()=>{if(st==="playing"||st==="paused")stop();});
paint();
