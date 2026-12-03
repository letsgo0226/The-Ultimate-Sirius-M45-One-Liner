"use strict";
/* Reuse the sibling PMR DOM/Web Audio fake against the EME single-file build. */
const {readFileSync}=require("node:fs"), {join}=require("node:path"), vm=require("node:vm");
const old=readFileSync(join(__dirname,"../pmr/test-ui-logic.js"),"utf8");
if(!old.includes('form:element("free")')||!old.includes('"/PMR-Reading-Room.html"'))throw Error("PMR mock interface changed");
const adapted=old.replace('form:element("free")','form:element("eme")')
 .replace('"/PMR-Reading-Room.html"','"/EME-PMR-Reading-Room.html"')
 .replace('assert.equal(get("count").textContent,"3");\n  get("mode").value="silent";',
          'assert.equal(get("count").textContent,"3");\n  assert.ok(ev("recent.length")>0);\n  get("mode").value="silent";');
vm.runInNewContext(adapted,{require,__dirname,console,process,ArrayBuffer});
