// Builds the whole site into dist/ with plain Node. No packages to install.
// Words live in src/content/data/site.json and src/content/data/blog.json.
import { readFileSync as read, writeFileSync as write, mkdirSync as mkdir, rmSync, cpSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';

const json = (f) => JSON.parse(read(new URL(f, import.meta.url), 'utf8'));
const s = json('src/content/data/site.json');
const posts = json('src/content/data/blog.json').items.filter((p) => p.published);
const ORIGIN = 'https://smrita.me';

const esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const draft = (o) => (o.draft ? ' data-draft' : '');
const v = (f) => `/assets/${f}?v=${createHash('sha1').update(read(`site/assets/${f}`)).digest('hex').slice(0, 8)}`;
const out = (path, html) => { const d = `dist${path}`; mkdir(d.replace(/[^/]*$/, ''), { recursive: true }); write(d, html); };
const day = (d) => new Date(/^\d{4}-/.test(d) ? `${d}T12:00:00Z` : `${d} 12:00 UTC`);
const nice = (d) => day(d).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' });

const MARK = '<svg class="mark" viewBox="0 0 442 288" aria-hidden="true"><path d="M221 0H96a96 96 0 0 0-4 192H0v96h129a92 96 0 0 0 92-96 92 96 0 0 0-92-96A92 96 0 0 0 221 0Z"/><path d="M221 0a92 96 0 0 0 92 96 92 96 0 0 0-92 96v96h96v-96h29a96 96 0 0 0 0-192Z"/></svg>';

const page = ({ title, desc, path, body, cls = '', script = '', image = '/assets/share.jpg', type = 'website', noindex = false }) => `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="description" content="${esc(desc)}">
${noindex ? '<meta name="robots" content="noindex">' : `<link rel="canonical" href="${ORIGIN}${path}">`}
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(desc)}">
<meta property="og:type" content="${type}">
<meta property="og:url" content="${ORIGIN}${path}">
<meta property="og:image" content="${ORIGIN}${image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#64badd">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/dela.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="${v('site.css')}">
${script}
</head>
<body class="${cls}">
<a class="skip" href="#main">Skip to the content</a>
${body}
</body>
</html>
`;

const nav = (here = '') => `<header class="top">
<a class="home" href="/" aria-label="Smrita Pandey, home">${MARK}</a>
<nav aria-label="Main">
<a href="/#path">Path</a>
<a href="/blog"${here === 'blog' ? ' aria-current="page"' : ''}>Writing</a>
<a href="/#drawings">Drawings</a>
<a href="/resume"${here === 'resume' ? ' aria-current="page"' : ''}>Resume</a>
</nav>
</header>`;

const foot = `<footer class="contact" id="contact">
<div class="contact-in">
<h2${draft(s.contact)}>${esc(s.contact.title)}</h2>
<p${draft(s.contact)}>${esc(s.contact.text)}</p>
<a class="mail" href="mailto:${s.email}">${s.email.replace('@', '<wbr>@')}</a>
<ul>
<li><a href="${s.links.linkedin}">LinkedIn</a></li>
<li><a href="${s.links.github}">GitHub</a></li>
<li><a href="${s.links.neurq}">NeurQ AI Labs</a></li>
<li><a href="/resume">Resume</a></li>
</ul>
</div>
${MARK}
</footer>`;

// ---------- Markdown, only what the essays use ----------
const inline = (t) => esc(t)
  .replace(/`([^`]+)`/g, '<code>$1</code>')
  .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
  .replace(/\*(?!\s)(.+?)\*/g, '<em>$1</em>')
  .replace(/\[([^\]]+)\]\((https?:[^)\s]+|\/[^)\s]*)\)/g, '<a href="$2">$1</a>');
const SKIP = new Set(['rocklee-determination']); // picture of someone else's character
function md(src, title) {
  const L = src.replace(/\r/g, '').split('\n'); let h = ''; let i = 0; const seen = new Set();
  const item = /^\s*([-*]|\d+\.)\s+(.*)$/;
  while (i < L.length) {
    const l = L[i].trimEnd();
    if (!l.trim()) { i++; continue; }
    if (/^```/.test(l)) { const c = []; i++; while (i < L.length && !/^```/.test(L[i])) c.push(L[i++]); i++; h += `<pre tabindex="0"><code>${esc(c.join('\n'))}</code></pre>\n`; continue; }
    if (/^(-{3,}|\*{3,})$/.test(l.trim())) { h += '<hr>\n'; i++; continue; }
    const im = l.match(/^!\[(.*?)\]\((.*?)\)/);
    if (im) {
      const n = im[2].split('/').pop().replace(/\.\w+$/, ''); i++;
      if (!SKIP.has(n) && !seen.has(n) && existsSync(`site/assets/blog/${n}.webp`)) { seen.add(n); h += `<figure><img src="/assets/blog/${n}.webp" alt="" width="640" height="640" loading="lazy"><figcaption>${inline(im[1])}</figcaption></figure>\n`; }
      continue;
    }
    const hd = l.match(/^(#{1,4})\s+(.*)$/);
    if (hd) { i++; const t = hd[2].replace(/^✦\s*/, ''); const norm = (x) => x.toLowerCase().replace(/[^a-z]/g, ''); if (hd[1].length === 1 && norm(title).includes(norm(t).slice(4, 30))) continue; const n = Math.min(4, Math.max(2, hd[1].length)); h += `<h${n}>${inline(t)}</h${n}>\n`; continue; }
    if (/^>/.test(l)) { const c = []; while (i < L.length && /^>/.test(L[i])) c.push(L[i++].replace(/^>\s?/, '')); h += `<blockquote><p>${inline(c.join(' '))}</p></blockquote>\n`; continue; }
    if (item.test(l)) { const ol = /^\s*\d/.test(l); const c = []; while (i < L.length && item.test(L[i])) c.push(`<li>${inline(L[i++].match(item)[2].trim())}</li>`); h += ol ? `<ol>${c.join('')}</ol>\n` : `<ul>${c.join('')}</ul>\n`; continue; }
    const c = []; while (i < L.length && L[i].trim() && !/^(#|>|```|!\[|-{3,}$)/.test(L[i]) && !item.test(L[i])) c.push(inline(L[i++].trim()) + (/ {2}$/.test(L[i - 1]) ? '<br>' : ''));
    if (!c.length) { c.push(inline(l)); i++; }
    h += `<p>${c.join(c.some((x) => /^[A-D]\. /.test(x)) ? '<br>' : '\n').replace(/(<br>)+/g, '<br>')}</p>\n`;
  }
  return h.replace(/(<hr>\n)+(?=<h2)/g, '').replace(/(<hr>\n)+$/, '');
}

// ---------- pages ----------
rmSync('dist', { recursive: true, force: true }); mkdir('dist', { recursive: true });
cpSync('site/assets', 'dist/assets', { recursive: true });
const listed = s.writing.slugs.map((x) => posts.find((p) => p.slug === x)).filter(Boolean);

const niche = (o) => `<li class="${o.wide ? 'wide' : ''}">
<a class="niche" href="#${o.id}" data-id="${o.id}">
<span class="hole"><img src="${v(`niches/${o.id}-s.webp`)}" srcset="${v(`niches/${o.id}-s.webp`)} ${o.wide ? 915 : 440}w, ${v(`niches/${o.id}.webp`)} ${o.wide ? 1520 : 760}w" sizes="${o.wide ? '(max-width: 700px) 94vw, (max-width: 1100px) 48vw, 34vw' : '(max-width: 700px) 46vw, (max-width: 1100px) 23vw, 17vw'}" width="${o.wide ? 1520 : 760}" height="760" alt="${esc(o.alt)}"></span>
<span class="tag"><b>${esc(o.tag)}</b>${o.gloss ? ` ${esc(o.gloss)}` : ''}</span>
</a>
</li>`;

const story = (o) => `<article class="story" id="${o.id}" tabindex="-1">
<h2${draft(o)}>${esc(o.title)}</h2>
${o.text.map((t) => `<p${draft(o)}>${esc(t)}</p>`).join('\n')}
${o.facts.length ? `<dl>${o.facts.map(([a, b]) => `<div><dt>${esc(a)}</dt><dd>${esc(b)}</dd></div>`).join('')}</dl>` : ''}
<div class="acts">${o.link ? `<a class="btn" href="${o.link[1]}">${esc(o.link[0])}</a>` : ''}<button class="btn quiet" type="button" data-back>Put it back</button></div>
</article>`;

const d = s.intro;
out('/index.html', page({
  title: 'Smrita Pandey, founder and engineer', path: '/', cls: 'front',
  desc: 'Smrita Pandey runs NeurQ AI Labs and is finishing a master’s at Brown. Ten things Smrita has built, drawn and written, on a shelf.',
  script: `<script>document.documentElement.classList.add('js')</script>
<script type="module" src="${v('site.js')}"></script>
<script type="application/ld+json">${JSON.stringify({ '@context': 'https://schema.org', '@type': 'Person', name: s.name, url: ORIGIN, jobTitle: 'CEO', worksFor: { '@type': 'Organization', name: 'NeurQ AI Labs', url: s.links.neurq }, alumniOf: ['Arizona State University'], affiliation: { '@type': 'CollegeOrUniversity', name: 'Brown University' }, sameAs: [s.links.linkedin, s.links.github] })}</script>`,
  body: `${nav()}
<main id="main">
<section class="cabinet" aria-label="Who I am and what I’ve made">
<div class="panel">
<div class="intro">
<h1>Smrita<br>Pandey</h1>
<p class="lead"${draft(d)}>${esc(d.text)}</p>
<p class="say"${draft(d)}>${esc(d.say)}</p>
<figure class="creed"><blockquote><p>${esc(d.quote)}</p></blockquote>
<figcaption>From <a href="/blog/${d.quoteFrom}">an essay I wrote</a></figcaption></figure>
<p class="invite"${draft(d)}>${esc(d.invite)}</p>
<div class="acts"><a class="btn" href="/resume">Read my resume</a><a class="btn quiet" href="mailto:${s.email}">Email me</a></div>
</div>
<div class="stories">${s.objects.map(story).join('\n')}</div>
</div>
<ul class="shelf">${s.objects.map(niche).join('\n')}</ul>
</section>

<section class="path" id="path">
<div class="path-head"><h2>${esc(s.path.title)}</h2>
<blockquote><p>${esc(s.path.quote)}</p></blockquote></div>
<ol>${s.path.steps.map((x) => `<li><span class="year">${x.year}</span><div><h3>${esc(x.what)}</h3><p${draft(s.path)}>${esc(x.text)}</p></div></li>`).join('\n')}</ol>
</section>

<section class="writing" id="writing">
<h2 data-draft>${esc(s.writing.title)}</h2>
<ul>${listed.map((p) => `<li><a href="/blog/${p.slug}"><span class="t">${esc(p.title)}</span><span class="x">${esc(p.excerpt)}</span></a></li>`).join('\n')}</ul>
</section>

<section class="drawings" id="drawings" aria-label="Drawings">
${s.drawings.map((x) => `<figure class="${x.image}"><img src="/assets/${x.image}.webp" alt="${esc(x.alt)}" loading="lazy" width="400" height="738"><figcaption><strong>${esc(x.title)}</strong> ${esc(x.text)}</figcaption></figure>`).join('\n')}
</section>
</main>
${foot}`,
}));

out('/blog.html', page({
  title: 'Writing by Smrita Pandey', path: '/blog', cls: 'plain rose', desc: 'Essays on attention, security, learning and anime, and the first chapters of a novel.',
  body: `${nav('blog')}<main id="main" class="writing"><h1 data-draft>${esc(s.writing.title)}</h1>
<ul>${listed.map((p) => `<li><a href="/blog/${p.slug}"><span class="t">${esc(p.title)}</span><span class="x">${esc(p.excerpt)}</span><time datetime="${day(p.date).toISOString().slice(0, 10)}">${nice(p.date)}</time></a></li>`).join('\n')}</ul></main>${foot}`,
}));

for (const p of posts) {
  const k = listed.indexOf(p); const next = k >= 0 ? listed[(k + 1) % listed.length] : listed[0];
  out(`/blog/${p.slug}.html`, page({
    title: `${p.title} | Smrita Pandey`, path: `/blog/${p.slug}`, cls: 'plain', type: 'article', desc: p.excerpt, noindex: k < 0,
    body: `${nav('blog')}<main id="main"><article class="post${p.slug === 'faraway-memories' ? ' fiction' : ''}">
<header><h1>${esc(p.title)}</h1><p><time datetime="${day(p.date).toISOString().slice(0, 10)}">${nice(p.date)}</time>, ${esc(p.readTime)} read</p></header>
<div class="prose">${md(p.content, p.title)}</div>
<p class="next">Next: <a href="/blog/${next.slug}">${esc(next.title)}</a></p></article></main>${foot}`,
  }));
}

const r = s.resume; const job = (x) => `<div class="job"><h3>${esc(x.what)}</h3><p class="when">${x.role ? `${esc(x.role)}, ` : ''}${esc(x.when)}</p>${x.text ? `<p>${esc(x.text)}</p>` : ''}${x.points ? `<ul>${x.points.map((y) => `<li>${esc(y)}</li>`).join('')}</ul>` : ''}</div>`;
out('/resume.html', page({
  title: 'Resume | Smrita Pandey', path: '/resume', cls: 'plain cv', desc: 'Smrita Pandey’s resume: NeurQ AI Labs, NBATech, MOSIP, BDO India, Brown University and Arizona State University.',
  script: `<script type="module">document.querySelector('[data-print]').addEventListener('click',()=>print());if(new URLSearchParams(location.search).has('drafts'))document.documentElement.classList.add('drafts')</script>`,
  body: `${nav('resume')}<main id="main" class="resume"><header><h1>Smrita Pandey</h1><p>${esc(r.headline)}</p>
<p class="ways">${esc(r.place)}<br><a href="mailto:${s.email}">${s.email}</a><br><a href="${s.links.linkedin}">linkedin.com/in/smrita-pandey-9439a2235</a><br><a href="${s.links.github}">github.com/SmritaPandey</a></p>
<button class="btn" type="button" data-print>Print or save as PDF</button></header>
<section><h2>Experience</h2><div>${r.experience.map(job).join('')}</div></section>
<section><h2>Education</h2><div>${r.education.map(job).join('')}</div></section>
<section><h2>Projects</h2><div>${r.projects.map(job).join('')}</div></section>
<section><h2>Skills</h2><dl>${r.skills.map(([a, b]) => `<div><dt>${esc(a)}</dt><dd>${esc(b)}</dd></div>`).join('')}</dl></section></main>${foot}`,
}));

out('/404.html', page({ title: 'Nothing on this shelf | Smrita Pandey', path: '/404', noindex: true, cls: 'plain lost', desc: 'Page not found.', body: `${nav()}<main id="main"><h1>Nothing on this shelf</h1><p>That page doesn’t exist, or it has moved.</p><a class="btn" href="/">See what’s on the others</a></main>${foot}` }));
out('/sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${['/', '/blog', '/resume', ...listed.map((p) => `/blog/${p.slug}`)].map((u) => `<url><loc>${ORIGIN}${u}</loc></url>`).join('')}</urlset>\n`);
out('/robots.txt', `User-agent: *\nAllow: /\nSitemap: ${ORIGIN}/sitemap.xml\n`);
console.log(`Built ${posts.length} posts and ${s.objects.length} objects into dist/`);
