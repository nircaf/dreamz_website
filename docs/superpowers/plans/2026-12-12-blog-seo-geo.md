# Dreamz Blog Plan (SEO + GEO)

**Goal:** Turn `dreamz.rest` into a trusted source on sleep, menopause sleep and sleep neurotechnology. Search engines should rank it (SEO). AI answer engines (ChatGPT, Perplexity, Gemini, Google AI Overviews, Claude) should quote and cite it (GEO). Readers should move from articles to the product pages and the pre-order.

**Time frame:** Foundation in weeks 1–2, then publishing 2 articles a week for 6 months (about 50 articles), with a review each month.

---

## 1. Where we start (audit, 2026-12-12)

What exists:
- `dreamz-blog.html` is a blog index with `Blog` + `BlogPosting` JSON-LD, a featured card and a newsletter signup (`supabase/functions/newsletter-subscribe`).
- `dreamz-post.html` has one real article, "Why deep sleep matters most", with good structure: TOC, H2 anchors, `BlogPosting` and `BreadcrumbList` schema.
- There are strong pillar pages already: `what-is-dreamz.html`, `dreamz-science.html`, `dreamz-research.html` (`ScholarlyArticle` schema), `dreamz-faq.html`, `dreamz-use-cases.html`. `llms.txt` exists and is consistent with them.
- `Dreamz-Voice.md` sets the voice: a friendly, science-literate friend with no hype and no medical overpromising.

Problems to fix before scaling:
1. **Five fake cards.** The index lists 5 articles that link to `#post-1` … `#post-5` and don't exist. That is a thin-content and trust signal. Write them or remove them.
2. **Blog is missing from the main nav.** `assets/site-chrome.js` has no blog link, so the blog gets almost no internal link equity.
3. **Flat, non-descriptive URL.** `dreamz-post.html` doesn't scale and says nothing about the topic.
4. **Faceless author.** `"author": "Dreamz Research Team"` (an Organization). Sleep and health topics are YMYL: Google's E-E-A-T rules and AI engines both favour named experts with credentials. We have them: Nir Cafri, Ph.D.; Prof. Felix Benninger, MD, Ph.D.
5. **Generic share image.** Every post uses the logo as `og:image`. Posts need their own images (social CTR and image search).
6. **Odd dates.** `datePublished: 2025-02-18` on a site whose other pages date from 2026. Check it is the real date.
7. No RSS feed, no categories or tag pages, no "related articles", and nothing to tell crawlers about new posts quickly.

---

## 2. Technical foundation (weeks 1–2)

### 2.1 URL structure
```
/blog/                                  ← index (moves from dreamz-blog.html)
/blog/<slug>.html                       ← articles, e.g. /blog/deep-sleep-why-it-matters.html
/blog/category/<category>.html          ← 4–5 hub pages
/blog/feed.xml                          ← RSS
```
- Slugs: lowercase with hyphens, built on the main query, no dates.
- 301-redirect `dreamz-blog.html` → `/blog/` and `dreamz-post.html` → `/blog/deep-sleep-why-it-matters.html`. The site runs on Render (see `requirements.txt`), which supports redirect rules for static sites. If redirects turn out not to be available, keep the old files as stubs with `<link rel="canonical">` plus `<meta http-equiv="refresh">`.

### 2.2 Authoring workflow: Markdown → static HTML
The site is hand-written static HTML. That is fine for 10 pages but breaks down at 50 posts: schema, nav, sitemap and `llms.txt` drift apart. Add one small build script, `scripts/build_blog.py` (Python is already used in this repo; deps: `markdown`, `pyyaml`, or `python-frontmatter`):

- Input: `blog/posts/<slug>.md` with front matter:
  ```yaml
  title: "…"            # ≤ 60 chars for <title>
  description: "…"      # 140–160 chars
  slug: deep-sleep-why-it-matters
  category: sleep-science
  author: nir-cafri      # key into blog/authors.yaml
  reviewer: felix-benninger   # medical reviewer, shown as "Medically reviewed by"
  published: 2026-12-15
  updated: 2026-12-15
  image: Photos/Blog/deep-sleep.jpg
  key_takeaways: [ "…", "…", "…" ]
  faq: [ {q: "…", a: "…"} ]
  sources: [ {title: "…", url: "https://pubmed…"} ]
  ```
- Output: `/blog/<slug>.html` from one template that copies the existing `dreamz-post.html` design. The template uses `site-chrome.js` for the header and footer.
- The script also regenerates `/blog/index.html`, the category pages, `/blog/feed.xml`, the `<url>` entries in `sitemap.xml` (with a real `lastmod`), and the `## Articles` section of `llms.txt`.
- Commit the generated HTML. Hosting stays unchanged.

### 2.3 What every article page includes (template checklist)
- `<title>`, meta description, canonical, OG/Twitter tags with a **per-post 1200×630 image**.
- JSON-LD in one `@graph`:
  - `BlogPosting` with `headline`, `datePublished`, `dateModified`, `image`, `author` (**Person**, with `@id` → author page, `jobTitle`, `sameAs` LinkedIn/Google Scholar/ORCID), `reviewedBy`, `publisher` → `#organization`, `about`/`mentions` (e.g. `MedicalCondition: Menopause`), `citation` list.
  - `BreadcrumbList`: Home › Blog › Category › Post.
  - `FAQPage` only when the post really has a visible FAQ section.
- Visible byline: author photo (`Photos/Team/*.jpg`), credentials, "Medically reviewed by …", published and updated dates.
- **Key takeaways** box at the top: 3–5 one-sentence facts (the main GEO hook, see §4).
- TOC with H2 anchors (already in the current post).
- **Sources** section with numbered references to PubMed/DOI.
- Wellness disclaimer footer (from `llms.txt`: "not a medical device…").
- **Related articles** (3, same category) and one contextual CTA block linking to the matching product page (not a hard sell).
- Images: `loading="lazy"`, `width`/`height`, descriptive `alt`, WebP.

### 2.4 Author pages
`/blog/author/nir-cafri.html`, `/blog/author/felix-benninger.html`, `/blog/author/ellie-bleiberg.html`. Each has a bio, credentials, publications, links out and `ProfilePage` + `Person` schema. Link them from `about.html`. This is the strongest E-E-A-T signal we can add cheaply.

### 2.5 Site-wide changes
- Add **Blog** to the header nav and footer in `assets/site-chrome.js`.
- Homepage: add a "From the blog" strip with the 3 latest posts.
- Pillar pages (`dreamz-science.html`, `dreamz-use-cases.html`, `dreamz-faq.html`): add "Read more" links to related posts, and the reverse from posts.
- `robots.txt`: keep it as it is. Do **not** block AI crawlers (`GPTBot`, `OAI-SearchBot`, `PerplexityBot`, `ClaudeBot`, `Google-Extended`); GEO depends on them.
- Submit the sitemap and RSS in Google Search Console and Bing Webmaster Tools (Bing feeds ChatGPT search and Copilot). Turn on **IndexNow** so Bing and Yandex see new posts at once (a key file plus one ping from the build script).
- Core Web Vitals: the blog must not load `dreamz_mask.glb` (13 MB) or the hero videos.

### 2.6 Cleanup
- Remove the 5 placeholder cards now, then add them back as real posts (they are good topics, all in the calendar below).
- Check the date on the existing post, assign Nir and Felix as author and reviewer, and give it its own hero image.

---

## 3. Content strategy

### 3.1 Audience and positioning
Main audience: **women in perimenopause and menopause with broken sleep** (hot flashes, night sweats, 3 a.m. wake-ups). Second audiences: people with racing thoughts or insomnia, and curious biohackers/neurotech readers. We win on the overlap nobody else covers well: **menopause sleep × neuroscience × gentle technology**.

### 3.2 Content pillars (= categories)

| Pillar | Why | Example search queries / AI prompts |
|---|---|---|
| **Menopause & sleep** (main focus) | Core buyers, high intent, few authoritative non-pharma sources | "why do I wake at 3am perimenopause", "night sweats sleep tips", "how to fall back asleep after a hot flash" |
| **Falling (back) asleep** | Problem-aware searchers, large volume | "can't turn my brain off at night", "how to fall back asleep fast", "racing thoughts at bedtime" |
| **Sleep science** | Topical authority, gets links, cited by AI | "what is slow-wave sleep", "sleep stages explained", "what does deep sleep do" |
| **Sleep neurotechnology** | Our home ground; owns the category before competitors do | "what is tDCS", "tACS for sleep", "is brain stimulation safe", "CES vs tDCS", "closed-loop stimulation" |
| **Guides & comparisons** | Bottom of funnel, product-adjacent | "best sleep masks for side sleepers", "smart sleep mask vs sleep tracker", "sleep tech for menopause" |

### 3.3 Content types (mix per month of ~8 posts)
- 3× **problem/answer articles** (1,200–1,800 words) on one specific question.
- 2× **pillar guides** (2,500–4,000 words), such as "The complete guide to menopause sleep". Each one is linked from every post in its cluster.
- 1× **science explainer** that turns a paper from `dreamz-research.html` into plain language with a diagram.
- 1× **comparison/"vs"** page with honest, fair tables. These get quoted by AI engines.
- 1× **original data / founder POV**: anonymised, aggregated app stats once there are beta users ("When do hot-flash wake-ups happen? N nights of data"), or a field note from development. Original data is the hardest thing for competitors and LLMs to copy, and the most likely to be cited.

### 3.4 First 12 weeks of the calendar (24 posts)
Clusters are built pillar-first so internal links work from day one.

**Weeks 1–4: Menopause & sleep cluster**
1. Pillar: *Menopause and sleep: the complete guide* (why sleep breaks, what helps, when to see a doctor)
2. Why do I wake up at 3 a.m.? (perimenopause edition)
3. Night sweats and hot flashes at night: what's happening in your body
4. How to fall back asleep after a hot flash: a step-by-step routine
5. Perimenopause insomnia vs. ordinary insomnia: what's different
6. HRT, CBT-I, supplements, devices: an honest overview of menopause sleep options
7. Bedroom setup for hot sleepers (temperature, bedding, masks)
8. Talking to your doctor about menopause sleep problems: a checklist

**Weeks 5–8: Falling asleep + sleep science**
9. Pillar: *Sleep stages explained: light, deep and REM* (placeholder card #4)
10. The racing thoughts problem: why your brain won't switch off (placeholder #2)
11. What one week of poor sleep does to your brain (placeholder #3)
12. How to build a sleep routine that actually works (placeholder #5)
13. What are slow oscillations and why do they matter for memory?
14. Heart rate during sleep: what your HRV tells you (ties to PPG sensing)
15. Skin temperature and sleep: the science of the "cool down"
16. Sleep latency: how long should it take to fall asleep?

**Weeks 9–12: Neurotechnology cluster**
17. Pillar: *Transcranial stimulation for sleep: tDCS, tACS, CES and taVNS explained*
18. What is transcranial stimulation, and is it safe? (placeholder #1)
19. tDCS vs tACS: what's the difference?
20. Closed-loop vs open-loop sleep stimulation
21. CES devices vs closed-loop masks: an honest comparison
22. Smart sleep mask vs sleep tracker: tracking sleep vs improving it
23. Reading the research: what the sleep-stimulation studies do and don't show
24. Why we built Dreamz for menopause first (founder story, from Nir)

Before writing, validate and prioritise with keyword data (Google Search Console once it has data, plus Ahrefs/Semrush or the free Google Keyword Planner). Also run "prompt research": ask ChatGPT, Perplexity and Gemini each target question, and record who gets cited and what's missing.

### 3.5 Weekly RocketBlue articles ("alternatives" and "best-of" pieces)
RocketBlue sends ready-made articles each week. First batch (2026-12):

| # | RocketBlue title | Pillar | Proposed slug | Note |
|---|---|---|---|---|
| 1 | Top Sleep Headphones and Earbuds Alternatives for 2026 | Guides & comparisons | `best-sleep-headphones-earbuds` | Product roundup; add the Dreamz mask as a "different approach" entry, not as a headphone |
| 2 | Effective Alternatives to CES for Insomnia: Evidence-Based Treatments | Neurotechnology | `alternatives-to-ces-for-insomnia` | **Overlaps with #4**: keep this one about *treatments* (CBT-I, meds, tDCS/tACS, etc.) |
| 3 | Neurostimulation Wearables for Sleep in 2026 | Neurotechnology | `neurostimulation-wearables-for-sleep` | Natural home for Dreamz; links to the neurotech pillar |
| 4 | Top FDA-Cleared Sleep Neurostimulation Devices | Neurotechnology | `fda-cleared-sleep-neurostimulation-devices` | Keep this one about *cleared devices only*. **Dreamz is not FDA-cleared and must not appear in the list** (at most, a clearly separated "wellness devices" note) |
| 5 | Nonhormonal Devices for Menopause Insomnia: Cooling, CBT-I, Neurostimulation | Menopause & sleep | `nonhormonal-devices-menopause-insomnia` | Best fit with our core audience; link it to the menopause pillar |

These articles suit GEO well. People ask AI tools "what are alternatives to X" and "best devices for Y", and AI tools answer from listicles and comparison tables. But they are AI-written, in a YMYL area, and they mention competitors and the FDA. **Every one goes through this gate before publishing:**

1. **Fact-check every claim about another product**: FDA clearance status and indication (check the FDA 510(k)/De Novo database and save the K-number), price, features. A wrong claim about a competitor is a legal risk, not just an SEO problem.
2. **Check every citation**: the paper exists, the DOI/PubMed link works, and the paper says what the article claims. AI-generated references are often made up.
3. **Check Dreamz mentions** against `llms.txt`: wellness device, PPG sensing today (no EEG yet), tDCS + tACS, pre-order price, no "treats insomnia" wording.
4. **Add what only we have**: an expert byline, a medical reviewer, one or two original insights or quotes from Nir/Felix, and our own comparison table. Unedited AI text is generic and the least likely to be cited.
5. **Avoid overlap.** #2 and #4 target almost the same query; give each a distinct angle and link them to each other. Check every new article against the published list.
6. **SEO hygiene**: `<title>` ≤ 60 chars (the long RocketBlue title can stay as the H1). Drop "2026" from slugs so URLs last; keep the year in the title and update it yearly. Add a visible "Updated" date.
7. **Check originality**: make sure the text isn't also published elsewhere (Copyscape or a search for a distinctive sentence).
8. **Publish**: paste into `blog/posts/<slug>.md` with front matter, run the build script, and run the pre-publish checklist (§5).

Cadence: the RocketBlue batch (~5/week) is more than we can review properly. Publish **2–3 reviewed pieces per week** and queue the rest, rather than publishing all 5 unchecked.

---

## 4. GEO playbook (getting cited by AI answer engines)

Apply to every post:
1. **Answer first.** The first 40–60 words under each H2 answer that H2's question directly, in one self-contained paragraph. LLMs lift these chunks word for word.
2. **Question-shaped headings** that match how people prompt ("How long does deep sleep last?").
3. **Key takeaways box** with plain, quotable facts that carry numbers and sources ("Adults spend about 13–23% of the night in deep sleep [1]").
4. **Cite primary sources** (PubMed/DOI) inline. Answer engines prefer pages that cite and are cited.
5. **Consistent entity facts.** Product name, sensing (PPG today, EEG later), price, regulatory status and team must match `llms.txt` and `what-is-dreamz.html` word for word. Keep one "facts" snippet that the template includes, so posts never contradict each other.
6. **Tables and lists** for comparisons, steps and definitions. These are easy to extract.
7. **Freshness.** Show a visible "Updated" date and `dateModified`, and review the top 20 posts every quarter.
8. **Off-site mentions** matter as much as on-site work for AI engines: guest posts and expert quotes (Felix on menopause/neurology), Reddit/Quora answers in r/Menopause and r/insomnia where genuinely helpful, podcast appearances, a Wikipedia-quality citation footprint, HARO/Qwoted/Featured responses, and press coverage of original data.
9. `llms.txt`: list every article with a one-line summary (generated automatically, §2.2). Optionally add `llms-full.txt` with the full text of the pillar pages.

---

## 5. Quality and compliance guardrails (YMYL)

- **Wellness device language only.** Never say "treats insomnia", "cures", or "clinically proven" about Dreamz. Say what the *research* shows and that it is not about the Dreamz mask (as `llms.txt` already does).
- Every health post gets a **medical review** by Prof. Benninger (or another qualified reviewer) before publishing, recorded in front matter (`reviewer`, `reviewed: <date>`).
- Follow the voice: `Dreamz-Voice.md` (short sentences, warm, curious, no hype).
- AI-assisted drafting is fine, but every post needs human expert input: a real quote, an opinion, data or an example only we have. Pure generic AI text won't rank and won't be cited.
- Pre-publish checklist (in the PR template or `blog/CHECKLIST.md`): facts match `llms.txt` · sources linked · medical review done · alt text · meta lengths · 3+ internal links in, 3+ out · CTA present · schema checked in Google's Rich Results Test.

---

## 6. Distribution (each post)
- Newsletter (existing Supabase signup): a monthly digest of new posts.
- Social: 3–5 snippets per post in the voice guide's formats (X thread, LinkedIn, Instagram carousel).
- Communities: answer real questions and link only where it truly helps.
- Repurpose pillars into short videos (the `Photos/Video` assets and the app onboarding clips).

---

## 7. Measurement

| Metric | Tool | 3-month target | 6-month target |
|---|---|---|---|
| Indexed blog URLs | Search Console | 24 | 50 |
| Blog organic clicks / month | Search Console | 500 | 3,000 |
| Queries in top 10 | Search Console | 30 | 150 |
| AI citations (tracked prompt set of ~40 questions) | Monthly manual check or a tool such as Profound / Peec / Otterly | cited in 3 | cited in 12 |
| AI referral sessions (chatgpt.com, perplexity.ai, gemini, copilot) | Analytics referrer report | tracked | growing month on month |
| Blog → pre-order / newsletter conversions | Analytics events | baseline | 2× baseline |
| Referring domains to /blog | Ahrefs/Semrush | 10 | 40 |

Note: check which analytics is installed. If there is none, add a privacy-friendly one (Plausible/GA4) and update `privacy.html` to match before launch.

Monthly review: refresh the declining posts, add internal links from new posts to old ones, and pick next month's topics from Search Console queries the site already ranks 8–20 for.

---

## 8. Implementation tasks (in order)

- [ ] 1. Remove the placeholder cards; add **Blog** to the nav and footer in `site-chrome.js`.
- [ ] 2. Create `blog/` structure, `blog/authors.yaml` and the article template based on `dreamz-post.html`.
- [ ] 3. Write `scripts/build_blog.py` (posts, index, categories, RSS, sitemap, llms.txt, IndexNow ping).
- [ ] 4. Migrate the deep-sleep post to Markdown at `/blog/deep-sleep-why-it-matters.html`; add 301 redirects for the old URLs.
- [ ] 5. Author pages with Person schema; link them from `about.html`.
- [ ] 6. Per-post OG image template (1200×630, brand colours, title + photo).
- [ ] 7. Homepage "From the blog" strip; cross-links from pillar pages.
- [ ] 8. Search Console + Bing Webmaster verification, sitemap and RSS submitted, IndexNow key.
- [ ] 9. Analytics and AI-referrer tracking; baseline of the prompt set.
- [ ] 10. Publish weeks 1–4 of the menopause cluster; then follow the calendar.
- [ ] 11. Monthly review (see §7).

## Open questions for the team
1. Who writes, and who is the medical reviewer? (Proposal: Ellie or a freelance health writer drafts, Nir edits, Felix reviews.)
2. Is a 2-posts-a-week cadence realistic, or should we start at 1 a week with longer, better posts? (Quality beats volume for YMYL.)
3. Do we have beta-user app data we may publish in aggregate? (Consent and privacy policy check.)
4. Keyword tool budget (Ahrefs/Semrush ≈ $130/mo) and AI-visibility tracking tool, or manual tracking only?
