#!/usr/bin/env python3
"""Write the RSS feed of all articles to assets/feed.xml.

Run from the repo root (new_article.py calls it automatically):
    python3 tools/feed.py

The live site serves it at https://advocateprateekgupta.com/feed.xml (a rewrite in
vercel.json to the pushed commit, like /assets/). A free Make.com scenario watches the
feed and posts each new item to the Google Business Profile "Advocate Prateek Gupta":
  - <title>        the article heading
  - <link>         the article URL (for the "Learn more" button)
  - <description>  the ready-made post text from tools/gbp_post.py (max 1500 chars,
                   BCI Rule 36: information only, no phone number)
  - <enclosure> / <media:content>  the featured image assets/gbp/<slug>.jpg (1200x900)
Items are newest first; <guid> is the article URL, so each article is posted once.
"""
import glob, json, os, sys
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gbp_post import summary_for

SITE = 'https://advocateprateekgupta.com'
IST = timezone(timedelta(hours=5, minutes=30))


def main():
    items, newest = [], None
    folders = [os.path.dirname(f) for f in glob.glob('content/*/article.json')]
    arts = sorted(((json.load(open(os.path.join(d, 'article.json'))), d) for d in folders),
                  key=lambda x: x[0]['date'], reverse=True)
    for a, d in arts:
        img = f'assets/gbp/{a["slug"]}.jpg'
        if not os.path.exists(img):
            raise SystemExit(f'missing featured image {img}: run tools/gbp_image.py {d}')
        url = f'{SITE}/blog/{a["slug"]}'
        when = datetime.strptime(a['date'], '%Y-%m-%d').replace(hour=11, tzinfo=IST)
        newest = newest or when
        items.append(
            '<item>'
            f'<title>{escape(a["h1"])}</title>'
            f'<link>{url}</link>'
            f'<guid isPermaLink="true">{url}</guid>'
            f'<pubDate>{format_datetime(when)}</pubDate>'
            f'<category>{escape(a["court"])}</category>'
            f'<description>{escape(summary_for(d))}</description>'
            f'<enclosure url="{SITE}/{img}" length="{os.path.getsize(img)}" type="image/jpeg"/>'
            f'<media:content url="{SITE}/{img}" medium="image" type="image/jpeg" width="1200" height="900"/>'
            '</item>')
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom">\n'
           '<channel>'
           '<title>Prateek Gupta, Advocate: Case insights</title>'
           f'<link>{SITE}/blog</link>'
           f'<atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>'
           '<description>Plain-language articles on Supreme Court of India and Delhi High Court law and procedure. For general information only; not legal advice.</description>'
           '<language>en-IN</language>'
           f'<lastBuildDate>{format_datetime(newest)}</lastBuildDate>\n'
           + '\n'.join(items) + '\n</channel>\n</rss>\n')
    open('assets/feed.xml', 'w').write(xml)
    print(json.dumps({'feed': 'assets/feed.xml', 'items': len(items), 'bytes': len(xml.encode())}))


if __name__ == '__main__':
    main()
