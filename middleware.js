// Locks everything under /private/ until the right password is entered.
// The password is a long random one, so only its hash is kept here.
import { createHash } from 'node:crypto';

export const config = { runtime: 'nodejs', matcher: ['/private', '/private/:path*'] };

const HASH = '60d7948cc613afe6d17e1b5d70bb0afea6bb58745bd20a2852cfc4be5b10488c';
const OK = 'c79ba10b08e017a88e75c121dc04797a0fcb1c433ce7842152fe9a1a50a01876';
const hash = (s) => createHash('sha256').update('yekke-attention:' + s).digest('hex');
const headers = { 'Cache-Control': 'private, no-store', 'X-Robots-Tag': 'noindex, nofollow' };

// The tree still with Yael's line cut into it, ready for the password page. That page is public: set to true only once
// Yael has agreed to be quoted and named, and copy both files from songs/quote-stills/ to public/ first.
const SHOW_QUOTE = false;
const quote = SHOW_QUOTE ? '<picture><source media="(max-width:760px) and (orientation:portrait)" srcset="/attention_still_quote_vertical.jpg"><img src="/attention_still_quote.jpg" alt="Woodcut of a young tree. Beside it: “If you leave feeling more confused than when you came, I did my job.” Yael"></picture>' : '';

const form = (wrong) => `<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Yekke</title>
<style>body{margin:0;min-height:100svh;display:grid;place-content:center;background:#1d1916;color:#ece4d6;font:18px/1.5 "Work Sans",system-ui,sans-serif}form{width:min(340px,88vw)}label{display:block;margin-bottom:10px;font-weight:600}input,button{font:inherit;width:100%;padding:12px;border:0;box-sizing:border-box}input{background:#ece4d6;color:#1d1916}button{background:#c79a45;color:#1d1916;font-weight:600;margin-top:10px;cursor:pointer}p{color:#d9a09c;margin:10px 0 0;width:min(340px,88vw)}[hidden]{display:none}${quote && 'body{justify-items:center;padding:0 0 32px}img{display:block;width:min(100vw,1100px);max-height:68svh;object-fit:contain;margin-bottom:28px}'}</style>
${quote}<form method="post"><label for="p">Password</label><input id="p" name="p" type="password" autocomplete="off" autofocus required><button>Open</button>${wrong ? '<p role="alert">That isn’t it. Try again.</p>' : ''}</form>
<p id="msg" role="status" hidden></p>
<script>
// A link ending in #k=<password> opens the page by itself. The part after # is never sent
// to the server or to link previews, and it is taken out of the address bar at once.
const k = new URLSearchParams(location.hash.slice(1)).get('k');
if (k) {
  const f = document.querySelector('form'), m = document.getElementById('msg');
  const stop = (t) => { f.hidden = false; m.textContent = t; };
  f.hidden = true; m.hidden = false; m.textContent = 'Opening\u2026';
  history.replaceState(null, '', location.pathname);
  fetch(location.pathname, { method: 'POST', body: new URLSearchParams({ p: k }) })
    .then((r) => r.ok ? location.reload() : stop('This link no longer works. Ask for a new one, or type the password.'))
    .catch(() => stop('That didn\u2019t load. Try the link again, or type the password.'));
}
</script></html>`;

export default async function middleware(request) {
  if (request.method === 'POST') {
    const typed = String((await request.formData()).get('p') || '').trim().toLowerCase();
    if (hash(typed) !== HASH) return new Response(form(true), { status: 401, headers: { ...headers, 'Content-Type': 'text/html; charset=utf-8' } });
    return new Response(null, { status: 303, headers: { ...headers, Location: new URL(request.url).pathname, 'Set-Cookie': `yk=${hash(typed + ':ok')}; Path=/private; Max-Age=2592000; HttpOnly; Secure; SameSite=Lax` } });
  }
  const cookie = /(?:^|;\s*)yk=([0-9a-f]{64})/.exec(request.headers.get('cookie') || '');
  if (cookie && cookie[1] === OK) return new Response(null, { headers: { 'x-middleware-next': '1' } });
  return new Response(form(false), { status: 401, headers: { ...headers, 'Content-Type': 'text/html; charset=utf-8' } });
}
