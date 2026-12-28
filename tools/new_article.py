#!/usr/bin/env python3
"""Build one blog article page and register it on the site.

Usage (from the repo root):
    python3 tools/new_article.py content/<slug>

content/<slug>/ must contain:
  body.md       Markdown body: paragraphs, "## " headings, "- " lists, "1. " lists, **bold**, *italic*.
                Do NOT include the H1 or the FAQ; they come from article.json.
  article.json  slug, date (YYYY-MM-DD), date_label ("23 Dec 2026"), keyword, competition_day,
                title_tag (50-60 chars), h1, meta (120-160 chars), court, topic, glyph, excerpt,
                image_alt, keywords_meta, links [[phrase, url], ...] (phrase must occur in body.md),
                sources (HTML string), faq [[q, a], ...]

It writes blog/<slug>.html, adds the post to assets/insights-data.js (as the featured post),
adds the URL to sitemap.xml, refreshes the static article list in blog.html
(tools/blog_static.py) and does NOT touch any other page. Only CSS classes that already
exist in assets/tailwind.css are used, so no stylesheet rebuild is needed.
"""
import html, json, re, sys, os

SITE = 'https://advocateprateekgupta.com'
H2 = 'font-serif text-[28px] sm:text-[34px] font-semibold text-navy leading-tight'
A_CLS = 'text-teal underline underline-offset-2 hover:text-navy'


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\*(.+?)\*', r'<em>\1</em>', t)
    return t


def ul(lines):
    return '<ul class="space-y-2 list-disc ps-6 marker:text-brass">' + ''.join(f'<li>{inline(l[2:])}</li>' for l in lines) + '</ul>'


def md_to_html(md):
    out = []
    for b in [b.strip() for b in md.strip().split('\n\n') if b.strip()]:
        lines = b.split('\n')
        if b.startswith('## '):
            out.append(f'<h2 class="{H2} pt-4">{inline(b[3:])}</h2>')
        elif b.startswith('- '):
            out.append(ul(lines))
        elif re.match(r'\d+\. ', b):
            items = [inline(re.sub(r'^\d+\. ', '', l)) for l in lines]
            out.append('<ol class="space-y-2 list-decimal ps-6 marker:text-brassdk marker:font-semibold">' + ''.join(f'<li>{x}</li>' for x in items) + '</ol>')
        elif len(lines) > 1 and lines[1].startswith('- '):
            out.append(f'<p>{inline(lines[0])}</p>')
            out.append(ul(lines[1:]))
        else:
            out.append(f'<p>{inline(b)}</p>')
    return out


def main(folder):
    a = json.load(open(os.path.join(folder, 'article.json')))
    md = open(os.path.join(folder, 'body.md')).read()
    slug = a['slug']; url = f'{SITE}/blog/{slug}'; date = a['date']
    parts = md_to_html(md)
    for phrase, href in a.get('links', []):
        ext = href.startswith('http')
        attrs = ' target="_blank" rel="noopener"' if ext else ''
        for i, p in enumerate(parts):
            if phrase in p and not p.startswith('<h2'):
                parts[i] = p.replace(phrase, f'<a href="{href}" class="{A_CLS}"{attrs}>{phrase}</a>', 1)
                break
        else:
            sys.exit(f'link phrase not found in body: {phrase}')
    fig = (f'<figure class="my-2"><img src="/assets/supreme-court.jpg?v=3" alt="{html.escape(a["image_alt"])}" '
           'width="1600" height="839" loading="lazy" class="w-full rounded-2xl object-cover aspect-[16/8]">'
           '<figcaption class="mt-2 text-[13.5px] text-slate2">The Supreme Court of India, New Delhi.</figcaption></figure>')
    parts.insert(1, fig)
    words = len(re.findall(r"\b[\w'’-]+\b", re.sub(r'[#*_]', '', md)))
    read = max(1, round(words / 200))
    faq_html = ''.join(
        f'<details class="group py-4"><summary class="flex cursor-pointer list-none items-center justify-between gap-4 min-h-[44px] font-semibold text-navy text-[17px]">{html.escape(q)}'
        '<svg class="shrink-0 transition-transform group-open:rotate-180" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></summary>'
        f'<p class="mt-2 text-slate2 text-[16px]">{html.escape(ans)}</p></details>' for q, ans in a['faq'])
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "@id": url + "#article", "headline": a['h1'], "name": a['title_tag'], "description": a['meta'],
         "url": url, "mainEntityOfPage": url, "image": f"{SITE}/assets/supreme-court.jpg",
         "datePublished": date + "T11:00:00+05:30", "dateModified": date + "T11:00:00+05:30",
         "author": {"@type": "Person", "@id": f"{SITE}/#person", "name": "Prateek Gupta", "url": f"{SITE}/about"},
         "publisher": {"@type": "Organization", "name": "Prateek Gupta, Advocate", "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/logo-mark.png"}},
         "articleSection": a['court'], "keywords": a['keywords_meta'], "wordCount": words, "inLanguage": "en-IN"},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a['faq']]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog"},
            {"@type": "ListItem", "position": 3, "name": a['keyword'].title(), "item": url}]}]}
    e = lambda s: html.escape(s, quote=True)
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="/">
<title>{e(a['title_tag'])}</title>
<meta name="description" content="{e(a['meta'])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{e(a['title_tag'])}">
<meta property="og:description" content="{e(a['meta'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/supreme-court.jpg">
<meta property="article:published_time" content="{date}T11:00:00+05:30">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Source+Sans+3:wght@400;600;700&family=Source+Serif+4:opsz,wght@8..60,300;8..60,400;8..60,600&display=swap" rel="stylesheet">
<link rel="icon" href="/assets/logo-mark.png" type="image/png">
<link rel="stylesheet" href="/assets/tailwind.css?v=4">
<link rel="stylesheet" href="/assets/site.css?v=4">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body data-page="blog" class="bg-parch text-ink font-sans">
<div id="site-header"></div>
<main id="main">
<article>
<header class="bg-navy text-ivory px-4 sm:px-6 pt-12 pb-14 md:pt-16">
<div class="max-w-[820px] mx-auto">
<nav aria-label="Breadcrumb" class="text-[14.5px] text-dawn"><a href="/" class="hover:underline">Home</a> <span aria-hidden="true">/</span> <a href="/blog" class="hover:underline">Blog</a></nav>
<div class="mt-5 flex flex-wrap gap-2 text-[12.5px] font-semibold"><span class="rounded-full px-2.5 py-0.5 bg-ivory text-navy">{e(a['court'])}</span><span class="rounded-full px-2.5 py-0.5 bg-dawn text-navy">{e(a['topic'])}</span></div>
<h1 class="mt-4 font-serif font-light text-[34px] sm:text-[46px] leading-[1.1]">{e(a['h1'])}</h1>
<p class="mt-5 text-[15px] text-ivory/75"><span class="notranslate">Prateek Gupta, Advocate</span> · <time datetime="{date}">{a['date_label']}</time> · {read} min read</p>
</div>
</header>
<div class="px-4 sm:px-6 py-12 sm:py-16">
<div class="max-w-[760px] mx-auto space-y-6 text-[17.5px] leading-[1.8]">
{chr(10).join(parts)}
<section class="pt-6"><h2 class="{H2}">Frequently asked questions</h2>
<div class="mt-5 divide-y divide-sand border-y border-sand">{faq_html}</div></section>
<aside class="rounded-2xl bg-navy text-ivory p-7 sm:p-9 !mt-12">
<p class="text-[16.5px] text-ivory/85 leading-relaxed">This article is for general information only and is not legal advice. Every case turns on its own facts and the applicable law. Have a question about a High Court order in your own matter? You may share the details in any Indian language or call <span class="notranslate">+91 85953 33579</span>.</p>
<a href="/contact" class="mt-6 min-h-[48px] inline-flex items-center rounded-full bg-brass px-6 font-semibold text-navy hover:bg-dawn" data-i18n="hero_cta1"></a>
</aside>
<p class="text-[14px] text-slate2">Last reviewed {a['date_label']}. Sources: {a['sources']}</p>
</div>
</div>
</article>
</main>
<div id="site-footer"></div>
<script src="/assets/i18n.js?v=4"></script>
<script src="/assets/site.js?v=4"></script>
</body>
</html>
'''
    os.makedirs('blog', exist_ok=True)
    open(f'blog/{slug}.html', 'w').write(page)

    # register on the blog list (insights-data.js is minified: insert after "window.POSTS=[")
    js = open('assets/insights-data.js').read()
    if f'/blog/{slug}"' not in js:
        js = js.replace('featured:!0,', '')  # only the newest post is featured
        vals = tuple(json.dumps(x, ensure_ascii=False) for x in [f'/blog/{slug}', a['court'], a['topic'], a['glyph'], a['h1'], a['excerpt'], date])
        entry = '{slug:%s,court:%s,topic:%s,glyph:%s,featured:!0,title:%s,excerpt:%s,date:%s,read:%d},' % (vals + (read,))
        assert 'window.POSTS=[' in js
        js = js.replace('window.POSTS=[', 'window.POSTS=[' + entry, 1)
        open('assets/insights-data.js', 'w').write(js)

    sm = open('sitemap.xml').read()
    loc = f'<url><loc>{url}</loc><lastmod>{date}</lastmod><priority>0.9</priority></url>\n'
    if url + '<' not in sm:
        sm = sm.replace('</urlset>', loc + '</urlset>')
    sm = re.sub(r'(<loc>https://advocateprateekgupta.com/blog</loc><lastmod>)[^<]+', r'\g<1>' + date, sm)
    open('sitemap.xml', 'w').write(sm)

    # keep blog.html crawlable: plain links to every article (see tools/blog_static.py)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blog_static
    blog_static.main()

    # featured image for the Google Business Profile post (see tools/gbp_image.py)
    import gbp_image
    gbp_image.main(folder)

    # RSS feed with the post text and image; Make.com posts new items to the Business Profile
    import feed
    feed.main()
    print(json.dumps({'page': f'blog/{slug}.html', 'words': words, 'read_min': read,
                      'title_len': len(a['title_tag']), 'meta_len': len(a['meta'])}))


if __name__ == '__main__':
    main(sys.argv[1].rstrip('/'))
