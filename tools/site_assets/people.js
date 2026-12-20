/* AG HQ people: original flat drawings, one person per desk. HQPeople.head(key) / HQPeople.desk(key,state,night) return SVG text. */
(function(){
'use strict';
/* s skin, h hair colour, c clothes, t type (man|hijab), x extras: b beard, g glasses, k kufi(colour), l hijab colour, p headphones, tie */
var P={
 'chief-of-staff':{s:'#c98f62',h:'#2a1d16',c:'#0b3b2e',t:'man',b:1,k:'#f3ead2',g:1},
 'data-analyst':{s:'#e0ae86',h:'#2b2320',c:'#3d5a80',t:'man',g:1},
 'trend-scout':{s:'#d9a078',h:'#1f1715',c:'#e07a5f',t:'hijab',l:'#2a9d8f'},
 'content-strategist':{s:'#b97e54',h:'#1b1412',c:'#f2cc8f',t:'hijab',l:'#8d4a5d',g:1},
 'video-studio':{s:'#a86d47',h:'#15100e',c:'#33415c',t:'man',p:1,b:1},
 'image-studio':{s:'#e3b48e',h:'#3a241a',c:'#9c6ade',t:'hijab',l:'#e9a23b'},
 'social-publisher':{s:'#c68a5e',h:'#231815',c:'#ef6f6c',t:'man'},
 'seo-blog':{s:'#d6a27b',h:'#2c201b',c:'#588157',t:'man',g:1,b:1},
 'performance-marketing':{s:'#b27a50',h:'#1a1311',c:'#1d4e89',t:'man',tie:'#c9a227'},
 'lifecycle-crm':{s:'#e0b08a',h:'#2a1d16',c:'#48a9a6',t:'hijab',l:'#33415c'},
 'teaching-quality':{s:'#bd8358',h:'#5c5552',c:'#e9e4d4',t:'man',b:1,k:'#0b3b2e'},
 'support-insights':{s:'#d8a179',h:'#201614',c:'#f28482',t:'hijab',l:'#6d6875',p:1},
 'finance':{s:'#cf966c',h:'#6b625e',c:'#4a4e69',t:'man',g:1,tie:'#8d2f3a'},
 'investor-readiness':{s:'#dba87f',h:'#241a17',c:'#22333b',t:'man',tie:'#2a9d8f',b:1},
 'linkedin-brand':{s:'#c08a60',h:'#1e1513',c:'#2667a8',t:'hijab',l:'#d8c3a5'},
 'guardian':{s:'#a9714b',h:'#171110',c:'#5a6b3b',t:'man',b:1,k:'#2b2b2b'}};
function p(k){return P[k]||P['chief-of-staff']}
/* head centred on 0,0; about 44 wide */
function face(o,mood){var s='';
 if(o.t==='hijab')s+='<path d="M-23 2C-25-25 25-25 23 2C24 16 20 30 24 36L-24 36C-20 30-24 16-23 2Z" fill="'+o.l+'"/>';
 else s+='<rect x="-6" y="14" width="12" height="14" rx="5" fill="'+o.s+'"/><path d="M-6 20Q0 25 6 20L6 17L-6 17Z" fill="#0002"/><circle cx="-17.5" cy="2" r="3.6" fill="'+o.s+'"/><circle cx="17.5" cy="2" r="3.6" fill="'+o.s+'"/>';
 s+='<path d="M-17-3C-17-22 17-22 17-3C17 12 10 20 0 20C-10 20-17 12-17-3Z" fill="'+o.s+'"/>';
 if(o.t==='hijab')s+='<path d="M-18 3C-20-21 20-21 18 3C16-10 9-14 0-14C-9-14-16-10-18 3Z" fill="'+o.l+'"/><path d="M-17 6C-14 18-7 22 0 22C7 22 14 18 17 6L21 30Q0 42-21 30Z" fill="'+o.l+'"/><path d="M-17 9C-12 22 8 26 19 22" fill="none" stroke="#0002" stroke-width="1.6"/>';
 else{
  if(o.b)s+='<path d="M-17 0C-17 15-9 23 0 23C9 23 17 15 17 0C15 7 11 8.5 6 7.6Q0 6-6 7.6C-11 8.5-15 7-17 0Z" fill="'+o.h+'"/>';
  if(o.k)s+='<path d="M-17.5-6C-17-25 17-25 17.5-6Q0-11.5-17.5-6Z" fill="'+o.k+'"/><path d="M-17.5-6Q0-11.5 17.5-6L17.5-3.4Q0-9-17.5-3.4Z" fill="#0002"/>';
  else s+='<path d="M-18 0C-21-25-4-25 4-22C17-23 20-11 18 0C16-5 15-9 11-11C3-8-8-8-13-11C-16-8-16-4-18 0Z" fill="'+o.h+'"/>';}
 s+='<path d="M-11-4.5Q-7.5-7-4-4.8M4-4.8Q7.5-7 11-4.5" fill="none" stroke="'+(o.t==='hijab'?'#3a2a22':o.h)+'" stroke-width="1.7" stroke-linecap="round"/>';
 s+='<g class="eyes"><circle cx="-7.2" cy="0.6" r="1.9" fill="#221a17"/><circle cx="7.2" cy="0.6" r="1.9" fill="#221a17"/></g><path d="M0 2.5Q2.2 6 0 6.6" fill="none" stroke="#0003" stroke-width="1.3" stroke-linecap="round"/>';
 s+=mood==='ask'?'<ellipse cx="0" cy="12" rx="2.6" ry="2.2" fill="#7b3f35"/>':'<path d="M-5 10.6Q0 '+(mood==='happy'?16:13.6)+' 5 10.6" fill="'+(mood==='happy'?'#fff':'none')+'" stroke="#7b3f35" stroke-width="1.6" stroke-linecap="round"/>';
 if(o.g)s+='<g fill="#ffffff30" stroke="#2b2b2b" stroke-width="1.4"><circle cx="-7.2" cy="0.8" r="5.2"/><circle cx="7.2" cy="0.8" r="5.2"/><path d="M-2 0.4Q0-0.8 2 0.4" fill="none"/></g>';
 if(o.p)s+='<path d="M-19 0C-21-27 21-27 19 0" fill="none" stroke="#222" stroke-width="3"/><rect x="-22.5" y="-4" width="7" height="12" rx="3.2" fill="#222"/><rect x="15.5" y="-4" width="7" height="12" rx="3.2" fill="#222"/>';
 return s}
function body(o){return '<path d="M-38 62C-38 36-24 29-9 27Q0 33 9 27C24 29 38 36 38 62Z" fill="'+o.c+'"/>'+(o.t==='hijab'?'':'<path d="M-9 27Q0 37 9 27L6 25Q0 30-6 25Z" fill="#fff" opacity=".85"/>')+(o.tie?'<path d="M-2.4 31L2.4 31L4 50L0 55L-4 50Z" fill="'+o.tie+'"/>':'')}
function head(k){var o=p(k);return '<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" fill="#e4ece2"/><g transform="translate(32 33) scale(1.02)">'+body(o)+(o.t==='hijab'?face(o,''):face(o,''))+'</g></svg>'}
function desk(k,state,night){var o=p(k),i=Object.keys(P).indexOf(k),w=state==='working',ask=state==='waiting',happy=state==='done';
 var wall=night?'#26403a':['#e9efe3','#f2ead9','#e6edf0','#f1e7e2'][i%4],sky=night?'#12211f':'#bfe0ea';
 var s='<svg viewBox="0 0 240 150" class="scene '+(w?'w':ask?'a':happy?'d':'i')+'" style="--d:-'+(i*0.37%2).toFixed(2)+'s" aria-hidden="true"><rect width="240" height="150" fill="'+wall+'"/>';
 s+='<g><rect x="16" y="16" width="46" height="50" rx="3" fill="#fff" opacity="'+(night?.25:1)+'"/><rect x="19" y="19" width="40" height="44" rx="2" fill="'+sky+'"/>'+(night?'<circle cx="48" cy="30" r="5" fill="#f3ead2"/><circle cx="28" cy="36" r="1" fill="#fff"/><circle cx="36" cy="26" r="1" fill="#fff"/>':'<circle cx="48" cy="30" r="6" fill="#f6d77a"/><path d="M19 56Q30 46 40 54T59 50V63H19Z" fill="#9cc59a"/>')+'<path d="M39 19V63M19 41H59" stroke="#fff" stroke-width="2" opacity="'+(night?.25:1)+'"/></g>';
 s+=i%2?'<g transform="translate(218 92)"><path d="M0 0C-16-10-14-28-6-32C-4-18 0-12 0 0C0-16 4-30 14-34C16-18 12-6 0 0Z" fill="#4f8a5b"/><path d="M-9 0H9L6 16H-6Z" fill="#c8794d"/></g>':'<g transform="translate(184 22)"><rect width="40" height="4" y="26" rx="1" fill="#b98a5a"/><rect x="4" y="8" width="6" height="18" fill="#8d4a5d"/><rect x="11" y="5" width="5" height="21" fill="#c9a227"/><rect x="17" y="10" width="7" height="16" fill="#3d5a80"/><rect x="26" y="7" width="5" height="19" fill="#588157" transform="rotate(9 28 26)"/></g>';
 s+='<rect x="84" y="62" width="72" height="56" rx="16" fill="#3b4a45"/>';
 s+='<g transform="translate(120 66) scale(1.12)">'+body(o)+'<g class="hd">'+face(o,ask?'ask':happy?'happy':'')+'</g></g>';
 if(ask)s+='<g class="hand"><path d="M162 112C172 100 172 84 170 70" fill="none" stroke="'+o.c+'" stroke-width="15" stroke-linecap="round"/><circle cx="170" cy="60" r="8" fill="'+o.s+'"/></g>';
 s+='<rect x="0" y="122" width="240" height="28" fill="#b98a5a"/><rect x="0" y="122" width="240" height="4" fill="#d3a674"/>';
 s+='<g><path d="M95 98H145Q148 98 148 101V124H92V101Q92 98 95 98Z" fill="#cfd8d4"/><circle cx="120" cy="111" r="4" fill="#0b3b2e"/><rect x="86" y="122" width="68" height="5" rx="2.5" fill="#9fb0a9"/></g>';
 s+='<g class="arms"><ellipse class="l" cx="84" cy="121" rx="9" ry="6" fill="'+o.s+'"/>'+(ask?'':'<ellipse class="r" cx="156" cy="121" rx="9" ry="6" fill="'+o.s+'"/>')+'</g>';
 s+='<g transform="translate(176 107)"><rect width="15" height="17" rx="2" fill="#fff"/><path d="M15 4Q22 4 22 9T15 13" fill="none" stroke="#fff" stroke-width="2.6"/>'+(w||happy?'<path class="steam" d="M4-3Q1-7 4-11M10-3Q7-7 10-11" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" opacity=".9"/>':'')+'</g>';
 s+='<g transform="translate(26 112)"><rect width="30" height="5" y="7" rx="1" fill="#e07a5f"/><rect x="2" width="26" height="6" y="1" rx="1" fill="#f2cc8f"/></g>';
 if(night&&!w)s+='<rect width="240" height="150" fill="#0a1a17" opacity=".35"/>';
 return s+'</svg>'}
window.HQPeople={head:head,desk:desk,node:function(svg,cls){var d=document.createElement('span');d.className=cls||'av';d.innerHTML=svg;return d}};
})();
