window.addEventListener("hashchange",()=>{if(location.hash)location.reload();});
const by = id => document.getElementById(id);
const key = location.hash.slice(1) || sessionStorage.getItem("deskSession") || "";
if (location.hash) { sessionStorage.setItem("deskSession", key); history.replaceState(null,"","/"); }
async function api(op,fields={}) {
  const reply=await fetch("/desk",{method:"POST",headers:{"Authorization":"Bearer "+key,"Content-Type":"application/json"},body:JSON.stringify({op,...fields})});
  const result=await reply.json(); if(!reply.ok)throw Error(result.error); return result;
}
function add(parent,tag,text){const node=document.createElement(tag);node.textContent=text;parent.append(node);return node;}
function click(node,fn){node.onclick=async()=>{node.disabled=true;by("notice").textContent="";try{await fn();}catch(err){by("notice").textContent=err.message;}finally{node.disabled=false;}};}
const sections=[...document.querySelectorAll("main section")];
function go(id){for(const s of sections)s.hidden=s.id!==id;for(const n of document.querySelector("nav").children)n.setAttribute("aria-current",n.textContent===id?"page":"false");by("notice").textContent="";if(id==="Memory")refresh().catch(e=>by("notice").textContent=e.message);}
for(const s of sections)click(add(document.querySelector("nav"),"button",s.id),()=>go(s.id));
for(const n of document.querySelectorAll("[data-go]"))click(n,()=>go(n.dataset.go));
async function refresh(){const res=await api("pending");by("pending").replaceChildren();for(const p of res.pending){
  const a=add(by("pending"),"article","");add(a,"strong",p.action+" · "+p.label);add(a,"p",p.value||"Forget all versions");if(p.start)add(a,"p",[p.kind,p.start,p.end,p.source].filter(Boolean).join(" � "));if(p.latest_confirmed_value)add(a,"p","Latest saved value: "+p.latest_confirmed_value);
  for(const decision of ["approve","reject"])click(add(a,"button",decision),async()=>{const result=await api(decision,{ticket:p.id});by("notice").textContent=result.state;for(const id of ["versions","choices","reply"])by(id).replaceChildren();await refresh();});
}if(!res.pending.length)by("pending").textContent="No pending proposals.";}
by("kind").onchange=()=>{by("untilLabel").hidden=by("kind").value!=="temporary";};
for(const n of document.querySelectorAll("[data-op]"))click(n,async()=>{await api(n.dataset.op,{label:by("label").value.trim(),date:by("effective").value,text:by("passage").value.trim(),kind:by("kind").value,expires:by("kind").value==="temporary"?by("until").value:null,authorized:true});await refresh();});
click(by("send"),async()=>{const r=await api("chat",{question:by("question").value,date:by("day").value,memory:by("enabled").checked,use_values:by("useValues").checked,model:by("model").value});by("reply").replaceChildren();add(by("reply"),"strong",r.answer);add(by("reply"),"p",r.reason);for(const f of r.evidence)add(by("reply"),"p",f.label+" · "+f.value+" · effective "+f.start+" · "+f.source);});
async function versions(){const r=await api("history",{label:by("historyLabel").value.trim()});by("versions").replaceChildren();for(const f of r.evidence)add(by("versions"),"p",f.start+" → "+(f.end||"current")+" · "+f.value+" · recorded "+f.observed+" · "+f.source);if(!r.evidence.length)by("versions").textContent="No permitted versions.";return r;}
click(by("history"),versions);
click(by("export"),async()=>{const r=await versions();const url=URL.createObjectURL(new Blob([JSON.stringify(r.evidence,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download="reviewed-history.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
click(by("pair"),async()=>{by("code").textContent=(await api("pair")).code;});
let selectedLabel;
click(by("loadShare"),async()=>{selectedLabel=by("shareLabel").value.trim();const r=await api("history",{label:selectedLabel});by("choices").replaceChildren();for(const f of r.evidence){const l=add(by("choices"),"label","");const check=document.createElement("input");check.type="checkbox";check.value=f.id;l.append(check,document.createTextNode(f.start+" · "+f.value));}});
click(by("grant"),async()=>{if(selectedLabel!==by("shareLabel").value.trim())throw Error("Load versions for this label first.");const ids=[...by("choices").querySelectorAll(":checked")].map(c=>c.value);const r=await api("share",{label:selectedLabel,client:by("client").value,ids});by("notice").textContent=r.status;});
click(by("backup"),async()=>{by("snapshot").value=(await api("backup")).backup;by("notice").textContent="Protected snapshot saved in the practice folder.";});
click(by("restore"),async()=>{by("recovery").textContent="Recovered to "+(await api("restore",{backup:by("snapshot").value})).restored;});
go("Overview");
api("status").then(r=>{by("connection").textContent="Protected fictional profile connected · "+r.models.length+" installed local models";by("day").value=by("effective").value=r.date;by("lab").href=r.lab;by("sdk").textContent=r.mcp_ready?"MCP SDK available in this service.":"For MCP, install requirements-mcp.txt in .rc-env and restart the launcher.";for(const m of r.models)by("model").add(new Option(m,m));if(!r.models.length)by("model").add(new Option("Start Ollama and reload",""));}).catch(e=>by("connection").textContent=e.message);
