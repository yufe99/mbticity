// Shared first-party event handling for the site's Worker.
const EVENT_NAME_RE = /^[a-z][a-z0-9_]{1,39}$/;
const HEX16_RE = /^[0-9a-f]{16}$/;
const COMMIT_RE = /^[0-9a-f]{40}$/;
const UTM_RE = /^[a-z0-9][a-z0-9_.-]{0,39}$/;
const HOST_RE = /^[a-z0-9.-]{1,253}$/i;
const SAFE_STRING_RE = /^[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}$/;

const SERVER_ONLY_EVENTS = new Set([
  'purchase', 'refund', 'paid_task', 'checkout_started', 'checkout_completed',
  'checkout_expired', 'payment_failed', 'checkout_error'
]);

const ALLOWED_PROP_KEYS = new Set([
  'probe', 'retry', 'entrance', 'referrer', 'returning',
  'utm_source', 'utm_medium', 'utm_campaign', 'utm_content',
  'moment', 'offer_id', 'variant', 'plan_id', 'plan', 'amount_usd',
  'provider', 'order_id', 'reason', 'outcome', 'state', 'task_id',
  'debit_id', 'next', 'lane', 'fmt', 'dur_s', 'kbps', 'use', 'test',
  'where', 'delivery', 'sfr'
]);

const BOOLEAN_KEYS = new Set(['retry', 'entrance', 'returning', 'test', 'delivered']);
const NUMBER_KEYS = new Set(['amount_usd', 'dur_s', 'kbps']);

function isPlainObject(value) {
  return !!value && typeof value === 'object' && !Array.isArray(value);
}

function randomHex16() {
  const bytes = new Uint8Array(8);
  globalThis.crypto.getRandomValues(bytes);
  return Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');
}

export async function sha256Base64Url(input) {
  const data = new TextEncoder().encode(String(input));
  const digest = await globalThis.crypto.subtle.digest('SHA-256', data);
  const bytes = new Uint8Array(digest);
  let binary = '';
  for (const b of bytes) binary += String.fromCharCode(b);
  return btoa(binary).split('+').join('-').split('/').join('_').replace(/=+$/, '');
}

export function resolveBuildMarker(env) {
  const version = env && typeof env.SHIPSITE_EVENT_VERSION === 'string' ? env.SHIPSITE_EVENT_VERSION.trim() : '';
  if (version && /^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$/.test(version)) {
    return { site_version_id: version };
  }
  const candidates = [
    env && env.SHIPSITE_COMMIT_SHA,
    env && env.SHIPSITE_DEPLOY_COMMIT,
    env && env.SHIPSITE_DEPLOYMENT_COMMIT
  ];
  for (const candidate of candidates) {
    if (typeof candidate === 'string' && COMMIT_RE.test(candidate.trim())) {
      return { site_commit_sha: candidate.trim() };
    }
  }
  return {};
}

function getEventDb(env) {
  if (!env || typeof env !== 'object') return null;
  for (const [name, value] of Object.entries(env)) {
    const upper = name.toUpperCase();
    if (upper === 'BILLING_DB' || upper.indexOf('PREVIEW') !== -1) continue;
    if (value && typeof value.prepare === 'function') return value;
  }
  return null;
}

function isProbeRequest(request) {
  if (!request || !request.headers) return false;
  if (request.headers.get('x-shipsite-probe') === '1') return true;
  if (request.headers.has('x-shipsite-qa-visit')) return true;
  const ua = request.headers.get('user-agent') || '';
  return /(headlesschrome|playwright|puppeteer|selenium|webdriver|chrome-lighthouse)/i.test(ua);
}

function sanitizePath(value) {
  let path = typeof value === 'string' ? value.trim() : '';
  if (!path) return '/';
  if (path.indexOf('http://') === 0 || path.indexOf('https://') === 0) {
    try { path = new URL(path).pathname; } catch { path = '/'; }
  }
  const q = path.indexOf('?');
  if (q !== -1) path = path.slice(0, q);
  const h = path.indexOf('#');
  if (h !== -1) path = path.slice(0, h);
  if (!path || path.charAt(0) !== '/') path = '/' + path;
  if (path.length > 200) path = path.slice(0, 200);
  return path;
}

function sanitizePropValue(key, value) {
  if (key === 'probe') {
    return value === 1 || value === true || value === '1' ? 1 : undefined;
  }
  if (BOOLEAN_KEYS.has(key)) {
    if (typeof value === 'boolean') return value;
    if (value === 1 || value === '1') return true;
    if (value === 0 || value === '0') return false;
    return undefined;
  }
  if (NUMBER_KEYS.has(key)) {
    if (typeof value === 'number' && Number.isFinite(value)) return value;
    if (typeof value === 'string' && value.trim() !== '' && Number.isFinite(Number(value))) return Number(value);
    return undefined;
  }
  if (typeof value !== 'string') return undefined;
  const s = value.trim();
  if (!s || s.length > 80) return undefined;
  if (s.indexOf('://') !== -1 || s.indexOf('www.') !== -1 || s.indexOf('?') !== -1 || s.indexOf('&') !== -1 || s.indexOf('=') !== -1 || s.indexOf('@') !== -1 || s.indexOf(' ') !== -1) {
    return undefined;
  }
  if (key.indexOf('utm_') === 0) {
    if (!UTM_RE.test(s)) return undefined;
    return s;
  }
  if (key === 'referrer') {
    if (!HOST_RE.test(s)) return undefined;
    return s.toLowerCase();
  }
  if (!SAFE_STRING_RE.test(s)) return undefined;
  return s;
}

function sanitizeProps(input, trustedMarker, probe) {
  const out = {};
  if (isPlainObject(input)) {
    for (const [key, value] of Object.entries(input)) {
      if (!ALLOWED_PROP_KEYS.has(key)) continue;
      const sanitized = sanitizePropValue(key, value);
      if (sanitized !== undefined) out[key] = sanitized;
    }
  }
  if (probe) out.probe = 1;
  if (trustedMarker) Object.assign(out, trustedMarker);
  return out;
}

async function insertEvent(env, id, name, path, props, occurredAt, sid) {
  const db = getEventDb(env);
  if (!db) return false;
  try {
    await db.prepare('INSERT INTO shipsite_events (id, name, path, props, occurred_at, sid) VALUES (?, ?, ?, ?, ?, ?)')
      .bind(id, name, path, JSON.stringify(props), occurredAt, sid)
      .run();
    return true;
  } catch {
    return false;
  }
}

export async function handleSiteEventsRequest(request, env) {
  const json = (obj, status) => new Response(JSON.stringify(obj), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' }
  });
  if (request.method !== 'POST') return json({ ok: false, error: 'method not allowed' }, 405);
  if (request.headers.get('dnt') === '1' || request.headers.get('sec-gpc') === '1') {
    return new Response(null, { status: 204, headers: { 'cache-control': 'no-store' } });
  }
  let data;
  try {
    data = JSON.parse(await request.text());
  } catch {
    return json({ ok: false, error: 'invalid json' }, 400);
  }
  if (!isPlainObject(data)) return json({ ok: false, error: 'invalid body' }, 400);
  const name = typeof data.name === 'string' ? data.name.trim() : '';
  if (!EVENT_NAME_RE.test(name)) return json({ ok: false, error: 'invalid event name' }, 400);
  if (SERVER_ONLY_EVENTS.has(name)) return json({ ok: false, error: 'server-only event' }, 400);
  const rawProps = isPlainObject(data.props) ? data.props : {};
  const probe = isProbeRequest(request) || rawProps.probe === 1 || rawProps.probe === true || rawProps.probe === '1';
  const props = sanitizeProps(rawProps, resolveBuildMarker(env), probe);
  const path = sanitizePath(data.path);
  const sid = typeof data.sid === 'string' && HEX16_RE.test(data.sid) ? data.sid : '';
  const id = 'evt_' + randomHex16();
  const occurredAt = new Date().toISOString();
  const stored = await insertEvent(env, id, name, path, props, occurredAt, sid);
  return json({ ok: true, id, stored }, 200);
}

export async function recordServerEvent(env, event) {
  if (!isPlainObject(event)) return null;
  const name = typeof event.name === 'string' ? event.name.trim() : '';
  if (!EVENT_NAME_RE.test(name)) return null;
  const rawProps = isPlainObject(event.props) ? event.props : {};
  const probe = isProbeRequest(event.request) || rawProps.probe === 1 || rawProps.probe === true || rawProps.probe === '1';
  const props = sanitizeProps(rawProps, resolveBuildMarker(env), probe);
  const path = sanitizePath(event.path);
  const sid = typeof event.sid === 'string' && HEX16_RE.test(event.sid) ? event.sid : '';
  const id = 'evs_' + randomHex16();
  const occurredAt = new Date().toISOString();
  await insertEvent(env, id, name, path, props, occurredAt, sid);
  return id;
}

const SCRIPT_HOSTS = [
  'https://www.googletagmanager.com',
  'https://plausible.shipsolo.io',
  'https://plausible.io',
  'https://www.clarity.ms',
  'https://static.cloudflareinsights.com',
  'https://cloudflareinsights.com'
];

const CONNECT_HOSTS = [
  'https://www.google-analytics.com',
  'https://region1.google-analytics.com',
  'https://www.googletagmanager.com',
  'https://plausible.shipsolo.io',
  'https://plausible.io',
  'https://static.cloudflareinsights.com',
  'https://cloudflareinsights.com',
  'https://c.clarity.ms'
];

export function mergeCsp(existing) {
  const base = existing && existing.trim();
  if (!base) {
    return [
      `default-src 'self'`,
      `script-src 'self' 'unsafe-inline' ` + SCRIPT_HOSTS.join(' '),
      `connect-src 'self' https: ` + CONNECT_HOSTS.join(' '),
      `img-src 'self' data: https:`,
      `style-src 'self' 'unsafe-inline' https:`,
      `font-src 'self' data: https:`,
      `frame-src https:`,
      `worker-src 'self' blob:`,
      `base-uri 'self'`
    ].join('; ');
  }
  const map = new Map();
  for (const part of base.split(';')) {
    const trimmed = part.trim();
    if (!trimmed) continue;
    const space = trimmed.indexOf(' ');
    const key = space === -1 ? trimmed : trimmed.slice(0, space);
    const val = space === -1 ? '' : trimmed.slice(space + 1);
    if (key) map.set(key, val);
  }
  const addHosts = (key, hosts) => {
    const current = (map.get(key) || '').split(' ').filter(Boolean);
    for (const host of hosts) {
      if (current.indexOf(host) === -1) current.push(host);
    }
    map.set(key, current.join(' '));
  };
  addHosts('script-src', SCRIPT_HOSTS);
  addHosts('connect-src', CONNECT_HOSTS);
  if (!map.has('img-src')) map.set('img-src', `'self' data: https:`);
  if (!map.has('style-src')) map.set('style-src', `'self' 'unsafe-inline' https:`);
  if (!map.has('font-src')) map.set('font-src', `'self' data: https:`);
  if (!map.has('default-src')) map.set('default-src', `'self'`);
  const out = [];
  for (const [key, val] of map.entries()) out.push(val ? key + ' ' + val : key);
  return out.join('; ');
}
