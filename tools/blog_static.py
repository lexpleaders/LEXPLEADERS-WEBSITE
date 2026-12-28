#!/usr/bin/env python3
"""Write crawlable, script-free content into blog.html.

blog.html is filled in by JavaScript (headings via data-i18n, the post grid from
assets/insights-data.js). Search engines then see an almost empty page. This script
puts the English heading text into those elements and a plain list of links to every
article inside #grid (between <!--static-posts--> markers), plus CollectionPage /
ItemList structured data. The page script overwrites all of it for visitors, so
nothing changes on screen.

Run from the repo root (new_article.py calls it automatically):
    python3 tools/blog_static.py
"""
import glob, html, json, re

SITE = 'https://advocateprateekgupta.com'
TEXT = {  # English strings from assets/i18n.js
    'nav_insights': 'Case insights',
    'blog_title': 'Supreme Court & Delhi High Court judgments, explained',
    'blog_sub': 'Plain-language articles on recent judgments: what the court decided, why it matters, and what it may mean for people in similar situations.',
    'blog_lang': 'Read every article in your language',
    'blog_lang_sub': 'Choose a language below. The whole page, including each article, changes to it.',
    'blog_cta': 'Facing a similar High Court order? You may share the details in any language.',
    'share': 'Share your matter',
}


def posts():
    out = []
    for f in glob.glob('content/*/article.json'):
        a = json.load(open(f))
        out.append(a)
    return sorted(out, key=lambda a: a['date'], reverse=True)


def card(a):
    e = html.escape
    return (f'<article class="rounded-2xl border border-sand bg-white p-6">'
            f'<h2 class="font-serif text-[24px] leading-snug font-semibold text-navy">'
            f'<a href="/blog/{a["slug"]}" class="hover:text-teal">{e(a["h1"])}</a></h2>'
            f'<p class="mt-2 text-[15px] text-slate2">{e(a["excerpt"])}</p>'
            f'<p class="mt-3 text-[14px] text-slate2"><time datetime="{a["date"]}">{e(a["date_label"])}</time> · {e(a["court"])}</p>'
            f'</article>')


def main():
    p = 'blog.html'
    s = open(p).read()
    # 1. fill empty data-i18n elements with their English text
    for k, v in TEXT.items():
        s = re.sub(r'(<(\w+)[^>]*\sdata-i18n="%s"[^>]*>)(</\2>)' % k,
                   lambda m: m.group(1) + html.escape(v, quote=False) + m.group(3), s)
    # 2. static post list inside #grid
    ps = posts()
    block = '<!--static-posts-->' + ''.join(card(a) for a in ps) + '<!--/static-posts-->'
    if '<!--static-posts-->' in s:
        s = re.sub(r'<!--static-posts-->.*?<!--/static-posts-->', lambda m: block, s, flags=re.S)
    else:
        s = s.replace('id="grid"></div>', 'id="grid">' + block + '</div>', 1)
    # 3. CollectionPage + ItemList structured data
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': TEXT['blog_title'],
          'url': f'{SITE}/blog', 'inLanguage': 'en-IN',
          'mainEntity': {'@type': 'ItemList', 'itemListElement': [
              {'@type': 'ListItem', 'position': i + 1, 'url': f'{SITE}/blog/{a["slug"]}', 'name': a['h1']}
              for i, a in enumerate(ps)]}}
    tag = '<script type="application/ld+json" id="blog-list-ld">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    if 'id="blog-list-ld"' in s:
        s = re.sub(r'<script type="application/ld\+json" id="blog-list-ld">.*?</script>', lambda m: tag, s, flags=re.S)
    else:
        s = s.replace('</head>', tag + '\n</head>', 1)
    open(p, 'w').write(s)
    print(json.dumps({'blog.html': 'updated', 'posts': len(ps)}))


if __name__ == '__main__':
    main()
