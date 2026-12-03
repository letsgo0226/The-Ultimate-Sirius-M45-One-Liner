"use strict";
const fs=require("node:fs"), {next,render,spec,SR,FADE}=require("./pmr-engine.js");
const args=process.argv.slice(2);
const opts={mode:"instrumental",form:"free",activity:"argument",style:"felt",minutes:"10",seed:"444"};
for(let i=0;i<args.length;i+=2){
  const k=args[i].startsWith("--")?args[i].slice(2):"";
  if(!["mode","form","activity","style","minutes","seed","out","spec"].includes(k)||args[i+1]===undefined)
    throw new Error("use --out reading.wav --minutes 1..40 --mode silent|instrumental|hum --style felt|glass|warm --form free|uto --activity clarify|argument|reflect --seed 444 (or --spec FILE)");
  opts[k]=args[i+1];
}
const mins=Number(opts.minutes),seed=Number(opts.seed);
if(!Number.isFinite(mins)||mins<1||mins>40||!Number.isSafeInteger(seed))throw new Error("invalid minutes or seed");
const first=next(seed,0,[],opts);
if(opts.spec)fs.writeFileSync(opts.spec,JSON.stringify(spec(first)),{flag:"wx"});
if(opts.out){
  const frames=Math.round(mins*60*SR), overlap=Math.round(FADE*SR);
  const fd=fs.openSync(opts.out,"wx");
  function writeAll(buf){for(let done=0;done<buf.length;){const n=fs.writeSync(fd,buf,done,buf.length-done);if(n<=0)throw new Error("file write stalled");done+=n;}}
  try{
    const h=Buffer.alloc(44);
    h.write("RIFF");h.writeUInt32LE(36+frames*2,4);h.write("WAVEfmt ",8);
    h.writeUInt32LE(16,16);h.writeUInt16LE(1,20);h.writeUInt16LE(1,22);
    h.writeUInt32LE(SR,24);h.writeUInt32LE(SR*2,28);h.writeUInt16LE(2,32);
    h.writeUInt16LE(16,34);h.write("data",36);h.writeUInt32LE(frames*2,40);
    writeAll(h);
    let recent=[],left=frames,index=0,old=new Float32Array(0);
    while(left>0){
      const phrase=next(seed,index++,recent,opts);recent=phrase.recent;
      const data=render(phrase);
      for(let i=0;i<old.length;i++){
        const w=i/overlap;
        data[i]=old[i]*Math.cos(w*Math.PI/2)+data[i]*Math.sin(w*Math.PI/2);
      }
      const emit=Math.min(left,data.length-overlap), pcm=Buffer.alloc(2*emit);
      for(let i=0;i<emit;i++){
        const endFade=Math.min(1,(left-i-1)/(SR*.22));
        pcm.writeInt16LE(Math.round(32767*Math.max(-1,Math.min(1,data[i]*endFade))),i*2);
      }
      writeAll(pcm);
      left-=emit;old=data.slice(data.length-overlap);
    }
  }finally{fs.closeSync(fd);}
}
if(!opts.out&&!opts.spec)throw new Error("choose --out or --spec");
