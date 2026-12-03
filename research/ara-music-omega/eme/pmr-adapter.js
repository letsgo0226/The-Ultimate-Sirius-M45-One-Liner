/* EME adapter: PMR's existing rules remain the default, unchanged. */
(function(root){
"use strict";
const hasNode=typeof module!=="undefined"&&module.exports;
const base=hasNode?require("../pmr/pmr-engine.js"):root.PMR;
const {field}=hasNode?require("./field.js"):root.EMEField;
const N=16, MAX_INDEX=10000, degrees=[0,2,4,7,9,12,14];
const tonic={felt:62,glass:67,warm:60};
const q=(x,n)=>Math.min(n-1,Math.max(0,Math.floor((x+1)*n/2)));
function next(seed,index,recent,options){
  if(options.form!=="eme")return base.next(seed,index,recent,options);
  if(!Number.isSafeInteger(index)||index<0||index>MAX_INDEX)throw new RangeError("EME index limit: 10000");
  if(!Array.isArray(recent))throw new TypeError("recent motifs");
  const t=((seed>>>0)%1537+17*index)/31, a=field(t,N);
  const s=(seed^Math.imul(1+q(a.im,127),0x2392))>>>0;
  const p=base.next(s,index,[],{...options,form:"free"});
  const notes=p.notes.filter(n=>n[4]==="lead");
  const phases=notes.map((_,j)=>field(t+(j+1)*3/53,N));
  const offsets=phases.map(x=>q(x.re,7));
  const ai=offsets[0]??0,bi=offsets[1]??0;
  let key="";
  if(notes.length)for(let k=0;k<=base.K;k++){
    offsets[0]=(ai+k%7)%7;offsets[1]=(bi+Math.floor(k/7))%7;
    key=offsets.map(x=>tonic[p.style]+degrees[x]-12).join(",");
    if(!recent.slice(-base.K).includes(key))break;
  }
  if(notes.length&&recent.slice(-base.K).includes(key))throw new Error("EME novelty guard");
  notes.forEach((n,j)=>{n[2]=tonic[p.style]+degrees[offsets[j]];
                       n[3]=0.047+(phases[j].im+1)*0.022;});
  const bpm=p.tempo+q(a.re,7)-3;
  return {...p,tempo:bpm,seconds:16*60/bpm,form:"eme",key,
          recent:[...recent.slice(1-base.K),key],eme:{N,index,time:[((seed>>>0)%1537+17*index),31]}};
}
function spec(p){
  const w=base.spec(p);
  if(p.form==="eme")w.A.eme=p.eme;
  return w;
}
function restore(seed,index,options){
  if(!Number.isSafeInteger(index)||index<0||index>MAX_INDEX)throw new RangeError("checkpoint index");
  let ring=[];
  for(let j=0;j<index;j++)ring=next(seed,j,ring,options).recent;
  return next(seed,index,ring,options);
}
const api={...base,next,spec,restore,N,MAX_INDEX};
if(hasNode)module.exports=api;else root.PMR=api;
})(globalThis);
