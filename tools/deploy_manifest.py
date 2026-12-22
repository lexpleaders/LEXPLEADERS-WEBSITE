#!/usr/bin/env python3
"""Print the Vercel create_deployment "files" list for the current repo state.

Usage: python3 tools/deploy_manifest.py <commit_sha> [inline paths ...]

- Every top-level *.html, robots.txt, sitemap.xml and every blog/*.html is included.
- Files named on the command line (plus sitemap.xml, robots.txt and vercel.json) are sent
  inline ("data"); every other file is referenced by its SHA-1 and size, which works because
  Vercel already holds those exact bytes from earlier deployments.
- vercel.json is generated with the asset rewrite pinned to <commit_sha>, which must be the
  pushed commit that contains the current assets/ folder.
Writes the list to /tmp/vercel_files.json and prints a short summary.
"""
import glob, hashlib, json, sys

sha = sys.argv[1]
inline = set(sys.argv[2:]) | {'sitemap.xml', 'robots.txt'}
paths = sorted(glob.glob('*.html') + glob.glob('blog/*.html') + ['robots.txt', 'sitemap.xml'])
files = []
for p in paths:
    b = open(p, 'rb').read()
    if p in inline:
        files.append({'file': p, 'encoding': 'utf-8', 'data': b.decode('utf-8')})
    else:
        files.append({'file': p, 'sha': hashlib.sha1(b).hexdigest(), 'size': len(b)})
vj = open('vercel.json').read().replace('COMMIT_SHA', sha)
files.append({'file': 'vercel.json', 'encoding': 'utf-8', 'data': vj})
json.dump(files, open('/tmp/vercel_files.json', 'w'), ensure_ascii=False)
for f in files:
    print(f['file'], 'INLINE' if 'data' in f else f"sha={f['sha']} size={f['size']}")
