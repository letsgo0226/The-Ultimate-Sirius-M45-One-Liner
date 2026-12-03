/* PMR: original local deterministic procedural score and oscillator renderer. */
(function(root){
  "use strict";
  const SR=24000, FADE=0.7, K=8, TAU=2*Math.PI;
  const styleRoots={felt:50,glass:55,warm:48};
  const chords=[[0,4,7],[5,9,12],[9,12,16],[7,11,14]];
  const scale=[0,2,4,7,9,12,14];
  function rng(seed){
    let a=seed>>>0;
    return ()=>{a=(a+0x6d2b79f5)|0;let z=Math.imul(a^(a>>>15),1|a);
      z^=z+Math.imul(z^(z>>>7),61|z);return ((z^(z>>>14))>>>0)/4294967296;};
  }
  function next(seed,index,recent,preferences) {
    if(!Number.isSafeInteger(seed)||!Number.isSafeInteger(index)||index<0||
       !Object.hasOwn(styleRoots,preferences.style)||
       !['clarify','argument','reflect'].includes(preferences.activity)||
       !['silent','instrumental','hum'].includes(preferences.mode))
      throw new Error("invalid score input");
    recent=recent.slice(-K);
    const {style,activity,mode,form='free'}=preferences;
    if(!['free','uto'].includes(form))throw new Error('invalid form');
    const tempo={clarify:73,argument:62,reflect:67}[activity];
    const rnd=rng(seed^Math.imul(index+1,0x9e3779b1));
    const motif=Array.from({length:8},()=>Math.floor(rnd()*scale.length));
    const selected=activity==="argument"?[0,2,4,6]:[0,1,2,3,4,5,6,7];
    const second=selected[1], firstValue=motif[0];
    const tonic=styleRoots[style];
    const utoDegrees=[0,3,5,0], utoScale=[0,2,4,5,7,9,11], response=[0,2,4,1,3,5,6];
    const diatonic=d=>utoScale[d%7]+12*Math.floor(d/7);
    const pitch=(bar,j)=>{
      const idx=bar*2+j, v=motif[idx];
      if(form==="free")return tonic+12+scale[v];
      if(bar===3&&j===(activity==="argument"?0:1))return tonic+12;
      const d=utoDegrees[bar]+(bar%2===0?motif[j]:response[v]);
      return tonic+12+diatonic(d);
    };
    const vary=form==="uto"?2:second;
    const varyingValue=motif[vary];
    let signature;
    for(let attempt=0;attempt<=K;attempt++){
      motif[0]=(firstValue+attempt%7)%7;
      motif[vary]=(varyingValue+Math.floor(attempt/7))%7;
      signature=selected.map(i=>pitch(Math.floor(i/2),i%2)-12).join(",");
      if(!recent.includes(signature))break;
    }
    if(recent.includes(signature)) throw new Error("finite novelty guard exhausted");
    const shift=Math.floor(rnd()*3), notes=[];
    for(let bar=0;bar<4;bar++){
      const d=utoDegrees[bar];
      const ch=form==="uto"?[diatonic(d),diatonic(d+2),diatonic(d+4)]:chords[(bar+shift)%4];
      notes.push([bar*4,3.66,tonic+ch[0]-12,0.098,"bass"]);
      for(let j=0;j<3;j++)notes.push([4*bar+j*.36,3.40-j*.36,tonic+ch[j],.046,"pad"]);
      const count=activity==='argument'?1:2;
      for(let j=0;j<count;j++){
        notes.push([4*bar+.8+1.65*j,1.47,pitch(bar,j),j?.065:.090,"lead"]);
      }
      if(mode==="hum"&&bar!==0)
        notes.push([4*bar+1.05,2.38,tonic+ch[(bar+1)%3]+12,.048,"hum"]);
    }
    return {key:signature,recent:[...recent,signature].slice(-K),tempo,style,mode,activity,form,
            index,seconds:16*60/tempo,notes:mode==="silent"?[]:notes};
  }
  function render(p,sr=SR) {
    const out=new Float32Array(Math.ceil(p.seconds*sr));
    const harmonics={felt:[1,.28,.10,.046],glass:[1,.16,.31,.078],warm:[1,.34,.15,.055]}[p.style];
    for(const [at,beats,midi,gain,role] of p.notes){
      const start=Math.round(at*60/p.tempo*sr), len=Math.min(Math.ceil(beats*60/p.tempo*sr),out.length-start);
      const w=TAU*440*Math.pow(2,(midi-69)/12)/sr;
      const voice=role==="hum", attack=voice?.18:role==="lead"?.06:.16, rel=voice?.25:.32;
      for(let i=0;i<len;i++){
        const t=i/sr, env=Math.min(1,t/attack,(len-1-i)/sr/rel);
        if(env<=0)continue;
        let ph=w*i;
        if(voice)ph+=.19*Math.sin(TAU*4.7*t);
        const o=voice ? Math.sin(ph)*.69+Math.sin(2*ph)*.26+Math.sin(3*ph)*.17+Math.sin(4*ph)*.08
          : role==="bass" ? Math.sin(ph)+.12*Math.sin(2*ph)
          : harmonics.reduce((sum,h,j)=>sum+h*Math.sin((j+1)*ph),0);
        const decay=role==="lead"?Math.exp(-1.55*t):1;
        out[start+i]+=gain*env*decay*o;
      }
    }
    return out;
  }
  function spec(p) {
    return {L:null,M:p.notes.filter(x=>x[4]==="lead"),H:p.notes.filter(x=>x[4]==="pad"),
      R:{bpm:p.tempo,beats:16},I:{style:p.style,bass:"sine"},V:{mode:p.mode,notes:p.notes.filter(x=>x[4]==="hum")},
      A:{activity:p.activity,form:p.form,index:p.index,bass:p.notes.filter(x=>x[4]==="bass")},
      X:{sample_rate:SR,transition_seconds:FADE,renderer:"pmr-engine/1"}};
  }
  const api={next,render,spec,SR,FADE,K};
  if(typeof module!=="undefined"&&module.exports)module.exports=api;
  else root.PMR=api;
})(globalThis);
