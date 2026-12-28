#!/usr/bin/env python3
"""Make the featured image for an article's Google Business Profile post.

Usage (from the repo root):
    python3 tools/gbp_image.py content/<slug>

Writes assets/gbp/<slug>.jpg (1200x900, the 4:3 size Google recommends for post
photos) in the site's colours and fonts: the Supreme Court photograph, the court and
topic, the article heading and the name. After the commit is pushed and deployed it is
public at https://advocateprateekgupta.com/assets/gbp/<slug>.jpg (assets are served
from the pushed commit, see vercel.json).
Needs Python Playwright (preinstalled) and the fonts in tools/fonts/ (SIL OFL).
"""
import base64, html, json, os, re, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def b64(path):
    return base64.b64encode(open(os.path.join(ROOT, path), 'rb').read()).decode()


def font(name, family, weight):
    return (f"@font-face{{font-family:'{family}';font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{b64('tools/fonts/' + name)}) format('woff2')}}")


def page(a):
    e = html.escape
    fonts = ''.join([font('source-serif-4-latin-300-normal.woff2', 'Serif', 300),
                     font('source-serif-4-latin-600-normal.woff2', 'Serif', 600),
                     font('source-sans-3-latin-400-normal.woff2', 'Sans', 400),
                     font('source-sans-3-latin-600-normal.woff2', 'Sans', 600),
                     font('cinzel-latin-700-normal.woff2', 'Brand', 700)])
    title = a.get('gbp_title') or a['h1']
    size = 64 if len(title) <= 60 else 56 if len(title) <= 80 else 50
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1200px;height:900px;background:rgb(11 29 82);color:#fff;font-family:'Sans';overflow:hidden;position:relative}}
.photo{{position:absolute;inset:0 0 auto 0;height:500px;background:url(data:image/jpeg;base64,{b64('assets/supreme-court.jpg')}) center 42%/cover}}
.photo:after{{content:'';position:absolute;inset:0;background:linear-gradient(to bottom,rgba(16,42,112,.15) 0%,rgba(16,42,112,.55) 55%,rgb(11 29 82) 100%)}}
.body{{position:absolute;left:72px;right:72px;top:430px;bottom:64px;display:flex;flex-direction:column}}
.tags{{display:flex;gap:12px}}
.tag{{font-weight:600;font-size:22px;padding:6px 18px;border-radius:999px;background:#fff;color:rgb(16 42 112)}}
.tag.t2{{background:rgb(243 217 138)}}
h1{{margin-top:28px;font-family:'Serif';font-weight:300;font-size:{size}px;line-height:1.1;letter-spacing:-.01em}}
.foot{{margin-top:auto;display:flex;align-items:center;justify-content:space-between;border-top:1px solid rgba(255,255,255,.18);padding-top:26px}}
.who{{display:flex;align-items:center;gap:18px}}
.who img{{width:64px;height:64px;background:#fff;border-radius:12px;padding:6px}}
.name{{font-family:'Brand';font-size:30px;letter-spacing:.04em}}
.name span{{color:rgb(213 155 19)}}
.role{{font-size:20px;color:rgba(255,255,255,.75);margin-top:2px}}
.url{{font-size:22px;color:rgb(243 217 138);font-weight:600}}
</style></head><body>
<div class="photo"></div>
<div class="body">
<div class="tags"><span class="tag">{e(a['court'])}</span><span class="tag t2">{e(a['topic'])}</span></div>
<h1>{re.sub(r'(\S+-\S+)', r'<span style="white-space:nowrap">\1</span>', e(title))}</h1>
<div class="foot">
<div class="who"><img src="data:image/png;base64,{b64('assets/logo-mark.png')}" alt="">
<div><div class="name">Prateek <span>Gupta</span></div><div class="role">Advocate, Supreme Court of India</div></div></div>
<div class="url">advocateprateekgupta.com</div>
</div></div></body></html>'''


def main(folder):
    a = json.load(open(os.path.join(folder, 'article.json')))
    out = os.path.join(ROOT, 'assets', 'gbp', a['slug'] + '.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1200, 'height': 900}, device_scale_factor=1)
        pg.set_content(page(a), wait_until='load')
        pg.evaluate('document.fonts.ready')
        pg.screenshot(path=out, type='jpeg', quality=88)
        b.close()
    print(json.dumps({'image': os.path.relpath(out, ROOT), 'bytes': os.path.getsize(out),
                      'url': f'https://advocateprateekgupta.com/assets/gbp/{a["slug"]}.jpg'}))


if __name__ == '__main__':
    main(sys.argv[1].rstrip('/'))
