importScripts('ort.wasm.min.js');
const CACHE = 'interviewpilot-minilm-v1';
const TOTAL = 34450100;
let session, vocab, bytes = 0, cached = true;

async function asset(path, digest) {
  const url = new URL(path, self.location).href;
  let cache, value;
  try {
    cache = await caches.open(CACHE);
    value = await (await cache.match(url))?.arrayBuffer();
  } catch { cached = false; }
  const fresh = !value;
  if (fresh) {
    const response = await fetch(url, {cache:'no-store', redirect:'error'});
    if (!response.ok) throw Error('Asset unavailable');
    const parts = [];
    const reader=response.body.getReader();
    while(true){
      const {done,value:chunk}=await reader.read();
      if(done)break;
      parts.push(chunk);bytes+=chunk.length;
      postMessage({status:'Loading MiniLM · '+Math.min(100,Math.round(bytes/TOTAL*100))+'%'});
    }
    value = await new Blob(parts).arrayBuffer();
  } else bytes += value.byteLength;
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', value));
  if (Array.from(hash, n=>n.toString(16).padStart(2,'0')).join('') !== digest) {
    await cache?.delete(url);
    throw Error('Invalid asset');
  }
  if (fresh) {
    try { if (cache) await cache.put(url, new Response(value)); else cached=false; }
    catch { cached=false; }
  }
  return value;
}

async function start(){
  const model = await asset('model.onnx','afdb6f1a0e45b715d0bb9b11772f032c399babd23bfc31fed1c170afc848bdb1');
  const wasm = await asset('engine.wasm','207d02be4591c156b0a98f024f3d58005b5b04c92274d759fb390338c63559ea');
  const words = await asset('vocab.txt','07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3');
  vocab=new Map(new TextDecoder().decode(words).split(/\r?\n/).map((w,i)=>[w,i]));
  ort.env.wasm.numThreads=1;
  ort.env.wasm.wasmPaths={mjs:new URL('engine.js',self.location).href};
  ort.env.wasm.wasmBinary=new Uint8Array(wasm);
  session=await ort.InferenceSession.create(new Uint8Array(model),{executionProviders:['wasm']});
  await embed('model ready');
  postMessage({ready:true,cached,bytes});
}

// Uncased BERT WordPiece with a bounded sequence for short English excerpts.
function tokens(text){
  const words=text.toLowerCase().normalize('NFD').replace(/\p{Mn}/gu,'')
    .match(/[\p{L}\p{N}]+|[^\s]/gu)||[];
  const result=[101];
  for(const word of words){
    const pieces=[];
    let i=0;
    while(i<word.length){
      let end=Math.min(word.length,i+100),id;
      while(end>i){
        id=vocab.get((i?'##':'')+word.slice(i,end));
        if(id!==undefined)break;
        end--;
      }
      if(id===undefined){pieces.splice(0,pieces.length,100);break}
      pieces.push(id);i=end;
    }
    result.push(...pieces);
    if(result.length>=95)break;
  }
  return result.slice(0,95).concat(102);
}

async function embed(text){
  const ids=tokens(text), n=ids.length;
  const feeds={};
  for(const name of session.inputNames){
    const data=name==='input_ids'?ids:ids.map(()=>name==='attention_mask'?1:0);
    feeds[name]=new ort.Tensor('int64',BigInt64Array.from(data,BigInt),[1,n]);
  }
  const output=await session.run(feeds);
  const vectors=output.last_hidden_state.data;
  const v=new Float32Array(384);
  for(let i=0;i<vectors.length;i++)v[i%384]+=vectors[i];
  const norm=Math.hypot(...v)||1;
  return v.map(x=>x/norm);
}

function chunks(text){
  const lines=text.split(/\n+|(?<=[.!?])\s+/).map(s=>s.trim()).filter(s=>s.length>=8);
  const parts=[];
  for(const line of lines){
    const words=line.split(/\s+/);
    for(let i=0;i<words.length;i+=45)parts.push(words.slice(i,i+45).join(' '));
  }
  return [...new Set(parts)];
}

async function match({cv,job}){
  const evidence=chunks(cv), needs=chunks(job);
  const excerpts=evidence.slice(0,40);
  const queries=needs.sort((a,b)=>Number(/required|must|experience|skills|ability|develop|build/i.test(b))-Number(/required|must|experience|skills|ability|develop|build/i.test(a))).slice(0,12);
  const vectors=[];
  let step=0;
  async function encode(s){
    postMessage({status:'Comparing excerpts · '+(++step)+' / '+(excerpts.length+queries.length)});
    return embed(s);
  }
  for(const text of excerpts)vectors.push(await encode(text));
  const results=[];
  for(const query of queries){
    const q=await encode(query);
    const scores=vectors.map(v=>v.reduce((sum,num,i)=>sum+num*q[i],0));
    const score=Math.max(...scores);
    if(score>=0.32)results.push({query,excerpt:excerpts[scores.indexOf(score)],score});
  }
  postMessage({results:results.sort((a,b)=>b.score-a.score).slice(0,5),
    limited:evidence.length>40||needs.length>12});
}

self.onmessage=async e=>{
  try{if(e.data.start)await start();else await match(e.data)}
  catch(err){postMessage({error:true});console.warn('Lite AI operation failed',err.name)}
};
