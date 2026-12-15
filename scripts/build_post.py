#!/usr/bin/env python3
"""Build one Dreamz blog article and register it across the site.

Usage:  python3 scripts/build_post.py <slug> [<slug> ...]

Reads, for each slug:
  blog/src/<slug>.json   metadata (see blog/WEEKLY_ARTICLES.md for the fields)
  blog/src/<slug>.html   article body: plain HTML, <h2 id="..."> sections,
                         optional <h2 id="faq"> with <h3>/<p> pairs,
                         <h2 id="sources"> with <li id="ref-N"> entries
Writes / updates:
  blog/<slug>.html       the article page (design copied from dreamz-post.html)
  dreamz-blog.html       card at the top of the grid (replaces one placeholder card
                         if any remain) and a BlogPosting entry in the JSON-LD
  sitemap.xml            <url> entry with lastmod
  llms.txt               line under "## Articles"
Safe to re-run: existing entries for the slug are updated, not duplicated.
Standard library only.
"""
import datetime
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://dreamz.rest'
DEFAULT_IMG = f'{SITE}/Photos/Brand/Social/Logo_social_share_1200x630.png'
DEFAULT_IMG_ALT = 'Dreamz logo: three soft black waves meeting in a deep violet centre'
WORDS_PER_MIN = 230

EXTRA_CSS = '''<style>
  .article-body ul, .article-body ol { margin: 0 0 1.6rem 1.4rem; color: var(--muted); line-height: 1.8; }
  .article-body li { margin-bottom: 0.5rem; }
  .article-body li strong { color: var(--soft); font-weight: 500; }
  .key-takeaways { border: 1px solid rgba(91,43,214,0.25); background: rgba(91,43,214,0.04); border-radius: 12px; padding: 1.6rem 1.8rem 0.6rem; margin: 2rem 0 2.6rem; }
  .key-takeaways-label { display:block; font-size: 0.68rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--iris); margin-bottom: 0.8rem; font-weight: 600; }
  .table-wrap { overflow-x: auto; margin: 1.6rem 0 2.4rem; }
  .compare-table { width: 100%; border-collapse: collapse; font-size: 0.92rem; line-height: 1.5; }
  .compare-table caption { text-align: left; font-size: 0.72rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--muted); padding-bottom: 0.8rem; }
  .compare-table th, .compare-table td { text-align: left; vertical-align: top; padding: 0.75rem 0.8rem; border-bottom: 1px solid rgba(11,11,16,0.1); }
  .compare-table thead th { font-weight: 600; font-size: 0.78rem; color: var(--soft); border-bottom: 2px solid rgba(11,11,16,0.18); }
  .compare-table tbody th { font-weight: 600; color: var(--soft); }
  .compare-table td { color: var(--muted); }
  .article-body ol.sources { font-size: 0.88rem; }
  .article-body ol.sources li { scroll-margin-top: 120px; }
  .article-body .disclaimer { font-size: 0.85rem; border-top: 1px solid rgba(11,11,16,0.1); padding-top: 1.4rem; margin-top: 2.4rem; }
</style>'''

HERO_SVG = '''<svg width="220" height="220" viewBox="0 0 220 220" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="110" cy="110" r="88" stroke="rgba(91, 43, 214,0.18)" stroke-width="1"/>
        <circle cx="110" cy="110" r="60" stroke="rgba(15, 138, 131,0.22)" stroke-width="1"/>
        <path d="M24 110 Q46 70 68 110 Q90 150 112 110 Q134 70 156 110 Q178 150 196 110" stroke="rgba(15, 138, 131,0.7)" stroke-width="1.5" fill="none"/>
        <path d="M40 150 Q75 140 110 150 Q145 160 180 150" stroke="rgba(91, 43, 214,0.3)" stroke-width="1" fill="none"/>
        <circle cx="110" cy="110" r="5" fill="rgba(91, 43, 214,0.5)"/>
      </svg>'''

CARD_SVG = '''<svg class="post-card-visual" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="50" cy="50" r="40" stroke="white" stroke-width="1.5"/>
            <path d="M20 50 Q35 30 50 50 Q65 70 80 50" stroke="white" stroke-width="2" fill="none"/>
          </svg>'''

SITE_NAV = ('<a href="../index.html">Home</a> <a href="../what-is-dreamz.html">What is Dreamz?</a> '
            '<a href="../how-it-works.html">How it works</a> <a href="../the-loop.html">The loop</a> '
            '<a href="../dreamz-use-cases.html">Use cases</a> <a href="../dreamz-faq.html">FAQ</a> '
            '<a href="../dreamz-science.html">Science &amp; evidence</a> <a href="../dreamz-research.html">Research</a> '
            '<a href="../dreamz-blog.html">Blog</a> <a href="../about.html">About</a> <a href="../contact.html">Contact</a>')

REQUIRED = ['slug', 'title', 'h1', 'description', 'category', 'published', 'breadcrumb_name',
            'card_excerpt', 'llms_summary', 'keywords', 'tags']


def esc(t):
    return html.escape(t, quote=True)


def plain(t):
    """HTML fragment -> plain text, dropping [n] citation links."""
    t = re.sub(r'\s*<a [^>]*>\[\d+\]</a>', '', t)
    return html.unescape(re.sub(r'<[^>]+>', '', t)).strip()


def human_date(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime('%b ') + str(d.day) + d.strftime(', %Y')


def head_assets():
    """CSS, fonts and favicons from the reference article, paths rewritten for /blog/."""
    lines = (ROOT / 'dreamz-post.html').read_text().split('\n')
    start = next(i for i, l in enumerate(lines) if 'rel="preconnect"' in l)
    end = next(i for i, l in enumerate(lines) if l.strip() == '</head>')
    block = '\n'.join(lines[start:end])
    return block.replace('href="Photos/', 'href="../Photos/').replace('href="assets/', 'href="../assets/')


def check(meta, body):
    missing = [k for k in REQUIRED if not meta.get(k)]
    if missing:
        sys.exit(f"{meta.get('slug')}: missing metadata {missing}")
    if len(meta['title']) > 60:
        sys.exit(f"{meta['slug']}: title is {len(meta['title'])} chars (max 60)")
    if not 110 <= len(meta['description']) <= 165:
        sys.exit(f"{meta['slug']}: description is {len(meta['description'])} chars (want 110-165)")
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', meta['slug']):
        sys.exit(f"{meta['slug']}: slug must be lowercase-hyphenated")
    for need in ('class="key-takeaways"', '<h2 id="sources">', 'class="disclaimer"'):
        if need not in body:
            sys.exit(f"{meta['slug']}: body is missing {need}")
    cited = set(re.findall(r'href="#(ref-\d+)"', body))
    defined = set(re.findall(r'<li id="(ref-\d+)"', body))
    if cited - defined:
        sys.exit(f"{meta['slug']}: citations without a source entry: {sorted(cited - defined)}")


def build_page(meta, body):
    slug = meta['slug']
    url = f'{SITE}/blog/{slug}.html'
    pub = meta['published']
    mod = meta.get('modified', pub)
    img = meta.get('image', DEFAULT_IMG)
    img_alt = meta.get('image_alt', DEFAULT_IMG_ALT)
    h1, h1_em = meta['h1'], meta.get('h1_em', '')
    full_h1 = f'{h1} {h1_em}'.strip()

    faq = []
    if '<h2 id="faq">' in body:
        part = body.split('<h2 id="faq">', 1)[1].split('<h2 id="sources">', 1)[0]
        faq = re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>', part, re.S)
    refs = re.findall(r'<li id="ref-\d+">.*?<a href="([^"]+)"[^>]*>(.*?)</a>', body, re.S)
    sections = [(i, plain(t)) for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body, re.S)
                if i not in ('faq', 'sources')]
    toc_short = meta.get('toc', {})
    words = len(plain(body).split())
    mins = max(1, round(words / WORDS_PER_MIN))

    graph = [
        {
            '@type': 'BlogPosting', '@id': url + '#article',
            'headline': full_h1[:110], 'description': meta['description'], 'image': img,
            'datePublished': pub, 'dateModified': mod,
            'author': meta.get('author_schema', {'@type': 'Organization', 'name': 'Dreamz', 'url': f'{SITE}/about.html'}),
            'publisher': {'@type': 'Organization', '@id': f'{SITE}/#organization', 'name': 'Dreamz', 'url': f'{SITE}/'},
            'mainEntityOfPage': {'@type': 'WebPage', '@id': url},
            'isPartOf': {'@id': f'{SITE}/dreamz-blog.html#blog'},
            'articleSection': meta['category'],
            'keywords': meta['keywords'],
            'wordCount': words,
            'inLanguage': 'en',
        },
    ]
    if meta.get('about'):
        graph[0]['about'] = [{'@type': a.get('type', 'Thing'), 'name': a['name']} for a in meta['about']]
    if refs:
        graph[0]['citation'] = [{'@type': 'CreativeWork', 'name': plain(t), 'url': u} for u, t in refs]
    if faq:
        graph.append({'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': plain(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}}
            for q, a in faq]})
    graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': f'{SITE}/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': f'{SITE}/dreamz-blog.html'},
        {'@type': 'ListItem', 'position': 3, 'name': meta['breadcrumb_name'], 'item': url}]})
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, indent=2, ensure_ascii=False)
    ld = ld.replace('</', '<\\/')

    toc_html = '\n'.join(
        f'          <a href="#{i}"{" class=\"active\"" if n == 0 else ""}>{esc(toc_short.get(i, t))}</a>'
        for n, (i, t) in enumerate(sections))
    tags = '\n'.join(f'      <span class="tag">{esc(t)}</span>' for t in meta['tags'])
    related = '\n'.join(f'      <a href="{esc(r["href"])}" class="tag">{esc(r["label"])}</a>'
                        for r in meta.get('related', []))
    cta = meta.get('sidebar_cta', {
        'text': 'Dreamz is a smart sleep mask that senses your body through the night and responds with gentle stimulation, to help you fall asleep and fall back asleep.',
        'href': '../what-is-dreamz.html', 'label': 'What is Dreamz? →'})
    h1_html = esc(h1) + (f'\n        <em>{esc(h1_em)}</em>' if h1_em else '')

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(meta['title'])}</title>
<meta name="description" content="{esc(meta['description'])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(full_h1)}">
<meta property="og:description" content="{esc(meta['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Dreamz">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(img_alt)}">
<meta property="article:published_time" content="{pub}">
<meta property="article:modified_time" content="{mod}">
<meta property="article:section" content="{esc(meta['category'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(full_h1)}">
<meta name="twitter:description" content="{esc(meta['description'])}">
<meta name="twitter:image" content="{img}">
<meta name="twitter:image:alt" content="{esc(img_alt)}">

<script type="application/ld+json">
{ld}
</script>

{head_assets()}
{EXTRA_CSS}
</head>
<body data-footer-type="editorial" data-active-page="blog">

<canvas id="bg-canvas"></canvas>

<div data-dreamz-nav><nav hidden aria-label="Site">{SITE_NAV}</nav></div>

<main role="main">

  <nav class="breadcrumb" aria-label="Breadcrumb">
    <a href="../index.html">Home</a>
    <span>›</span>
    <a href="../dreamz-blog.html">Blog</a>
    <span>›</span>
    <span class="current" aria-current="page">{esc(meta['breadcrumb_name'])}</span>
  </nav>

  <header class="article-hero">
    <div class="article-hero-left">
      <span class="article-category">{esc(meta['category'])}</span>
      <h1 class="article-title">
        {h1_html}
      </h1>
      <div class="article-meta">
        <div class="article-meta-item"><span>{esc(meta.get('byline', 'Dreamz'))}</span></div>
        <div class="article-meta-item"><time datetime="{pub}">{human_date(pub)}</time></div>
        <div class="article-meta-item">{mins} min read</div>
        <div class="article-meta-item">{esc(meta.get('meta_topics', meta['category']))}</div>
      </div>
    </div>
    <div class="article-hero-visual" aria-hidden="true">
      {HERO_SVG}
    </div>
  </header>

  <div class="article-layout">

    <article class="article-body">

{body.rstrip()}

    </article>

    <aside class="article-sidebar" aria-label="Article sidebar">
      <div class="sidebar-block">
        <span class="sidebar-label">In This Article</span>
        <nav class="toc" aria-label="Table of contents">
{toc_html}
        </nav>
      </div>
      <div class="sidebar-block">
        <div class="sidebar-cta">
          <p>{esc(cta['text'])}</p>
          <a href="{esc(cta['href'])}">{esc(cta['label'])}</a>
        </div>
      </div>
    </aside>
  </div>

  <div class="article-footer">
    <div class="article-tags" aria-label="Article tags">
{tags}
{related}
    </div>
  </div>

</main>

<div data-dreamz-footer></div>
<script src="../assets/site-chrome.js"></script>

<script>
const sections = {json.dumps([i for i, _ in sections])};
const tocLinks = document.querySelectorAll('.toc a');
window.addEventListener('scroll', () => {{
  let current = sections[0];
  sections.forEach(id => {{
    const el = document.getElementById(id);
    if (el && window.scrollY >= el.offsetTop - 160) current = id;
  }});
  tocLinks.forEach(a => a.classList.toggle('active', a.getAttribute('href') === '#' + current));
}});
const obs = new IntersectionObserver(es => es.forEach(e => {{ if (e.isIntersecting) e.target.classList.add('visible'); }}), {{ threshold: 0.1 }});
document.querySelectorAll('.reveal').forEach(r => obs.observe(r));
</script>
</body>
</html>
''', mins


def update_index(meta, mins):
    p = ROOT / 'dreamz-blog.html'
    s = p.read_text()
    slug = meta['slug']
    href = f'blog/{slug}.html'
    url = f'{SITE}/{href}'
    card = f'''    <a href="{href}" class="post-card reveal">
      <div class="post-card-image">
        <div class="post-card-image-inner">
          {CARD_SVG}
        </div>
      </div>
      <div class="post-card-body">
        <span class="post-card-category">{esc(meta['category'])}</span>
        <h3 class="post-card-title">{esc(meta.get('card_title', (meta['h1'] + ' ' + meta.get('h1_em', '')).strip()))}</h3>
        <p class="post-card-excerpt">{esc(meta['card_excerpt'])}</p>
      </div>
      <div class="post-card-footer">
        <span class="post-card-date">{human_date(meta['published'])}</span>
        <span class="post-card-read">{mins} min</span>
      </div>
    </a>
'''
    existing = re.search(r'(    <!-- [^\n]*-->\n)?    <a href="' + re.escape(href) + r'" class="post-card[^"]*">.*?\n    </a>\n', s, re.S)
    if existing:
        s = s[:existing.start()] + card + s[existing.end():]
    else:
        # drop one placeholder card (href="#post-N"; meta replaces_placeholder picks which),
        # then add the new card first in the grid
        target = re.escape(meta['replaces_placeholder']) if meta.get('replaces_placeholder') else r'#post-\d+'
        ph = re.search(r'\n?    <!-- POST \d+ -->\n    <a href="' + target + r'"[^>]*class="post-card[^"]*">.*?\n    </a>\n', s, re.S)
        if ph:
            anchor = re.search(r'href="(#post-\d+)"', ph.group(0)).group(1)
            s = s[:ph.start()] + '\n' + s[ph.end():]
            # drop footer links that pointed at the removed placeholder
            s = re.sub(r'^[ \t]*<a href="' + re.escape(anchor) + r'"[^\n]*</a>\n', '', s, flags=re.M)
        marker = '<div class="posts-grid">\n'
        if marker not in s:
            sys.exit('dreamz-blog.html: posts-grid not found')
        s = s.replace(marker, marker + '\n' + card, 1)

    entry = {
        '@type': 'BlogPosting', '@id': url + '#article',
        'headline': (meta['h1'] + ' ' + meta.get('h1_em', '')).strip()[:110], 'url': url,
        'image': meta.get('image', DEFAULT_IMG),
        'datePublished': meta['published'], 'dateModified': meta.get('modified', meta['published']),
        'articleSection': meta['category'],
        'author': meta.get('author_schema', {'@type': 'Organization', 'name': 'Dreamz', 'url': f'{SITE}/about.html'}),
        'publisher': {'@id': f'{SITE}/#organization'},
    }
    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S)
    data = json.loads(m.group(2))
    blog = next(n for n in data['@graph'] if n.get('@type') == 'Blog')
    posts = [x for x in blog.get('blogPost', []) if x.get('@id') != entry['@id']]
    blog['blogPost'] = [entry] + posts
    s = s[:m.start(2)] + '\n' + json.dumps(data, indent=2, ensure_ascii=False) + '\n' + s[m.end(2):]
    p.write_text(s)


def update_sitemap(meta):
    p = ROOT / 'sitemap.xml'
    s = p.read_text()
    loc = f'{SITE}/blog/{meta["slug"]}.html'
    line = f'  <url><loc>{loc}</loc><lastmod>{meta.get("modified", meta["published"])}</lastmod></url>\n'
    s = re.sub(r'  <url><loc>' + re.escape(loc) + r'</loc>.*?</url>\n', '', s)
    s = s.replace('</urlset>', line + '</urlset>')
    s = re.sub(r'(<loc>https://dreamz.rest/dreamz-blog.html</loc><lastmod>)[^<]*', r'\g<1>' + meta['published'], s)
    p.write_text(s)


def update_llms(meta):
    p = ROOT / 'llms.txt'
    s = p.read_text()
    url = f'{SITE}/blog/{meta["slug"]}.html'
    line = f'- [{meta.get("llms_title", meta["breadcrumb_name"])}]({url}): {meta["llms_summary"]}'
    s = re.sub(r'^- \[[^\]]*\]\(' + re.escape(url) + r'\).*\n', '', s, flags=re.M)
    head = '## Articles\n\n'
    i = s.index(head) + len(head)
    j = s.find('\n\n', i)
    j = len(s) if j == -1 else j
    s = s[:j] + '\n' + line + s[j:]
    p.write_text(s)


def main(slugs):
    if not slugs:
        sys.exit(__doc__)
    for slug in slugs:
        meta = json.loads((ROOT / 'blog/src' / f'{slug}.json').read_text())
        body = (ROOT / 'blog/src' / f'{slug}.html').read_text()
        if meta.get('slug') != slug:
            sys.exit(f'{slug}: slug in JSON does not match file name')
        check(meta, body)
        page, mins = build_page(meta, body)
        (ROOT / 'blog' / f'{slug}.html').write_text(page)
        update_index(meta, mins)
        update_sitemap(meta)
        update_llms(meta)
        print(f'built blog/{slug}.html ({mins} min read)')


if __name__ == '__main__':
    main(sys.argv[1:])
