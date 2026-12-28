#!/usr/bin/env python3
"""Build the Google Business Profile post for an article.

Usage (from the repo root):
    python3 tools/gbp_post.py content/<slug>

Prints the exact arguments for Composio GOOGLE_BUSINESS_PROFILE_CREATE_LOCAL_POST:
a STANDARD post with the article heading, excerpt and key points, a LEARN_MORE button
to the article and the featured image from tools/gbp_image.py. The location comes from
content/gbp.json ({"location_name": "accounts/<id>/locations/<id>"}).

The text follows BCI Rule 36 like the article itself: information only, no
solicitation, no claims. Google rejects phone numbers in post text, so none is added.
"""
import json, os, re, sys

SITE = 'https://advocateprateekgupta.com'
LIMIT = 1500  # Google's limit for the post text


def key_points(md):
    m = re.search(r'## Key points to remember\n\n((?:- .*\n?)+)', md)
    return [l[2:].strip() for l in m.group(1).strip().split('\n')] if m else []


def summary_for(folder):
    """The post text: heading, excerpt, key points, link line and disclaimer (max 1500 chars)."""
    a = json.load(open(os.path.join(folder, 'article.json')))
    md = open(os.path.join(folder, 'body.md')).read()
    head = f'{a["h1"]}\n\n{a["excerpt"]}\n\nKey points:\n'
    tail = '\n\nRead the full article on the website. For general information only; not legal advice.'
    pts = ''
    for p in key_points(md):
        line = f'• {p}\n'
        if len(head) + len(pts) + len(line) + len(tail) > LIMIT:
            break
        pts += line
    summary = head + pts.rstrip('\n') + tail
    assert len(summary) <= LIMIT, len(summary)
    assert not re.search(r'\+?\d[\d\s-]{8,}\d', summary), 'no phone numbers in GBP posts'
    return summary


def main(folder):
    a = json.load(open(os.path.join(folder, 'article.json')))
    cfg = json.load(open('content/gbp.json'))
    url = f'{SITE}/blog/{a["slug"]}'
    summary = summary_for(folder)
    args = {
        'location_name': cfg['location_name'],
        'language_code': 'en-IN',
        'topic_type': 'STANDARD',
        'summary': summary,
        'call_to_action': {'action_type': 'LEARN_MORE', 'url': url},
        'media': [{'media_format': 'PHOTO', 'source_url': f'{SITE}/assets/gbp/{a["slug"]}.jpg'}],
    }
    print(json.dumps(args, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(sys.argv[1].rstrip('/'))
