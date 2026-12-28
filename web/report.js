// Browser-only analysis. Each topic counts once regardless of follow-up count.
const dimensions = [
  {
    name: 'Technical reasoning',
    cue: 'a rationale or trade-off',
    matches: text => /\b(because|so that|instead of|trade[- ]?offs?|compared (with|to)|rather than|due to|in order to)\b/i.test(text),
    drill: 'Compare two approaches and explain which constraint drove your choice.'
  },
  {
    name: 'Communication clarity',
    cue: 'a sequence or concise multi-sentence explanation',
    matches(text) {
      const sentences = text.split(/[.!?]+(?:\s+|$)/).filter(s=>s.trim());
      const lengths = sentences.map(s=>s.trim().split(/\s+/).length);
      return lengths.every(n=>n<=30) && (
        lengths.filter(n=>n>=4).length>=2 ||
        /\b(first|initially)\b.+\b(then|next|finally)\b/is.test(text)
      );
    },
    drill: 'Give a 60-second response in three parts. State the problem, your action and the result.'
  },
  {
    name: 'Supporting evidence',
    cue: 'a measurement or observed result',
    matches: text => /\d\s*(%|ms\b|seconds?\b|requests?\b|samples?\b|examples?\b)|\b(measured|observed|verified|benchmarked|reduced|increased|improved)\b.{3,}/i.test(text),
    drill: 'Describe a baseline, how you checked the outcome and what changed. If you have no data, propose a test.'
  }
];

function summarize(turns, skipped) {
  const groups = new Map();
  for (const turn of turns) {
    if (!groups.has(turn.id)) groups.set(turn.id, []);
    groups.get(turn.id).push(turn);
  }
  const topics = [...groups].map(([id, entries])=>{
    const checks = dimensions.map(d=>entries.find(t=>d.matches(t.answer)));
    return {id, checks, missing:dimensions.filter((_,i)=>!checks[i]), last:entries.at(-1)};
  });
  const counts = dimensions.map((_,i)=>topics.filter(t=>t.checks[i]).length);
  return {topics, counts, skipped:[...skipped].filter(id=>!groups.has(id)),
          priorities:topics.filter(t=>t.missing.length)
            .sort((a,b)=>b.missing.length-a.missing.length).slice(0,3)};
}

if (typeof module !== 'undefined') module.exports = {summarize};
