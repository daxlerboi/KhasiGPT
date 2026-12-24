const $ = (s) => document.querySelector(s);
const form=$("#chat-form"), input=$("#prompt"), messages=$("#messages"), welcome=$("#welcome");
const send=$("#send-button"), model=$("#model-select"), language=$("#language-select");
const STORAGE_KEY="khasigpt.browserHistory.v1";
const MAX_CONVERSATIONS=50;
let conversations=[];
let activeId=null;
let history=[];

function safeLoad(){
 try{
  const parsed=JSON.parse(localStorage.getItem(STORAGE_KEY)||"[]");
  return Array.isArray(parsed)?parsed.filter(x=>x&&typeof x.id==="string"&&Array.isArray(x.messages)): [];
 }catch{return [];}
}
function persist(){
 try{localStorage.setItem(STORAGE_KEY,JSON.stringify(conversations.slice(0,MAX_CONVERSATIONS)));}
 catch{$("#history-status").textContent="Browser storage is full. Export or clear older chats.";}
}
function titleFor(items){
 const first=items.find(x=>x.role==="user");
 return first?(first.content||"").replace(/\s+/g," ").trim().slice(0,42)||"New conversation":"New conversation";
}
function saveActive(){
 if(!activeId||!history.length)return;
 const existing=conversations.find(x=>x.id===activeId);
 const item={id:activeId,title:titleFor(history),updatedAt:Date.now(),messages:history};
 if(existing)Object.assign(existing,item);else conversations.unshift(item);
 conversations.sort((a,b)=>b.updatedAt-a.updatedAt);
 conversations=conversations.slice(0,MAX_CONVERSATIONS);
 persist();renderHistory();
}
function renderHistory(){
 const list=$("#history-list");if(!list)return;
 list.replaceChildren();
 const sorted=[...conversations].sort((a,b)=>b.updatedAt-a.updatedAt);
 if(!sorted.length){const empty=document.createElement("div");empty.className="history-empty";empty.textContent="Your conversations will appear here.";list.appendChild(empty);}
 for(const item of sorted){
  const row=document.createElement("div");row.className="history-row"+(item.id===activeId?" active":"");
  const open=document.createElement("button");open.type="button";open.className="history-open";open.textContent=item.title||"New conversation";open.title=item.title||"New conversation";open.addEventListener("click",()=>openConversation(item.id));
  const remove=document.createElement("button");remove.type="button";remove.className="history-delete";remove.textContent="×";remove.setAttribute("aria-label","Delete conversation");remove.title="Delete conversation";remove.addEventListener("click",()=>deleteConversation(item.id));
  row.append(open,remove);list.appendChild(row);
 }
 $("#history-status").textContent=sorted.length+" saved "+(sorted.length===1?"conversation":"conversations")+" · stored in this browser";
}
function openConversation(id){
 const item=conversations.find(x=>x.id===id);if(!item)return;
 activeId=item.id;history=item.messages.map(x=>({...x}));
 messages.replaceChildren();history.forEach(x=>addMessage(x.role,x.content,x.citations||[],false));
 welcome.hidden=history.length>0;
 $(".breadcrumb strong").textContent=item.title||"Conversation";
 renderHistory();
 // On phones the sidebar overlays the chat; close it after choosing a saved chat.
 if(innerWidth<=760)$("#sidebar").classList.remove("open");
 input.focus();
}
function deleteConversation(id){
 conversations=conversations.filter(x=>x.id!==id);
 if(activeId===id){activeId=null;history=[];messages.replaceChildren();welcome.hidden=false;$(".breadcrumb strong").textContent="New chat";}
 persist();renderHistory();
}
function addMessage(role,text,citations=[],scroll=true){
 welcome.hidden=true;
 const wrap=document.createElement("article");wrap.className="message "+role;
 if(role==="assistant"){const avatar=document.createElement("div");avatar.className="avatar";avatar.textContent="K";wrap.appendChild(avatar);}
 const body=document.createElement("div");body.className="message-body";
 const meta=document.createElement("div");meta.className="message-meta";meta.textContent=role==="user"?"YOU":"KHASIGPT";
 const content=document.createElement("div");content.className="message-text";content.textContent=text;body.append(meta,content);
 wrap.appendChild(body);messages.appendChild(wrap);
 if(scroll)wrap.scrollIntoView({behavior:"smooth",block:"end"});
}
function typing(){const n=document.createElement("div");n.className="typing";n.id="typing";n.textContent="KhasiGPT is thinking";messages.appendChild(n);n.scrollIntoView({behavior:"smooth",block:"end"});}
async function fetchJsonWithTimeout(url,timeoutMs=8000){
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),timeoutMs);
 try{
  const response=await fetch(url,{signal:controller.signal,cache:"no-store"});
  if(!response.ok)throw new Error(url+" returned HTTP "+response.status);
  return await response.json();
 }finally{clearTimeout(timer);}
}
async function loadConfig(){
 if(model.dataset.loading==="true")return;
 model.dataset.loading="true";model.disabled=true;
 $("#status-title").textContent="Loading models…";
 $("#status-detail").textContent="Checking NVIDIA model availability";
 const [healthResult,modelsResult]=await Promise.allSettled([
  fetchJsonWithTimeout("/api/health",8000),fetchJsonWithTimeout("/api/models",10000)
 ]);
 const health=healthResult.status==="fulfilled"?healthResult.value:{};
 const data=modelsResult.status==="fulfilled"?modelsResult.value:null;
 model.replaceChildren();
 if(data&&Array.isArray(data.models)&&data.models.length){
  const grouped=new Map();
  data.models.forEach(item=>{
   const provider=item.provider||"Other";
   if(!grouped.has(provider)){const group=document.createElement("optgroup");group.label=provider;grouped.set(provider,group);model.appendChild(group);}
   const opt=document.createElement("option");opt.value=item.id;opt.textContent=item.label||item.id;opt.title=item.id;opt.selected=item.id===data.default;grouped.get(provider).appendChild(opt);
  });
  if(!model.value&&data.default)model.value=data.default;
 }else{
  const fallback=health.default_model||"nvidia/nemotron-3.5-lightning-30b-a3b";
  const opt=document.createElement("option");opt.value=fallback;opt.textContent="Default model · "+fallback;opt.title=fallback;model.appendChild(opt);
  $("#status-detail").textContent="Model list timed out or unavailable — default model remains selectable";
 }
 if(health.nvidia_configured){
  $("#status-dot").classList.add("ready");
  $("#status-title").textContent="API configured";
  if(data&&Array.isArray(data.models)&&data.models.length){
   const sourceLabel=data.source==="account"?"models available to your NVIDIA account":data.source==="allowlist"?"models from admin allowlist":"published catalogue fallback";
   $("#status-detail").textContent=(data.count||data.models.length)+" "+sourceLabel;
   if(data.discovery_error)$("#status-detail").title=data.discovery_error;
  }
 }else{
  $("#status-title").textContent="API status unavailable";
  if(healthResult.status==="fulfilled")$("#status-detail").textContent="NVIDIA_API_KEY is not configured";
 }
 if(modelsResult.status==="rejected")$("#status-detail").title=modelsResult.reason?.message||"Model discovery request timed out";
 model.disabled=false;model.dataset.loading="false";
}
async function sendMessage(value){
 const text=value.trim();if(!text||send.disabled)return;
 if(!activeId)activeId=(crypto.randomUUID?crypto.randomUUID():String(Date.now())+"-"+Math.random().toString(16).slice(2));
 const priorHistory=history.slice(-12);
 history.push({role:"user",content:text});addMessage("user",text);saveActive();
 input.value="";input.style.height="auto";send.disabled=true;typing();
 try{
  const res=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:text,history:priorHistory,model:model.value,language:language.value})});
  const data=await res.json();if(!res.ok)throw new Error(data.detail||"Request failed");
  $("#typing")?.remove();history.push({role:"assistant",content:data.answer});addMessage("assistant",data.answer,data.citations||[]);saveActive();
 }catch(err){
  $("#typing")?.remove();const errorText="I couldn't complete that request. "+err.message;history.push({role:"assistant",content:errorText});addMessage("assistant",errorText);saveActive();
 }finally{send.disabled=false;input.focus();}
}
form.addEventListener("submit",e=>{e.preventDefault();sendMessage(input.value);});
input.addEventListener("input",()=>{input.style.height="auto";input.style.height=Math.min(input.scrollHeight,150)+"px";});
input.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();form.requestSubmit();}});
document.querySelectorAll(".suggestion").forEach(b=>b.addEventListener("click",()=>sendMessage(b.dataset.prompt)));
$("#new-chat").addEventListener("click",()=>{activeId=null;history=[];messages.replaceChildren();welcome.hidden=false;$(".breadcrumb strong").textContent="New chat";renderHistory();input.focus();});
$("#history-toggle").addEventListener("click",()=>{const toggle=$("#history-toggle"),content=$("#history-content");const willExpand=toggle.getAttribute("aria-expanded")!=="true";toggle.setAttribute("aria-expanded",String(willExpand));content.hidden=!willExpand;});
$("#clear-history").addEventListener("click",()=>{
 if(!conversations.length)return;
 if(!confirm("Delete all saved conversations from this browser?"))return;
 conversations=[];activeId=null;history=[];messages.replaceChildren();welcome.hidden=false;$(".breadcrumb strong").textContent="New chat";persist();renderHistory();
});
$("#mobile-menu").addEventListener("click",()=>$("#sidebar").classList.toggle("open"));
document.addEventListener("click",e=>{if(innerWidth<=760&&!e.target.closest("#sidebar")&&!e.target.closest("#mobile-menu"))$("#sidebar").classList.remove("open");});
conversations=safeLoad();renderHistory();loadConfig();