const el=id=>document.getElementById(id);
const sites=["chatgpt.com","claude.ai","chat.deepseek.com","gemini.google.com"];
let reviewed=null,revision=0;
const day=new Date();
el("date").value=new Date(day-day.getTimezoneOffset()*60000).toISOString().slice(0,10);
function reset(choices=true){
  ++revision;reviewed=null;el("draft").textContent="";el("size").textContent="";
  el("insert").disabled=el("copy").disabled=true;
  if(choices)el("choices").replaceChildren();
}
function scope(){return {site:el("site").value,project:el("project").value.trim(),date:el("date").value,question:el("question").value.trim()};}
async function api(op,fields){
  const {code}=await chrome.storage.session.get("code");
  if(!code)throw Error("Open the memory desk and pair the bridge first.");
  const r=await fetch("http://127.0.0.1:38761/owner",{method:"POST",redirect:"error",credentials:"omit",
    headers:{"Content-Type":"application/json","Authorization":"Bearer "+code},body:JSON.stringify({op,...fields})});
  if(!r.ok)throw Error("Request declined. Check pairing, project, date and source grants.");
  return r.json();
}
function listen(id,fn){el(id).onclick=async()=>{try{await fn();}catch(e){reset();el("status").textContent=e.message;}};}
function originPattern(){return "https://"+scope().site+"/*";}
listen("allow",async()=>{
  const ok=await chrome.permissions.request({origins:[originPattern()]});
  el("status").textContent=ok?"Composer access enabled":"Composer access declined";
});
listen("remove",async()=>{await chrome.permissions.remove({origins:[originPattern()]});el("capture").checked=false;reset();el("status").textContent="Composer access removed";});
for(const id of ["site","project","question","date","enabled"])el(id).oninput=()=>{
  if(id==="site"||id==="project"){el("capture").checked=false;el("enabled").checked=false;}
  reset();
};
listen("find",async()=>{
  reset();
  if(!el("enabled").checked)throw Error("Turn memory on to retrieve passages.");
  const rev=revision,{evidence}=await api("candidates",scope());
  if(rev!==revision)return;
  for(const r of evidence){
    const label=document.createElement("label"),box=document.createElement("input");
    box.type="checkbox";box.value=r.id;box.onchange=()=>reset(false);
    label.append(box," "+r.label+" · "+r.value+" ("+r.start+" – "+(r.end||"current")+")");
    el("choices").append(label);
  }
  el("status").textContent=evidence.length?"Select the passages to include.":"No matching authorized passages.";
});
async function compose(){
  const s=scope();
  if(!s.question)throw Error("Enter a question.");
  if(!el("enabled").checked)return s.question;
  const ids=Array.from(el("choices").querySelectorAll("input:checked"),x=>x.value);
  return (await api("compose",{...s,ids})).draft;
}
listen("preview",async()=>{
  const rev=revision,text=await compose();if(rev!==revision)return;
  reviewed=text;el("draft").textContent=text;el("size").textContent=new TextEncoder().encode(text).length+" UTF-8 bytes";
  el("insert").disabled=el("copy").disabled=false;
});
async function checked(){
  const rev=revision,text=await compose();
  if(rev!==revision||reviewed===null||text!==reviewed)throw Error("Evidence changed. Preview the draft again.");
  return text;
}
listen("copy",async()=>{const text=await checked();await navigator.clipboard.writeText(text);el("status").textContent="Copied";});
async function target(){
  const site=scope().site;
  if(!sites.includes(site)||!await chrome.permissions.contains({origins:[originPattern()]}))throw Error("Enable composer access on the chosen site first.");
  const [tab]=await chrome.tabs.query({active:true,currentWindow:true});
  if(!tab?.url||new URL(tab.url).origin!=="https://"+site)throw Error("Open the selected website in the active tab, or use Copy draft.");
  const [frame]=await chrome.scripting.executeScript({target:{tabId:tab.id},func:()=>location.origin});
  if(frame.result!=="https://"+site)throw Error("Destination changed.");
  return {tabId:tab.id,documentIds:[frame.documentId]};
}
function writeComposer(site,text){
  if(location.origin!=="https://"+site || document.querySelector('input[type=password]') ||
     /\/(login|signin|auth|account|settings)(?:\/|$)/i.test(location.pathname))return false;
  const selectors={"chatgpt.com":"#prompt-textarea","claude.ai":"[data-testid=chat-input],div.ProseMirror[contenteditable=true]",
    "chat.deepseek.com":"textarea#chat-input","gemini.google.com":"rich-textarea [contenteditable=true]"};
  const nodes=[...document.querySelectorAll(selectors[site])].filter(e=>e.getClientRects().length&&getComputedStyle(e).visibility==="visible"&&
    (e instanceof HTMLTextAreaElement&&!e.disabled&&!e.readOnly||e.isContentEditable));
  if(nodes.length!==1)return false;
  const e=nodes[0],area=e instanceof HTMLTextAreaElement;
  if((area?e.value:e.innerText).trim())return false;
  e.focus();
  if(area)Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,"value").set.call(e,text);
  else e.textContent=text;
  e.dispatchEvent(new InputEvent("input",{bubbles:true,inputType:"insertText",data:text}));
  return (area?e.value:e.textContent)===text;
}
listen("insert",async()=>{
  const rev=revision,t=await target(),text=await checked();
  if(rev!==revision)throw Error("Destination changed.");
  const [r]=await chrome.scripting.executeScript({target:t,func:writeComposer,args:[scope().site,text]});
  if(!r.result)throw Error("An empty visible composer could not be verified. Use Copy draft.");
  el("status").textContent="Inserted. Review in the website before sending.";
});
listen("review",async()=>{
  const s=scope(),rev=revision;
  if(!el("capture").checked||!s.project)throw Error("Choose a project and enable capture first.");
  const t=await target();
  const [r]=await chrome.scripting.executeScript({target:t,func:()=>{
    if(document.querySelector('input[type=password]') || /\/(login|signin|auth|account|settings)(?:\/|$)/i.test(location.pathname))return "";
    const sel=getSelection();
    if(!sel||sel.rangeCount!==1||sel.isCollapsed)return "";
    const range=sel.getRangeAt(0),node=range.commonAncestorContainer;
    const parent=node.nodeType===1?node:node.parentElement;
    if(!parent||parent.closest("input,textarea,[contenteditable]:not([contenteditable=false]),form")||
       !range.getClientRects().length||document.activeElement?.matches("input,textarea,[contenteditable=true]"))return "";
    const value=sel.toString();return value.length<=240?value:"";
  }});
  if(revision!==rev||!el("capture").checked||!r.result)throw Error("Select up to 240 characters of visible non-editor text.");
  await chrome.storage.session.set({selection:r.result,source:"selection:"+s.site});
  await chrome.tabs.create({url:chrome.runtime.getURL("practice.html")});
});
