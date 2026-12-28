# Daily article runbook: advocateprateekgupta.com

Owner: Prateek Gupta, Advocate (Supreme Court of India and Delhi High Court).
Site: https://advocateprateekgupta.com, a static site on Vercel. This branch
(`advocateprateekgupta-site` of `lexpleaders/LEXPLEADERS-WEBSITE`) is the source of truth.
Never touch any other branch: the Lex Pleaders firm website lives elsewhere in this repo.

## 1. Decide today's keyword type
`content/log.json` lists every article published, newest first. Alternate strictly:
- if the newest entry's `competition_day` is `high`, today is **low**;
- if it is `low`, today is **high**.
(2026-12-22 was `high`, so 2026-12-23 is `low`, 2026-12-24 `high`, and so on.)

- **High competition day:** a head term with high search volume in India (ideally 1,000+ a month)
  and comparatively higher keyword difficulty or Google Ads competition, such as
  "supreme court advocate", "curative petition", "advocate on record" or "review petition in supreme court".
- **Low competition day:** a long-tail question term with keyword difficulty under 10 and modest
  volume (about 50-1,000), easier to rank quickly, such as "how to file slp in supreme court",
  "slp limitation period", "transfer petition in supreme court for divorce case" or "difference between slp and appeal".

## 2. Keyword research (costs a few US cents)
Use Composio `GETANYAPI_SEO_KEYWORD_IDEAS` or `GETANYAPI_SEO_KEYWORD_OVERVIEW` with
`location: 2356` (India) and `language: "en"`, and `max_cost_usd` "0.05". Fields: searchVolume,
keywordDifficulty, competition, searchIntent. Seed from Supreme Court of India and Delhi High Court
practice: SLPs, appeals, transfer petitions, writ petitions (Arts. 32/226), review and curative
petitions, bail and criminal appeals before the SC, limitation and condonation, AOR, case filing and listing,
landmark procedure. Skip any keyword, or close variant, already in `content/log.json`. Skip navigational
terms (for example "supreme court case status", which belongs to sci.gov.in) and terms needing
current-events coverage. Choose informational intent.

## 3. Write the article (about 800 words of body)
- Plain English for litigants, accurate for lawyers. Indian English spelling.
- Verify every legal statement (articles, rules, Orders, time limits, case citations) with web
  search against primary or reputable sources (sci.gov.in, indiankanoon.org, India Code, LiveLaw,
  SCC Online). If something cannot be verified, leave it out.
- **BCI Rule 36:** information only. No solicitation, no claims of results, wins, experience
  or specialisation, no "best lawyer" or testimonials. The standard closing box (already in the
  template) is the only invitation to get in touch.
- Structure: intro paragraph containing the exact keyword; 6-8 `## ` sections, at least two of
  them containing the keyword; a short bullet list somewhere; a "Key points to remember" list;
  3-4 FAQs (in article.json, not in body.md).
- Keep sentences short: under 25% may run past 20 words, and no paragraph may exceed 120 words.
- Use the exact keyword about 1% of the words, never stuffed.
- Link 1-2 authoritative external sources through article.json `links`; the template already adds
  the internal links (Home, Blog, Contact).

Create `content/<slug>/body.md` and `content/<slug>/article.json`; copy
`content/special-leave-petition-supreme-court/article.json` as the model.
- `slug`: the keyword in kebab case, plus at most 2 extra words.
- `title_tag`: 50-60 characters, starting with the keyword.
- `meta`: 120-160 characters, containing the keyword.
- `competition_day`: "high" or "low".

## 4. Build and score
```
python3 tools/new_article.py content/<slug>
python3 tools/seo_score.py blog/<slug>.html "<keyword>"
```
The score must be **95-100**. Fix the text and rebuild until it is. new_article.py also updates
assets/insights-data.js (the newest post becomes featured), sitemap.xml, the static article list in
blog.html (tools/blog_static.py, so Google can crawl /blog without JavaScript) and makes the
Google Business Profile image assets/gbp/<slug>.jpg (tools/gbp_image.py) and rewrites the RSS feed
assets/feed.xml (tools/feed.py). Look at the image before committing: the heading must be fully
visible and not cut off. Add the entry to the top of
`content/log.json`, with date, competition_day, keyword, volume_in, kd, slug and related terms.

## 5. Commit and push
```
git add -A && git commit -m "Article: <keyword>" && git -c push.negotiate=true push origin advocateprateekgupta-site
```
Note the pushed commit SHA (`git rev-parse HEAD`).

## 6. Deploy to Vercel (production)
```
python3 tools/deploy_manifest.py <commit_sha> blog/<slug>.html blog.html
```
This writes `/tmp/vercel_files.json`. Call Vercel `create_deployment` with:
- teamId `team_oBkDU5yDne7xmhmQlPjUflNy` and skipAutoDetectionConfirmation "1";
- requestBody `{name: "advocateprateekgupta", project: "advocateprateekgupta", target: "production",
  projectSettings: {framework: null, buildCommand: null, outputDirectory: null, installCommand: null},
  files: <contents of /tmp/vercel_files.json>}`.

Files listed by sha are already stored on Vercel. If Vercel answers `missing_files`, send those files
inline (`encoding: "utf-8"`, `data: <file text>`). Wait until `get_deployment` shows READY.
Check with `web_fetch_vercel_url` on `https://advocateprateekgupta.vercel.app/blog/<slug>`: status 200,
correct title. Also check `/assets/insights-data.js?v=3`: the header x-jsd-version must equal the commit SHA.
Compare every inlined page with the built file (fetch `/blog/<slug>` and `/blog`, save the `text` field and
`diff` it against the local file, ignoring only a trailing newline). The files are copied into the
deployment call by hand, so any difference is a copying error: fix it and deploy again.
Also check `/assets/gbp/<slug>.jpg` returns 200 with content-type image/jpeg.
Do not change index.html or the other pages.

## 7. Google
With Composio google_search_console (site `sc-domain:advocateprateekgupta.com`):
- `GOOGLE_SEARCH_CONSOLE_SUBMIT_SITEMAP` with feedpath https://advocateprateekgupta.com/sitemap.xml
- `GOOGLE_SEARCH_CONSOLE_INSPECT_URL` for the new URL. "URL is unknown to Google" is normal on day 0.
  Also inspect the previous days' articles and report any that are still not indexed.
The "Request indexing" button has no API, so give the owner the inspectionResultLink to click.

## 7b. Google Business Profile post (automatic, through the feed)
The post is made by a free Make.com scenario owned by the site owner: it watches
https://advocateprateekgupta.com/feed.xml and creates a "What's New" post on the profile
"Advocate Prateek Gupta" with the item's description as the text, its image and a "Learn more"
button to the article. Nothing to call here. After the deployment is READY, check:
- `/feed.xml` returns 200 and its first `<item>` is today's article (title, link, description);
- the item's image URL `/assets/gbp/<slug>.jpg` returns 200, image/jpeg.
The post text is built by tools/gbp_post.py (`summary_for`): BCI Rule 36, information only;
never add a phone number, offer or claim to it. Make checks the feed about every 15 minutes, so
report the GBP post as "queued via feed" unless you can see it live.
(Optional: if a working Composio google_business_profile connection exists and `content/gbp.json`
holds a real location, the same post can be made directly with `python3 tools/gbp_post.py
content/<slug>` and GOOGLE_BUSINESS_PROFILE_CREATE_LOCAL_POST; then the Make scenario must be
off, so the article is not posted twice.)

## 8. Report
Send the owner one short message:
- the keyword (volume, difficulty, high/low day);
- the SEO title and meta description;
- the live URL;
- the SEO score;
- the Google status, with the Request-indexing link;
- the Google Business Profile status: feed updated with today's item (image URL), posted by Make.

If any step fails, report exactly which one and leave nothing half-published: either the
deployment is READY with the new page, or nothing changed on the live site.

IDs: Vercel team `team_oBkDU5yDne7xmhmQlPjUflNy`, project `prj_K6m80PXApRGFhRJvqSxNsxybdbUc`.
