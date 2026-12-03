/* Opt-in listening preview of the frozen Q4096 golden candidate, not certified ranking in browser. */
(function(root){
"use strict";
const node=typeof module!=="undefined"&&module.exports;
const earlier=node?require("../eme/pmr-adapter.js"):root.PMR;
const P=[60,62,64,67,69,72,74,76], BASE=4096;
const THETA=(Math.floor(Math.sqrt(5*BASE*BASE))-BASE)>>1, DELTA=(3*THETA)%BASE;
function events(start,count){
  if(!Number.isSafeInteger(start)||start<0||start>100000||!Number.isSafeInteger(count)||count<1||count>64)
    throw new RangeError("bounded EMOC trace");
  const phase=i=>(2137+i*DELTA)%BASE;
  return Array.from({length:count},(_,j)=>{
    const i=start+j, a=phase(i), p=phase(i?i-1:0);
    return [P[(a*8)>>12],1+(((a*19)>>12)+((p*7)>>12))%3];
  });
}
function next(seed,index,recent,prefs){
  if(prefs.form!=="emoc")return earlier.next(seed,index,recent,prefs);
  if(!Number.isSafeInteger(index)||index<0||index>10000)throw new RangeError("bounded EMOC preview");
  const p=earlier.next(seed,index,recent,{...prefs,form:"free"});
  const lead=p.notes.filter(x=>x[4]==="lead");
  const source=events(index*8+(seed>>>0)%593,8);
  lead.forEach((x,j)=>{x[2]=source[j][0];x[1]=.65+.25*source[j][1];});
  const id=lead.map(x=>x[2]-12).join(",");
  return {...p,key:id,recent:[...recent.slice(1-earlier.K),id],form:"emoc"};
}
const api={...earlier,next,events,DELTA};
if(node)module.exports=api;else root.PMR=api;
})(globalThis);
