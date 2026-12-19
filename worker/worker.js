// shaheenarif.com — Cloudflare Worker "shaheenarif-site"
// Bindings: SITE (R2 bucket "shaheenarif-site"), DB (D1 "shaheenarif-comments")
// Variable: CONTACT_EMAIL (plain text) — the public contact address shown on the page
// Secret:   ADMIN_KEY — password for /admin comment review
// Set both in Cloudflare: Workers & Pages > shaheenarif-site > Settings > Variables and Secrets
// Help: https://developers.cloudflare.com/workers/configuration/secrets/

const SITE = 'https://shaheenarif.com';
let EMAIL = '';
const SOCIAL = [
  ['Facebook', 'https://www.facebook.com/profile.php?id=61597264301066', 'M14 8h3V4h-3c-2.8 0-4 1.7-4 4.3V10H7v4h3v8h4v-8h3l1-4h-4V8.6c0-.4.3-.6.7-.6Z'],
  ['Instagram', 'https://www.instagram.com/shaheenarif.hopkinton1978/', 'M7 3h10a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4Zm5 5a4 4 0 1 0 0 8 4 4 0 0 0 0-8Zm5.2-1.7a1 1 0 1 0 0 2 1 1 0 0 0 0-2Z'],
  ['X', 'https://x.com/Shaheenarifch', 'M4 4h4.6l4 5.6L17.4 4H20l-6.2 7.2L20.5 20h-4.6l-4.4-6.1L6.2 20H3.6l6.7-7.8Z'],
  ['LinkedIn', 'https://www.linkedin.com/in/shaheen-arif-servicenow/', 'M5 9h3v11H5Zm1.5-5a1.8 1.8 0 1 1 0 3.6 1.8 1.8 0 0 1 0-3.6ZM10 9h3v1.6c.5-.9 1.7-1.8 3.4-1.8 3.2 0 3.8 2.1 3.8 4.8V20h-3v-5.6c0-1.4 0-3.1-1.9-3.1s-2.2 1.5-2.2 3V20h-3Z'],
];
const OPTIONS = [
  ['Senior living', 'Housing for older residents'],
  ['Income-restricted housing', 'Affordable homes'],
  ['Municipal reuse', 'Town offices or services'],
  ['Sale or lease', 'To a private buyer or tenant'],
];

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const mail = (subj) => `mailto:${esc(EMAIL)}?subject=${encodeURIComponent(subj)}`;
const icon = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true" width="20" height="20"><path fill="currentColor" d="${d}"/></svg>`;

const SECURITY = {
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
  'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
  'X-Frame-Options': 'DENY',
  'Content-Security-Policy': "default-src 'self'; img-src 'self' data:; media-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'",
};
const html = (body, status = 200, cache = 'public, max-age=300') =>
  new Response(body, { status, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': cache, ...SECURITY } });
const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...SECURITY } });

const CSS = `
:root{--ink:#14202e;--muted:#4b5a6a;--brand:#0e2b4a;--accent:#1d6fb8;--bg:#f6f8fb;--card:#fff;--line:#dfe5ec}
*{box-sizing:border-box}body{margin:0;font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink);background:var(--bg)}
a{color:var(--accent)}a:focus-visible,button:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:#fff;padding:8px;z-index:9}
.top{background:var(--brand);color:#fff}.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 16px}
.top a{color:#fff;text-decoration:none;font-weight:700}.socials{display:flex;gap:6px;flex-wrap:wrap}
.socials a{display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;border-radius:50%;background:rgba(255,255,255,.12);color:#fff}
.socials a:hover{background:rgba(255,255,255,.25)}
.wrap{max-width:760px;margin:0 auto;padding:0 16px}
main .wrap>section{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px;margin:18px 0}
h1{font-size:clamp(1.7rem,5vw,2.4rem);line-height:1.2;margin:.2em 0 .4em;color:var(--brand)}h2{color:var(--brand);margin-top:0;font-size:1.35rem}
video{display:block;height:78vh;max-height:760px;width:auto;max-width:100%;aspect-ratio:9/16;object-fit:contain;border-radius:12px;background:#000;margin:10px auto}
@media(max-width:560px){video{width:100%;height:auto;max-height:none}}
.tags{color:var(--muted)}.sig{font-weight:600}
.share{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}
.share a,.share button,.btn{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:8px 14px;font:inherit;font-size:15px;text-decoration:none;cursor:pointer}
.share a:hover,.share button:hover{border-color:var(--accent)}
.btn.primary{background:var(--accent);color:#fff;border-color:var(--accent)}
.opts{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin:12px 0}
.opts a{display:block;border:1px solid var(--line);border-radius:12px;padding:12px;text-decoration:none;color:var(--ink)}
.opts a strong{display:block;color:var(--brand)}.opts a span{color:var(--muted);font-size:15px}.opts a:hover{border-color:var(--accent)}
.about{display:grid;grid-template-columns:140px 1fr;gap:18px;align-items:start}
.about img{width:140px;height:140px;border-radius:50%;object-fit:cover}
.family{width:100%;height:auto;border-radius:12px;margin-top:12px}
@media(max-width:560px){.about{grid-template-columns:1fr}.about img{width:120px;height:120px}}
.help{color:var(--muted);font-size:15px}
label{display:block;font-weight:600;margin:10px 0 4px}input,textarea{width:100%;border:1px solid var(--line);border-radius:10px;padding:10px;font:inherit}
textarea{min-height:110px}.hp{position:absolute;left:-5000px}
.comment{border-top:1px solid var(--line);padding:12px 0}.comment .meta{color:var(--muted);font-size:14px}
.status{margin-top:8px;font-weight:600}
footer{background:var(--brand);color:#e6eef7;margin-top:28px;padding:26px 0;font-size:15px}
footer a{color:#fff}footer strong{color:#fff;font-size:17px}footer .row{display:flex;flex-wrap:wrap;justify-content:space-between;gap:16px}
footer p{margin:.35em 0}footer .small{opacity:.85;font-size:14px}
`;

const THEME = 'green';
const THEMES = {
  navy: { color: '#0e2b4a', vars: `body.home{--brand:#0e2b4a;--accent:#1d6fb8;--bg:#f4f6f9;--hero-bg:linear-gradient(135deg,#0e2b4a 0%,#173f6b 100%);--hero-ink:#fff;--hero-muted:#c9d7e8;--chip-line:rgba(255,255,255,.35);--chip-bg:rgba(255,255,255,.08);--band:#fff;--head:Georgia,"Times New Roman",serif;--eyebrow:#9cc3ec}` },
  green: { color: '#1f4d3a', vars: `body.home{--brand:#1f4d3a;--accent:#2e7d5b;--bg:#f7f5ef;--hero-bg:#efe9da;--hero-ink:#1c2b22;--hero-muted:#4d5b52;--chip-line:#cfc6b0;--chip-bg:#fffdf7;--band:#fff;--head:Georgia,"Times New Roman",serif;--eyebrow:#2e7d5b;--line:#e3ddcd}` },
  modern: { color: '#111827', vars: `body.home{--brand:#111827;--accent:#b4441b;--bg:#fff;--hero-bg:#fff;--hero-ink:#111827;--hero-muted:#4b5563;--chip-line:#d1d5db;--chip-bg:#fff;--band:#f6f6f4;--head:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;--eyebrow:#b4441b;--line:#e5e7eb}` },
};
const HOME_CSS = `
body.home .wrap{max-width:1120px;padding:0 20px}
body.home .topbar{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 20px;flex-wrap:wrap}
body.home .brand{font-family:var(--head);font-size:1.25rem}
body.home .topnote{color:#d6e1ee;font-size:14px}
.hero{background:var(--hero-bg);color:var(--hero-ink);padding:48px 0 56px}
.hero-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(260px,360px);gap:56px;align-items:center}
.hero h1{font-family:var(--head);color:var(--hero-ink);font-size:clamp(2rem,4.2vw,3.1rem);line-height:1.12;margin:.15em 0 .45em;letter-spacing:-.01em}
.hero .eyebrow{text-transform:uppercase;letter-spacing:.12em;font-size:13px;font-weight:700;color:var(--eyebrow);margin:0}
.hero .lead{font-size:1.2rem}
.hero .q{font-size:1.08rem}
.hero p{color:var(--hero-ink)}.hero .tags,.hero .help{color:var(--hero-muted)}
.hero .sig{font-family:var(--head);font-style:italic;font-size:1.1rem}
.hero .share-h{color:var(--hero-ink);font-size:1rem;margin:22px 0 6px;text-transform:uppercase;letter-spacing:.08em}
.hero .share a,.hero .share button{background:var(--chip-bg);color:var(--hero-ink);border-color:var(--chip-line)}
.hero .share a:hover,.hero .share button:hover{border-color:var(--hero-ink)}
.hero-video video{display:block;width:100%;height:auto;max-height:82vh;aspect-ratio:9/16;object-fit:cover;border-radius:18px;background:#000;margin:0;box-shadow:0 18px 50px rgba(0,0,0,.28)}
.hero-video{position:relative}
.vposter{position:absolute;inset:0;border:0;padding:0;margin:0;border-radius:18px;overflow:hidden;cursor:pointer;background:#000;display:block;width:100%}
.vposter[hidden]{display:none}
.vposter img{width:100%;height:100%;object-fit:cover;display:block}
.vposter .play{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:72px;height:72px;border-radius:50%;background:rgba(255,255,255,.92);color:var(--brand);display:flex;align-items:center;justify-content:center;box-shadow:0 6px 20px rgba(0,0,0,.35);padding-left:4px}
.vposter:hover .play,.vposter:focus-visible .play{transform:translate(-50%,-50%) scale(1.08)}
.vposter .vhint{position:absolute;left:50%;bottom:18px;transform:translateX(-50%);background:rgba(0,0,0,.6);color:#fff;font-size:14px;padding:6px 12px;border-radius:999px;white-space:nowrap}
.band{background:var(--band);padding:44px 0;border-bottom:1px solid var(--line)}
.band h2,.two h2{font-family:var(--head);font-size:1.6rem;color:var(--brand)}
.band .opts{grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:18px 0}
.band .opts a{position:relative;padding:18px 16px 16px;border-radius:14px;background:var(--bg);transition:transform .15s,border-color .15s}
.band .opts a:hover{transform:translateY(-2px)}
.band .opts .n{display:inline-flex;width:28px;height:28px;border-radius:50%;align-items:center;justify-content:center;background:var(--brand);color:#fff;font-weight:700;font-size:14px;margin-bottom:8px}
.band .opts strong{font-size:1.05rem}
.two{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:24px;margin:32px auto;align-items:start}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:26px}
.about-card{text-align:center;position:sticky;top:20px}
.about-card img{width:150px;height:150px;border-radius:50%;object-fit:cover;border:4px solid var(--bg);box-shadow:0 4px 16px rgba(0,0,0,.12)}
.about-card h2{margin:12px 0 6px}
body.home footer .wrap{max-width:1120px}
@media(max-width:900px){.band .opts{grid-template-columns:repeat(2,minmax(0,1fr))}.two{grid-template-columns:1fr}.about-card{position:static}}
@media(max-width:760px){.hero{padding:28px 0 36px}.hero-grid{grid-template-columns:1fr;gap:24px}.hero-video{max-width:360px;margin:0 auto;width:100%}body.home .topnote{display:none}}
@media(max-width:420px){.band .opts{grid-template-columns:1fr}}
`;

function page() {
  const title = 'Elmwood: What Would You Like to See? | Shaheen Arif, Hopkinton';
  const desc = "Hopkinton's Elmwood Reuse Committee member Shaheen Arif asks residents: senior living, income-restricted housing, municipal reuse, or sale or lease? Watch the clip and share your view.";
  const shareText = 'Elmwood: What would you like to see? Share your view with Shaheen Arif, Elmwood Reuse Committee, Hopkinton';
  const u = encodeURIComponent(SITE + '/');
  const t = encodeURIComponent(shareText);
  const socials = SOCIAL.map(([n, href, d]) => `<a href="${href}" target="_blank" rel="noopener me" aria-label="Shaheen Arif on ${n}" title="${n}">${icon(d)}</a>`).join('');
  const contact = EMAIL ? `<a href="mailto:${esc(EMAIL)}">${esc(EMAIL)}</a>` : '';
  const ld = {
    '@context': 'https://schema.org', '@graph': [
      { '@type': 'Person', '@id': SITE + '/#shaheen', name: 'Shaheen Arif', url: SITE, image: SITE + '/img/shaheen-headshot.jpg',
        jobTitle: 'AI Implementer', homeLocation: { '@type': 'Place', name: 'Hopkinton, Massachusetts' }, sameAs: SOCIAL.map((s) => s[1]) },
      { '@type': 'WebPage', name: title, url: SITE + '/', description: desc, author: { '@id': SITE + '/#shaheen' },
        video: { '@type': 'VideoObject', name: 'Elmwood: What Would You Like to See?', description: desc, contentUrl: SITE + '/elmwood-clip.mp4', thumbnailUrl: SITE + '/img/og-elmwood.jpg', uploadDate: '2026-12-19' } },
    ],
  };
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${title}</title><meta name="description" content="${esc(desc)}"><link rel="canonical" href="${SITE}/">
<meta property="og:type" content="website"><meta property="og:site_name" content="Shaheen Arif"><meta property="og:url" content="${SITE}/">
<meta property="og:title" content="Elmwood: What Would You Like to See?"><meta property="og:description" content="${esc(desc)}">
<meta property="og:image" content="${SITE}/img/og-elmwood.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Shaheen Arif, Elmwood School Reuse Committee, Hopkinton MA">
<meta property="og:video" content="${SITE}/elmwood-clip.mp4"><meta property="og:video:type" content="video/mp4">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@Shaheenarifch"><meta name="twitter:image" content="${SITE}/img/og-elmwood.jpg">
<link rel="icon" type="image/png" sizes="32x32" href="/img/favicon-32.png"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<meta name="theme-color" content="${THEMES[THEME].color}"><script type="application/ld+json">${JSON.stringify(ld)}</script><style>${CSS}${THEMES[THEME].vars}${HOME_CSS}</style></head>
<body class="home"><a class="skip" href="#main">Skip to main content</a>
<header class="top"><div class="wrap topbar"><a class="brand" href="/">Shaheen Arif</a><span class="topnote">Elmwood School Reuse Committee · Hopkinton, MA</span></div></header>
<main id="main">
<section class="hero" aria-labelledby="h1"><div class="wrap hero-grid">
<div class="hero-text">
<p class="eyebrow">Community input · Elmwood School</p>
<h1 id="h1">Elmwood: What Would You Like to See?</h1>
<p class="lead">As a member of Hopkinton's Elmwood Reuse Committee, I want to hear from you first.</p>
<p class="q"><strong>Senior living? Income-restricted housing? Municipal reuse? Sale or lease?</strong></p>
<p>This short clip shows the process I believe in: ask residents, gather the facts, weigh every option in the open, reach a shared plan — then build it right, with every detail addressed.</p>
<p>No decision has been made. Your feedback is part of how we get there. What would you like to see for Elmwood?</p>
<p class="sig">— Shaheen Arif</p>
<p class="tags">#Hopkinton #HopkintonMA #Elmwood #CommunityInput</p>
<h2 id="share-h" class="share-h">Share this page</h2>
<div class="share" role="group" aria-labelledby="share-h">
<button type="button" id="native-share" hidden>Share…</button>
<a href="https://www.facebook.com/sharer/sharer.php?u=${u}" target="_blank" rel="noopener">Facebook</a>
<a href="https://wa.me/?text=${t}%20${u}" target="_blank" rel="noopener">WhatsApp</a>
<a href="https://x.com/intent/post?text=${t}&amp;url=${u}" target="_blank" rel="noopener">X</a>
<a href="https://www.linkedin.com/sharing/share-offsite/?url=${u}" target="_blank" rel="noopener">LinkedIn</a>
<a href="mailto:?subject=${encodeURIComponent('Elmwood: What would you like to see?')}&amp;body=${t}%0A%0A${u}">Email</a>
<button type="button" id="copy-link">Copy link</button>
</div>
<p class="help share-status" id="share-status" role="status" aria-live="polite">Sharing helps more Hopkinton residents have their say.</p>
</div>
<div class="hero-video"><video id="clip" controls playsinline muted preload="auto" width="1080" height="1920" poster="/img/elmwood-poster.jpg"><source src="/elmwood-clip.mp4?v=2" type="video/mp4">Your browser can't play this video. <a href="/elmwood-clip.mp4">Download the clip</a>.</video><button type="button" class="vposter" id="vposter" aria-label="Play the Elmwood clip with sound"><img src="/img/elmwood-poster.jpg" width="720" height="1280" alt="Shaheen Arif in front of Elmwood School, Hopkinton"><span class="play" aria-hidden="true"><svg viewBox="0 0 24 24" width="30" height="30"><path fill="currentColor" d="M8 5v14l11-7z"/></svg></span><span class="vhint">Play with sound</span></button></div>
</div></section>

<section class="band" aria-labelledby="opt-h"><div class="wrap">
<h2 id="opt-h">Tell me which option you'd like for Elmwood</h2>
<p class="help">Tap an option to send a quick email. Add any details or ideas you'd like.</p>
<div class="opts">${OPTIONS.map(([o, s], i) => `<a href="${mail('Elmwood feedback: ' + o)}"><span class="n">${i + 1}</span><strong>${o}</strong><span>${s}</span></a>`).join('')}</div>
<p><a class="btn primary" href="${mail('Elmwood feedback')}">Share your feedback</a></p>
<p class="help">Need help? Tapping an option or the button opens your email app with the subject filled in.${contact ? ' If nothing opens, email ' + contact + '.' : ' If nothing opens, post a comment below instead.'}</p>
</div></section>

<div class="wrap two">
<section class="card" aria-labelledby="c-h">
<h2 id="c-h">Comments</h2>
<p class="help">Share your view publicly. Comments are reviewed before they appear, usually within a day. Please be respectful and keep to Elmwood. Fellow committee members: under the Open Meeting Law, please don't use this page to discuss committee business with each other — bring that to a posted meeting. <a href="https://www.mass.gov/the-open-meeting-law" target="_blank" rel="noopener">About the Open Meeting Law</a></p>
<div id="comments" aria-live="polite"><p class="help">Loading comments…</p></div>
<form id="cform" novalidate>
<label for="c-name">Your name</label><input id="c-name" name="name" maxlength="60" required autocomplete="name">
<label for="c-town">Neighborhood or street (optional)</label><input id="c-town" name="town" maxlength="60" placeholder="e.g. Hopkinton center">
<label for="c-text">Your comment</label><textarea id="c-text" name="text" maxlength="1500" required></textarea>
<div class="hp" aria-hidden="true"><label for="c-web">Leave blank</label><input id="c-web" name="website" tabindex="-1" autocomplete="off"></div>
<p class="help">Your name and comment will be shown publicly after review. Don't include phone numbers, addresses or other private details.</p>
<button class="btn primary" type="submit">Post comment</button>
<p class="status" id="c-status" role="status" aria-live="polite"></p>
</form>
</section>
<aside class="card about-card" aria-labelledby="about-h">
<img src="/img/shaheen-headshot.jpg" width="480" height="480" alt="Shaheen Arif, smiling, in a navy blazer">
<h2 id="about-h">About Shaheen</h2>
<p>I'm a Hopkinton resident and work for Mass General Brigham, supporting mission-critical applications that help deliver better patient care day to day — and helping the organization transform with AI.</p>
</aside>
</div>
</main>

<footer><div class="wrap">
<div class="row"><div>
<strong>Shaheen Arif</strong>
<p>Member, Elmwood School Reuse Committee</p>
${contact ? `<p>Contact: ${contact}</p>` : ''}
</div><nav class="socials" aria-label="Shaheen Arif on social media">${socials}</nav></div>
<p class="small">For official Elmwood Reuse Committee meeting notices, agendas and minutes, see the <a href="https://www.hopkintonma.gov/" target="_blank" rel="noopener">Town of Hopkinton website</a>. This page shares my own views as one committee member, not an official committee position, and is not an official Town of Hopkinton or Mass General Brigham page.</p>
<p class="small">© 2026 Shaheen Arif · Hopkinton, Massachusetts</p>
</div></footer>
<script>
(function(){
var v=document.getElementById('clip'),ov=document.getElementById('vposter');
if(v&&ov){
  var show=function(){if(!v.seeking)ov.hidden=false;};
  v.addEventListener('play',function(){ov.hidden=true;});
  v.addEventListener('pause',show);
  v.addEventListener('ended',function(){v.currentTime=0;ov.hidden=false;});
  ov.addEventListener('click',function(){v.muted=false;if(v.ended)v.currentTime=0;v.play().catch(function(){ov.hidden=false;});});
  var calm=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(!calm){v.muted=true;var p=v.play();if(p&&p.catch)p.catch(function(){ov.hidden=false;});}
}
})();
(function(){
var url=location.origin+'/',st=document.getElementById('share-status');
var ns=document.getElementById('native-share');
if(navigator.share){ns.hidden=false;ns.onclick=function(){navigator.share({title:document.title,text:${JSON.stringify(shareText)},url:url}).catch(function(){});};}
document.getElementById('copy-link').onclick=function(){
  var done=function(){st.textContent='Link copied — paste it anywhere to share.';};
  if(navigator.clipboard){navigator.clipboard.writeText(url).then(done,function(){st.textContent='Copy this link: '+url;});}else{st.textContent='Copy this link: '+url;}
};
var box=document.getElementById('comments');
function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML;}
function load(){fetch('/api/comments').then(function(r){return r.json();}).then(function(j){
  var c=j.comments||[];
  box.innerHTML=c.length?c.map(function(x){return '<div class="comment"><div class="meta"><strong>'+esc(x.name)+'</strong>'+(x.town?' · '+esc(x.town):'')+' · '+new Date(x.created_at.replace(' ','T')+'Z').toLocaleDateString()+'</div><div>'+esc(x.text).replace(/\\n/g,'<br>')+'</div></div>';}).join(''):'<p class="help">No comments yet. Be the first to share your view.</p>';
}).catch(function(){box.innerHTML='<p class="help">Comments could not load. Please try again later.</p>';});}
load();
var f=document.getElementById('cform'),cs=document.getElementById('c-status');
f.onsubmit=function(e){e.preventDefault();
  var d={name:f.elements.name.value.trim(),town:f.elements.town.value.trim(),text:f.elements.text.value.trim(),website:f.elements.website.value};
  if(!d.name||!d.text){cs.textContent='Please add your name and a comment.';return;}
  var b=f.querySelector('button');b.disabled=true;cs.textContent='Sending…';
  fetch('/api/comments',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(function(r){return r.json().then(function(j){return [r.ok,j];});})
  .then(function(a){if(a[0]){f.reset();cs.textContent='Thank you! Your comment will appear after review.';}else{cs.textContent=a[1].error||'Something went wrong. Please try again.';}})
  .catch(function(){cs.textContent='Something went wrong. Please try again.';}).finally(function(){b.disabled=false;});
};
})();
</script></body></html>`;
}

function adminPage() {
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Comment review | shaheenarif.com</title><style>${CSS}</style></head><body><main><div class="wrap"><section>
<h1>Comment review</h1>
<p class="help">Enter your admin key — the ADMIN_KEY secret you set on the Worker in Cloudflare (Workers &amp; Pages › shaheenarif-site › Settings › Variables and Secrets). It's kept only in this browser. <a href="https://developers.cloudflare.com/workers/configuration/secrets/#adding-secrets-to-your-project" target="_blank" rel="noopener">How to add a secret</a></p>
<label for="k">Admin key</label><input id="k" type="password" autocomplete="current-password"><p><button class="btn primary" id="go">Show comments</button></p>
<div id="list" aria-live="polite"></div></section></div></main>
<script>
var k=document.getElementById('k'),list=document.getElementById('list');try{k.value=localStorage.getItem('ak')||'';}catch(e){}
function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML;}
function api(p,o){o=o||{};o.headers={'X-Admin-Key':k.value};return fetch(p,o).then(function(r){return r.json().then(function(j){if(!r.ok)throw new Error(j.error||r.status);return j;});});}
function load(){try{localStorage.setItem('ak',k.value);}catch(e){}
 api('/api/admin/comments').then(function(j){var c=j.comments;list.innerHTML=c.length?c.map(function(x){return '<div class="comment"><div class="meta"><strong>'+esc(x.name)+'</strong> '+esc(x.town||'')+' · '+x.created_at+' · '+(x.approved?'Published':'<b>Waiting for review</b>')+'</div><div>'+esc(x.text)+'</div><p>'+(x.approved?'':'<button class="btn primary" data-a="approve" data-id="'+x.id+'">Approve</button> ')+'<button class="btn" data-a="delete" data-id="'+x.id+'">Delete</button></p></div>';}).join(''):'<p class="help">No comments yet.</p>';})
 .catch(function(e){list.innerHTML='<p class="status">'+esc(e.message)+'</p>';});}
document.getElementById('go').onclick=load;
list.onclick=function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.a==='delete'&&!confirm('Delete this comment for good?'))return;
 api('/api/admin/comments/'+b.dataset.id+'/'+b.dataset.a,{method:'POST'}).then(load).catch(function(e){alert(e.message);});};
if(k.value)load();
</script></body></html>`;
}

const notFound = () => html(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Page not found | Shaheen Arif</title><style>${CSS}</style></head><body><main><div class="wrap"><section><h1>Page not found</h1><p>That page doesn't exist. <a href="/">Go to the Elmwood page</a>.</p></section></div></main></body></html>`, 404, 'no-store');

async function ensureTable(env) {
  await env.DB.prepare(`CREATE TABLE IF NOT EXISTS comments (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, town TEXT, text TEXT NOT NULL, approved INTEGER NOT NULL DEFAULT 0, ip_hash TEXT, created_at TEXT NOT NULL DEFAULT (datetime('now')))`).run();
}
async function sha(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('').slice(0, 32);
}
function isAdmin(req, env) {
  const k = req.headers.get('X-Admin-Key') || '';
  if (!env.ADMIN_KEY || k.length !== env.ADMIN_KEY.length) return false;
  let d = 0; for (let i = 0; i < k.length; i++) d |= k.charCodeAt(i) ^ env.ADMIN_KEY.charCodeAt(i);
  return d === 0;
}

async function api(req, env, path) {
  if (!env.DB) return json({ error: 'Comments are not set up yet.' }, 503);
  await ensureTable(env);
  if (path === '/api/comments' && req.method === 'GET') {
    const { results } = await env.DB.prepare('SELECT name, town, text, created_at FROM comments WHERE approved = 1 ORDER BY id DESC LIMIT 200').all();
    return json({ comments: results });
  }
  if (path === '/api/comments' && req.method === 'POST') {
    let d; try { d = await req.json(); } catch { return json({ error: 'Invalid request.' }, 400); }
    if (d.website) return json({ ok: true }); // honeypot: silently drop bots
    const name = String(d.name || '').trim().slice(0, 60), town = String(d.town || '').trim().slice(0, 60), text = String(d.text || '').trim().slice(0, 1500);
    if (name.length < 2 || text.length < 3) return json({ error: 'Please add your name and a comment.' }, 400);
    if ((text.match(/https?:\/\//g) || []).length > 2) return json({ error: 'Please include no more than two links.' }, 400);
    const ipHash = await sha((req.headers.get('CF-Connecting-IP') || '') + '|shaheenarif');
    const recent = await env.DB.prepare("SELECT COUNT(*) AS n FROM comments WHERE ip_hash = ? AND created_at > datetime('now','-1 hour')").bind(ipHash).first();
    if (recent && recent.n >= 5) return json({ error: "You've posted several comments recently. Please try again later." }, 429);
    await env.DB.prepare('INSERT INTO comments (name, town, text, ip_hash) VALUES (?, ?, ?, ?)').bind(name, town || null, text, ipHash).run();
    return json({ ok: true });
  }
  if (path.startsWith('/api/admin/')) {
    if (!env.ADMIN_KEY) return json({ error: 'ADMIN_KEY is not set on the Worker yet.' }, 503);
    if (!isAdmin(req, env)) return json({ error: 'Wrong admin key.' }, 401);
    if (path === '/api/admin/comments' && req.method === 'GET') {
      const { results } = await env.DB.prepare('SELECT id, name, town, text, approved, created_at FROM comments ORDER BY approved ASC, id DESC LIMIT 500').all();
      return json({ comments: results });
    }
    const m = path.match(/^\/api\/admin\/comments\/(\d+)\/(approve|delete)$/);
    if (m && req.method === 'POST') {
      if (m[2] === 'approve') await env.DB.prepare('UPDATE comments SET approved = 1 WHERE id = ?').bind(+m[1]).run();
      else await env.DB.prepare('DELETE FROM comments WHERE id = ?').bind(+m[1]).run();
      return json({ ok: true });
    }
  }
  return json({ error: 'Not found.' }, 404);
}

async function r2(req, env, key, type, cache) {
  const obj = await env.SITE.get(key, { range: req.headers, onlyIf: req.headers });
  if (!obj) return null;
  const h = new Headers({ 'Content-Type': type, 'Cache-Control': cache, 'Accept-Ranges': 'bytes', ETag: obj.httpEtag, ...SECURITY });
  if (!('body' in obj)) return new Response(null, { status: 304, headers: h });
  if (obj.range && req.headers.get('Range')) {
    const off = obj.range.offset ?? 0, len = obj.range.length ?? obj.size - off;
    h.set('Content-Range', `bytes ${off}-${off + len - 1}/${obj.size}`); h.set('Content-Length', String(len));
    return new Response(obj.body, { status: 206, headers: h });
  }
  h.set('Content-Length', String(obj.size));
  return new Response(obj.body, { headers: h });
}

export default {
  async fetch(req, env) {
    EMAIL = env.CONTACT_EMAIL || '';
    const url = new URL(req.url);
    if (url.hostname === 'www.shaheenarif.com') return Response.redirect(SITE + url.pathname + url.search, 301);
    const p = url.pathname;
    try {
      if (p.startsWith('/api/')) return await api(req, env, p);
      if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Method not allowed', { status: 405 });
      if (p === '/' || p === '/index.html') return html(page());
      if (p === '/admin') return html(adminPage(), 200, 'no-store');
      if (p === '/robots.txt') return new Response(`User-agent: *\nDisallow: /admin\nDisallow: /api/\nSitemap: ${SITE}/sitemap.xml\n`, { headers: { 'Content-Type': 'text/plain' } });
      if (p === '/sitemap.xml') return new Response(`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>${SITE}/</loc><lastmod>2026-12-19</lastmod></url></urlset>`, { headers: { 'Content-Type': 'application/xml' } });
      if (p === '/favicon.ico') return Response.redirect(SITE + '/img/favicon-32.png', 301);
      if (p === '/elmwood-clip.mp4') return (await r2(req, env, 'c2a7fe80-9d3a-4c2f-923e-76c0321393a0.mp4', 'video/mp4', 'public, max-age=86400')) || notFound();
      const im = p.match(/^\/img\/([a-z0-9-]+\.(jpg|png))$/);
      if (im) return (await r2(req, env, 'img/' + im[1], im[2] === 'png' ? 'image/png' : 'image/jpeg', 'public, max-age=604800')) || notFound();
      return notFound();
    } catch (e) {
      return html('<!doctype html><title>Error</title><p>Something went wrong. Please try again in a moment.</p>', 500, 'no-store');
    }
  },
};
