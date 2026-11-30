const el=id=>document.getElementById(id);
async function start(){
 const session=await (await fetch("/api/session")).json();
 el("date").value=session.today;
 for(const model of (await (await fetch("/api/models")).json()).models)el("model").add(new Option(model,model));
 const preferred=session.model||"qwen2.5:7b-instruct-q4_K_M";
 if(Array.from(el("model").options).some(o=>o.value===preferred))el("model").value=preferred;
 async function api(op,ticket){
  const body=Object.fromEntries(["label","text","date","question","model"].map(id=>[id,el(id).value]));
  const resp=await fetch("/api/v6-practice",{method:"POST",headers:{"Content-Type":"application/json","X-Workspace-Token":session.token},body:JSON.stringify({...body,op,ticket,authorized:el("authorized").checked})});
  const r=await resp.json(); if(!resp.ok)throw Error(r.error); return r;
 }
 async function refresh(){
  el("pending").replaceChildren();
  for(const p of (await api("pending")).pending){
   const row=document.createElement("p"); row.textContent=[p.action,p.label,p.value,p.start,p.latest_confirmed_value&&"Previously: "+p.latest_confirmed_value].filter(Boolean).join(" · ");
   for(const op of ["approve","reject"]){const b=document.createElement("button");b.textContent=op;b.onclick=()=>act(op,p.id);row.append(" ",b);}
   el("pending").append(row);
  }
 }
 async function act(op,ticket){
  try{el("status").textContent="Working…";const r=await api(op,ticket);
   if(op==="history")el("history").textContent=r.evidence.map(x=>x.start+" · "+x.value).join("\n")||"No permitted history.";
   if(op==="ask"){
    el("retrieved").textContent=r.retrieved.map(x=>[r.citations.includes(x.id)?"Cited":"Retrieved",x.text,"effective "+x.effective,"observed "+x.observed,x.source].join(" · ")).join("\n")||"No eligible passage.";
    el("answer").textContent=r.answer||"Insufficient evidence.";
   }
   if(op==="approve"){el("history").textContent="";el("retrieved").textContent="";el("answer").textContent="";}
   await refresh();el("status").textContent=r.state||r.status||"Complete";
  }catch(e){el("status").textContent=e.message;}
 }
 await refresh();
 for(const b of document.querySelectorAll("[data-op]")){
   b.onclick=()=>act(b.dataset.op);
   b.disabled=false;
 }
}
start().catch(e=>el("status").textContent=e.message);
