#!/usr/bin/env python3
"""On-page SEO score (0-100), Yoast / Rank Math style.
Usage: python3 tools/seo_score.py blog/<slug>.html "<focus keyword>"
Prints each check and the final score. Aim for 95-100."""
import html as H, re, sys

path, KW = sys.argv[1], sys.argv[2].lower()
s = open(path).read()
title = re.search(r'<title>(.*?)</title>', s).group(1)
meta = re.search(r'name="description" content="(.*?)"', s).group(1)
h1 = re.findall(r'<h1[^>]*>(.*?)</h1>', s)
h2 = [re.sub('<.*?>', '', x) for x in re.findall(r'<h2[^>]*>(.*?)</h2>', s)]
body = re.search(r'<article>(.*?)</article>', s, re.S).group(1)
text = H.unescape(re.sub(r'<[^>]+>', ' ', body))
W = len(re.findall(r"[A-Za-z0-9][\w'’-]*", text))
first = H.unescape(re.sub('<.*?>', '', re.search(r'<p>(.*?)</p>', body).group(1))).lower()
occ = len(re.findall(re.escape(KW), text, re.I)); dens = occ / W * 100
links = re.findall(r'<a href="([^"]+)"', body)
internal = [l for l in links if l.startswith('/')]; ext = set(l for l in links if l.startswith('http'))
alts = re.findall(r'alt="([^"]*)"', body)
blocks = [H.unescape(re.sub('<.*?>', '', x)) for x in re.findall(r'<(?:p|li|summary|figcaption)[^>]*>(.*?)</(?:p|li|summary|figcaption)>', body, re.S)]
sents = [x for b in blocks for x in re.split(r'(?<=[.!?])\s+', b.strip()) if len(x.split()) > 2]


def syl(w):
    w = w.lower(); w = re.sub(r'e$', '', w) if len(w) > 3 else w
    return max(1, len(re.findall(r'[aeiouy]+', w)))


sw = [w for x in sents for w in re.findall(r"[A-Za-z][\w'’-]*", x)]
fl = 206.835 - 1.015 * len(sw) / len(sents) - 84.6 * sum(map(syl, sw)) / len(sw)
long = sum(len(x.split()) > 20 for x in sents) / len(sents) * 100
paras = [re.sub('<.*?>', '', p) for p in re.findall(r'<p>(.*?)</p>', body)]
slugkw = KW.replace(' ', '-')
C = [
    ('Focus keyword in SEO title', KW in title.lower(), 8),
    ('Keyword near start of SEO title', title.lower().find(KW) in range(0, 15), 4),
    ('SEO title 50-60 chars (%d)' % len(title), 50 <= len(title) <= 60, 6),
    ('Keyword in meta description', KW in meta.lower(), 6),
    ('Meta description 120-160 chars (%d)' % len(meta), 120 <= len(meta) <= 160, 5),
    ('Keyword in URL slug', slugkw in path, 6),
    ('Single H1 containing keyword', len(h1) == 1 and KW in h1[0].lower(), 6),
    ('Keyword in 2+ subheadings (%d)' % sum(KW in x.lower() for x in h2), sum(KW in x.lower() for x in h2) >= 2, 5),
    ('Keyword in first paragraph', KW in first, 6),
    ('Keyword density 0.5-2.5%% (%.2f%%, %d uses)' % (dens, occ), 0.5 <= dens <= 2.5, 6),
    ('Length >= 800 words on page (%d)' % W, W >= 800, 8),
    ('Internal links >= 2 (%d)' % len(internal), len(internal) >= 2, 5),
    ('External authoritative link (%d)' % len(ext), len(ext) >= 1, 4),
    ('Image alt contains keyword', any(KW in a.lower() for a in alts), 4),
    ('Canonical set', 'rel="canonical"' in s, 3),
    ('Indexable (index, follow)', 'content="index, follow' in s, 3),
    ('Article + FAQ + Breadcrumb schema', all(t in s for t in ['"BlogPosting"', '"FAQPage"', '"BreadcrumbList"']), 5),
    ('Open Graph tags', 'og:image' in s and 'og:title' in s, 2),
    ('Flesch reading ease >= 50 (%.0f)' % fl, fl >= 50, 4),
    ('Long sentences (>20 words) < 25%% (%.0f%%)' % long, long < 25, 2),
    ('Paragraphs <= 120 words (max %d)' % max(len(p.split()) for p in paras), max(len(p.split()) for p in paras) <= 120, 2),
]
score = sum(w for _, ok, w in C if ok)
for n, ok, w in C:
    print(('PASS' if ok else 'FAIL') + f' [{w}] {n}')
print('SCORE', score)
