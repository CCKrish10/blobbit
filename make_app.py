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
    <p class="note" id="appVer">App version: __VER__</p>
  </section>

  <section class="panel" aria-labelledby="frH">'''
assert '  <section class="panel" aria-labelledby="frH">' in rest
import re
panel=panel.replace('__VER__',re.search(r"CACHE='blobbit-v(\d+)'",s_self:=open(__file__).read()).group(1))
rest=rest.replace('  <section class="panel" aria-labelledby="frH">',panel,1)
appjs='''<script>
{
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
function showAlertState(){const p=perm();$('alertBtn').textContent=p==='granted'?'Alerts on':'Turn on alerts';$('alertBtn').disabled=p==='granted'||p==='unsupported';
  if(p==='unsupported')note(ios&&!standalone?'Add Blobbit to your home screen first to use alerts.':'This browser cannot show alerts.');if(p==='denied')note('Alerts are blocked. Allow notifications for this site in your browser settings.')}
$('alertBtn').onclick=async()=>{if(!('Notification' in window))return showAlertState();const r=await Notification.requestPermission();showAlertState();if(r==='granted')note('Alerts on. You will get one when your pet needs you while the app is open or in the background.')};
showAlertState();
const WORDS={hungry:'is hungry',bored:'is bored',sick:'is sick',messy:'made a mess',calling:'is calling for you'};
window.blobbitAlert=(name,list)=>{if(perm()!=='granted'||!list.length)return;const body=name+' '+list.map(x=>WORDS[x]||x).join(' and ')+'.';
  const opt={body,icon:'icon-192.png',badge:'icon-192.png',tag:'blobbit',renotify:true,vibrate:[80,60,80]};
  (reg?reg.showNotification('Blobbit needs you',opt):Promise.reject()).catch(()=>{try{new Notification('Blobbit needs you',opt)}catch(e){}})};
}
</script>
'''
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
open(os.path.join(out,'sw.js'),'w').write('''const CACHE='blobbit-v21';
const CORE=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon-maskable.png','./apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;
  if(r.mode==='navigate'){e.respondWith(fetch(r,{cache:'no-cache'}).then(res=>{const cp=res.clone();caches.open(CACHE).then(c=>c.put('./index.html',cp));return res}).catch(()=>caches.match('./index.html')));return}
  e.respondWith(caches.match(r).then(hit=>{const net=fetch(r).then(res=>{if(res&&(res.ok||res.type==='opaque')){const cp=res.clone();caches.open(CACHE).then(c=>c.put(r,cp))}return res}).catch(()=>hit);return hit||net}))});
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
