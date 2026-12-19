const $ = (s) => document.querySelector(s);
const form=$("#chat-form"), input=$("#prompt"), messages=$("#messages"), welcome=$("#welcome");
const send=$("#send-button"), model=$("#model-select"), language=$("#language-select"), history=[];
function renderInline(parent,text){
 const pattern=/\*\*(.+?)\*\*|__(.+?)__|\*(.+?)\*|_(.+?)_|\x60([^\x60]+)\x60|\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g;
 let last=0,match;
 while((match=pattern.exec(text))){
  parent.appendChild(document.createTextNode(text.slice(last,match.index)));
  let node;
  if(match[1]||match[2]){node=document.createElement("strong");node.textContent=match[1]||match[2];}
  else if(match[3]||match[4]){node=document.createElement("em");node.textContent=match[3]||match[4];}
  else if(match[5]){node=document.createElement("code");node.textContent=match[5];}
  else{node=document.createElement("a");node.textContent=match[6];node.href=match[7];node.target="_blank";node.rel="noopener noreferrer";}
  parent.appendChild(node);last=pattern.lastIndex;
 }
 parent.appendChild(document.createTextNode(text.slice(last)));
}
function renderMarkdown(container,markdown){
 container.replaceChildren();
 const lines=String(markdown??"").replace(/\r\n?/g,"\n").split("\n");
 let list=null,listType="";
 const closeList=()=>{if(list){container.appendChild(list);list=null;listType="";}};
 for(const line of lines){
  const heading=line.match(/^ {0,3}(#{1,3})\s+(.+)$/);
  const bullet=line.match(/^\s*[-*+]\s+(.+)$/);
  const numbered=line.match(/^\s*\d+[.)]\s+(.+)$/);
  if(!line.trim()){closeList();continue;}
  if(heading){closeList();const el=document.createElement("h"+heading[1].length);renderInline(el,heading[2]);container.appendChild(el);continue;}
  if(bullet||numbered){
   const type=bullet?"ul":"ol";
   if(!list||listType!==type){closeList();list=document.createElement(type);listType=type;}
   const item=document.createElement("li");renderInline(item,(bullet||numbered)[1]);list.appendChild(item);continue;
  }
  closeList();const p=document.createElement("p");renderInline(p,line);container.appendChild(p);
 }
 closeList();
}
function addMessage(role,text,citations=[]){
 welcome.hidden=true;
 const wrap=document.createElement("article");wrap.className="message "+role;
 if(role==="assistant"){const avatar=document.createElement("div");avatar.className="avatar";avatar.textContent="K";wrap.appendChild(avatar);}
 const body=document.createElement("div");body.className="message-body";
 const meta=document.createElement("div");meta.className="message-meta";meta.textContent=role==="user"?"YOU":"KHASIGPT";
 const content=document.createElement("div");content.className="message-text";renderMarkdown(content,text);body.append(meta,content);
 if(citations.length){const list=document.createElement("div");list.className="citations";citations.forEach(src=>{const chip=src.url?document.createElement("a"):document.createElement("span");chip.className="citation";chip.textContent=(src.type==="web"?"Web ":"Repo ")+src.id+" · "+src.title;chip.title=src.url||src.path||src.title;if(src.url){chip.href=src.url;chip.target="_blank";chip.rel="noopener noreferrer";}list.appendChild(chip);});body.appendChild(list);}
 wrap.appendChild(body);messages.appendChild(wrap);wrap.scrollIntoView({behavior:"smooth",block:"end"});
}
function typing(){const n=document.createElement("div");n.className="typing";n.id="typing";n.textContent="KhasiGPT is thinking";messages.appendChild(n);n.scrollIntoView({behavior:"smooth",block:"end"});}
async function loadConfig(){
 try{
  const [h,m]=await Promise.all([fetch("/api/health"),fetch("/api/models")]);const health=await h.json(),data=await m.json();
  model.replaceChildren();data.models.forEach(item=>{const opt=document.createElement("option");opt.value=item.id;opt.textContent=item.label;opt.title=item.id;opt.selected=item.id===data.default;model.appendChild(opt);});
  if(health.nvidia_configured){$("#status-dot").classList.add("ready");$("#status-title").textContent="API configured";$("#status-detail").textContent="Ready to connect to NVIDIA";}
  else{$("#status-title").textContent="Setup required";$("#status-detail").textContent="Add your NVIDIA API key";}
 }catch{$("#status-title").textContent="Backend unavailable";$("#status-detail").textContent="Start the FastAPI server";}
}
async function sendMessage(value){
 const text=value.trim();if(!text||send.disabled)return;
 addMessage("user",text);history.push({role:"user",content:text});input.value="";input.style.height="auto";send.disabled=true;typing();
 try{
  const res=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:text,history:history.slice(0,-1).slice(-12),model:model.value,language:language.value})});
  const data=await res.json();if(!res.ok)throw new Error(data.detail||"Request failed");
  $("#typing")?.remove();addMessage("assistant",data.answer,data.citations||[]);history.push({role:"assistant",content:data.answer});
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