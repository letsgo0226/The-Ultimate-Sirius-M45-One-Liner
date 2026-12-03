"use strict";
const {restore,spec}=require("./pmr-adapter.js");
const [seed="444",index="0",mode="hum"]=process.argv.slice(2);
const p=restore(Number(seed),Number(index),{style:"felt",activity:"argument",mode,form:"eme"});
process.stdout.write(JSON.stringify(spec(p),null,2)+"\n");
