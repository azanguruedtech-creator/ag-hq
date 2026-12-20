(function(){
'use strict';
var HQ=JSON.parse(document.getElementById('hqdata').textContent||'{}'),D={};(HQ.desks||[]).forEach(function(d){D[d.key]=d});
var CHIEF='chief-of-staff',$=function(i){return document.getElementById(i)},log=$('log'),text=$('text');
var last=0,epoch='',items={},order=[],pend=[],room='',jobs={},drafts={},reply=null,queue=[],typing='',alive=true,online=true,timer=null,first=true,fileFor=null;
function el(t,c){var e=document.createElement(t);if(c)e.className=c;for(var i=2;i<arguments.length;i++){var a=arguments[i];if(a!=null&&a!==false)e.append(a)}return e}
function btn(label,fn,c){var b=el('button',c||'',label);b.type='button';b.addEventListener('click',fn);return b}
function av(k){return HQPeople.node(HQPeople.head(k),'av')}
function name(k){return D[k]?D[k].name:'Team'}
var KEYS=[CHIEF].concat(Object.keys(D).filter(function(k){return k!==CHIEF}));
/* same rule as in_room() in chat_worker.py */
function inRoom(i,r){if(!r)return !i.dm||i.kind==='q'||i.kind==='work';if(i.kind==='q')return i.from===r;if(i.kind==='work')return i.dm===r||i.to===r;if(i.dm)return i.dm===r;return r!==CHIEF&&i.kind==='text'&&(i.from===r||i.to===r||(i.tags||[]).indexOf(r)>=0)}
function groupFace(){var g=el('span','av grp');[CHIEF,'content-strategist','data-analyst','seo-blog'].forEach(function(k){g.append(av(k))});return g}
/* highlight @Name; also used to find who is tagged */
var TAGS=KEYS.map(function(k){return{k:k,n:name(k)}}).concat([{k:CHIEF,n:'Chief'}]).sort(function(a,b){return b.n.length-a.n.length}),TAGRE=new RegExp('@(Sab|All|'+TAGS.map(function(t){return t.n.replace(/[.*+?^${}()|[\]\\/]/g,'\\$&')}).join('|')+')(?![A-Za-z])','gi');
function tagged(t){var o=[];t.replace(TAGRE,function(m,n){n=n.toLowerCase();if(n==='sab'||n==='all')o=KEYS.slice();else TAGS.forEach(function(x){if(x.n.toLowerCase()===n&&o.indexOf(x.k)<0)o.push(x.k)})});return o}
function withTags(d,s){var i=0;s.replace(TAGRE,function(m,n,at){if(at>i)d.append(s.slice(i,at));d.append(el('span','tag',m));i=at+m.length;return m});if(i<s.length)d.append(s.slice(i));return d}
function hhmm(s){return new Date(s).toLocaleTimeString('en-IN',{hour:'numeric',minute:'2-digit'})}
function dayOf(s){var d=new Date(s),n=new Date(),y=new Date(Date.now()-864e5);return d.toDateString()===n.toDateString()?'Today':d.toDateString()===y.toDateString()?'Yesterday':d.toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'})}
function rich(s){var d=el('div','tx');String(s).replace(/`([^`\n]+)`/g,'$1').split(/(\*\*[^*\n]+\*\*)/).forEach(function(p){if(/^\*\*.+\*\*$/.test(p))d.append(withTags(el('b'),p.slice(2,-2)));else withTags(d,p)});return d}
function dlg(title,body){var x=$('dlg'),c=btn('✕',function(){x.close()});c.setAttribute('aria-label','Close');x.replaceChildren(el('div','dh',el('b','',title),c),body);if(!x.open)x.showModal();x.scrollTop=0}
$('dlg').addEventListener('click',function(e){if(e.target===this)this.close()});
function docs(list){if(!list||!list.length)return null;var w=el('div','docs');list.forEach(function(p){var n=p.replace(/^out\//,'').split('/').join('-');
  if(/\.md$/.test(p)){var t=p.split('/').pop().replace(/\.md$/,'').replace(/^(\d{4})-(\d\d)-(\d\d)-?/,'').replace(/-/g,' ')||'Open';w.append(btn('📄 '+t.charAt(0).toUpperCase()+t.slice(1),function(){openDoc('docs/'+n.replace(/\.md$/,'')+'.html',t)}))}
  else if(/\.mp4$/.test(p)){var v=el('video');v.controls=true;v.preload='metadata';v.src='media/'+n;v.setAttribute('playsinline','');w.append(v)}
  else{var im=el('img');im.src='media/'+n;im.alt='';im.loading='lazy';var b=btn('',function(){var g=el('img');g.src=im.src;g.style.maxWidth='100%';dlg('Image',el('div','db',g))});b.setAttribute('aria-label','Open image');b.append(im);w.append(b)}});return w}
function openDoc(u,t){fetch(u,{credentials:'same-origin'}).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(h){var d=new DOMParser().parseFromString(h,'text/html').querySelector('.doc');if(!d)throw 0;d.className='db';dlg(t.charAt(0).toUpperCase()+t.slice(1),document.importNode(d,true))}).catch(function(){dlg('File',el('div','db','Yeh file abhi nahi khul rahi. Thodi der mein dobara dekhein.'))})}

/* ---------- sending ---------- */
function cid(){var a=new Uint8Array(12);crypto.getRandomValues(a);return Array.from(a,function(x){return('0'+x.toString(16)).slice(-2)}).join('')}
function post(o){var f=new FormData();Object.keys(o).forEach(function(k){if(o[k]&&k!=='shown'&&k!=='err'&&k!=='at'&&k!=='prog')k==='audio'?f.append('audio',o.audio,o.audio.name):k==='files'?o.files.forEach(function(x){f.append('files[]',x,x.name)}):f.append(k,o[k])});
 if(o.files)return new Promise(function(ok,no){var x=new XMLHttpRequest();x.open('POST','api/chat');x.setRequestHeader('X-AG-HQ','1');x.upload.onprogress=function(e){if(e.lengthComputable){o.prog=Math.round(e.loaded/e.total*100);var n=document.querySelector('[data-pend="'+o.cid+'"] .prog');if(n)n.textContent=o.prog+'%'}};
  x.onload=function(){if(x.status===401||/login\.html/.test(x.responseURL||'')){location.href='login.html';return no({m:''})}var d=null;try{d=JSON.parse(x.responseText)}catch(e){}if(d&&d.ok){soon();ok()}else no({m:(d&&d.error)||(x.status===413?'File bahut badi hai':'Server error')})};x.onerror=function(){no({m:'Network nahi mila'})};x.send(f)});
 return fetch('api/chat',{method:'POST',body:f,credentials:'same-origin',headers:{'X-AG-HQ':'1'}}).then(function(r){if(r.redirected||r.status===401){location.href='login.html';throw{m:''}}return r.json().catch(function(){throw{m:'Server error'}})}).then(function(d){if(!d.ok)throw{m:d.error||'Nahi gaya'};soon()})}
function say(o){o.cid=o.cid||cid();if(o.room==null)o.room=room;o.at=new Date().toISOString();o.err='';if(pend.indexOf(o)<0)pend.push(o);draw(true);post(o).catch(function(e){o.err=(e&&e.m)||'Network nahi mila';draw(true)})}
function press(it,b,t,node){if(node)node.querySelectorAll('button').forEach(function(x){x.disabled=true});post({cid:cid(),btn:b,ref:it.id,text:t||'',room:room}).catch(function(e){if(node)node.querySelectorAll('button').forEach(function(x){x.disabled=false});dlg('Not sent',el('div','db',((e&&e.m)||'Network nahi mila')+'. Dobara dabayein.'))})}

/* ---------- message parts ---------- */
function choiceOf(o){o=o.toLowerCase();return /nahi|nahin|hata|reject|^no\b|rehne/.test(o)?'reject':/change|badl/.test(o)?'change':'approve'}
function setReply(it,why){reply={id:it.id,label:why||it.text,btn:why?'change':''};ctx();text.focus()}
function question(it,c){var left=it.left>1?' · '+it.left+' baaki':'';c.append(el('div','kick','Sawaal'+left),el('div','q',it.text));
 if(it.brief&&it.brief!==it.text)c.append(el('details','',el('summary','','Details'),el('div','',it.brief)));
 var ds=docs(it.links);if(ds)c.append(ds);
 if(it.answered){var a=el('div','ans','✓ '+it.answered);if(it.undo)a.append(btn('Undo',function(){press(it,'undo','',a)},'lnk'));c.append(a);return}
 var b=el('div','bt');
 if(it.qtype==='yesno'){var os=it.options||[];if(os.length)os.forEach(function(o,i){var ch=choiceOf(o);b.append(btn(o,function(){ch==='change'?setReply(it,'Kya badalna hai?'):press(it,ch,o,b)},i?'':'p'))});
  else b.append(btn('Approve',function(){press(it,'approve','',b)},'p'),btn('Change',function(){setReply(it,'Kya badalna hai?')}),btn('Reject',function(){press(it,'reject','',b)}));b.append(btn('Later',function(){press(it,'later','',b)}))}
 else{if(it.qtype!=='text')b.append(btn('Upload',function(){pick({task:it.task_id},it.qtype==='video'?'video/*':it.qtype==='voice'?'audio/*':'')},'p'));
  b.append(btn('Answer',function(){setReply(it)},it.qtype==='text'?'p':''),btn('Later',function(){press(it,'later','',b)}),btn('Not needed',function(){press(it,'notneeded','',b)}))}
 c.append(b)}
function work(it,c){var s=it.status||'',k=/Poora/.test(s)?'ok':/Ban raha|jaanch|utha/.test(s)?'go':/sawaal|Atka/.test(s)?'ask':'';
 var r=el('div','');r.style.minWidth=0;r.append(el('div','kick','Kaam'+(it.to===room?'':' → '+name(it.to))),el('div','t',it.title||''));
 if(it.text&&it.text!==it.title)r.append(el('details','',el('summary','','Details'),el('div','tx',it.text)));
 r.append(el('span','st '+k,s));c.append(el('div','work',it.to===room?null:av(it.to),r));var ds=docs(it.links);if(ds)c.append(ds);
 if(it.inbox_id&&!it.undone&&it.undo!==''&&/Likh liya|bhej diya/.test(s))c.append(btn('Undo',function(){press(it,'undo','',c)},'lnk'))}
function confirmCard(it,c){c.append(el('div','kick','Maine yeh samjha'),rich(it.text));if(it.answered){c.append(el('div','ans','✓ '+it.answered));return}
 var b=el('div','bt');b.append(btn('Yes, correct',function(){press(it,'confirm','',b)},'p'),btn('No',function(){press(it,'cancel','',b)}));c.append(b)}
function bubble(it,prev){var me=it.from==='owner',same=prev&&prev.from===it.from&&new Date(it.at)-new Date(prev.at)<3e5&&dayOf(prev.at)===dayOf(it.at),m=el('div','m'+(me?' me':'')+(same?' same':'')),b=el('div','b'+(it.kind==='text'?'':' card'));
 if(!me&&!room){var a0=btn('',function(){go(it.from)},'avb');a0.append(av(it.from));a0.setAttribute('aria-label','Chat with '+name(it.from));m.append(a0);if(!same)b.append(el('div','nm',name(it.from)+(it.mention?' → '+name(it.mention):'')))}
 if(it.re)b.append(el('div','re',it.re));if(me&&it.to&&!room)b.append(el('div','re','To: '+name(it.to)));
 if(it.kind==='q')question(it,b);else if(it.kind==='work')work(it,b);else if(it.kind==='confirm')confirmCard(it,b);
 else if(it.kind==='act'){var a=el('div','act');(it.lines||[]).forEach(function(l){a.append(el('div','',l))});b.append(a);var d2=docs(it.links);if(d2)b.append(d2)}
 else{if(it.text||!it.files)b.append(rich((it.voice?'🎤 ':'')+it.text));if(it.files)b.append(filesNode(it.files));var d=docs(it.links);if(d)b.append(d)}
 b.append(el('time','',hhmm(it.at)+(me?' ✓✓':'')));m.append(b);return m}

/* ---------- drawing ---------- */
function nearEnd(){return log.scrollHeight-log.scrollTop-log.clientHeight<140}
function hero(){if(!room)return null;var d=D[room],c=el('div','hero');c.append(HQPeople.node(HQPeople.desk(room,mood(room),false),'sc'),el('p','',d.role||''));return c}
function draw(force){var stick=force||first||nearEnd(),open={};log.querySelectorAll('[data-id]').forEach(function(n){if(n.querySelector('details[open]'))open[n.dataset.id]=1});
 var f=document.createDocumentFragment(),prev=null,day='',h=hero();if(h)f.append(h);order.forEach(function(id){var it=items[id];if(!inRoom(it,room))return;var d=dayOf(it.at);if(d!==day){f.append(el('div','day',el('span','',d)));day=d;prev=null}var n=bubble(it,prev);n.dataset.id=id;if(open[id]){var x=n.querySelector('details');if(x)x.open=true}f.append(n);prev=it});
 pend.forEach(function(p){if(p.btn&&!p.text||p.room!==room)return;var m=el('div','m me pend'),b=el('div','b',p.audio?'🎤 Voice message':rich(p.text));m.dataset.pend=p.cid;if(p.files){b.append(el('div','re','📎 '+p.files.length+(p.files.length>1?' files':' file')+' · '),el('span','prog',(p.prog||0)+'%'));b.querySelector('.re').append(b.lastChild)}if(p.err){m.className='m me';b.append(btn(p.err+'. Retry',function(){say(p)},'fail'))}m.append(b);f.append(m)});
 if(typing&&(!room||typing===room)){var t=el('div','m');if(!room)t.append(av(typing));t.append(el('div','b',el('span','typing',el('i'),el('i'),el('i'))));f.append(t)}
 log.replaceChildren(f);if(stick)log.scrollTop=log.scrollHeight;first=false;$('down').hidden=nearEnd()}
function mood(k){return (D[k]||{}).state==='working'?'working':asks(k).length?'waiting':'idle'}
function stateText(k){var m=mood(k);return m==='working'?'Kaam chal raha hai'+(jobs[k]?': '+jobs[k]:''):m==='waiting'?'Aapke jawab ka intezaar':'Abhi khaali'}
function asks(k){return queue.filter(function(q){return !k||(D[q.from]?q.from:CHIEF)===k})}
function head(){var busy=KEYS.filter(function(k){return D[k]&&D[k].state==='working'}).length;
 $('face').replaceChildren(room?av(room):groupFace());$('who').textContent=room?name(room):'HQ Team';
 $('sub').textContent=!online?'No internet. Message bhejne par Retry aayega.':typing&&(!room||typing===room)?(room?'likh rahe hain…':name(typing)+' likh rahe hain…'):!alive?'Chat abhi offline. Message save hoga, jawab baad mein.':room?stateText(room):KEYS.length+' log'+(busy?' · '+busy+' kaam kar rahe hain':'');
 var b=$('qbtn'),n=asks(room).length;b.hidden=!n;b.textContent='Sawaal '+n}
/* ---------- chat list ---------- */
var seen={};try{seen=JSON.parse(localStorage.getItem('hq_seen')||'{}')||{}}catch(e){}
function paneOpen(){return !document.hidden&&(!document.body.classList.contains('list')||matchMedia('(min-width:820px)').matches)}
function mark(){if(paneOpen()&&seen[room]!==last){seen[room]=last;try{localStorage.setItem('hq_seen',JSON.stringify(seen));localStorage.setItem('hq_chat_seen',String(last))}catch(e){}}}
function preview(i){var t=i.kind==='work'?'Kaam: '+(i.title||''):i.kind==='act'?(i.lines||[]).join(' · '):i.text||'';return(i.from==='owner'?'Aap: ':'')+t.replace(/\*\*|`/g,'').replace(/\s+/g,' ').slice(0,90)}
function when(s){var d=dayOf(s);return d==='Today'?hhmm(s):d==='Yesterday'?d:new Date(s).toLocaleDateString('en-IN',{day:'numeric',month:'short'})}
function list(){mark();var n=$('list'),top=n.scrollTop,f=document.createDocumentFragment();
 [''].concat(KEYS).forEach(function(k){var l=null,u=0;order.forEach(function(id){var i=items[id];if(!inRoom(i,k))return;l=i;if(i.from!=='owner'&&i.n>(seen[k]==null?(seen.base||0):seen[k]))u++});
  var b=btn('',function(){go(k)},'chat'),w=k&&D[k].state==='working',q=k?asks(k).length:0,ty=typing&&(k?typing===k:true);if(k===room)b.setAttribute('aria-current','true');
  var line=ty?el('span','ln now','likh rahe hain…'):w?el('span','ln now',jobs[k]||'Kaam chal raha hai'):el('span','ln',l?((!k&&l.from!=='owner'?name(l.from)+': ':'')+preview(l)):k?(D[k].role||''):'');
  b.append(el('span','wrap',k?av(k):groupFace(),k?el('i','dot '+mood(k)):null),el('span','mid',el('span','top',el('b','',k?name(k):'HQ Team'),el('time',u?'on':'',l?when(l.at):'')),el('span','bot',line,q?el('span','qn',q+' sawaal'):null,u?el('span','un',u>99?'99+':String(u)):null)));f.append(b)});
 n.replaceChildren(f);n.scrollTop=top}
function show(k,lst){if(k!==room){drafts[room]=text.value;room=k;reply=null;text.value=drafts[k]||''}document.body.classList.toggle('list',!!lst);closeTags();fit();ctx();head();draw(true);list()}
function go(k){var h='#'+(k||'team');if(location.hash===h)route();else location.hash=h;if(matchMedia('(pointer:fine)').matches)text.focus()}
function route(){var h=location.hash.slice(1);if(h==='chats')show(room,true);else show(D[h]?h:'',false)}
window.addEventListener('hashchange',route);$('tolist').addEventListener('click',function(){location.hash='#chats'});
function ctx(){var c=$('ctx');c.replaceChildren();c.hidden=!reply;if(reply){c.append(el('span','l','Reply: '+reply.label));var x=btn('✕',function(){reply=null;ctx()});x.setAttribute('aria-label','Remove');c.append(x)}text.placeholder=reply?'Your answer':room?'Message '+name(room):'Message · @ se kisi ko tag karein'}
$('qbtn').addEventListener('click',function(){var b=el('div','db');asks(room).forEach(function(q){b.append(btn('',function(){$('dlg').close();post({cid:cid(),btn:'bring',ref:q.id,room:room}).catch(function(){})},'ql'));b.lastChild.append(av(D[q.from]?q.from:CHIEF),el('span','',q.q,el('small','',name(q.from)+(q.later?' · Later':''))))});dlg('Aapke jawab ka intezaar ('+asks(room).length+')',b)});
$('down').addEventListener('click',function(){log.scrollTop=log.scrollHeight});log.addEventListener('scroll',function(){$('down').hidden=nearEnd()});

/* ---------- composer ---------- */
function fit(){text.style.height='auto';text.style.height=Math.min(text.scrollHeight+2,132)+'px';var has=!!text.value.trim()||att.length>0;$('send').hidden=!has;$('mic').hidden=has}
text.addEventListener('input',function(){fit();openTags()});
/* @ picker (group only) */
var tagSel=0,tagList=[];
function closeTags(){tagList=[];$('tagbox').hidden=true}
function openTags(){var m=!room&&/(^|\s)@([A-Za-z& ()\/]{0,20})$/.exec(text.value.slice(0,text.selectionStart));if(!m)return closeTags();var q=m[2].toLowerCase();
 tagList=[{k:'',n:'Sab',d:'Sabko tag karein'}].concat(KEYS.map(function(k){return{k:k,n:name(k),d:D[k].role||''}})).filter(function(x){return x.n.toLowerCase().split(/[^a-z]+/).some(function(w,i){return w&&w.indexOf(q)===0})||x.n.toLowerCase().indexOf(q)===0});tagSel=0;if(!tagList.length)return closeTags();paintTags()}
function paintTags(){var b=$('tagbox');b.hidden=false;b.replaceChildren();tagList.forEach(function(x,i){var o=el('button','',x.k?av(x.k):groupFace(),el('span','',el('b','',x.n),el('small','',x.d)));o.type='button';o.setAttribute('role','option');o.setAttribute('aria-selected',String(i===tagSel));o.addEventListener('pointerdown',function(e){e.preventDefault()});o.addEventListener('click',function(){putTag(x)});b.append(o);if(i===tagSel)o.scrollIntoView({block:'nearest'})})}
function putTag(x){var p=text.selectionStart,a=text.value.slice(0,p).replace(/@[^@]*$/,'@'+x.n+' ');text.value=a+text.value.slice(p).replace(/^ /,'');text.focus();text.setSelectionRange(a.length,a.length);closeTags();fit()}
text.addEventListener('blur',function(){setTimeout(closeTags,150)});
text.addEventListener('keydown',function(e){if(tagList.length){if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();tagSel=(tagSel+(e.key==='ArrowDown'?1:-1)+tagList.length)%tagList.length;return paintTags()}if(e.key==='Enter'||e.key==='Tab'){e.preventDefault();return putTag(tagList[tagSel])}if(e.key==='Escape')return closeTags()}
 if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing&&matchMedia('(pointer:fine)').matches){e.preventDefault();send()}});
$('composer').addEventListener('submit',function(e){e.preventDefault();send()});
function send(){var t=text.value.trim();if(!t&&!att.length)return;var o={text:t,to:reply||room?'':tagged(t).join(',')};if(att.length&&!reply){o.files=att;att=[];paintAtt()}if(reply){o.ref=reply.id;o.btn=reply.btn}text.value='';reply=null;fit();ctx();say(o)}
/* voice: record, pause, then the words appear in the box to check and edit; nothing is sent until Send */
var mr=null,chunks=[],used=0,from=0,tick=null,keep=false;
function secs(){return used+(mr&&mr.state==='recording'?Date.now()-from:0)}
function recUi(on){$('recbar').hidden=!on;$('recbar').classList.remove('paused');$('rstate').textContent='Recording';$('rpause').setAttribute('aria-label','Pause');$('rpause').innerHTML='<svg viewBox="0 0 24 24"><path d="M9 6v12M15 6v12"/></svg>'}
function showTime(){var n=Math.floor(secs()/1000);$('rtime').textContent=Math.floor(n/60)+':'+('0'+n%60).slice(-2);if(n>=300)finish(true)}
function finish(k){if(!mr||mr.state==='inactive')return;keep=k;if(mr.state==='recording')used+=Date.now()-from;mr.stop()}
$('mic').addEventListener('click',function(){if(mr&&mr.state!=='inactive')return;
 if(!navigator.mediaDevices||!window.MediaRecorder){dlg('Voice',el('div','db','Is browser mein recording nahi chalti. Keyboard ka mic istemaal karein.'));return}
 navigator.mediaDevices.getUserMedia({audio:true}).then(function(s){var mt=['audio/mp4','audio/webm','audio/ogg'].filter(function(x){return MediaRecorder.isTypeSupported(x)})[0];mr=mt?new MediaRecorder(s,{mimeType:mt}):new MediaRecorder(s);chunks=[];used=0;keep=false;
  mr.ondataavailable=function(e){if(e.data.size)chunks.push(e.data)};
  mr.onstop=function(){clearInterval(tick);s.getTracks().forEach(function(x){x.stop()});recUi(false);var ty=mr.mimeType||'audio/webm',ex=/mp4/.test(ty)?'m4a':/ogg/.test(ty)?'ogg':'webm';
   if(!keep||used<900){fit();return}
   toText(new File([new Blob(chunks,{type:ty})],'v.'+ex,{type:ty}))};
  mr.start();from=Date.now();recUi(true);showTime();tick=setInterval(showTime,500)
 }).catch(function(){dlg('Mic',el('div','db','Mic ki permission nahi mili. Browser settings mein allow karein.'))})});
$('rpause').addEventListener('click',function(){if(!mr)return;var b=$('recbar');
 if(mr.state==='recording'&&mr.pause){used+=Date.now()-from;mr.pause();b.classList.add('paused');$('rstate').textContent='Ruka hua';this.setAttribute('aria-label','Continue recording');this.innerHTML='<svg viewBox="0 0 24 24"><path d="M8 5.5v13l10.5-6.5z"/></svg>'}
 else if(mr.state==='paused'){mr.resume();from=Date.now();recUi(true)}});
$('rdone').addEventListener('click',function(){finish(true)});
$('rcancel').addEventListener('click',function(){finish(false)});
function toText(file){var id=cid(),f=new FormData(),before=text.value,tries=0;f.append('cid',id);f.append('draft','1');f.append('audio',file,file.name);
 text.disabled=true;text.placeholder='Aapki baat likh raha hoon…';$('mic').hidden=true;
 var done=function(t,err){text.disabled=false;if(t){text.value=(before.trim()?before.replace(/\s*$/,' '):'')+t.trim()}else text.value=before;ctx();fit();text.focus();text.setSelectionRange(text.value.length,text.value.length);
  if(err)dlg('Voice',el('div','db',err))};
 fetch('api/chat',{method:'POST',body:f,credentials:'same-origin',headers:{'X-AG-HQ':'1'}}).then(function(r){if(r.redirected||r.status===401){location.href='login.html';throw 0}return r.json()}).then(function(d){if(!d.ok)throw{m:d.error};
  (function ask(){fetch('api/chat?draft='+id,{credentials:'same-origin',cache:'no-store'}).then(function(r){return r.json()}).then(function(d){
   if(d.pending){if(++tries<90)return setTimeout(ask,1000);throw{m:'Abhi likh nahi paaya. Dobara bolein, ya hath se likhein.'}}
   if(!d.ok)throw{m:d.error==='silent'?'Recording mein awaaz nahi aayi. Mic check karke dobara bolein.':'Abhi likh nahi paaya. Dobara bolein, ya hath se likhein.'};done(d.text)
  }).catch(function(e){done('',(e&&e.m)||'Network nahi mila. Dobara try karein.')})})()
 }).catch(function(e){done('',(e&&e.m)||'Network nahi mila. Dobara try karein.')})}
function pick(f,accept){fileFor=f;var i=$('file');i.value='';i.multiple=!!f.tray;i.accept=accept||'.webm,.ogg,.opus,.mp3,.m4a,.wav,.aac,.mp4,.mov,.m4v,.jpg,.jpeg,.png,.webp,.gif,.heic,.pdf';i.click()}
$('attach').addEventListener('click',function(){pick({tray:true})});
$('file').addEventListener('change',function(){if(fileFor.tray){addFiles(this.files);return}var f=this.files[0];if(!f)return;var fd=new FormData(),act,note=text.value.trim();fd.append('file',f,f.name);
 if(fileFor.task){act='answer';fd.append('task_id',fileFor.task);fd.append('choice','');fd.append('text',note)}else{act='task';fd.append('to',fileFor.to);fd.append('title',note?note.slice(0,180):'File: '+f.name);fd.append('text',note)}
 var p=el('progress');p.max=100;p.value=0;p.style.width='100%';var msg=el('p','','Bhej raha hoon: '+f.name);dlg('Upload',el('div','db',msg,p));var x=new XMLHttpRequest();x.open('POST','api/inbox?action='+act);x.setRequestHeader('X-AG-HQ','1');
 x.upload.onprogress=function(e){if(e.lengthComputable)p.value=e.loaded/e.total*100};
 x.onload=function(){var d=null;try{d=JSON.parse(x.responseText)}catch(e){}if(d&&d.ok){text.value='';fit();$('dlg').close();soon()}else{p.remove();msg.textContent='Nahi gaya: '+((d&&d.error)||'server error')}};x.onerror=function(){p.remove();msg.textContent='Network nahi mila. Dobara try karein.'};x.send(fd)});

/* ---------- attachments: +, paste (Cmd+V a screenshot), drag and drop; sent together with the text ---------- */
var att=[],OKX=/\.(jpe?g|png|webp|gif|heic|mp4|mov|m4v|webm|mp3|m4a|wav|ogg|opus|aac|pdf)$/i;
function fsize(n){return n>=1048576?(n/1048576).toFixed(1)+' MB':Math.max(1,Math.round(n/1024))+' KB'}
function fname(f){if(f.name&&f.name!=='image.png')return f.name;var t=(f.type||'image/png').split('/');return 'Screenshot-'+new Date().toTimeString().slice(0,8).replace(/:/g,'')+'.'+(t[1]==='jpeg'?'jpg':t[1]||'png')}
function addFiles(list){var bad=[];Array.from(list||[]).forEach(function(f){var n=fname(f);if(!OKX.test(n)){bad.push(n);return}if(f.size>1073741824){bad.push(n+' (1 GB se badi)');return}if(att.length<6)att.push(new File([f],n,{type:f.type}))});
 if(bad.length)dlg('Yeh file nahi jaa sakti',el('div','db','Photo, video, audio ya PDF bhejein. Nahi chali: '+bad.join(', ')));paintAtt();fit();text.focus()}
function paintAtt(){var c=$('atts');c.replaceChildren();c.hidden=!att.length;att.forEach(function(f,i){var t=el('div','at'),k=/^image\//.test(f.type)?'':/^video\//.test(f.type)?'🎬':/^audio\//.test(f.type)?'🎵':'📄';
 if(!k){var im=el('img');im.src=URL.createObjectURL(f);im.alt='';t.append(im)}else t.append(el('span','ico',k));t.append(el('span','fn',f.name),el('span','fs',fsize(f.size)));var x=btn('✕',function(){att.splice(i,1);paintAtt();fit()});x.setAttribute('aria-label','Remove '+f.name);t.append(x);c.append(t)})}
text.addEventListener('paste',function(e){var d=e.clipboardData;if(!d||!d.files||!d.files.length)return;var tx=(d.getData('text/plain')||'').trim(),names=Array.from(d.files).map(function(f){return f.name});
 if(tx&&names.indexOf(tx)<0&&!/^\S+\.\w{2,4}$/.test(tx))return;e.preventDefault();addFiles(d.files)});
['dragenter','dragover'].forEach(function(ev){$('pane').addEventListener(ev,function(e){if(e.dataTransfer&&Array.from(e.dataTransfer.types||[]).indexOf('Files')>=0){e.preventDefault();$('pane').classList.add('drop')}})});
['dragleave','drop'].forEach(function(ev){$('pane').addEventListener(ev,function(e){if(ev==='dragleave'&&e.relatedTarget&&$('pane').contains(e.relatedTarget))return;$('pane').classList.remove('drop')})});
$('pane').addEventListener('drop',function(e){if(e.dataTransfer&&e.dataTransfer.files.length){e.preventDefault();addFiles(e.dataTransfer.files)}});
function filesNode(fs){var w=el('div','docs files');fs.forEach(function(f){var u=f.url;
 if(f.kind==='image'){var im=el('img');im.src=u;im.alt=f.name||'';im.loading='lazy';var b=btn('',function(){var g=el('img');g.src=u;g.style.maxWidth='100%';dlg(f.name||'Photo',el('div','db',g))});b.setAttribute('aria-label','Open '+(f.name||'photo'));b.append(im);w.append(b)}
 else if(f.kind==='video'){var v=el('video');v.controls=true;v.preload='metadata';v.src=u;v.setAttribute('playsinline','');w.append(v)}
 else if(f.kind==='audio'){var a=el('audio');a.controls=true;a.preload='metadata';a.src=u;w.append(a)}
 else{var l=el('a','fl','📄 '+(f.name||'File')+' · '+fsize(f.bytes||0));l.href=u;l.target='_blank';l.rel='noopener';w.append(l)}});return w}

/* ---------- polling ---------- */
function soon(){clearTimeout(timer);timer=setTimeout(poll,500)}
function poll(){clearTimeout(timer);fetch('api/chat?after='+last,{credentials:'same-origin',cache:'no-store'}).then(function(r){if(r.redirected||r.status===401){location.href='login.html';throw 0}return r.json()}).then(function(d){if(!d.ok)throw 0;
  if(epoch&&d.epoch&&d.epoch!==epoch){epoch='';last=0;items={};order=[];return soon()}epoch=d.epoch||epoch;
  var ch=d.items.length>0||typing!==d.typing||!online;typing=d.typing;alive=d.alive;online=true;queue=d.queue||[];jobs=d.jobs||{};Object.keys(d.desks||{}).forEach(function(k){if(D[k])D[k].state=d.desks[k]});
  d.items.forEach(function(i){last=Math.max(last,i.n);if(i.kind==='upd'){if(items[i.ref])Object.assign(items[i.ref],i.patch)}else{if(!items[i.id])order.push(i.id);items[i.id]=i;if(i.cid)pend=pend.filter(function(p){return p.cid!==i.cid})}});
  pend=pend.filter(function(p){return p.err||!(p.btn&&!p.text)});
  if(seen.base==null){seen.base=last;try{localStorage.setItem('hq_seen',JSON.stringify(seen))}catch(e){}}if(ch||first)draw();head();list();
 }).catch(function(){online=false;head()}).then(function(){timer=setTimeout(poll,document.hidden?30000:(typing||pend.length)?1200:3500)})}
document.addEventListener('visibilitychange',function(){if(!document.hidden)poll()});
matchMedia('(min-width:820px)').addEventListener('change',function(){draw(true);list()});
if(window.visualViewport)visualViewport.addEventListener('resize',function(){document.body.style.height=visualViewport.height+'px';window.scrollTo(0,0);if(nearEnd()||document.activeElement===text)log.scrollTop=log.scrollHeight});
var q=new URLSearchParams(location.search).get('to');if(q)history.replaceState(null,'',location.pathname+(D[q]?'#'+q:''));
route();poll();
})();
