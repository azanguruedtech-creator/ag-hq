(function(){
'use strict';
var HQ=JSON.parse(document.getElementById('hqdata').textContent||'{}');
var S={gst:(function(){try{return localStorage.getItem('hq_gst')!=='0'}catch(e){return true}})(),live:null,metrics:null,ads:null,adsMissing:false,period:(function(){try{return localStorage.getItem('hq_period')||'7'}catch(e){return '7'}})(),from:(function(){try{return localStorage.getItem('hq_from')||''}catch(e){return ''}})(),to:(function(){try{return localStorage.getItem('hq_to')||''}catch(e){return ''}})(),sort:{k:'cpp_7d',dir:1},stamp:{}};
var $=function(id){return document.getElementById(id)};
function h(tag,attrs){var e=document.createElement(tag);if(attrs)for(var k in attrs){if(k==='class')e.className=attrs[k];else if(k==='on')for(var ev in attrs.on)e.addEventListener(ev,attrs.on[ev]);else e.setAttribute(k,attrs[k])}
 (function add(list){for(var i=0;i<list.length;i++){var c=list[i];if(c==null||c===false)continue;if(Array.isArray(c)){add(c);continue}e.append(c.nodeType?c:document.createTextNode(String(c)))}})(Array.prototype.slice.call(arguments,2));return e}
function inr(v){return v==null||isNaN(v)?'–':'₹'+Math.round(Number(v)).toLocaleString('en-IN')}
function num(v){return v==null||isNaN(v)?'–':Number(v).toLocaleString('en-IN')}
function x2(v){return v==null||!isFinite(v)?'–':(Math.round(v*100)/100).toFixed(2)+'x'}
var MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
function dlabel(d){var p=String(d).split('-');return p.length<3?String(d):(+p[2])+' '+MON[+p[1]-1]}
function hhmm(iso){var d=new Date(iso);return isNaN(d)?'':d.toLocaleTimeString('en-IN',{hour:'2-digit',minute:'2-digit'})}
function sum(a,k){return a.reduce(function(s,r){return s+(Number(r[k])||0)},0)}
function div(a,b){return b>0?a/b:null}

/* ---------- dialog ---------- */
var dlg=h('dialog',{class:'dlg','aria-modal':'true'});document.body.append(dlg);
function closeDlg(){if(dlg.open)dlg.close()}
dlg.addEventListener('click',function(e){if(e.target===dlg)closeDlg()});
function openDlg(title,nodes){dlg.replaceChildren(h('button',{class:'x','aria-label':'Close',on:{click:closeDlg}},'✕'),h('div',{class:'in'},h('h3',null,title)));
 nodes.forEach(function(n){dlg.firstChild.nextSibling.append(n)});if(!dlg.open)dlg.showModal();}
function explain(ex,valueText){var n=[];if(valueText)n.push(h('div',{class:'val'},valueText));
 var dl=h('dl');[['Kya hai',ex.what],['Kaise nikala',ex.how],['Kitna hona chahiye',ex.much],['Kyun zaroori',ex.why],['Kya karein',ex.todo]].forEach(function(p){if(p[1]){dl.append(h('dt',null,p[0]),h('dd',null,p[1]))}});
 n.push(dl);openDlg(ex.title,n)}

var EX={
 rec:{title:'Recurring (har mahine ki fees)',what:'Purane learners ki dobara aayi fees. Yeh nayi sale nahi hai, isliye alag hai.',how:'AutoPay ki agli kisht, haath se darj ki gayi monthly fees, aur wahi monthly plan dobara lena.',why:'Ads ka ROAS sirf nayi sale se banta hai. Fees usme mil jaye to ads jhoothe achhe dikhte hain.',todo:'Yeh gire to renewals aur AutoPay fail hone wale learners dekho.'},
 rev:{title:'Aaj ki nayi sale',what:'Aaj IST din mein jitni nayi sale hui. Purane learners ki monthly fees isme nahi, woh Recurring mein hai.',how:'Hamare server ke paid orders ka jod, recurring hata kar. Har minute update hota hai.',much:'Roz ki kamai ad spend se kam se kam 2-3 guna honi chahiye.',why:'Yeh asli paisa hai, ads ke dashboard ka andaza nahi.',todo:'Agar kal se bahut kam hai to alerts aur unfinished checkouts dekho.'},
 spend:{title:'Ad spend (Meta ka kharcha)',what:'Meta ads par is period mein kitna paisa laga.',how:'Meta Ads account ke din-wise spend ka jod (ads.json).',much:'Aapke daily budget ke aaspaas; achanak double ho to check karo.',why:'Kamai se zyada kharcha matlab nuksan.',todo:'Spend badh raha hai par orders nahi, to worst campaign ko pause karne ka socho.'},
 cpp:{title:'Cost per purchase (Blended)',what:'Ek paid order laane mein ads par kitna kharcha aaya.',how:'Ad spend ÷ HAMARI nayi sale ke orders (sirf Meta ke nahi). Purane learners ki monthly fees nahi ginte. Isliye ise blended kehte hain.',much:'Jitna kam utna accha. Course ki price se bahut neeche hona chahiye, taaki margin bache.',why:'Yeh batata hai ads se profit ho raha hai ya nahi.',todo:'Agar cost price ke paas pahunch raha hai to creative ya audience badlo, ya worst campaign band karo.'},
 roas:{title:'ROAS',what:'Ads par har ₹1 kharch karke kitne ₹ kamai hui.',how:'Nayi sale ÷ Ad spend. Purane learners ki monthly fees (recurring) isme nahi ginte.',much:'1x se neeche matlab nuksan. 3x ya zyada accha hai.',why:'Ek number mein profit-health dikhata hai.',todo:'1x ke neeche ho to spend kam karo ya kaam karne wale campaign par shift karo.'},
 metacpp:{title:'Cost per purchase (Meta ke hisaab se)',what:'Meta jitne purchases apne aap ko credit karta hai, unke hisaab se cost.',how:'Ad spend ÷ Meta-reported purchases. Meta sirf wohi orders ginta hai jo uske ad se jude (attribution).',much:'Blended se aksar alag hota hai.',why:'Blended CPP hamare asli orders par hai; Meta wala sirf Meta ka claim. Dono ka fark attribution ka hai: kuch log ad dekhkar baad mein seedha ya Google se kharidte hain, jo Meta nahi ginta (ya kabhi zyada ginta hai).',todo:'Faisle ke liye blended CPP ko pehle dekho; Meta CPP se campaign ko aapas mein compare karo.'},
 last:{title:'Last paid order',what:'Sabse recent paid order ka time aur amount.',how:'Server ke live data se, har minute.',why:'Bahut der se koi order na aaye to checkout ya payment mein dikkat ho sakti hai.',todo:'Din mein 3-4 ghante se zyada gap ho to checkout test karwao (khud payment mat karo, team ko batao).'},
 pend:{title:'Unfinished / Failed checkouts (aaj)',what:'Jinhone checkout shuru kiya par paise nahi diye (unfinished), aur jinka payment fail hua (failed).',how:'Aaj ke orders jo paid nahi hue, status ke hisaab se ginti.',why:'Yeh log kharidne ke bahut paas the. Recover karna sabse sasta hai.',todo:'Failed bahut ho to Razorpay/payment issue check karwao; unfinished ko reminder bhejne ka plan banao.'},
 signups:{title:'Aaj ke signups',what:'Aaj kitne naye log register hue.',how:'Aaj bane naye accounts ki ginti.',why:'Signups aage chalke paid learners ban sakte hain.',todo:'Signup tez par orders kam ho to follow-up/trial ka funnel dekho.'},
 c_rev:{title:'New sale vs Ad spend (per day)',what:'Har din hari patti = nayi sale, sunehri line = ad spend, baingani line = recurring fees. Sab ₹ mein ek hi scale par.',how:'Nayi sale aur recurring: hamare paid orders. Spend: Meta ads.json.',why:'Patti line se upar rahe to ads se kamai ho rahi hai.',todo:'Jis din line patti ke upar gayi, us din ke campaign aur creative dekho. Din par tap karke detail kholo.'},
 c_ord:{title:'New orders and Cost per purchase (per day)',what:'Upar: roz ke nayi sale ke orders. Neeche: roz ka blended cost per purchase (spend ÷ orders).',how:'Orders: hamare server. CPP: Meta spend ÷ hamare orders.',why:'Orders badhein aur CPP gire to ads accha chal rahe hain.',todo:'CPP achanak upar jaye to us din ki spend aur orders dekho.'},
 c_sig:{title:'Signups and Learners (per day)',what:'Upar: roz ke naye signups. Neeche: us din kitne learners ne app/site use kiya.',how:'Hamare server ke metrics (30 min mein refresh).',why:'Growth aur engagement ek saath dikhta hai.',todo:'Signup badhe par learners na badhein to onboarding sudharo.'},
 gst:{title:'Ad spend: With / Without GST',what:'Meta ke spend number mein GST shamil hota hai ya nahi, yeh switch tay karta hai.',how:'With GST = Meta ka spend x 1.18. Without GST = Meta ka asli number.',why:"Meta 'Amount spent' me GST shamil nahi hota; India me Meta 18% GST upar se lagata hai. Asli kitna paisa gaya = With GST.",todo:'Agar ad account par GSTIN hai to CA se poochein, 18% input credit mil sakta hai. Exact paid amount: Meta Billing & payments ke invoice me. Revenue ke numbers par is switch ka asar nahi hota.'},
 src:{title:'Sales by source',what:'Kharidne wala kahan se aaya: Google Ads, YouTube Ads, Facebook, Instagram, seedha ya app.',how:'Har order par darj aakhri ad ya link se (30 din tak yaad rehta hai). Har 30 minute mein naya.',why:'Isse pata chalta hai kis jagah ka paisa sale la raha hai.',todo:'Google ka kharcha abhi Google Ads mein dekhein; wahan ka kharcha aur yahan ki sale milakar faisla karein.'},
 camp:{title:'Campaigns',what:'Har Meta campaign ka spend, purchases aur cost per purchase (7 aur 30 din).',how:'Meta se; purchases Meta ke attribution ke hisaab se hain.',why:'Sabse mehnge campaign yahin pakde jaate hain. Laal rows sabse kharab CPP wale hain.',todo:'Laal rows par creative/audience badlo ya pause karo (pehle Ads desk se baat karo). Header par tap karke sort karo.'}
};
var PERIODS={today:'Today',yesterday:'Yesterday',7:'Last 7 days',30:'Last 30 days',month:'This month',lastmonth:'Last month',custom:'Custom'};
function savePeriod(){try{localStorage.setItem('hq_period',S.period);localStorage.setItem('hq_from',S.from||'');localStorage.setItem('hq_to',S.to||'')}catch(e){}}
var GSTK=1.18;function gm(){return S.gst?GSTK:1}

/* ---------- fetch ---------- */
function getJ(u){return fetch(u+'?'+Date.now(),{cache:'no-store'}).then(function(r){if(!r.ok)throw new Error(r.status);return r.json()})}
function loadLive(){getJ('data/live.json').then(function(d){S.live=d;S.stamp.live=d.generated_at;renderMoney();renderStamp()}).catch(function(){S.live=null;renderMoney();renderStamp()})}
function loadSlow(){getJ('data/metrics.json').then(function(d){S.metrics=d;S.stamp.metrics=d.generated_at;renderAll()}).catch(function(){S.metrics=null;renderAll()});
 getJ('data/ads.json').then(function(d){S.ads=d;S.adsMissing=false;S.stamp.ads=d.generated_at;renderAll()}).catch(function(){S.ads=null;S.adsMissing=true;renderAll()})}
function renderAll(){renderMoney();renderAlerts();renderCharts();renderSources();renderCamps();renderTopAds();renderOther();renderStamp()}
function renderStamp(){var t=$('stamp');if(!t)return;var p=[];if(S.stamp.live)p.push('live '+hhmm(S.stamp.live));if(S.stamp.metrics)p.push('data '+hhmm(S.stamp.metrics));if(S.stamp.ads)p.push('ads '+hhmm(S.stamp.ads));t.textContent=p.length?'Updated '+p.join(' · '):'Loading…'}

/* ---------- data helpers ---------- */
/* orders and revenue = new sales only; monthly fees of old learners stay in rec_* */
function fresh(r){return r&&r.new_revenue!=null?Object.assign({},r,{orders:r.new_orders,revenue:r.new_revenue}):r}
function merged(){var m=S.metrics&&S.metrics.series||[];var ad={};((S.ads&&S.ads.days)||[]).forEach(function(r){ad[r.day]=r});
 return m.map(function(r0){var r=fresh(r0),a=ad[r.day]||null;var sp=a?Number(a.spend)*gm():null;return {day:r.day,orders:r.orders,revenue:r.revenue,rec_orders:r.rec_orders,rec_revenue:r.rec_revenue,pending:r.pending,failed:r.failed,signups:r.signups,learners:r.learners,spend:sp,mpurch:a?Number(a.purchases):null,clicks:a?a.clicks:null,impr:a?a.impressions:null,trials:a?a.trials:null,cpp:a&&r.orders>0?sp/r.orders:null,hasAd:!!a}})}
function ymd(d){return d.getUTCFullYear()+'-'+('0'+(d.getUTCMonth()+1)).slice(-2)+'-'+('0'+d.getUTCDate()).slice(-2)}
function pd(s){var p=String(s).split('-');return new Date(Date.UTC(+p[0],+p[1]-1,+p[2]))}
function addDays(s,n){var d=pd(s);d.setUTCDate(d.getUTCDate()+n);return ymd(d)}
function dataDays(){var m=S.metrics&&S.metrics.series||[];return m.map(function(r){return r.day})}
function todayStr(){var d=S.live&&S.live.today&&S.live.today.day;if(d)return d;var a=dataDays();return a.length?a[a.length-1]:ymd(new Date())}
function range(){var t=todayStr(),p=S.period,f,e;
 if(p==='today'){f=e=t}else if(p==='yesterday'){f=e=(S.live&&S.live.yesterday&&S.live.yesterday.day)||addDays(t,-1)}
 else if(p==='7'){e=t;f=addDays(t,-6)}else if(p==='30'){e=t;f=addDays(t,-29)}
 else if(p==='month'){e=t;f=t.slice(0,8)+'01'}
 else if(p==='lastmonth'){var first=pd(t.slice(0,8)+'01');first.setUTCDate(0);e=ymd(first);f=e.slice(0,8)+'01'}
 else{f=S.from||addDays(t,-6);e=S.to||t;if(f>e){var x=f;f=e;e=x}}
 return {from:f,to:e,single:f===e}}
function rangeLabel(){var r=range();return r.single?dlabel(r.from):dlabel(r.from)+' – '+dlabel(r.to)}
function periodRows(){var r=range();return merged().filter(function(x){return x.day>=r.from&&x.day<=r.to})}
function chartRows(){var r=range(),m=merged();if(r.single){var i=-1;m.forEach(function(x,k){if(x.day===r.from)i=k});if(i<0)return [];return m.slice(Math.max(0,i-7),i+1).map(function(x,k,a){return Object.assign({},x,{hl:k===a.length-1})})}
 return m.filter(function(x){return x.day>=r.from&&x.day<=r.to})}
function customDlg(){var d=dataDays(),mn=d[0]||'',mx=d[d.length-1]||todayStr(),r=range(),f=h('input',{type:'date',min:mn,max:mx,value:r.from}),t=h('input',{type:'date',min:mn,max:mx,value:r.to}),msg=h('div',{class:'small'});
 openDlg('Custom range',[h('div',null,'From '),f,h('div',{style:'margin-top:8px'},'To '),t,h('div',{class:'small',style:'margin-top:8px'},'Data available from '+(mn||'–')),h('div',{class:'btns act',style:'margin-top:10px'},h('button',{type:'button',on:{click:function(){if(!f.value||!t.value){msg.textContent='Dono dates chuno.';return}S.period='custom';S.from=f.value;S.to=t.value;savePeriod();closeDlg();renderAll()}}},'Apply')),msg])}
function periodStats(){
 var rows=periodRows(),adRows=rows.filter(function(r){return r.hasAd});
 var rg=range(),single=rg.single,t=fresh(single&&S.live?(S.live.today&&S.live.today.day===rg.from?S.live.today:(S.live.yesterday&&S.live.yesterday.day===rg.from?S.live.yesterday:null)):null),orders,rev;
 if(single&&t){orders=t.orders;rev=t.revenue}else if(single){orders=sum(rows,'orders');rev=sum(rows,'revenue')}else{orders=sum(rows,'orders');rev=sum(rows,'revenue')}
 var hasAds=!!S.ads&&adRows.length>0,spend=hasAds?sum(adRows,'spend'):null,mp=hasAds?sum(adRows,'mpurch'):null;
 if(!single&&hasAds){var ro=sum(adRows,'orders'),rr=sum(adRows,'revenue');orders=ro;rev=rr}
 var lastAd=S.ads&&S.ads.days&&S.ads.days.length?S.ads.days[S.ads.days.length-1].day:null;
 return {notyet:single&&!!S.ads&&!hasAds,lastAd:lastAd,orders:orders,rev:rev,spend:spend,mp:mp,cpp:spend==null?null:div(spend,orders),roas:spend==null?null:div(rev,spend),mcpp:spend==null?null:div(spend,mp)}}

/* ---------- money row ---------- */
function tile(cls,k,v,s,ex,val){return h('button',{class:'tile '+(cls||''),on:{click:function(){explain(ex,val||(k+': '+v+(s?' ('+s+')':'')))}}},h('div',{class:'k'},k),h('div',{class:'v'},v),h('div',{class:'s'},s||' '))}
function renderMoney(){var el=$('money');if(!el)return;el.replaceChildren();
 var seg=h('div',{class:'seg',role:'group','aria-label':'Period'});Object.keys(PERIODS).forEach(function(p){seg.append(h('button',{'aria-pressed':String(S.period===p),on:{click:function(){if(p==='custom'){customDlg();return}S.period=p;savePeriod();renderAll()}}},PERIODS[p]))});
 var gst=h('div',{class:'seg',role:'group','aria-label':'GST'},[[false,'Ad spend: Without GST'],[true,'With GST (18%)']].map(function(p){return h('button',{'aria-pressed':String(S.gst===p[0]),on:{click:function(){S.gst=p[0];try{localStorage.setItem('hq_gst',p[0]?'1':'0')}catch(e){}renderAll()}}},p[1])}));
 el.append(h('div',{class:'toolbar'},seg,gst,h('button',{class:'info',style:'margin-bottom:8px',on:{click:function(){explain(EX.gst)}}},'What is GST?'),h('span',{class:'upd',id:'stamp'})));
 var L=S.live,t=fresh(L&&L.today),y=fresh(L&&L.yesterday),st=periodStats(),pl=S.period==='custom'||S.period==='month'||S.period==='lastmonth'?rangeLabel():PERIODS[S.period];
 if(!L)el.append(h('div',{class:'empty'},'Live data abhi available nahi hai.'));
 var noad='Ad spend not connected yet';
 var tiles=h('div',{class:'tiles'});
 tiles.append(tile('top','New sale today',t?inr(t.revenue):'–',t?t.orders+' orders'+(y?' · kal '+inr(y.revenue):''):'',EX.rev));
 if(t&&t.rec_revenue!=null)tiles.append(tile('','Recurring today',inr(t.rec_revenue),t.rec_orders+' orders'+(y?' · kal '+inr(y.rec_revenue):''),EX.rec));
 var ny=st.notyet,nyS='Meta data last: '+(st.lastAd||'–'),gn=S.gst?' · incl. 18% GST':'',nv=function(v,f){return ny?'Not yet':(v==null?'–':f(v))};
 tiles.append(tile('top','Ad spend ('+pl+')',nv(st.spend,inr),ny?nyS:(st.spend==null?noad:(S.gst?'incl. 18% GST':'excl. GST')),EX.spend,st.spend==null?'Meta ad spend connect nahi hai ya is din ka data abhi nahi aaya.':'Spend '+inr(st.spend)+(S.gst?' (Meta amount x 1.18 GST)':' (GST ke bina)')));
 tiles.append(tile('top','Cost / purchase ('+pl+')',nv(st.cpp,inr),ny?nyS:(st.cpp==null?(st.spend==null?noad:'Is period mein orders nahi'):'blended · '+num(st.orders)+' orders'+gn),EX.cpp,st.cpp==null?null:'Spend '+inr(st.spend)+' ÷ '+num(st.orders)+' orders = '+inr(st.cpp)+(S.gst?' (GST ke saath)':'')));
 tiles.append(tile('','ROAS ('+pl+')',nv(st.roas,x2),ny?nyS:(st.roas==null?noad:inr(st.rev)+' ÷ '+inr(st.spend)+gn),EX.roas));
 tiles.append(tile('','Meta cost / purchase ('+pl+')',nv(st.mcpp,inr),ny?nyS:(st.mcpp==null?noad:num(st.mp)+' Meta purchases'+gn),EX.metacpp,st.mcpp==null?null:'Spend '+inr(st.spend)+' ÷ '+num(st.mp)+' Meta purchases = '+inr(st.mcpp)+'. Hamare orders: '+num(st.orders)+' (isliye blended alag hai).'));
 el.append(tiles);
 var t2=h('div',{class:'tiles',style:'margin-top:10px'});
 t2.append(tile('','Last paid order',L&&L.last_paid?hhmm(L.last_paid.at):'–',L&&L.last_paid?inr(L.last_paid.amount):'koi nahi',EX.last));
 t2.append(tile('','Unfinished / failed today',t?t.pending+' / '+t.failed:'–','checkouts',EX.pend));
 t2.append(tile('','Signups today',t?num(t.signups):'–',y?'kal '+num(y.signups):'',EX.signups));
 el.append(t2);
 if(S.adsMissing)el.append(h('button',{class:'alert',style:'margin-top:10px',on:{click:function(){explain({title:'Ad spend connected nahi hai',what:'Page ko data/ads.json nahi mila.',how:'Is file mein Meta ad account (INR) ke din-wise spend, purchases, clicks, impressions, trials aur campaigns hote hain.',why:'Iske bina cost per purchase aur ROAS nahi nikal sakte.',todo:'Server job se ads.json banwao (Meta read-only access chahiye). Owner ki approval ke baad hi.'})}}},'Ad spend not connected yet. Tap karke dekho kya chahiye.'));
 var st2=$('stamp');if(st2)renderStamp()}

/* ---------- alerts ---------- */
function renderAlerts(){var el=$('alerts');if(!el)return;el.replaceChildren();var a=S.metrics&&S.metrics.alerts||[];
 a.forEach(function(t){el.append(h('button',{class:'alert',on:{click:function(){openDlg('Alert',[h('div',{class:'val'},t),h('dl',null,h('dt',null,'Kya hai'),h('dd',null,'Server ke 30-minute check ne yeh baat pakdi.'),h('dt',null,'Kyun zaroori'),h('dd',null,'Isse payment, login ya orders par asar pad sakta hai.'),h('dt',null,'Kya karein'),h('dd',null,'Chief of Staff ya Guardian desk ko is par task do. Payment/checkout ko khud mat chhedo, pehle tech team ko batao.'))])}}},'⚠ '+t))})}

/* ---------- charts ---------- */
function niceMax(v){if(!(v>0))return 1;var p=Math.pow(10,Math.floor(Math.log10(v))),f=v/p;return (f<=1?1:f<=2?2:f<=2.5?2.5:f<=5?5:10)*p}
function chart(host,rows,spec){
 host.replaceChildren();var W=host.clientWidth||320,Ht=spec.h||170,m={l:spec.yfmt===inr?58:40,r:8,t:8,b:22},pw=W-m.l-m.r,ph=Ht-m.t-m.b,n=rows.length;
 var vals=[];spec.series.forEach(function(s){rows.forEach(function(r){var v=r[s.key];if(v!=null)vals.push(v)})});
 if(!n||!vals.length){host.append(h('div',{class:'empty'},spec.empty||'Data nahi hai.'));return}
 var mx=niceMax(Math.max.apply(null,vals)),ns='http://www.w3.org/2000/svg';
 function el(t,a,txt){var e=document.createElementNS(ns,t);for(var k in a)e.setAttribute(k,a[k]);if(txt!=null)e.textContent=txt;return e}
 var svg=el('svg',{viewBox:'0 0 '+W+' '+Ht,role:'img','aria-label':spec.label});
 var step=pw/n,X=function(i){return m.l+step*(i+.5)},Y=function(v){return m.t+ph-v/mx*ph};
 for(var g=0;g<=4;g++){var gv=mx*g/4,gy=Y(gv);svg.append(el('line',{x1:m.l,x2:W-m.r,y1:gy,y2:gy,stroke:'#e3ebe6','stroke-width':1}));svg.append(el('text',{x:m.l-5,y:gy+4,'text-anchor':'end','font-size':10,fill:'#4d5f56'},spec.yfmt(gv)))}
 var every=Math.max(1,Math.ceil(n/(W<500?5:8)));for(var i=0;i<n;i+=every)svg.append(el('text',{x:X(i),y:Ht-6,'text-anchor':'middle','font-size':10,fill:'#4d5f56'},dlabel(rows[i].day)));
 rows.forEach(function(r,i){if(r.hl)svg.append(el('rect',{x:X(i)-step/2,y:m.t,width:step,height:ph,fill:'#f3d36b',opacity:.3}))});
 spec.series.filter(function(s){return s.type==='bar'}).forEach(function(s){var bw=Math.max(2,step-Math.min(3,step*.3));rows.forEach(function(r,i){var v=r[s.key];if(v==null)return;var y=Y(v),hh=Math.max(v>0?1:0,m.t+ph-y);svg.append(el('rect',{x:X(i)-bw/2,y:m.t+ph-hh,width:bw,height:hh,rx:Math.min(4,bw/2),fill:s.color}))})});
 spec.series.filter(function(s){return s.type==='line'}).forEach(function(s){var d='',pen=false;rows.forEach(function(r,i){var v=r[s.key];if(v==null){pen=false;return}d+=(pen?'L':'M')+X(i).toFixed(1)+' '+Y(v).toFixed(1);pen=true});svg.append(el('path',{d:d,fill:'none',stroke:s.color,'stroke-width':2,'stroke-linejoin':'round'}));
  if(n<=20)rows.forEach(function(r,i){if(r[s.key]!=null)svg.append(el('circle',{cx:X(i),cy:Y(r[s.key]),r:3.5,fill:s.color,stroke:'#fff','stroke-width':2}))})});
 var cross=el('line',{y1:m.t,y2:m.t+ph,stroke:'#0b3b2e','stroke-width':1,opacity:0});svg.append(cross);
 var tip=h('div',{class:'tip'}),wrap=h('div',{class:'cwrap'});wrap.append(svg,tip);host.append(wrap);
 var cur=-1;
 function show(i){if(i<0||i>=n)return;cur=i;var r=rows[i];cross.setAttribute('x1',X(i));cross.setAttribute('x2',X(i));cross.setAttribute('opacity',.5);tip.replaceChildren(h('b',null,r.day));
  spec.series.forEach(function(s){tip.append(h('div',null,s.label+': '+(r[s.key]==null?'–':s.fmt(r[s.key]))))});tip.append(h('u',null,'Tap for day details'));
  tip.style.display='block';var tw=tip.offsetWidth,left=X(i)+12;if(left+tw>W)left=X(i)-tw-12;tip.style.left=Math.max(0,Math.min(left,W-tw))+'px';tip.style.top='4px'}
 function pos(e){var b=svg.getBoundingClientRect();var i=Math.floor(((e.clientX-b.left)/b.width*W-m.l)/step);return Math.max(0,Math.min(n-1,i))}
 svg.addEventListener('pointermove',function(e){if(e.pointerType==='mouse')show(pos(e))});
 svg.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse'){tip.style.display='none';cross.setAttribute('opacity',0)}});
 svg.addEventListener('pointerdown',function(e){var i=pos(e);if(e.pointerType!=='mouse'&&cur!==i){show(i);e.preventDefault();return}});
 svg.addEventListener('click',function(e){var i=pos(e);if(e.pointerType==='mouse'||cur===i)dayDlg(rows[i])});
 svg.style.cursor='pointer';
}
function dayDlg(r){var f=function(l,v){return [l,v==null?'–':v]};var rowsT=[f('New sale',inr(r.revenue)),f('New orders (paid)',num(r.orders)),f('Recurring',r.rec_revenue==null?null:inr(r.rec_revenue)+' · '+num(r.rec_orders)+' orders'),f('Unfinished checkouts',num(r.pending)),f('Failed payments',num(r.failed)),f('Signups',num(r.signups)),f('Learners',num(r.learners)),
  f('Ad spend',r.spend==null?null:inr(r.spend)),f('Cost per purchase (blended)',r.cpp==null?null:inr(r.cpp)),f('ROAS',r.spend?x2(r.revenue/r.spend):null),f('Meta purchases',r.mpurch==null?null:num(r.mpurch)),f('Meta cost per purchase',r.mpurch>0?inr(r.spend/r.mpurch):null),f('Clicks',r.clicks==null?null:num(r.clicks)),f('Impressions',r.impr==null?null:num(r.impr)),f('Trials',r.trials==null?null:num(r.trials))];
 var tb=h('table');rowsT.forEach(function(p){var tr=tb.insertRow();tr.insertCell().textContent=p[0];var c=tr.insertCell();c.textContent=p[1];c.style.fontWeight='700'});
 openDlg('Din ka detail: '+r.day,[tb,h('p',{class:'small'},'Cost per purchase = ad spend ÷ hamare paid orders. Meta wala Meta ke purchases se alag hota hai (attribution).')])}
var CH={green:'#1f8a5b',gold:'#b7791f',blue:'#2563eb',purple:'#7c3aed'};
function legend(a){return h('div',{class:'legend'},a.map(function(s){return h('span',null,h('i',{style:'background:'+s.color}),s.label)}))}
function chartCard(id,ex,specs){var c=$(id);if(!c)return;c.replaceChildren();
 var all=[];specs.forEach(function(s){all=all.concat(s.series)});
 c.append(h('div',{class:'hd'},h('h3',null,ex.title+' · '+rangeLabel()),h('button',{class:'info',on:{click:function(){explain(ex)}}},'What is this?')),legend(all));
 var rows=chartRows();
 if(!rows.length){c.append(h('div',{class:'empty'},'Metrics data abhi available nahi hai.'));return}
 specs.forEach(function(sp){var host=h('div');c.append(host);chart(host,rows,sp)})}
function renderCharts(){
 var f=function(v){return inr(v)};
 chartCard('ch1',EX.c_rev,[{label:'New sale vs ad spend',yfmt:inr,h:190,series:[{key:'revenue',label:'New sale',type:'bar',color:CH.green,fmt:inr},{key:'rec_revenue',label:'Recurring',type:'line',color:CH.purple,fmt:inr},{key:'spend',label:'Ad spend'+(S.gst?' (incl. GST)':''),type:'line',color:CH.gold,fmt:inr}],empty:'Data nahi hai.'}]);
 chartCard('ch2',EX.c_ord,[{label:'Orders per day',yfmt:num,h:140,series:[{key:'orders',label:'New orders',type:'bar',color:CH.blue,fmt:num}]},{label:'Cost per purchase',yfmt:inr,h:140,series:[{key:'cpp',label:'Cost per purchase',type:'line',color:CH.gold,fmt:inr}],empty:'Cost per purchase ke liye ads.json chahiye (Ad spend not connected yet).'}]);
 chartCard('ch3',EX.c_sig,[{label:'Signups',yfmt:num,h:130,series:[{key:'signups',label:'Signups',type:'bar',color:CH.green,fmt:num}]},{label:'Learners',yfmt:num,h:130,series:[{key:'learners',label:'Learners',type:'line',color:CH.purple,fmt:num}]}])}
var rt;window.addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(renderCharts,200)});

/* ---------- sales by source ---------- */
function renderSources(){var el=$('sources');if(!el)return;el.replaceChildren();var s=S.metrics&&S.metrics.sources;if(!s||!s.days)return;
 var r=range(),t={};s.days.forEach(function(x){if(x.day<r.from||x.day>r.to)return;var o=t[x.source]=t[x.source]||{k:x.source,paid:0,rev:0,rec:0,st:0};o.paid+=x.paid;o.rev+=x.revenue;o.rec+=x.rec_revenue||0;o.st+=x.started});
 ['google_ads','youtube_ads'].forEach(function(k){if(!t[k])t[k]={k:k,paid:0,rev:0,rec:0,st:0}});
 var rows=Object.keys(t).map(function(k){return t[k]}).sort(function(a,b){return b.rev-a.rev||b.st-a.st});
 var tb=h('table'),hr=tb.createTHead().insertRow();['Source','New orders','New sale','Recurring','Started'].forEach(function(x){hr.append(h('th',{style:'white-space:nowrap'},x))});
 var bd=tb.createTBody();rows.forEach(function(o){var tr=bd.insertRow();[s.labels[o.k]||o.k,num(o.paid),inr(o.rev),inr(o.rec),num(o.st)].forEach(function(v){var c=tr.insertCell();c.style.whiteSpace='nowrap';c.textContent=v})});
 el.append(h('div',{class:'hd',style:'display:flex;justify-content:space-between;gap:8px'},h('h2',{style:'margin:0 0 8px'},'Sales by source'),h('button',{class:'info',style:'align-self:center',on:{click:function(){explain(EX.src)}}},'What is this?')),h('div',{class:'small',style:'margin-bottom:6px'},rangeLabel()),h('div',{class:'card wrap'},tb))}

/* ---------- campaigns ---------- */
function renderCamps(){var el=$('camps');if(!el)return;el.replaceChildren();
 el.append(h('div',{class:'hd',style:'display:flex;justify-content:space-between;gap:8px'},h('h2',{style:'margin:0 0 8px'},'Campaigns'),h('button',{class:'info',style:'align-self:center',on:{click:function(){explain(EX.camp)}}},'What is this?')));
 if(S.adsMissing||!S.ads){el.append(h('div',{class:'card empty'},'Ad spend not connected yet. ads.json chahiye: Meta account ka din-wise spend/purchases aur campaigns.'));return}
 var c=(S.ads.campaigns||[]).map(function(r){var o=Object.assign({},r),m=gm();['spend_7d','spend_30d','cpp_7d','cpp_30d'].forEach(function(k){if(o[k]!=null)o[k]=Number(o[k])*m});return o});if(!c.length){el.append(h('div',{class:'card empty'},'Koi campaign data nahi.'));return}
 var cols=[['name','Campaign'],['status','Status'],['spend_7d','Spend 7d'],['purchases_7d','Purch 7d'],['cpp_7d','CPP 7d'],['spend_30d','Spend 30d'],['purchases_30d','Purch 30d'],['cpp_30d','CPP 30d']];
 var r0=range(),days=(r0.from>r0.to)?7:Math.round((pd(r0.to)-pd(r0.from))/864e5)+1,win=days>10?'30':'7',k=S.sort.k,d=S.sort.dir;c.sort(function(a,b){var x=a[k],y=b[k];if(x==null&&y==null)return 0;if(x==null)return 1;if(y==null)return -1;return (typeof x==='string'?x.localeCompare(y):x-y)*d});
 var worst=c.filter(function(r){return r['cpp_'+win+'d']!=null&&r['spend_'+win+'d']>0}).sort(function(a,b){return b['cpp_'+win+'d']-a['cpp_'+win+'d']}).slice(0,Math.max(1,Math.floor(c.length/4))).map(function(r){return r.name});
 var tb=h('table',{class:'sortable'}),hr=tb.createTHead().insertRow();
 cols.forEach(function(cl){var th=h('th',{tabindex:'0',role:'button'},cl[1]+(k===cl[0]?(d>0?' ▲':' ▼'):''));var go=function(){S.sort=S.sort.k===cl[0]?{k:cl[0],dir:-S.sort.dir}:{k:cl[0],dir:1};renderCamps()};th.addEventListener('click',go);th.addEventListener('keydown',function(e){if(e.key==='Enter')go()});hr.append(th)});
 var bd=tb.createTBody();c.forEach(function(r){var tr=bd.insertRow();if(worst.indexOf(r.name)>=0&&c.length>1)tr.className='worst';
  [r.name,r.status,inr(r.spend_7d),num(r.purchases_7d),r.cpp_7d==null?'–':inr(r.cpp_7d),inr(r.spend_30d),num(r.purchases_30d),r.cpp_30d==null?'–':inr(r.cpp_30d)].forEach(function(v){tr.insertCell().textContent=v})});
 el.append(h('div',{class:'small',style:'margin-bottom:6px'},'Campaign numbers: last '+win+' days (closest available to your selection)'),h('div',{class:'card wrap'},tb),h('div',{class:'small',style:'margin-top:4px'},'Laal rows: sabse kharab cost per purchase (Meta ke purchases par based).'+(S.gst?' Spend incl. 18% GST.':'')))}

/* ---------- top videos (per-ad) ---------- */
function renderTopAds(){var el=$('topads');if(!el)return;el.replaceChildren();
 el.append(h('div',{class:'hd'},h('h2',{style:'margin:0 0 8px'},'Top videos')));
 if(S.adsMissing||!S.ads)return;
 var raw=S.ads.ads||[];if(!raw.length){el.append(h('div',{class:'card empty'},'Video-wise data abhi nahi aaya. Collector ke agle run (server job) ke baad yahan dikhega.'));return}
 var r0=range(),days=(r0.from>r0.to)?7:Math.round((pd(r0.to)-pd(r0.from))/864e5)+1,w=days>10?'30d':'7d',m=gm();
 var rows=raw.map(function(a){return{name:a.name,campaign:a.campaign,spend:(a['spend_'+w]||0)*m,p:a['purchases_'+w]||0,cpp:a['cpp_'+w]!=null?a['cpp_'+w]*m:null,ctr:a['ctr_'+w],hook:a['hook_'+w],hold:a['hold_'+w],imp:a['impressions_'+w]||0,clk:a['clicks_'+w]||0}}).filter(function(r){return r.spend>0});
 if(!rows.length){el.append(h('div',{class:'card empty'},'Is period mein kisi video par kharcha nahi.'));return}
 var ranked=rows.slice().sort(function(a,b){if(b.p!==a.p)return b.p-a.p;var x=a.cpp==null?1e9:a.cpp,y=b.cpp==null?1e9:b.cpp;if(x!==y)return x-y;return(b.hook||0)-(a.hook||0)});
 function detail(r){openDlg(r.name,[h('p',{class:'small'},'Campaign: '+(r.campaign||'–')+' · last '+(w==='30d'?'30':'7')+' days'),
  h('table',null,[['Spend',inr(r.spend)],['Purchases (Meta)',num(r.p)],['Cost per purchase',r.cpp==null?'–':inr(r.cpp)],['Impressions',num(r.imp)],['Clicks',num(r.clk)],['CTR',r.ctr==null?'–':r.ctr+'%'],['Hook rate (3-sec views / impressions)',r.hook==null?'–':r.hook+'%'],['Hold rate (watched to the end / 3-sec views)',r.hold==null?'–':r.hold+'%']].map(function(x){var tr=h('tr');tr.append(h('td',null,x[0]),h('td',null,x[1]));return tr})),
  h('p',{class:'small'},'Hook = kitne logon ne pehle 3 second ke baad bhi dekha. Hold = unme se kitno ne poora dekha. Hook kam = pehle seconds weak; Hold kam = beech mein bore.')])}
 function card(r,i){return h('button',{class:'card',style:'display:block;width:100%;text-align:left;margin-bottom:8px',on:{click:function(){detail(r)}}},h('b',null,'#'+(i+1)+' '+r.name),h('div',{class:'small'},inr(r.spend)+' spend · '+num(r.p)+' purchases · '+(r.cpp==null?'no purchase yet':inr(r.cpp)+' per purchase')+(r.hook==null?'':' · hook '+r.hook+'%')))}
 ranked.slice(0,5).forEach(function(r,i){el.append(card(r,i))});
 if(ranked.length>5)el.append(h('button',{class:'info',on:{click:function(){var tb=h('table',{class:'sortable'}),hr=tb.createTHead().insertRow();['Video','Spend','Purch','CPP','Hook','Hold'].forEach(function(t){hr.append(h('th',null,t))});var bd=tb.createTBody();ranked.forEach(function(r){var tr=bd.insertRow();tr.style.cursor='pointer';tr.addEventListener('click',function(){detail(r)});[r.name,inr(r.spend),num(r.p),r.cpp==null?'–':inr(r.cpp),r.hook==null?'–':r.hook+'%',r.hold==null?'–':r.hold+'%'].forEach(function(v){tr.insertCell().textContent=v})});openDlg('All videos ('+ranked.length+')',[h('div',{class:'card wrap'},tb)])}}},'All '+ranked.length+' videos'));
 el.append(h('div',{class:'small',style:'margin-top:4px'},'Ranking: sabse zyada purchases, phir sabse kam cost per purchase. Meta ke purchases par based; tap karke detail.'+(S.gst?' Spend incl. 18% GST.':'')))}

/* ---------- other numbers ---------- */
var OPS={today:'Today',yesterday:'Yesterday','7d':'7 days','30d':'30 days'};
var OP=(function(){try{var v=localStorage.getItem('hq_op');return OPS[v]?v:'7d'}catch(e){return '7d'}})();
function renderOther(){var el=$('other');if(!el)return;el.replaceChildren();var d=S.metrics;if(!d)return;
 var t=todayStr(),f,e=t;if(OP==='today')f=t;else if(OP==='yesterday'){f=e=addDays(t,-1)}else f=addDays(t,OP==='7d'?-6:-29);
 var w=(d.series||[]).filter(function(r){return r.day>=f&&r.day<=e}).map(fresh),pl=OPS[OP],P=(d.periods&&d.periods[OP])||(OP==='7d'?{ai:d.ai_7d,shorts:d.shorts_7d,fp_started:d.free_pass&&d.free_pass.started_7d}:null)||{};
 var seg=h('div',{class:'seg',role:'group','aria-label':'Period'});Object.keys(OPS).forEach(function(k){seg.append(h('button',{'aria-pressed':String(OP===k),on:{click:function(){OP=k;try{localStorage.setItem('hq_op',k)}catch(x){}renderOther()}}},OPS[k]))});
 el.append(h('div',{class:'toolbar'},seg));
 var G=function(title,what,how,why,todo){return {title:title,what:what,how:how,why:why,todo:todo}};
 var ai=P.ai,sh=P.shorts,fp=d.free_pass;
 var items=[['New sale ('+pl+')',inr(sum(w,'revenue')),num(sum(w,'orders'))+' orders',G('New sale','Is period ki nayi sale. Purane learners ki monthly fees isme nahi.','Server ke paid orders ka jod, recurring hata kar.','Ads ka asar isi se dikhta hai.','Kam lage to alerts aur unfinished checkouts dekho.')],
  ['Recurring ('+pl+')',inr(sum(w,'rec_revenue')),num(sum(w,'rec_orders'))+' orders',EX.rec],
  ['Unfinished checkouts ('+pl+')',num(sum(w,'pending')),'paid nahi hue',G('Unfinished checkouts','Jinhone checkout shuru kiya par paise nahi diye.','Is period ke unpaid orders ki ginti.','Yeh log kharidne ke paas the.','Reminder ya follow-up ka plan banao.')],
  ['Failed payments ('+pl+')',num(sum(w,'failed')),'payments',G('Failed payments','Jinka payment fail ho gaya.','Is period ke failed orders ki ginti.','Zyada ho to payment me dikkat ho sakti hai.','Tech team ko batao, khud payment test mat karo.')],
  ['Signups ('+pl+')',num(sum(w,'signups')),'',G('Signups','Naye register hue log.','Is period ke naye accounts.','Aage chalke paid learners ban sakte hain.','Signup zyada par orders kam ho to funnel dekho.')],
  ['AG AI questions ('+pl+')',ai?num(ai.requests):'–',ai?((ai.users!=null?num(ai.users)+' learners · ':'')+'≈ ₹'+Math.round(Number(ai.cost_usd||0)*90)):'',G('AG AI questions','App ke AG AI se kitni baar sawaal poochha gaya.','Server ki AI usage ginti. Kharcha dollar ko ₹90 maan kar.','Dikhata hai learners AI use kar rahe hain aur kharcha kitna hai.','Kharcha achanak badhe to Finance desk ko task do.')],
  ['Community chat AI replies ('+pl+')',P.community_ai?num(P.community_ai.replies):'–','',G('Community chat AI replies','Community chat mein AzanGuru AI ne kitne jawab diye.','Server ki AI usage ginti (answer_source community_ai). AG AI ke jawab isme nahi jude.','Dikhata hai AI group chat mein kitna kaam kar raha hai.','Zyada ho to dekho kahin spam to nahi lag raha; team inbox bhi dekho.')],
  ['Support AI replies ('+pl+')',P.support_ai?num(P.support_ai.replies):'–','',G('Support AI replies','WhatsApp, Direct Support, Messenger, Instagram aur forms par Support AI ke jawab.','Server ki AI usage ginti (answer_source support_ai). AG AI aur Community ke jawab alag.','Dikhata hai support ka kitna kaam AI se hua.','Team ko dekhna hai kitne case insaan tak gaye.')],
  ['Shorts views ('+pl+')',sh?num(sh.views):'–',sh?num(sh.viewers)+' viewers':'',G('Shorts views','Shorts videos kitni baar dekhe gaye.','Server ki Shorts views ginti; viewers = alag alag log.','Shorts se log app tak aate hain.','Views gire to naye Shorts banwao.')],
  ['Free Pass started ('+pl+')',P.fp_started!=null?num(P.fp_started):'–','',G('Free Pass started','Is period me kitno ne Free Pass shuru kiya.','Server ke Free Pass records.','Free Pass se paid learner bante hain.','Kam ho to offer ka popup dekho.')],
  ['Free Pass active',fp?num(fp.active):'–','right now',G('Free Pass active','Abhi kitne logon ka Free Pass chal raha hai.','Abhi ki ginti, period se alag.','Inhe paid me badalna hai.','Khatam hone se pehle reminder bhejne ka socho.')],
  ['Login errors (24 hours)',num((d.auth401_24h||[]).reduce(function(a,r){return a+Number(r.n)},0)),'login needed',G('Login errors','Pichhle 24 ghante me kitni baar app ko "login dobara karo" mila.','Server ki 401 ginti. Is chip se alag.','Zyada hone par learner pay ya padh nahi pata.','500 se upar ho to tech check karwayein.')]];
 var g=h('div',{class:'tiles'});items.forEach(function(i){g.append(tile('',i[0],i[1],i[2],i[3]))});el.append(g);
 if((d.learning_7d||[]).length){var tb=h('table');d.learning_7d.forEach(function(r){var tr=tb.insertRow();tr.insertCell().textContent=r.type;tr.insertCell().textContent=r.users+' learners';tr.insertCell().textContent=r.hours+' hrs'});el.append(h('div',{class:'card wrap',style:'margin-top:10px'},h('div',{class:'small'},'Learning, last 7 days'),tb))}}

/* ---------- desks / needs / tasks ---------- */
var LBL={working:'Working',done:'Done',waiting:'Needs you',idle:'Free'};
function deskDlg(d){var n=[h('div',{class:'val'},LBL[d.state]||d.state),h('div',{class:'bar'},h('i',{style:'width:'+(+d.progress||0)+'%'})),
  h('dl',null,h('dt',null,'Task'),h('dd',null,d.task||'–'),h('dt',null,'Progress'),h('dd',null,(d.progress||0)+'%'),h('dt',null,'Needs'),h('dd',null,d.needs||'Kuch nahi'),h('dt',null,'Updated'),h('dd',null,d.updated||'–'))];
 if(d.docs.length){var p=h('p');d.docs.forEach(function(l,i){if(i)p.append(' · ');p.append(h('a',{href:l[1]},l[0]))});n.push(h('h4',null,'Docs'),p)}
 n.push(h('h4',null,'Last log lines'));if(d.log.length){var u=h('ul',{class:'feed'});d.log.forEach(function(l){u.append(h('li',null,l))});n.push(u)}else n.push(h('div',{class:'small'},'Is desk ki koi log line nahi.'));
 n.unshift(HQPeople.node(HQPeople.desk(d.key,d.state,!officeOpen()),'sc'),h('p',null,h('a',{class:'msgto',href:'chat.html?to='+d.key},'Message '+d.name)));
 openDlg(d.name,n)}
function officeOpen(){var p=new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Kolkata',hour:'2-digit',minute:'2-digit',hour12:false}).format(new Date()).split(':'),m=+p[0]*60+ +p[1];return m>=555&&m<1200}
function renderDesks(){var el=$('desks');if(!el)return;el.replaceChildren();var open=officeOpen(),hr=$('hours');if(hr)hr.textContent=open?'Open till 8:00 PM':'Closed. Opens 9:15 AM';
 (HQ.desks||[]).forEach(function(d){var say=d.state==='waiting'?(d.needs||d.task):d.task;
  el.append(h('button',{class:'cardbtn person',on:{click:function(){deskDlg(d)}}},HQPeople.node(HQPeople.desk(d.key,d.state,!open),'sc'),
   h('span',{class:'ph'},h('b',null,d.name),h('span',{class:'pill '+d.state},LBL[d.state]||d.state)),say?h('span',{class:'ps'},say):null))})}
var chatN=0;
function chatBtn(){var c=$('chatgo');if(!c)return;c.replaceChildren(h('a',{class:'chatgo',href:'chat.html'},h('span',{class:'faces'},['chief-of-staff','image-studio','video-studio'].map(function(k){return HQPeople.node(HQPeople.head(k),'fc')})),h('span',{class:'ct'},h('b',null,'Team chat'),h('span',null,S.chatQ?S.chatQ+' sawaal aapke jawab ke intezaar mein':'Chief se baat karein, kaam dein')),chatN?h('span',{class:'nb'},chatN>99?'99+':String(chatN)):null))}
function loadChat(){var seen=0;try{seen=+localStorage.getItem('hq_chat_seen')||0}catch(e){}
 fetch('api/chat?after='+seen,{credentials:'same-origin',cache:'no-store'}).then(function(r){return r.json()}).then(function(d){if(!d.ok)return;chatN=d.items.filter(function(i){return i.kind!=='upd'&&i.from!=='owner'}).length;S.chatQ=(d.queue||[]).length;chatBtn();
  var ch=false;(HQ.desks||[]).forEach(function(k){var v=(d.desks||{})[k.key];if(v&&v!==k.state){k.state=v;ch=true}});if(ch)renderDesks()}).catch(function(){})}
/* ---------- inbox (phone -> office) ---------- */
var ANSWERED={};
function loadRecent(){fetch('api/inbox?action=recent',{credentials:'same-origin',cache:'no-store'}).then(function(r){return r.json()}).then(function(d){
  if(!d||!d.ok)return;S.recent=d.items||[];ANSWERED={};S.recent.forEach(function(i){if(i.kind==='answers'&&i.task_id)ANSWERED[i.task_id]=true});renderSent();markAnswered()}).catch(function(){})}
function markAnswered(){document.querySelectorAll('[data-need]').forEach(function(b){var done=!!ANSWERED[b.getAttribute('data-need')];b.classList.toggle('answered',done);var t=b.querySelector('.ans');if(t)t.textContent=done?'Answered ✓ ':''})}
function renderSent(){var el=$('sent');if(!el)return;el.replaceChildren();var r=(S.recent||[]).slice(0,10);if(!r.length)return;
 var u=h('ul',{class:'feed'});r.forEach(function(i){u.append(h('li',null,(i.kind==='tasks'?'Task: ':'Answer: ')+(i.title||i.task_id||i.id)+(i.choice?' ('+i.choice+')':'')+' · '+(i.at?new Date(i.at).toLocaleString('en-IN',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'}):'')+' · '+(i.picked_up?'picked up':'waiting for office')))});
 el.append(h('div',{class:'card',style:'margin-top:12px'},h('div',{class:'small'},'Sent from phone (last 10)'),u))}
function xhrSend(action,fd,bar,done){var x=new XMLHttpRequest();x.open('POST','api/inbox?action='+action);x.setRequestHeader('X-AG-HQ','1');x.withCredentials=true;
 x.upload.onprogress=function(e){if(e.lengthComputable&&bar)bar.value=Math.round(e.loaded/e.total*100)};
 x.onload=function(){var d=null;try{d=JSON.parse(x.responseText)}catch(e){}done(d&&d.ok?null:((d&&d.error)||('Server error '+x.status)),d)};
 x.onerror=function(){done('Network error. Dobara try karo.')};x.send(fd)}
function recorder(onFile){var box=h('div',{class:'rec'}),st=h('div',{class:'small'},'Mic se record karo ya audio upload karo.'),btn=h('button',{type:'button',class:'primary big'},'Record'),stop=h('button',{type:'button',style:'display:none'},'Stop'),prev=h('audio',{controls:'controls',style:'display:none;width:100%'});
 var mr=null,chunks=[],tm=null,t0=0,stream=null;
 function tick(){var s=Math.floor((Date.now()-t0)/1000);st.textContent='Recording… '+Math.floor(s/60)+':'+('0'+s%60).slice(-2)}
 btn.addEventListener('click',function(){if(!navigator.mediaDevices||!window.MediaRecorder){st.textContent='Is browser mein recording nahi chalti. "Upload audio" use karo.';return}
  navigator.mediaDevices.getUserMedia({audio:true}).then(function(s){stream=s;var mt=['audio/webm','audio/mp4','audio/ogg'].filter(function(t){return MediaRecorder.isTypeSupported(t)})[0];mr=mt?new MediaRecorder(s,{mimeType:mt}):new MediaRecorder(s);chunks=[];
   mr.ondataavailable=function(e){if(e.data&&e.data.size)chunks.push(e.data)};
   mr.onstop=function(){clearInterval(tm);stream.getTracks().forEach(function(t){t.stop()});var type=mr.mimeType||'audio/webm',ext=type.indexOf('mp4')>=0?'m4a':type.indexOf('ogg')>=0?'ogg':'webm';var blob=new Blob(chunks,{type:type});prev.src=URL.createObjectURL(blob);prev.style.display='block';stop.style.display='none';btn.style.display='';btn.textContent='Record again';st.textContent='Recorded. Preview suno, phir Send dabao.';onFile(new File([blob],'voice-note.'+ext,{type:type}))};
   mr.start();t0=Date.now();tm=setInterval(tick,500);tick();btn.style.display='none';stop.style.display=''}).catch(function(){st.textContent='Mic permission nahi mili. Browser settings mein allow karo, ya audio upload karo.'})});
 stop.addEventListener('click',function(){if(mr&&mr.state!=='inactive')mr.stop()});
 var up=h('input',{type:'file',accept:'audio/*'});up.addEventListener('change',function(){if(up.files[0]){onFile(up.files[0]);st.textContent='Selected: '+up.files[0].name}});
 box.append(st,h('div',{class:'btns'},btn,stop),prev,h('label',{class:'small'},'Upload audio: ',up));return box}
/* kind: yesno|text|voice|video|file ; fields = extra form data fn */
function answerForm(taskId,kind,afterOk,mode){
 mode=mode||'answer';var file=null,choice='',text=h('textarea',{rows:'3',placeholder:kind==='yesno'?'Optional note':'Yahan likho',style:'width:100%;box-sizing:border-box'}),
  msg=h('div',{class:'small',role:'status'}),bar=h('progress',{max:'100',value:'0',style:'width:100%;display:none'}),send=h('button',{type:'button',class:'primary'},'Send'),root=h('div',null,h('h4',null,'Your answer'));
 function go(c){choice=c;if(kind==='text'&&!text.value.trim()&&!file){msg.textContent='Kuch likho ya file chuno.';return}
  if(kind!=='yesno'&&kind!=='text'&&!file&&!text.value.trim()){msg.textContent='Pehle file/recording chuno.';return}
  var fd=new FormData();fd.append('task_id',taskId);fd.append('choice',c);fd.append('text',text.value.slice(0,8000));if(file)fd.append('file',file,file.name);
  root.querySelectorAll('button').forEach(function(b){b.disabled=true});bar.style.display=file?'block':'none';msg.textContent='Sending…';
  xhrSend('answer',fd,bar,function(err){if(err){msg.textContent='Error: '+err;root.querySelectorAll('button').forEach(function(b){b.disabled=false});return}
   msg.textContent='Received ✓ — office next run me uthayega';ANSWERED[taskId]=true;markAnswered();loadRecent();if(afterOk)afterOk()})}
 if(kind==='yesno'){root.append(h('div',{class:'btns act'},[['Approve','approve'],['Change','change'],['Reject','reject']].map(function(p){return h('button',{type:'button',class:'primary',on:{click:function(){go(p[1])}}},p[0])})),text)}
 else{if(kind==='voice')root.append(recorder(function(f){file=f}));
  else if(kind==='video'||kind==='file'){var fi=h('input',{type:'file',accept:kind==='video'?'video/*':'.webm,.ogg,.mp3,.m4a,.wav,.aac,.mp4,.mov,.jpg,.jpeg,.png,.webp,.heic,.pdf'});fi.addEventListener('change',function(){file=fi.files[0]||null});root.append(fi)}
  root.append(text,h('div',{class:'btns act'},send));send.addEventListener('click',function(){go('')})}
 root.append(bar,msg);return root}
function answerArea(taskId,kind){return answerForm(taskId,kind||'yesno')}
function needKey(q,i){var s=0;for(var k=0;k<q.length;k++)s=(s*31+q.charCodeAt(k))|0;return 'need-'+i+'-'+(s>>>0).toString(16)}
function needKind(q){return /voice|record|audio/i.test(q)?'voice':/video/i.test(q)?'video':/upload|file|photo|logo|image/i.test(q)?'file':/approve|yes|no\?|ok\?/i.test(q)?'yesno':'text'}
function needDlg(q,key){openDlg('Needs you',[h('div',{class:'val'},q),h('dl',null,h('dt',null,'Kya karein'),h('dd',null,'Neeche se jawab bhejo. Office apne agle run mein ise utha lega. Kuch publish ya send nahi hota jab tak aap haan na bolo.')),answerArea(key,needKind(q))])}
function renderNeeds(){var el=$('needs');if(!el)return;if(!(HQ.needs||[]).length){el.append(h('div',{class:'empty'},'Abhi koi decision pending nahi.'));return}
 HQ.needs.forEach(function(q,i){var k=needKey(q,i);el.append(h('button',{class:'alert','data-need':k,on:{click:function(){needDlg(q,k)}}},h('b',{class:'ans'}),q))})}
var COLS=['open','doing','review','needs-owner','blocked','done'];
function taskDlg(t){var dl=h('dl');[['From → To',(t.from||'?')+' → '+(t.to||'?')],['Status',t.status],['Priority',t.priority],['Due',t.due],['Brief',t.brief],['Inputs',(t.inputs||[]).join(', ')],['Outputs',(t.outputs||[]).join(', ')],['Created',t.created],['Updated',t.updated]].forEach(function(p){if(p[1])dl.append(h('dt',null,p[0]),h('dd',null,p[1]))});
 var n=[dl];if(t.needs_owner&&t.needs_owner.question){n.push(h('div',{class:'val'},'Owner se: '+t.needs_owner.question+((t.needs_owner.options||[]).length?' ['+t.needs_owner.options.join(' / ')+']':'')),answerArea(t.id,t.needs_owner.type))}
 if((t.history||[]).length){var u=h('ul',{class:'feed'});t.history.forEach(function(x){u.append(h('li',null,typeof x==='string'?x:JSON.stringify(x)))});n.push(h('h4',null,'History'),u)}
 openDlg(t.title||t.id,n)}
function renderTasks(){var el=$('tasks');if(!el)return;var T=HQ.tasks||[];if(!T.length)return;el.append(h('h2',null,'Task board ('+T.length+')'));var cols=h('div',{class:'cols'});
 COLS.forEach(function(c){var items=T.filter(function(t){return t.status===c});if(!items.length&&c!=='open'&&c!=='doing'&&c!=='done')return;var col=h('div',{class:'col'},h('h4',null,c+' ('+items.length+')'));items.forEach(function(t){col.append(h('button',{class:'cardbtn',on:{click:function(){taskDlg(t)}}},h('b',null,(ANSWERED[t.id]?'Answered ✓ ':'')+(t.title||t.id)),h('div',{class:'small'},(t.to||'?')+(t.priority?' · '+t.priority:''))))});cols.append(col)});el.append(cols)}
function renderLog(){var el=$('worklog');if(!el)return;var u=h('ul',{class:'feed'});(HQ.log||[]).forEach(function(l){u.append(h('li',null,l))});el.append(u)}

/* ---------- boot ---------- */
document.addEventListener('keydown',function(e){if(e.key==='Escape')closeDlg()});
document.querySelectorAll('[data-info]').forEach(function(b){b.addEventListener('click',function(){explain(EX[b.getAttribute('data-info')])})});
chatBtn();loadChat();setInterval(loadChat,60000);
renderDesks();renderNeeds();loadRecent();renderTasks();renderLog();
renderAll();loadLive();loadSlow();
setInterval(loadLive,60000);setInterval(loadSlow,300000);
document.addEventListener('visibilitychange',function(){if(!document.hidden){loadLive();loadChat()}});
})();
