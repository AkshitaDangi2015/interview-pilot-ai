(() => {
 const byId=id=>document.getElementById(id);
 const box=document.createElement('div');
 box.className='lesson';
 box.innerHTML=`<b>Lite AI · Optional</b>
 <p>Find related passages in your CV and job description with MiniLM. The first download is 34.5 MB. Only model assets are cached. Matching runs in this browser. Normal analysis still uses the local FastAPI server.</p>
 <button type="button" id="loadLite">Enable Lite AI</button>
 <button type="button" hidden id="stopLite">Unload</button>
 <button type="button" id="deleteLite">Delete model cache</button>
 <p role="status" id="liteStatus">Basic mode · No model loaded</p>`;
 byId('includeSchedule').closest('p').before(box);
 const load=byId('loadLite'),stop=byId('stopLite'),erase=byId('deleteLite'),status=byId('liteStatus');
 const panel=document.createElement('div');
 panel.id='matches';panel.hidden=true;panel.setAttribute('aria-live','polite');
 byId('topics').after(panel);
 const cacheName='interviewpilot-minilm-v1';
 let worker=null,ready=false,started=0,cacheLabel='';
 function clear(){panel.hidden=true;panel.replaceChildren()}
 function unload(message){
   worker?.terminate();worker=null;ready=false;
   load.hidden=false;stop.hidden=true;clear();
   status.textContent=message;
 }
 function failure(){unload('Lite AI could not run. Basic mode is available. Run bash scripts/setup-lite.sh and check browser support.')}
 stop.onclick=()=>unload('Basic mode · Worker stopped. Cached files can be reused.');
 erase.onclick=async()=>{
   unload('Deleting cached assets…');load.disabled=erase.disabled=true;
   try{await caches.delete(cacheName);status.textContent='Model cache cleared · Basic mode'}
   catch{status.textContent='Cache unavailable. Clear site data in browser settings.'}
   finally{load.disabled=erase.disabled=false}
 };
 function show(data){
   clear();panel.hidden=false;
   const title=document.createElement('h3');
   title.textContent='Related CV excerpts · MiniLM';panel.append(title);
   const desc=document.createElement('p');
   desc.textContent=(data.results.length?'Review these links before claiming a skill. Similarity does not prove experience.':'No close passages found. Review the documents manually.')+
      (data.limited?' Checked up to 40 CV excerpts and 12 job excerpts.':'');
   panel.append(desc);
   for(const hit of data.results){
     const card=document.createElement('div');card.className='lesson';
     for(const [label,value] of [['Job',hit.query],['CV',hit.excerpt]]){
       const line=document.createElement('p'),tag=document.createElement('b');
       tag.textContent=label+' · ';line.append(tag,value);card.append(line);
     }
     const cue=document.createElement('small');
     cue.textContent='Practice explaining where your experience transfers and what you would still need to learn.';
     card.append(cue);panel.append(card);
   }
 }
 function compare(){
   clear();if(!ready)return;
   const cv=byId('cv').value.trim(),job=byId('job').value.trim();
   if(!cv||!job)return;
   ready=false;started=performance.now();panel.hidden=false;panel.textContent='Comparing passages on this device…';
   worker.postMessage({cv,job});
 }
 load.onclick=()=>{
   if(!window.Worker||!window.WebAssembly||!window.isSecureContext)return failure();
   load.hidden=true;stop.hidden=false;stop.textContent='Cancel';
   status.textContent='Starting Lite AI…';started=performance.now();
   try{
    const active=new Worker('lite/worker.js');worker=active;
    active.onerror=()=>{if(worker===active)failure()};
    active.onmessage=({data})=>{
      if(worker!==active)return;
      if(data.error)return failure();
      if(data.status){status.textContent=data.status;return}
      ready=true;stop.textContent='Unload';
      if(data.ready){
        cacheLabel=data.cached?'cached':'memory only';
        status.textContent='MiniLM ready · '+cacheLabel+' · Analyze topics to compare';
        if(!byId('results').hidden)compare();
      }else{
        status.textContent='MiniLM ready · '+cacheLabel+' · Compared in '+Math.round(performance.now()-started)+' ms';
        show(data);
      }
    };
    active.postMessage({start:true});
   }catch{failure()}
 };
 function invalidate(){
   clear();
   if(worker&&!ready)unload('Inputs changed · Enable Lite AI again to compare.');
 }
 for(const id of ['cv','job'])byId(id).addEventListener('input',invalidate);
 for(const file of document.querySelectorAll('[data-field]'))file.addEventListener('change',invalidate);
 byId('setup').addEventListener('reset',()=>unload('Session cleared · Cached assets retained if available.'));
 window.compareLite=compare;
})();
