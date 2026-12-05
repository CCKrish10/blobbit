// Blobbit alerts: remembers when a pet will next need its owner and sends a
// Web Push at that time. Push messages carry no data; the app's service worker
// shows the text it saved when it scheduled the alert.
// The VAPID signing key is generated inside Cloudflare on first use and is
// stored only in a Durable Object. It never appears in this repository.

const ORIGINS = ['https://cckrish10.github.io'];
const CONTACT = 'https://cckrish10.github.io/blobbit/';
const MAX_TIMES = 12;

const b64u = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const enc = s => new TextEncoder().encode(s);

function cors(req) {
  const o = req.headers.get('Origin');
  return {
    'Access-Control-Allow-Origin': ORIGINS.includes(o) ? o : ORIGINS[0],
    'Access-Control-Allow-Methods': 'GET,POST,OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Vary': 'Origin'
  };
}
const json = (req, body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', ...cors(req) } });

// Only real browser push services, so the service can't be used to send
// requests to any other site.
const PUSH_HOSTS = [/^fcm\.googleapis\.com$/, /^updates\.push\.services\.mozilla\.com$/, /^web\.push\.apple\.com$/, /\.notify\.windows\.com$/];
function pushHost(ep) {
  try { const u = new URL(ep); return u.protocol === 'https:' && PUSH_HOSTS.some(r => r.test(u.hostname)) } catch (e) { return false }
}

async function subId(endpoint) {
  return b64u(await crypto.subtle.digest('SHA-256', enc(endpoint)));
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(req) });
    if (req.method === 'GET' && url.pathname === '/key') {
      const k = env.KEYS.get(env.KEYS.idFromName('vapid'));
      return json(req, { key: await (await k.fetch('https://do/public')).text() });
    }
    if (req.method === 'POST' && (url.pathname === '/schedule' || url.pathname === '/cancel' || url.pathname === '/status')) {
      let body;
      try { body = await req.json() } catch (e) { return json(req, { error: 'bad json' }, 400) }
      const ep = body && body.sub && body.sub.endpoint;
      if (typeof ep !== 'string' || ep.length > 1000 || !pushHost(ep)) return json(req, { error: 'bad subscription' }, 400);
      const stub = env.PETS.get(env.PETS.idFromName(await subId(ep)));
      const r = await stub.fetch('https://do' + url.pathname, { method: 'POST', body: JSON.stringify(body) });
      return json(req, await r.json(), r.status);
    }
    return json(req, { ok: true, service: 'blobbit-alerts' });
  }
};

// One instance holds the VAPID key pair.
export class Keys {
  constructor(state) { this.state = state }
  async pair() {
    let jwk = await this.state.storage.get('jwk');
    if (!jwk) {
      const kp = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
      jwk = { priv: await crypto.subtle.exportKey('jwk', kp.privateKey), pub: b64u(await crypto.subtle.exportKey('raw', kp.publicKey)) };
      await this.state.storage.put('jwk', jwk);
    }
    return jwk;
  }
  async fetch(req) {
    const url = new URL(req.url), jwk = await this.pair();
    if (url.pathname === '/public') return new Response(jwk.pub);
    if (url.pathname === '/sign') {
      const { aud } = await req.json();
      const key = await crypto.subtle.importKey('jwk', jwk.priv, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
      const head = b64u(enc(JSON.stringify({ typ: 'JWT', alg: 'ES256' })));
      const claims = b64u(enc(JSON.stringify({ aud, exp: Math.floor(Date.now() / 1000) + 3600, sub: CONTACT })));
      const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, enc(head + '.' + claims));
      return new Response(JSON.stringify({ jwt: head + '.' + claims + '.' + b64u(sig), pub: jwk.pub }));
    }
    return new Response('not found', { status: 404 });
  }
}

// One instance per phone: its push subscription and the times to ping it.
export class Pet {
  constructor(state, env) { this.state = state; this.env = env }
  async fetch(req) {
    const url = new URL(req.url), body = await req.json();
    if (url.pathname === '/status') {
      return Response.json({ times: (await this.state.storage.get('times')) || [], last: (await this.state.storage.get('last')) || null, got: (await this.state.storage.get('got')) || null, seen: (await this.state.storage.get('seen')) || null, alarm: await this.state.storage.getAlarm() });
    }
    // The app is open: hold alerts for a couple of minutes but keep the plan,
    // so a stray "app opened" signal can never wipe it.
    if (url.pathname === '/cancel') {
      await this.state.storage.put('seen', Date.now());
      return Response.json({ ok: true });
    }
    const now = Date.now();
    const times = (Array.isArray(body.times) ? body.times : [])
      .map(Number).filter(t => Number.isFinite(t) && t > now && t < now + 14 * 864e5)
      .sort((a, b) => a - b).slice(0, MAX_TIMES);
    await this.state.storage.put('sub', { endpoint: body.sub.endpoint });
    await this.state.storage.put('times', times);
    if (body.open) await this.state.storage.put('seen', now); else { await this.state.storage.delete('seen'); await this.state.storage.put('got', { at: now, n: times.length }); }
    if (times.length) await this.state.storage.setAlarm(times[0]); else await this.state.storage.deleteAlarm();
    return Response.json({ ok: true, scheduled: times.length });
  }
  async alarm() {
    const sub = await this.state.storage.get('sub');
    let times = (await this.state.storage.get('times')) || [];
    const now = Date.now();
    const seen = (await this.state.storage.get('seen')) || 0;
    if (sub && now - seen > 150000 && times.some(t => t <= now + 5000)) {
      let res;
      try { res = await this.push(sub.endpoint) } catch (e) { res = { status: 0, text: async () => String(e && e.message || e) } }
      await this.state.storage.put('last', { at: now, status: res.status, info: (await res.text()).slice(0, 200) });
      if (res.status === 404 || res.status === 410) { await this.state.storage.delete(['sub', 'times']); return }
    }
    times = times.filter(t => t > now + 5000);
    await this.state.storage.put('times', times);
    if (times.length) await this.state.storage.setAlarm(times[0]);
  }
  async push(endpoint) {
    const aud = new URL(endpoint).origin;
    const k = this.env.KEYS.get(this.env.KEYS.idFromName('vapid'));
    const { jwt, pub } = await (await k.fetch('https://do/sign', { method: 'POST', body: JSON.stringify({ aud }) })).json();
    return fetch(endpoint, { method: 'POST', headers: { 'TTL': '3600', 'Urgency': 'high', 'Authorization': `vapid t=${jwt}, k=${pub}`, 'Content-Length': '0' } });
  }
}
