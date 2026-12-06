// Research-only replay. Node.js standard library; no network, model calls or writes.
// Usage: node scripts/research_optional_budget.cjs [repository root]
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
function audit(rows,replay){
  const n=rows.length, ev=replay.ev, cap=Math.floor(n/3);
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  check(n>0&&ev.length===n&&ev.every(Number.isFinite),"invalid score vector");
  const rewards=rows.map(r=>{
    check(Array.isArray(r.gold)&&r.gold.length>0&&typeof r.base==="string"&&typeof r.alternate==="string","invalid row");
    check(typeof r.valid==="boolean"&&(r.valid||r.alternate===r.base),"invalid inference must retain base");
    check(Number.isSafeInteger(r.input)&&r.input>=0&&Number.isSafeInteger(r.output)&&r.output>=0,"invalid token cost");
    return Number(r.gold.includes(r.alternate))-Number(r.gold.includes(r.base));
  });
  const base=rows.reduce((s,r)=>s+Number(r.gold.includes(r.base)),0);
  function summarize(ids){
    check(new Set(ids).size===ids.length&&ids.every(i=>Number.isInteger(i)&&i>=0&&i<n),"invalid schedule");
    const gains=ids.filter(i=>rewards[i]===1).length,harms=ids.filter(i=>rewards[i]===-1).length;
    const tokens = ids.reduce((sum, i) => sum + rows[i].input + rows[i].output, 0);
    check(Number.isSafeInteger(tokens), "token total overflow");
    return {calls:ids.length,correct:base+gains-harms,gains,harms,tokens,ids};
  }
  function randomExact(k,net){
    // count all equally likely size-k subsets, conditional on observed finite cohort.
    const dp=Array.from({length:k+1},()=>new Map());dp[0].set(0,1);
    for(const r of rewards)for(let j=k;j>0;j--)for(const [v,c] of dp[j-1])dp[j].set(v+r,(dp[j].get(v+r)||0)+c);
    const dist=[...dp[k]].sort((a,b)=>a[0]-b[0]);
    const total=dist.reduce((s,[,c])=>s+c,0);
    check(Number.isSafeInteger(total)&&total>0,"count overflow");
    const prob=f=>dist.reduce((s,[v,c])=>s+(f(v)?c:0),0)/total;
    return {expected_net:k*rewards.reduce((s,x)=>s+x,0)/n,prob_improve:prob(v=>v>0),prob_harm:prob(v=>v<0),prob_at_least_observed:prob(v=>v>=net),min_net:dist[0][0],max_net:dist.at(-1)[0],subsets:total};
  }
  const ids=Array.from({length:n},(_,i)=>i);
  const fixed={};
  for(const name of ["zero","all","random","earliest","margin","batch","sequential","downstream"]){
    const s=summarize(replay.schedules[name]);
    const required = name === "all" ? n : name === "zero" ? 0 : cap;
    check(s.calls === required, "incorrect archived budget " + name);
    const ref=replay.policies[name];
    check(s.correct===ref.correct&&s.calls===ref.calls&&s.gains===ref.gains&&s.harms===ref.harms&&s.tokens===ref.input+ref.output,"archive mismatch "+name);
    fixed[name]=s;
  }
  const positive=ids.filter(i=>ev[i]>0);
  const quotaFree=summarize(positive.slice(0,cap));
  const clipped=summarize(replay.schedules.sequential.filter(i=>ev[i]>0));
  const negativeForced=replay.schedules.sequential.filter(i=>ev[i]<=0);
  return {n,cap,base,positive_scores:positive.length,cohort_rewards:{gains:rewards.filter(x=>x===1).length,harms:rewards.filter(x=>x===-1).length},fixed,positive_only:quotaFree,clipped_sequential:clipped,nonpositive_sequential:summarize(negativeForced),random_matched_cap:randomExact(cap,fixed.sequential.correct-base),random_matched_positive:randomExact(quotaFree.calls,quotaFree.correct-base),oracle_at_most_cap:base+Math.min(cap,rewards.filter(x=>x===1).length)};
}
const root=process.argv[2]||'.';
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'research/optional_budget_audit/results.json'), 'utf8'));
function read(p) {
  const content = fs.readFileSync(path.join(root, p), 'utf8').replace(/\r\n/g, '\n');
  const header = 'blob ' + Buffer.byteLength(content) + '\0';
  const blob = crypto.createHash('sha1').update(header).update(content).digest('hex');
  if (manifest.inputs.find(entry => entry.path === p)?.blob !== blob) {
    throw Error('Input differs from frozen Git blob: ' + p);
  }
  return JSON.parse(content);
}
const r=read('research/source_interventions/requests.json');
const t=read('research/source_interventions/transfer.json');
const w=read('research/source_interventions/werkzeug.json');
console.log(JSON.stringify({requests:audit(r.rows,t),werkzeug:audit(w.data.rows,w.transfer)},null,2));
