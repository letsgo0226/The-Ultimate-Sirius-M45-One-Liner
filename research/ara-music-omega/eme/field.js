(function(root){
"use strict";
function primes(N){
  if(!Number.isSafeInteger(N)||N<0||N>64)throw new RangeError("0 <= N <= 64");
  const p=[];
  for(let j=2;p.length<N;j++)
    if(p.every(k=>k*k>j||j%k!==0))p.push(j);
  return p;
}
const ps=primes(64);
function field(t,N=16){
  if(!Number.isFinite(t)||Math.abs(t)>1e6||!Number.isSafeInteger(N)||N<0||N>64)throw new RangeError("field input");
  let re=0,im=0;
  for(let k=0;k<N;k++){
    const phase=(t*Math.sqrt(ps[k]))%1;
    const a=2**(-k-1),x=2*Math.PI*phase;
    re+=a*Math.cos(x);im+=a*Math.sin(x);
  }
  return {re,im,tail:2**(-N)};
}
const api={field,primes};
if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.EMEField=api;
})(globalThis);
