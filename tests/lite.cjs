const {chromium}=require('playwright'),assert=require('assert');
(async()=>{const b=await chromium.launch({headless:true});
try{
const ctx=await b.newContext(),p=await ctx.newPage(), requests=[];
ctx.on('request',r=>requests.push([r.method(),r.url()]));
p.on('pageerror',console.error);p.setDefaultTimeout(30000);
await p.goto('http://127.0.0.1:8137');
assert(!requests.some(r=>r[1].includes('/lite/')));
for(const stage of ['cold','warm']){
const start=Date.now();await p.click('#loadLite');await p.waitForFunction(()=>document.querySelector('#liteStatus').textContent.includes('MiniLM ready'));
console.log(stage,Date.now()-start,await p.innerText('#liteStatus'));
if(stage==='cold'){
 await p.fill('#cv','Designed dashboards using SQL for a sales team. Built a containerized inference service.');
 await p.fill('#job','Deploy machine learning models using Docker.');
 const before=requests.length;
 await p.click('#submitBtn');await p.waitForSelector('#matches .lesson');
 console.log(await p.innerText('#liteStatus'),await p.innerText('#matches'));
 assert.match(await p.innerText('#matches'),/containerized/);assert.deepEqual(requests.slice(before).map(r=>r[0]),["POST"]);
 await p.click('#stopLite');await p.reload();
}}
assert.equal(requests.filter(r=>r[1].includes('model.onnx')).length,1);
assert(requests.every(([m,url])=>url.startsWith('http://127.0.0.1:8137/')));
await p.click('#deleteLite');await p.waitForFunction(()=>document.querySelector('#liteStatus').textContent.includes('cache cleared'));
assert.equal(await p.evaluate(()=>caches.has('interviewpilot-minilm-v1')),false);console.log('PASS')
}finally{await b.close()}})()
