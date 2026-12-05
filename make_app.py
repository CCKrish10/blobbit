import re,os
from PIL import Image,ImageDraw
src=open('src/blobbit.html').read()
out='.'
# ---- icons from the Blobbit sprite
sprite=[".kk..........kk.","kyyk........kyyk",".kkkkkkkkkkkkkk.",".kbbbbbbbbbbbbk.","kbblbbbbbbbbbbbk","kblbbbbbbbbbbbbk","kbbfeebbbbfeebbk","kbbeeebbbbeeebbk","kbbbbbbkkbbbbbbk",".kbbbbbbbbbbbbk.","..kbbcccccccbk..",".kkbccccccccbkk.","kbkbccccccccbkbk",".kkbbccccccbbkk.","..kbbbkkkkbbbk..","..kkkk....kkkk.."]
pal={'k':'#1f2a1c','y':'#ffd84a','b':'#b39cff','l':'#ddd2ff','e':'#1f2a1c','f':'#ffffff','c':'#fff3d6'}
def master():
    N=1024;im=Image.new('RGB',(N,N),'#3a2d68');d=ImageDraw.Draw(im)
    for (x,y,r) in [(150,170,7),(860,140,6),(120,820,5),(890,860,7),(780,300,4),(240,520,4),(830,600,5)]:
        d.rectangle([x-r,y-r,x+r,y+r],fill='#cbbcff')
    K='#1f2a1c';cx=N//2
    # keychain ring
    d.ellipse([cx-46,150,cx+46,242],outline='#d8dde4',width=16)
    # pebble casing
    box=[cx-290,200,cx+290,860]
    d.rounded_rectangle([box[0],box[1]+14,box[2],box[3]+14],radius=230,fill='#b8304a')
    d.rounded_rectangle(box,radius=230,fill='#ff5d73',outline=K,width=18)
    d.ellipse([cx-200,240,cx-40,330],fill='#ff8c9c')
    # bezel + screen
    d.rounded_rectangle([cx-210,300,cx+210,640],radius=40,fill='#2d2140')
    sx0,sy0,sx1,sy1=cx-180,330,cx+180,610
    d.rounded_rectangle([sx0,sy0,sx1,sy1],radius=18,fill='#b8d48b')
    # pet peeking up from the bottom of the screen, big pixels, clipped to screen
    px=22;top=sy0+48;left=cx-8*px
    layer=Image.new('RGBA',(N,N),(0,0,0,0));ld=ImageDraw.Draw(layer)
    for j,r in enumerate(sprite):
        for i,ch in enumerate(r):
            if ch!='.':ld.rectangle([left+i*px,top+j*px,left+(i+1)*px-1,top+(j+1)*px-1],fill=pal[ch])
    mask=Image.new('L',(N,N),0);ImageDraw.Draw(mask).rounded_rectangle([sx0,sy0,sx1,sy1],radius=18,fill=255)
    lm=Image.composite(layer,Image.new('RGBA',(N,N),(0,0,0,0)),mask);im.paste(lm,(0,0),lm)
    # screen glare
    gl=Image.new('RGBA',(N,N),(0,0,0,0));ImageDraw.Draw(gl).polygon([(sx0,sy0),(sx0+120,sy0),(sx0,sy0+120)],fill=(255,255,255,60));gl=Image.composite(gl,Image.new('RGBA',(N,N),(0,0,0,0)),mask);im.paste(gl,(0,0),gl)
    # buttons
    for bx in (cx-120,cx,cx+120):
        d.ellipse([bx-42,700,bx+42,784],fill=K);d.ellipse([bx-38,690,bx+38,766],fill='#fff4d6',outline=K,width=8)
    return im
M=master()
for size,name in [(192,'icon-192.png'),(512,'icon-512.png'),(512,'icon-maskable.png'),(180,'apple-touch-icon.png')]:
    M.resize((size,size),Image.LANCZOS).save(os.path.join(out,name))
M.save(os.path.join(out,'icon-1024.png'))
head='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#ff5d73"><meta name="description" content="A 90s-style pocket pet you hatch, feed and raise.">
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Blobbit"><meta name="apple-mobile-web-app-status-bar-style" content="default">
<style>html,body{margin:0}:root{padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}[hidden]{display:none!important}img{max-width:100%}</style>
'''
body=src.replace('<meta name="claude:viewport-fit-sides" content="cover">\n','')
i=body.index('<style>');j=body.index('</style>')+8
headpart=body[:j];rest=body[j:]
panel='''  <section class="panel" aria-labelledby="apH"><h2 id="apH">App</h2>
    <p id="appStatus">Install Blobbit to play full screen and offline.</p>
    <div class="ctrl"><button class="pill" id="installBtn" hidden>Install app</button><button class="pill" id="alertBtn">Turn on alerts</button></div>
    <div class="note" id="appNote" aria-live="polite"></div>
    <p class="note" id="pushStat"></p>
    <div class="ctrl"><button class="pill" id="testBtn" hidden>Send test alert</button></div>
    <p class="note" id="appVer">App version: __VER__</p>
  </section>

  <section class="panel" aria-labelledby="frH">'''
assert '  <section class="panel" aria-labelledby="frH">' in rest
import re
panel=panel.replace('__VER__',re.search(r"CACHE='blobbit-v(\d+)'",s_self:=open(__file__).read()).group(1))
rest=rest.replace('  <section class="panel" aria-labelledby="frH">',panel,1)
PUSH_URL='https://blobbit.ksworkersdev.workers.dev'
appjs='''<script>
{
const PUSH='__PUSH__';
const $=id=>document.getElementById(id),note=t=>{$('appNote').textContent=t};
const standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone;
const ios=/iphone|ipad|ipod/i.test(navigator.userAgent);
let reg=null;
if('serviceWorker' in navigator){
  const had=!!navigator.serviceWorker.controller;let reloaded=false;
  navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(r=>{reg=r;r.update().catch(()=>{})}).catch(()=>{});
  navigator.serviceWorker.addEventListener('controllerchange',()=>{if(had&&!reloaded){reloaded=true;location.reload()}});
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&reg)reg.update().catch(()=>{})});
}
let deferred=null;
addEventListener('beforeinstallprompt',e=>{e.preventDefault();deferred=e;$('installBtn').hidden=false});
$('installBtn').onclick=async()=>{if(!deferred)return;deferred.prompt();const r=await deferred.userChoice;deferred=null;$('installBtn').hidden=true;note(r.outcome==='accepted'?'Installed! Open Blobbit from your home screen.':'No problem, you can install later.')};
addEventListener('appinstalled',()=>{$('installBtn').hidden=true});
$('appStatus').textContent=standalone?'Running as an app. It works offline too.':ios?'On iPhone: tap Share, then Add to Home Screen. Alerts on iPhone need the installed app.':'Install Blobbit to play full screen and offline.';
const perm=()=>('Notification' in window)?Notification.permission:'unsupported';
const wantGet=()=>{try{const v=localStorage.getItem('blobbit-alerts');return v===null?perm()==='granted':v==='1'}catch(e){return perm()==='granted'}};
const wantSet=v=>{try{localStorage.setItem('blobbit-alerts',v?'1':'0')}catch(e){}};
function showAlertState(){const p=perm(),w=wantGet(),b=$('alertBtn');
  b.textContent=p==='granted'&&w?'Turn off alerts':w&&p!=='unsupported'?'Turn alerts back on':'Turn on alerts';b.disabled=p==='unsupported';
  if(p==='unsupported')note(ios&&!standalone?'Add Blobbit to your home screen first to use alerts.':'This browser cannot show alerts.');
  else if(p==='denied')note(w?'Your phone or browser has blocked alerts for Blobbit. Allow notifications for this site in your browser settings to get them back.':'Alerts are blocked. Allow notifications for this site in your browser settings.');
  else if(w&&p!=='granted')note('Your phone or browser switched alerts off. Tap Turn alerts back on.')}
async function alertsOff(){wantSet(false);beacon('/schedule',{times:[]});try{const r=reg||await navigator.serviceWorker.ready;const sub=await r.pushManager.getSubscription();if(sub)await sub.unsubscribe()}catch(e){}
  pushOn=false;subEp=null;testAt=0;$('testBtn').hidden=true;pstat('Closed-app alerts: off.');showAlertState();note('Alerts off. Tap Turn on alerts to get them again.')}
let offArm=0;
$('alertBtn').onclick=async()=>{if(perm()==='granted'&&wantGet()){if(Date.now()<offArm){offArm=0;return alertsOff()}offArm=Date.now()+4000;$('alertBtn').textContent='Tap again to turn off';note('Alerts stay on unless you tap again.');setTimeout(()=>{if(offArm&&Date.now()>=offArm){offArm=0;showAlertState();note('')}},4100);return}if(!('Notification' in window))return showAlertState();
  const r=await Notification.requestPermission();if(r==='granted')wantSet(true);showAlertState();if(r==='granted'){const ok=!!(await pushSub());note(ok?'Alerts on. They stay on until you tap Turn off alerts.':'Alerts on while the app is open or in the background.')}};
showAlertState();
const b64k=s=>{s=s.replace(/-/g,'+').replace(/_/g,'/');const r=atob(s+'='.repeat((4-s.length%4)%4));return Uint8Array.from(r,c=>c.charCodeAt(0))};
let pushOn=false,subEp=null,testAt=0;try{testAt=+localStorage.getItem('blobbit-test')||0}catch(e){}
const pstat=t=>{const el=$('pushStat');if(el)el.textContent=t};
async function pushSub(){if(!PUSH)return null;if(!wantGet()){pstat('Closed-app alerts: off.');return null}
  if(!('PushManager' in window)||!('serviceWorker' in navigator)){pstat('Closed-app alerts: this browser cannot receive them.');return null}
  if(perm()!=='granted'){pstat('Closed-app alerts: off.');return null}
  try{const r=reg||await navigator.serviceWorker.ready;reg=r;let sub=await r.pushManager.getSubscription();
    if(!sub){const k=(await (await fetch(PUSH+'/key')).json()).key;sub=await r.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:b64k(k)})}
    pushOn=true;subEp=sub.endpoint;pstat('Closed-app alerts: on (via '+new URL(sub.endpoint).hostname+').');$('testBtn').hidden=false;return sub}
  catch(e){pstat('Closed-app alerts: could not sign up ('+(e&&e.message||e)+'). In Brave, turn on Settings > Privacy and security > Use Google services for push messaging, then reopen the app.');return null}}
function beacon(path,body){if(!PUSH||!subEp)return;const data=JSON.stringify({sub:{endpoint:subEp},...body});
  try{if(navigator.sendBeacon&&navigator.sendBeacon(PUSH+path,new Blob([data],{type:'text/plain'})))return}catch(e){}
  fetch(PUSH+path,{method:'POST',keepalive:true,headers:{'Content-Type':'text/plain'},body:data}).catch(()=>{})}
function planList(){const list=((window.blobbitPredict&&window.blobbitPredict())||[]).slice();if(testAt>Date.now())list.push({at:testAt,msg:'Test alert: Blobbit alerts are working!',p:9});return list.sort((a,b)=>a.at-b.at)}
function pushPlan(open){if(!subEp)return;const list=planList();
  try{caches.open('blobbit-push').then(c=>c.put('./push-msgs',new Response(JSON.stringify(list))).then(()=>c.delete('./push-shown')))}catch(e){}
  beacon('/schedule',{times:list.map(x=>x.at),...(open?{open:1}:{})})}
setInterval(()=>{if(document.visibilityState==='visible'&&subEp)pushPlan(true)},60000);
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')pushPlan();else pushPlan(true)});
addEventListener('pagehide',()=>pushPlan());
const svc=()=>{const h=subEp?new URL(subEp).hostname:'';return /apple/.test(h)?'Apple':/google/.test(h)?'Google':/mozilla/.test(h)?'Mozilla':/windows/.test(h)?'Microsoft':'the push service'};
const hm=t=>new Date(t).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'});
async function pushCheck(){if(!subEp)return;try{const r=await (await fetch(PUSH+'/status',{method:'POST',headers:{'Content-Type':'text/plain'},body:JSON.stringify({sub:{endpoint:subEp}})})).json();
  let t='Closed-app alerts: on. ';t+=r.got?`Last plan reached the service at ${hm(r.got.at)} (${r.got.n} alert${r.got.n===1?'':'s'}). `:'The service has not had a plan from this phone yet. ';
  if(r.alarm&&r.times&&r.times.length)t+=`Next alert planned for ${hm(r.times[0])}. `;if(r.last)t+=`Last alert sent ${hm(r.last.at)}: ${r.last.status>=200&&r.last.status<300?'delivered to '+svc():'failed, code '+r.last.status+' '+(r.last.info||'')}.`;pstat(t)}catch(e){pstat('Closed-app alerts: on, but the alert service could not be reached ('+(e&&e.message||e)+').')}}
pushSub().then(async s=>{if(s){await pushCheck();pushPlan(true)}});
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')setTimeout(pushCheck,1500)});
$('testBtn').onclick=()=>{if(!subEp)return;testAt=Date.now()+60000;try{localStorage.setItem('blobbit-test',testAt)}catch(e){}pushPlan();note('Test alert coming in about 1 minute. You can close the app to check it arrives.')};
const WORDS={hungry:'is hungry',bored:'is bored',sick:'is sick',messy:'needs cleaning',calling:'is calling for you'};
window.blobbitAlert=(name,list)=>{if(perm()!=='granted'||!wantGet()||!list.length||pushOn)return;const body=name+' '+list.map(x=>WORDS[x]||x).join(' and ')+'.';
  const opt={body,icon:'icon-192.png',badge:'icon-192.png',tag:'blobbit',renotify:true,vibrate:[80,60,80]};
  (reg?reg.showNotification('Blobbit needs you',opt):Promise.reject()).catch(()=>{try{new Notification('Blobbit needs you',opt)}catch(e){}})};
}
</script>
'''
appjs=appjs.replace('__PUSH__',PUSH_URL)
html=head+headpart[headpart.index('<title>'):]+'\n</head><body>\n'+rest+'\n'+appjs+'</body></html>\n'
open(os.path.join(out,'index.html'),'w').write(html)
open(os.path.join(out,'manifest.webmanifest'),'w').write('''{
  "name": "Blobbit Pocket Pet",
  "short_name": "Blobbit",
  "description": "A 90s-style pocket pet you hatch, feed and raise.",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "orientation": "portrait",
  "background_color": "#efe4ff",
  "theme_color": "#ff5d73",
  "icons": [
    {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
    {"src": "icon-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}
''')
open(os.path.join(out,'sw.js'),'w').write('''const CACHE='blobbit-v39';
const CORE=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon-maskable.png','./apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;
  if(r.mode==='navigate'){e.respondWith(fetch(r,{cache:'no-cache'}).then(res=>{const cp=res.clone();caches.open(CACHE).then(c=>c.put('./index.html',cp));return res}).catch(()=>caches.match('./index.html')));return}
  e.respondWith(caches.match(r).then(hit=>{const net=fetch(r).then(res=>{if(res&&(res.ok||res.type==='opaque')){const cp=res.clone();caches.open(CACHE).then(c=>c.put(r,cp))}return res}).catch(()=>hit);return hit||net}))});
self.addEventListener('push',e=>{e.waitUntil(caches.open('blobbit-push').then(async c=>{
  const rd=async k=>{try{const r=await c.match(k);return r?await r.json():[]}catch(x){return[]}};
  const list=await rd('./push-msgs'),shown=await rd('./push-shown'),now=Date.now(),key=x=>x.at+'|'+x.msg;
  let due=list.filter(x=>x.at<=now+20000&&!shown.includes(key(x))).sort((a,b)=>(b.p||0)-(a.p||0)||a.at-b.at);
  await c.put('./push-shown',new Response(JSON.stringify(shown.concat(due.map(key)))));
  const body=due.length?due.slice(0,3).map(x=>x.msg).join(' '):'Your pet needs you!';
  return self.registration.showNotification('Blobbit needs you',{body,icon:'icon-192.png',badge:'icon-192.png',tag:'blobbit-'+now,vibrate:[80,60,80]})}))});
self.addEventListener('notificationclick',e=>{e.notification.close();e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(cs=>{for(const c of cs){if('focus' in c)return c.focus()}return self.clients.openWindow('./')}))});
''')
if not os.path.exists(os.path.join(out,'README.md')): open(os.path.join(out,'README.md'),'w').write('''# Blobbit Pocket Pet

A 90s-style virtual pet you hatch, feed and raise, as an installable web app.

## Play

Open the GitHub Pages address on your phone, then:

- **Android (Chrome):** tap **Install app** in the App section, or use the browser menu and choose **Install app**.
- **iPhone (Safari):** tap **Share**, then **Add to Home Screen**.

After the first visit it works offline.

## Alerts

Tap **Turn on alerts**. You get an alert when your pet gets hungry, bored, sick, messy or calls for you, while the app is open or running in the background. A phone usually stops background apps after a few minutes, so alerts can't arrive once the app is fully closed. That would need a push server.

## Moving your pet

Saves stay on each device. Use **Move your pet** on the page: make a save code on one device and load it on another.

## Files

- `index.html`: the whole game
- `sw.js`: offline cache and alert clicks
- `manifest.webmanifest` and `icon-*.png`: home-screen install
''')
print('built',os.listdir(out))
