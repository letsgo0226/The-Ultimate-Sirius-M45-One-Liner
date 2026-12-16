// Run the unmodified inline script using a minimal DOM adapter.
import {readFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
import {webcrypto} from 'node:crypto'
import vm from 'node:vm'
import {execFileSync} from 'node:child_process'
const source=readFileSync('CSV-Review.html','utf8').split('<script>')[1].split('</script>')[0]
class Element {
  constructor(){this.files=[];this.children=[]}
  append(x){this.children.push(x)}
  replaceChildren(){this.children=[]}
  click(){}
}
const nodes=new Map(), document={getElementById(k){if(!nodes.has(k)) nodes.set(k,new Element());return nodes.get(k)},documentElement:{},querySelectorAll:()=>[],createElement:()=>new Element(),createDocumentFragment:()=>new Element()}
const env=vm.createContext({document,crypto:webcrypto,TextEncoder,TextDecoder,URL,Blob,setTimeout})
const run=s=>vm.runInContext(s,env,{timeout:4000})
run(source)
const sample=readFileSync('rows.csv'),bad=readFileSync('claims.csv'),clean=readFileSync('corrected.csv')
const file=b=>({size:b.length,arrayBuffer:async()=>b})
async function compare(a,b){
 nodes.get('rows').files=[file(a)];nodes.get('claims').files=[file(b)]
 await run('example=false;run()')
 return run('receipt')
}
for(let language of [true,false]){
 env.en=language;await run('english=en;example=true;run()')
 const demo=run('receipt')
 assert.equal(Object.keys(JSON.parse(demo).exceptions).length,3)
 assert.equal(await compare(sample,bad),demo)
 for(const [a,b] of [[sample,bad],[sample,clean],[Buffer.from('\ufeff'+sample.toString().replaceAll('\n','\r\n')),clean],[Buffer.from('id,group,cents\n'+Array.from({length:5000},(_,i)=>'A'+i+',B,9999999999\n').join('')),bad]]){
  const raw=await compare(a,b)
  execFileSync('python3',['-I','-c',`import sys,base64,tempfile,pathlib,json,runpy
with tempfile.TemporaryDirectory() as d:
 p=[pathlib.Path(d)/str(i) for i in range(3)]
 for f,x in zip(p,json.load(sys.stdin)):f.write_bytes(base64.b64decode(x))
 runpy.run_path('customer_check.py')['verify'](p)`],{input:JSON.stringify([a,b,Buffer.from(raw)].map(x=>x.toString('base64')))})
 }
 for(const a of [Buffer.alloc(250001),Buffer.from([255]),...['X','A,B,01','A,B,-0','A,B,1\nA,B,1','=A,B,1','A,B,1\n'.repeat(5001)].map(s=>Buffer.from('id,group,cents\n'+s))]){
  assert.equal(await compare(a,clean),null)
  assert.equal(nodes.get('status').className,'bad')
  assert.equal(nodes.get('save').disabled,true)
 }
 assert.match(nodes.get('status').textContent,language?/records/:/筆/)
}
console.log('Node DOM adapter passed: two languages, eight independent SQLite comparisons and sixteen rejected inputs')
