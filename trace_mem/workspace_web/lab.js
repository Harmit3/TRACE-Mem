const el = id => document.getElementById(id);
function line(parent, tag, value) {
  const node = document.createElement(tag);
  node.textContent = value;
  parent.append(node);
  return node;
}
function table(parent, headers, rows) {
  const t = document.createElement("table");
  parent.append(t);
  for (const [i, row] of [headers, ...rows].entries()) {
    const tr = t.insertRow();
    for (const cell of row) line(tr, i ? "td" : "th", cell);
  }
}
async function start() {
  if (el("bench")) {
    const data = await (await fetch("/api/lab-results")).json();
    for (const study of data) {
      const card = document.createElement("article");
      el("bench").append(card);
      line(card,"h2",study.name);
      line(card,"p",study.note);
      table(card, study.headers, study.rows);
    }
    return;
  }
  const models = (await (await fetch("/api/models")).json()).models;
  for (const tag of models) el("model").add(new Option(tag,tag));
  if ((await (await fetch("/api/session")).json()).v6) {
    if(models.includes("qwen2.5:7b-instruct-q4_K_M"))el("model").value="qwen2.5:7b-instruct-q4_K_M";
    el("mode").add(new Option("V6 · concise cited answer","v6"));
    el("mode").add(new Option("V7 experimental context","v7"));
    el("mode").add(new Option("V7 comparison with memory off","v7-off"));
    const link=document.createElement("a"); link.href="/practice-v6"; link.textContent="Persistent practice";
    document.querySelector("nav").append(link);
  }
  if (!models.length) el("status").textContent="Start local Ollama with an installed model, then reload.";
  el("task").onchange = () => { el("custom").hidden = el("task").value !== "custom"; };
  let report;
  el("run").onsubmit = async event => {
    event.preventDefault();
    const data = Object.fromEntries(["model","mode","task","horizon","question"].map(k=>[k,el(k).value]));
    data.count=Number(el("count").value); data.seed=Number(el("seed").value);
    data.approved=el("approved").checked; data.message=data.task==="custom"?el("message").value:"";
    const expected = data.task==="custom"?el("expected").value.trim():"";
    el("go").disabled=true; el("results").hidden=true;
    el("status").textContent="Running locally…";
    try {
      const session=await (await fetch("/api/session")).json();
      const reply=await fetch("/api/lab-run",{method:"POST",headers:{"Content-Type":"application/json","X-Workspace-Token":session.token},body:JSON.stringify(data)});
      const result=await reply.json();
      if(!reply.ok)throw new Error(result.error||"Experiment failed");
      if(expected){
        const normalize = s => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu," ").trim();
        result.expected=expected;
        result.passed=["v6","v7","v7-off"].includes(data.mode) ? normalize(result.answer)===normalize(expected) : result.answer.toLowerCase().includes(expected.toLowerCase());
      }
      report={settings:data,...result};
      el("out").replaceChildren(); el("timeline").replaceChildren();
      const out=el("out");
      line(out,"h3",result.question);
      line(out,"p","Model answer · "+result.answer);
      line(out,"p","Expected · "+(result.expected??(data.task==="custom"?"Unscored":"Abstain"))+" · "+(result.passed===null?"Unscored":result.passed?"Pass":"Fail"));
      line(out,"p",result.usage.input_tokens+" input tokens · "+result.usage.output_tokens+" output tokens · "+result.elapsedMs+" ms total · "+result.retrievalMs+" ms retrieval · "+result.storageBytes+" database bytes");
      line(out,"p",result.messages+" original messages / "+result.historyBytes+" stored text bytes");
      line(out,"h3","Evidence at "+result.questionDate);
      line(out,"p",result.selection+". "+result.eligible+" messages eligible; "+result.included.length+" fit the selected context. A subtotal covers only counted entries.");
      for(const e of result.included)line(out,"p",e.id+" · "+(e.cited?"Cited · ":"")+e.message+(e.reason?" ("+e.reason+")":""));
      for(const e of result.timeline)line(el("timeline"),"p","#"+e.order+" · "+e.message+" · observed "+e.observed+" · effective "+e.effective+(e.end?" until "+e.end:"")+" · "+(e.eligible?"eligible":"excluded by date or forgetting")+" · rules: "+(e.rules.join(", ")||"no selection"));
      el("results").hidden=false;el("status").textContent="Complete";
      el("results").scrollIntoView({behavior:"smooth"});
    }catch(error){el("status").textContent=error.message;}
    finally{el("go").disabled=false;}
  };
  el("export").onclick=()=>{
    const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:"application/json"}));
    const a=document.createElement("a");a.href=url;a.download="fictional-memory-experiment.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),500);
  };
}
start().catch(e=>line(document.querySelector("main"),"p",e.message));
