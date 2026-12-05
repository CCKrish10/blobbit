const CACHE='blobbit-v38';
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
