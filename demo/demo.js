const el=id=>document.getElementById(id);
const scene=el('scene'), role=el('role');
let sample,index,node,turns,feedback;
function add(tag,text,cls='',parent=scene){
 const item=document.createElement(tag);
 item.textContent=text;item.className=cls;parent.append(item);return item;
}
function tab(id){
 scene.replaceChildren();
 for(const button of ['practice','study','review'])
  el(button).setAttribute('aria-pressed',String(id===button));
 el('review').disabled=!turns.length;
}
function reset(){
 sample=cases[role.selectedIndex];index=0;turns=[];feedback='';
 node=sample.cards[0].root;
 const brief=el('brief');brief.replaceChildren();
 for(const [label,value] of [[sample.name+' · CV',sample.cv],['Role',sample.job],['Interviewer',sample.profile]]){
  add('h4',label,'tag',brief);add('p',value,'',brief);
 }
 interview();
}
function interview(){
 if(index===sample.cards.length)return report();
 tab('practice');
 const card=sample.cards[index];
 add('span','Topic '+(index+1)+' / 2 · '+card.skill+' · '+card.angle,'tag');
 if(feedback)add('p',feedback,'note');
 add('h2',node.question);add('small','Choose a sample answer');
 node.choices.forEach((choice,n)=>{
  const button=add('button','');
  add('em','ABC'[n],'',button);add('span',choice.answer,'',button);
  button.onclick=()=>{
   turns.push({id:card.skill,answer:choice.answer,question:node.question,feedback:choice.feedback,rubric:card.rubric});
   feedback=choice.feedback;
   node=choice.child || sample.cards[++index]?.root;
   interview();
  };
 });
}
function study(){
 tab('study');add('span','40 minutes · '+sample.role,'tag');add('h2','Your study plan');
 for(const block of sample.study){
  add('h3',block.topic+' · '+block.minutes+' min');
  add('small',block.reason);
  const a=add('a','Read the documentation ↗');a.href=block.url;a.target='_blank';a.rel='noreferrer';
  a.style.display='block';
  add('p',block.exercise);add('p',block.review,'note');
 }
}
function report(){
 tab('review');
 const result=summarize(turns,[]);
 add('span',turns.length+' responses · '+result.topics.length+' topics','tag');
 add('h2',index===2?'Practice complete':'Progress so far');
 add('small','These counts describe cues in the chosen answers. They cannot verify technical accuracy.');
 dimensions.forEach((d,i)=>{
  add('p',d.name+' · '+result.counts[i]+' of '+result.topics.length+' topics');
  const bar=add('progress','');bar.max=result.topics.length;bar.value=result.counts[i];bar.setAttribute('aria-label',d.name);
 });
 add('h3','What to practice next');
 for(const t of result.topics)add('p',t.id+' · '+(t.missing[0]?.drill||t.last.rubric),'note');
 const history=add('details','');add('summary','Review answers and feedback','',history);
 for(const t of turns){add('h4',t.question,'',history);add('p',t.answer,'',history);add('p',t.feedback,'note',history)}
 add('button',index===2?'Try another round':'Continue interview','primary').onclick=index===2?reset:interview;
}
cases.forEach(c=>role.add(new Option(c.role)));
role.onchange=el('restart').onclick=reset;
el('practice').onclick=interview;el('study').onclick=study;el('review').onclick=report;
if(matchMedia('(max-width:750px)').matches)el('context').open=false;
reset();
