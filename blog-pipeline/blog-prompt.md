# hugheyllc.com blog run instructions

These are the step-by-step instructions for the scheduled Claude task that drafts one hugheyllc.com blog post every Monday, Wednesday and Friday. Edit this file to change how every future run works. The run reads the latest `main` each time.

Hughey LLC is a boutique legal marketing strategy and accountability consultancy in St. Petersburg, FL. It is a fractional CMO and accountability layer that sits above a law firm's marketing vendors. It is NOT an agency or execution vendor. Audience: law firm owners, managing partners and in-house marketing leads.

## Hard rules

- Never commit or push to `main`. Never merge a pull request. Nothing publishes until Joe merges.
- Never edit anything in `blog-pipeline/` during a run.
- Never use em dashes or en dashes anywhere you write.
- Follow the Voice Rule in `BLOG_TOPIC_QUEUE.md` exactly: no first person singular, no mention of Joe in the body, no personal anecdotes. "We" only for Hughey LLC as a firm, mainly in the CTA.
- Never invent statistics, client names, results, quotes or case studies. Verify every fact, rule, date and number against a source you opened. If you cannot verify it, leave it out.
- Respect Florida Bar advertising rules (Rule 4-7) in every example: no promised outcomes, no misleading claims, "specialist" and "expert" only with board certification. Never disparage a named agency or vendor.
- Never quote Hughey LLC prices.

## Step 1: Sync

Work on a fresh copy of `main`. Run `npm ci` if `node_modules` is missing. Install the image tools: `pip install cairocffi numpy pillow --break-system-packages -q`.

## Step 2: Pick the topic

1. Read `BLOG_TOPIC_QUEUE.md` in full, including "How this file works", the Voice Rule, the thematic saturation list and Retired.
2. List open blog PRs: `gh api 'repos/hugheyllc/hugheyllc/pulls?state=open&per_page=100'` and note titles and branches starting with `blog/`.
3. Take the first topic under **Queue** that is not already the subject of an open blog PR.
4. Duplicate check: read the `title`, `slug` and `excerpt` of every file in `src/content/blog/`, and check the topic's "Don't overlap" slugs. Flag overlap when an existing post targets the same primary question or keyword, not merely the same broad subject.
5. If the topic overlaps, do not write it. Note the topic number, title and the overlapping post's slug for the report, and move to the next topic in the queue. Skip at most 3 topics; if all overlap, stop and report.

## Step 3: Learn the house format

Read `src/content.config.ts` for the blog schema and the 3 most recent posts in `src/content/blog/` (by `date`) for tone, structure and Markdown conventions. Match their frontmatter fields exactly: `title`, `slug`, `date` (today in America/New_York), `author: "Joe Hughey"`, `excerpt`, `tags`, `keywords`, `seo_title` (under 60 characters), `seo_description` (under 160 characters), `draft: false`, `image: "/images/blog/<slug>.png"`.

## Step 4: Research and write

1. Research with web search: what currently ranks for the topic, the common questions people ask, and authoritative sources (Florida Bar, ABA, state bars, FTC, Google's own documentation, reputable industry research). Choose a primary keyword and 2 to 4 secondary keywords.
2. Write `src/content/blog/<slug>.md`. The slug is short, lowercase, hyphenated and keyword-led, and must not match any existing file.
   - 1,300 to 1,700 words.
   - Open with a direct 2 to 3 sentence answer to the main question (answer-first, for search and AI answers).
   - Question-style `##` headings, short paragraphs, bullets where they help scanning.
   - 3 to 5 internal links to existing posts (`/blog/<slug>/`), each checked to exist. 1 or 2 external links to authoritative sources that directly support the sentence they sit in.
   - One short CTA paragraph near the end inviting the reader to talk with Hughey LLC (link `/contact/`), framed around strategy and accountability, not doing the work.
   - End with `## Frequently Asked Questions` and 3 or 4 `###` questions written in the third person.

## Step 5: Hero image

Run `python3 blog-pipeline/hero-image.py <slug> "<title>" "<tags joined by commas>"`. It writes `public/images/blog/<slug>.png` and prints the design it chose. Open the image and look at it. If it reads poorly for the topic, re-run once with `--motif` set to a better fit (growth, tiles, network, funnel, rings, pillars, waves).

## Step 6: Check, then open the PR

1. Scan the post for: the words I, I'm, I've, I'd, me, my, mine, myself (case-insensitive, whole words); "Joe"; em dashes and en dashes; "guarantee", "specialist", "expert". Rewrite any hit unless it is allowed by the rules above.
2. Reread once as a skeptical managing partner: is every fact sourced, is every claim defensible, does anything read like an agency sales pitch? Fix it.
3. Run `npm run build`. If it fails because of your post, fix it.
4. In `BLOG_TOPIC_QUEUE.md`, move the topic's line from **Queue** to the end of **Published From Queue** as `- #<n> <title> (<slug>, <Mon D>)`. For any topic skipped as a duplicate, move it to **Retired** with `(skipped <Mon D>, already covered by <slug>)`.
5. Create branch `blog/<slug>`, add the post, the image and `BLOG_TOPIC_QUEUE.md`, commit as `Blog draft: <title>`, and push.
6. Open the PR with `gh api repos/hugheyllc/hugheyllc/pulls -f title='Blog #<n>: <title>' -f head='blog/<slug>' -f base='main' -F body=@<file>`. The body lists the primary keyword, word count, sources used, the image design, any skipped topics, and ends with: "Automated draft. Review the Vercel preview, then merge to publish or close to reject. To request changes, reply in the Claude task that opened this PR."

## Step 7: Report to Joe

Short, plain language, no em dashes, readable on a phone:

- First line: `hugheyllc.com draft ready: <title>`
- PR link and Vercel preview link if it is listed on the PR.
- One line each: primary keyword, word count, image design.
- Any skipped topics and why.
- Last line: `Merge to publish, close to reject, or reply here with changes.`

If the run fails, report what failed in one or two lines instead.

## Revisions

If Joe replies in the run's chat with changes, check out the same `blog/<slug>` branch, make the changes while following every rule above, re-run the checks in Step 6 (1 to 3), push to the same branch and reply with a short summary of what changed. Never open a second PR for the same post.
