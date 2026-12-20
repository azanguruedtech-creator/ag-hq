(function(){
'use strict';
var HQ=JSON.parse(document.getElementById('hqdata').textContent||'{}'),D={};(HQ.desks||[]).forEach(function(d){D[d.key]=d});
var CHIEF='chief-of-staff',$=function(i){return document.getElementById(i)},log=$('log'),text=$('text');
var last=0,epoch='',items={},order=[],pend=[],to='',reply=null,queue=[],typing='',alive=true,online=true,timer=null,first=true,fileFor=null;
function el(t,c){var e=document.createElement(t);if(c)e.className=c;for(var i=2;i<arguments.length;i++){var a=arguments[i];if(a!=null&&a!==false)e.append(a)}return e}
function btn(label,fn,c){var b=el('button',c||'',label);b.type='button';b.addEventListener('click',fn);return b}
function av(k){return HQPeople.node(HQPeople.head(k),'av')}
function name(k){return D[k]?D[k].name:'Team'}
function hhmm(s){return new Date(s).toLocaleTimeString('en-IN',{hour:'numeric',minute:'2-digit'})}
function dayOf(s){var d=new Date(s),n=new Date(),y=new Date(Date.now()-864e5);return d.toDateString()===n.toDateString()?'Today':d.toDateString()===y.toDateString()?'Yesterday':d.toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'})}
function rich(s){var d=el('div','tx');String(s).replace(/`([^`\n]+)`/g,'$1').split(/(\*\*[^*\n]+\*\*)/).forEach(function(p){if(/^\*\*.+\*\*$/.test(p))d.append(el('b','',p.slice(2,-2)));else d.append(p)});return d}
function dlg(title,body){var x=$('dlg'),c=btn('✕',function(){x.close()});c.setAttribute('aria-label','Close');x.replaceChildren(el('div','dh',el('b','',title),c),body);if(!x.open)x.showModal();x.scrollTop=0}
$('dlg').addEventListener('click',function(e){if(e.target===this)this.close()});
function docs(list){if(!list||!list.length)return null;var w=el('div','docs');list.forEach(function(p){var n=p.replace(/^out\//,'').split('/').join('-');
  if(/\.md$/.test(p)){var t=p.split('/').pop().replace(/\.md$/,'').replace(/^(\d{4})-(\d\d)-(\d\d)-?/,'').replace(/-/g,' ')||'Open';w.append(btn('📄 '+t.charAt(0).toUpperCase()+t.slice(1),function(){openDoc('docs/'+n.replace(/\.md$/,'')+'.html',t)}))}
  else if(/\.mp4$/.test(p)){var v=el('video');v.controls=true;v.preload='metadata';v.src='media/'+n;v.setAttribute('playsinline','');w.append(v)}
  else{var im=el('img');im.src='media/'+n;im.alt='';im.loading='lazy';var b=btn('',function(){var g=el('img');g.src=im.src;g.style.maxWidth='100%';dlg('Image',el('div','db',g))});b.setAttribute('aria-label','Open image');b.append(im);w.append(b)}});return w}
function openDoc(u,t){fetch(u,{credentials:'same-origin'}).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(h){var d=new DOMParser().parseFromString(h,'text/html').querySelector('.doc');if(!d)throw 0;d.className='db';dlg(t.charAt(0).toUpperCase()+t.slice(1),document.importNode(d,true))}).catch(function(){dlg('File',el('div','db','Yeh file abhi nahi khul rahi. Thodi der mein dobara dekhein.'))})}

/* ---------- sending ---------- */
function cid(){var a=new Uint8Array(12);crypto.getRandomValues(a);return Array.from(a,function(x){return('0'+x.toString(16)).slice(-2)}).join('')}
function post(o){var f=new FormData();Object.keys(o).forEach(function(k){if(o[k]&&k!=='shown'&&k!=='err'&&k!=='at')k==='audio'?f.append('audio',o.audio,o.audio.name):f.append(k,o[k])});
 return fetch('api/chat',{method:'POST',body:f,credentials:'same-origin',headers:{'X-AG-HQ':'1'}}).then(function(r){if(r.redirected||r.status===401){location.href='login.html';throw{m:''}}return r.json().catch(function(){throw{m:'Server error'}})}).then(function(d){if(!d.ok)throw{m:d.error||'Nahi gaya'};soon()})}
function say(o){o.cid=o.cid||cid();o.at=new Date().toISOString();o.err='';if(pend.indexOf(o)<0)pend.push(o);draw(true);post(o).catch(function(e){o.err=(e&&e.m)||'Network nahi mila';draw(true)})}
function press(it,b,t,node){if(node)node.querySelectorAll('button').forEach(function(x){x.disabled=true});post({cid:cid(),btn:b,ref:it.id,text:t||''}).catch(function(e){if(node)node.querySelectorAll('button').forEach(function(x){x.disabled=false});dlg('Not sent',el('div','db',((e&&e.m)||'Network nahi mila')+'. Dobara dabayein.'))})}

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
 var r=el('div','');r.style.minWidth=0;r.append(el('div','kick','Kaam → '+name(it.to)),el('div','t',it.title||''));
 if(it.text&&it.text!==it.title)r.append(el('details','',el('summary','','Details'),el('div','tx',it.text)));
 r.append(el('span','st '+k,s));c.append(el('div','work',av(it.to),r));var ds=docs(it.links);if(ds)c.append(ds);
 if(it.inbox_id&&!it.undone&&it.undo!==''&&/Likh liya|bhej diya/.test(s))c.append(btn('Undo',function(){press(it,'undo','',c)},'lnk'))}
function confirmCard(it,c){c.append(el('div','kick','Maine yeh samjha'),rich(it.text));if(it.answered){c.append(el('div','ans','✓ '+it.answered));return}
 var b=el('div','bt');b.append(btn('Yes, correct',function(){press(it,'confirm','',b)},'p'),btn('No',function(){press(it,'cancel','',b)}));c.append(b)}
function bubble(it,prev){var me=it.from==='owner',same=prev&&prev.from===it.from&&new Date(it.at)-new Date(prev.at)<3e5&&dayOf(prev.at)===dayOf(it.at),m=el('div','m'+(me?' me':'')+(same?' same':'')),b=el('div','b'+(it.kind==='text'?'':' card'));
 if(!me){m.append(av(it.from));if(!same)b.append(el('div','nm',name(it.from)+(it.mention?' → '+name(it.mention):'')))}
 if(it.re)b.append(el('div','re',it.re));if(me&&it.to)b.append(el('div','re','To: '+name(it.to)));
 if(it.kind==='q')question(it,b);else if(it.kind==='work')work(it,b);else if(it.kind==='confirm')confirmCard(it,b);
 else if(it.kind==='act'){var a=el('div','act');(it.lines||[]).forEach(function(l){a.append(el('div','',l))});b.append(a);var d2=docs(it.links);if(d2)b.append(d2)}
 else{b.append(rich((it.voice?'🎤 ':'')+it.text));var d=docs(it.links);if(d)b.append(d)}
 b.append(el('time','',hhmm(it.at)));m.append(b);return m}

/* ---------- drawing ---------- */
function nearEnd(){return log.scrollHeight-log.scrollTop-log.clientHeight<140}
function draw(force){var stick=force||first||nearEnd(),open={};log.querySelectorAll('[data-id]').forEach(function(n){if(n.querySelector('details[open]'))open[n.dataset.id]=1});
 var f=document.createDocumentFragment(),prev=null,day='';order.forEach(function(id){var it=items[id],d=dayOf(it.at);if(d!==day){f.append(el('div','day',d));day=d;prev=null}var n=bubble(it,prev);n.dataset.id=id;if(open[id]){var x=n.querySelector('details');if(x)x.open=true}f.append(n);prev=it});
 pend.forEach(function(p){if(p.btn&&!p.text)return;var m=el('div','m me pend'),b=el('div','b',p.audio?'🎤 Voice message':rich(p.text));if(p.err){m.className='m me';b.append(btn(p.err+'. Retry',function(){say(p)},'fail'))}m.append(b);f.append(m)});
 if(typing){var t=el('div','m');t.append(av(typing),el('div','b',el('span','typing',el('i'),el('i'),el('i'))));f.append(t)}
 log.replaceChildren(f);if(stick)log.scrollTop=log.scrollHeight;first=false;$('down').hidden=nearEnd()}
function head(){$('sub').textContent=!online?'No internet. Message bhejne par Retry aayega.':typing?name(typing)+' likh rahe hain…':alive?'Chief of Staff aur 15 desks':'Chief abhi offline. Message save hoga, jawab baad mein.';
 var q=$('qbtn');q.hidden=!queue.length;q.textContent='Sawaal '+queue.length}
function people(){var n=$('people');n.replaceChildren();var ks=[CHIEF].concat((HQ.desks||[]).map(function(d){return d.key}).filter(function(k){return k!==CHIEF}));
 ks.forEach(function(k){var d=D[k],b=btn('',function(){to=(to===k||k===CHIEF)?'':k;people();ctx();text.focus()},'who'),w=el('span','wrap',av(k),el('i','dot '+(d?d.state:'')));b.append(w,k===CHIEF?'Chief':name(k));b.setAttribute('aria-pressed',String(to?to===k:k===CHIEF));b.title=name(k);n.append(b)})}
function ctx(){var c=$('ctx');c.replaceChildren();c.hidden=!(to||reply);if(reply)c.append(el('span','l','Reply: '+reply.label));else if(to)c.append(av(to),el('span','l','To: '+name(to)));
 if(to||reply){var x=btn('✕',function(){if(reply)reply=null;else to='';people();ctx()});x.setAttribute('aria-label','Remove');c.append(x)}text.placeholder=reply?'Your answer':to?'Message '+name(to):'Message'}
$('qbtn').addEventListener('click',function(){var b=el('div','db');queue.forEach(function(q){b.append(btn('',function(){$('dlg').close();post({cid:cid(),btn:'bring',ref:q.id}).catch(function(){})},'ql'));b.lastChild.append(av(D[q.from]?q.from:CHIEF),el('span','',q.q,el('small','',name(q.from)+(q.later?' · Later':''))))});dlg('Aapke jawab ka intezaar ('+queue.length+')',b)});
$('down').addEventListener('click',function(){log.scrollTop=log.scrollHeight});log.addEventListener('scroll',function(){$('down').hidden=nearEnd()});

/* ---------- composer ---------- */
function fit(){text.style.height='auto';text.style.height=Math.min(text.scrollHeight+2,132)+'px';var has=!!text.value.trim();$('send').hidden=!has;$('mic').hidden=has}
text.addEventListener('input',fit);
text.addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing&&matchMedia('(pointer:fine)').matches){e.preventDefault();send()}});
$('composer').addEventListener('submit',function(e){e.preventDefault();send()});
function send(){var t=text.value.trim();if(!t)return;var o={text:t,to:reply?'':to};if(reply){o.ref=reply.id;o.btn=reply.btn}text.value='';reply=null;fit();ctx();say(o)}
var mr=null,chunks=[],t0=0,tick=null;
$('mic').addEventListener('click',function(){if(mr&&mr.state==='recording'){mr.stop();return}
 if(!navigator.mediaDevices||!window.MediaRecorder){dlg('Voice',el('div','db','Is browser mein recording nahi chalti. Keyboard ka mic istemaal karein.'));return}
 navigator.mediaDevices.getUserMedia({audio:true}).then(function(s){var mt=['audio/mp4','audio/webm','audio/ogg'].filter(function(x){return MediaRecorder.isTypeSupported(x)})[0];mr=mt?new MediaRecorder(s,{mimeType:mt}):new MediaRecorder(s);chunks=[];
  mr.ondataavailable=function(e){if(e.data.size)chunks.push(e.data)};
  mr.onstop=function(){clearInterval(tick);s.getTracks().forEach(function(x){x.stop()});$('mic').classList.remove('rec');$('mic').setAttribute('aria-label','Record a voice message');ctx();var ty=mr.mimeType||'audio/webm',ex=/mp4/.test(ty)?'m4a':/ogg/.test(ty)?'ogg':'webm';if(Date.now()-t0<900)return;
   var o={to:reply?'':to,audio:new File([new Blob(chunks,{type:ty})],'v.'+ex,{type:ty})};if(reply)o.ref=reply.id;reply=null;ctx();say(o)};
  mr.start();t0=Date.now();$('mic').classList.add('rec');$('mic').setAttribute('aria-label','Stop and send');var show=function(){var n=Math.floor((Date.now()-t0)/1000);text.placeholder='Recording '+Math.floor(n/60)+':'+('0'+n%60).slice(-2)+' · tap to send';if(n>=300)mr.stop()};show();tick=setInterval(show,500)
 }).catch(function(){dlg('Mic',el('div','db','Mic ki permission nahi mili. Browser settings mein allow karein.'))})});
function pick(f,accept){fileFor=f;var i=$('file');i.value='';i.accept=accept||'.webm,.ogg,.mp3,.m4a,.wav,.aac,.mp4,.mov,.jpg,.jpeg,.png,.webp,.heic,.pdf';i.click()}
$('attach').addEventListener('click',function(){pick({to:to||CHIEF})});
$('file').addEventListener('change',function(){var f=this.files[0];if(!f)return;var fd=new FormData(),act,note=text.value.trim();fd.append('file',f,f.name);
 if(fileFor.task){act='answer';fd.append('task_id',fileFor.task);fd.append('choice','');fd.append('text',note)}else{act='task';fd.append('to',fileFor.to);fd.append('title',note?note.slice(0,180):'File: '+f.name);fd.append('text',note)}
 var p=el('progress');p.max=100;p.value=0;p.style.width='100%';var msg=el('p','','Bhej raha hoon: '+f.name);dlg('Upload',el('div','db',msg,p));var x=new XMLHttpRequest();x.open('POST','api/inbox?action='+act);x.setRequestHeader('X-AG-HQ','1');
 x.upload.onprogress=function(e){if(e.lengthComputable)p.value=e.loaded/e.total*100};
 x.onload=function(){var d=null;try{d=JSON.parse(x.responseText)}catch(e){}if(d&&d.ok){text.value='';fit();$('dlg').close();soon()}else{p.remove();msg.textContent='Nahi gaya: '+((d&&d.error)||'server error')}};x.onerror=function(){p.remove();msg.textContent='Network nahi mila. Dobara try karein.'};x.send(fd)});

/* ---------- polling ---------- */
function soon(){clearTimeout(timer);timer=setTimeout(poll,500)}
function poll(){clearTimeout(timer);fetch('api/chat?after='+last,{credentials:'same-origin',cache:'no-store'}).then(function(r){if(r.redirected||r.status===401){location.href='login.html';throw 0}return r.json()}).then(function(d){if(!d.ok)throw 0;
  if(epoch&&d.epoch&&d.epoch!==epoch){epoch='';last=0;items={};order=[];return soon()}epoch=d.epoch||epoch;
  var ch=d.items.length>0||typing!==d.typing||!online;typing=d.typing;alive=d.alive;online=true;queue=d.queue||[];var mv=false;Object.keys(d.desks||{}).forEach(function(k){if(D[k]&&D[k].state!==d.desks[k]){D[k].state=d.desks[k];mv=true}});if(mv)people();
  d.items.forEach(function(i){last=Math.max(last,i.n);if(i.kind==='upd'){if(items[i.ref])Object.assign(items[i.ref],i.patch)}else{if(!items[i.id])order.push(i.id);items[i.id]=i;if(i.cid)pend=pend.filter(function(p){return p.cid!==i.cid})}});
  pend=pend.filter(function(p){return p.err||!(p.btn&&!p.text)});
  if(ch||first)draw();head();if(!document.hidden)try{localStorage.setItem('hq_chat_seen',String(last))}catch(e){}
 }).catch(function(){online=false;head()}).then(function(){timer=setTimeout(poll,document.hidden?30000:(typing||pend.length)?1200:3500)})}
document.addEventListener('visibilitychange',function(){if(!document.hidden)poll()});
if(window.visualViewport)visualViewport.addEventListener('resize',function(){document.body.style.height=visualViewport.height+'px';window.scrollTo(0,0);if(nearEnd()||document.activeElement===text)log.scrollTop=log.scrollHeight});
var q=new URLSearchParams(location.search).get('to');if(q&&D[q]&&q!==CHIEF)to=q;
people();ctx();fit();poll();
})();
