const test=require('node:test');
const assert=require('node:assert/strict');
const {summarize}=require('../web/report.js');

test('skips do not lower counts',()=>{
 const result=summarize([],['SQL']);
 assert.deepEqual(result.counts,[0,0,0]);
 assert.deepEqual(result.skipped,['SQL']);
 assert.equal(result.priorities.length,0);
});
test('combine follow-ups and link specific responses',()=>{
 const result=summarize([{id:'SQL',answer:'I chose a join because the keys were unique.'},
 {id:'SQL',answer:'First I measured latency. Then I reduced it by 30%.'}],['SQL']);
 assert.deepEqual(result.counts,[1,1,1]);
 assert.equal(result.topics.length,1);
 assert.equal(result.skipped.length,0);
 assert.match(result.topics[0].checks[2].answer,/30%/);
});
test('prioritize missing cues and ignore bare version numbers',()=>{
 const result=summarize([{id:'Python',answer:'I chose Python because I needed a prototype.'},
 {id:'SQL',answer:'SQL Server 2022'}],[]);
 assert.equal(result.priorities[0].id,'SQL');
 assert.equal(result.counts[2],0);
});
