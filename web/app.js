const $ = (s) => document.querySelector(s);
const form=$("#chat-form"), input=$("#prompt"), messages=$("#messages"), welcome=$("#welcome");
const send=$("#send-button"), model=$("#model-select"), language=$("#language-select"), history=[];
function addMessage(role,text,citations=[],retrieval=""){
 welcome.hidden=true;
 const wrap=document.createElement("article");wrap.className="message "+role;
 if(role==="assistant"){const avatar=document.createElement("div");avatar.className="avatar";avatar.textContent="K";wrap.appendChild(avatar);}
 const body=document.createElement("div");body.className="message-body";
 const meta=document.createElement("div");meta.className="message-meta";meta.textContent=role==="user"?"YOU":"KHASIGPT";
 const content=document.createElement("div");content.className="message-text";content.textContent=text;body.append(meta,content);
 if(role==="assistant"&&retrieval){const note=document.createElement("div");note.className="retrieval-note";note.textContent="Retrieval: "+retrieval;body.appendChild(note);}
 if(citations.length){const list=document.createElement("div");list.className="citations";citations.forEach(src=>{const chip=document.createElement("span");chip.className="citation";const section=src.heading?" · "+src.heading:"";chip.textContent="[Source "+src.id+"] "+src.title+" · passage "+src.chunk+section;chip.title=src.path;list.appendChild(chip);});body.appendChild(list);}
 wrap.appendChild(body);messages.appendChild(wrap);wrap.scrollIntoView({behavior:"smooth",block:"end"});
}
function typing(){const n=document.createElement("div");n.className="typing";n.id="typing";n.textContent="KhasiGPT is thinking";messages.appendChild(n);n.scrollIntoView({behavior:"smooth",block:"end"});}
async function loadConfig(){
 try{
  const [h,m]=await Promise.all([fetch("/api/health"),fetch("/api/models")]);const health=await h.json(),data=await m.json();
  model.replaceChildren();data.models.forEach(item=>{const opt=document.createElement("option");opt.value=item.id;opt.textContent=item.label;opt.title=item.id;opt.selected=item.id===data.default;model.appendChild(opt);});
  if(health.nvidia_configured){$("#status-dot").classList.add("ready");$("#status-title").textContent="API configured";$("#status-detail").textContent=health.semantic_vectors_available?"Hybrid retrieval ready":health.indexed_chunks+" passages indexed";}
  else{$("#status-title").textContent="Setup required";$("#status-detail").textContent="Add your NVIDIA API key";}
 }catch{$("#status-title").textContent="Backend unavailable";$("#status-detail").textContent="Start the FastAPI server";}
}
async function sendMessage(value){
 const text=value.trim();if(!text||send.disabled)return;
 addMessage("user",text);history.push({role:"user",content:text});input.value="";input.style.height="auto";send.disabled=true;typing();
 try{
  const res=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:text,history:history.slice(0,-1).slice(-12),model:model.value,language:language.value})});
  const data=await res.json();if(!res.ok)throw new Error(data.detail||"Request failed");
  $("#typing")?.remove();addMessage("assistant",data.answer,data.citations||[],data.retrieval);history.push({role:"assistant",content:data.answer});
 }catch(err){$("#typing")?.remove();addMessage("assistant","I couldn't complete that request. "+err.message);}
 finally{send.disabled=false;input.focus();}
}
form.addEventListener("submit",e=>{e.preventDefault();sendMessage(input.value);});
input.addEventListener("input",()=>{input.style.height="auto";input.style.height=Math.min(input.scrollHeight,150)+"px";});
input.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();form.requestSubmit();}});
document.querySelectorAll(".suggestion").forEach(b=>b.addEventListener("click",()=>sendMessage(b.dataset.prompt)));
$("#new-chat").addEventListener("click",()=>{history.length=0;messages.replaceChildren();welcome.hidden=false;input.focus();});
$("#mobile-menu").addEventListener("click",()=>$("#sidebar").classList.toggle("open"));
document.addEventListener("click",e=>{if(innerWidth<=760&&!e.target.closest("#sidebar")&&!e.target.closest("#mobile-menu"))$("#sidebar").classList.remove("open");});
loadConfig();
