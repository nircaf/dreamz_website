# Weekly blog run: playbook

A scheduled cloud session follows this file once a week and opens **one pull request with 5 new
articles**. A human reviews and merges it; merging is what publishes to dreamz.rest.
Background: `docs/superpowers/plans/2026-12-12-blog-seo-geo.md` (strategy, GEO rules).

## 0. Ground rules (never break these)

- **Facts about Dreamz come only from `llms.txt`** (and `what-is-dreamz.html`). Today the mask senses
  heart rate (PPG), movement and skin temperature. It does **not** read brain activity or EEG yet.
  It uses tDCS + tACS in a closed loop. It is a wellness device, **not a medical device**, and
  **not FDA-cleared**. Dreamz has published no studies of its own product. Never invent features,
  safety mechanisms, numbers, prices, testimonials or study results.
- **No treatment claims for Dreamz.** Never say "treats", "cures" or "clinically proven" about Dreamz,
  and don't call it "designed for insomnia". Allowed: "helps you fall asleep faster and fall back
  asleep after waking", "designed especially for women in perimenopause and menopause".
- **Every factual health claim needs a real source you have opened**: PubMed/PMC, DOI, a guideline
  body (AASM, ACP, NAMS/The Menopause Society, NICE), FDA databases, or a government report. Check
  that each link resolves and that the source says what you write. Use the NCBI E-utilities
  (`eutils.ncbi.nlm.nih.gov`) and `api.crossref.org` to confirm titles; NCBI web pages may show a
  CAPTCHA. If a claim can't be sourced, cut it.
- **Competitors:** state only what you can verify (FDA status via accessdata.fda.gov 510(k)/De Novo/PMA
  search, with the number; features from the maker's own site). Be fair. No disparaging language.
  If unsure, leave it out.
- **No fake people.** The byline is "Dreamz" until a human adds a named author/reviewer. Never write
  "medically reviewed by" yourself.
- Voice: `Dreamz-Voice.md`. Warm, curious, short sentences, no hype, no emoji in articles.
- Never edit `llms.txt` facts, product pages, prices or policies in this run. Only the files listed
  in step 4.

## 1. Pick topics

Take the first 5 unchecked items from `blog/topics.md` → Queue. Before writing each one, check it
doesn't target the same search as an existing article: list `blog/src/*.json`, and if it overlaps,
give it a distinct angle and link the two, or skip it and note why in the PR. If the queue has fewer than 5,
add new topics in the pillars listed there (menopause sleep first) and say so in the PR.

## 2. Research and write (each article)

You write every article yourself. Use the topic's **title as given** in `blog/topics.md` as the H1
(split it at the colon into `h1` / `h1_em`), and follow the **team's article template** below. It
comes from the example article the team provided, and it is the shape of
`blog/src/alternatives-to-ces-for-insomnia.html`. Copy the structure, not the facts: the original
example contained claims that were wrong and had to be fixed.

**Team article template (section flow):**
1. **Relatable intro** (2 paragraphs): name the reader's problem in their words (can't fall asleep,
   3 a.m. waking, menopause night sweats). Name the thing they're probably considering (the device,
   method or product category in the title). Promise what the article will cover and that it will
   compare options honestly, including FDA status and evidence strength.
2. **Key takeaways** box (our GEO addition, see the structure below).
3. **The baseline option explained, and its limits** (e.g. "Understanding CES and its limits"): what
   it is, regulatory status, what independent reviews say, safety.
4. **One H2 per alternative/option/product** (usually 3–6), from strongest evidence to most
   experimental. For each: what it is, how it works, evidence (cited), FDA/regulatory status, who it
   suits, side effects.
5. **"Comparing Dreamz with other …"** section with a comparison table. Dreamz is one row/entry,
   described only with `llms.txt` facts. Other products are described fairly and verifiably.
6. **Safety and contraindications** for the category (including Dreamz's list from `llms.txt` when
   stimulation is involved), plus "talk to a healthcare professional".
7. **Practical takeaway: choosing what works for you**: a short numbered list, strongest evidence first.
   End with one line pointing to a relevant Dreamz page (relative link, not a hard sell).
8. **FAQ**: 5 questions in the reader's words (definitions, how X works, is X safe, does X help with
   menopause, how is Dreamz different from X).
9. **Sources** and the **disclaimer** (our additions).

Title style for new topics: see the note at the top of `blog/topics.md`.

- 1,300–2,200 words (pillar pages 2,500+). Plain HTML body only. The script adds the page chrome.
- Structure, in order:
  1. 2 short intro paragraphs (hook + what the reader will get).
  2. `<div class="key-takeaways"><span class="key-takeaways-label">Key takeaways</span><ul>…</ul></div>`
     with 3–5 one-sentence, quotable facts, each with a citation link.
  3. 5–8 sections `<h2 id="kebab-id">Question-shaped heading?</h2>`. The **first sentence(s)
     answer the heading directly** in ≤ 60 words (wrap the key sentence in `<strong>`). Then explain.
  4. Where it helps, a comparison table:
     `<div class="table-wrap"><table class="compare-table"><caption>…</caption>…</table></div>`
     using `<th scope="col">` / `<th scope="row">`.
  5. Dreamz appears at most in 1–2 places, where it truly fits, using `llms.txt` wording. Some
     topics (e.g. pure sleep science) may mention it in one sentence or not at all.
  6. `<h2 id="faq">FAQ</h2>` with 3–5 `<h3>Question?</h3>` + one `<p>` answer each (no lists inside).
  7. `<h2 id="sources">Sources</h2><ol class="sources"><li id="ref-1">Authors. <a href="URL" rel="noopener">Title</a>. Journal/Org, Year.</li>…</ol>`
     Cite inline as `<a href="#ref-N">[N]</a>`. Every cited ref must exist; the build fails otherwise.
  8. `<p class="disclaimer">This article is for general information and is not medical advice. Dreamz is a wellness device, not a medical device. It is not intended to diagnose, treat, cure or prevent any disease. Talk to a qualified healthcare professional about persistent sleep problems.</p>`
- Add 3+ internal links using `../` paths: product/science pages (`../what-is-dreamz.html`,
  `../how-it-works.html`, `../the-loop.html`, `../dreamz-science.html`, `../dreamz-research.html`,
  `../dreamz-use-cases.html`, `../dreamz-faq.html`) and other blog articles (`<slug>.html`, same folder).
- Reference: `blog/src/alternatives-to-ces-for-insomnia.html` is a finished example.

## 3. Metadata: `blog/src/<slug>.json`

Choose a relevant photo from Photos for each post. Set image to its absolute https://dreamz.rest/ URL and image_alt to a short description. Check the card and header crops on mobile and desktop.

Copy `blog/src/alternatives-to-ces-for-insomnia.json` and fill in:
- `slug`: lowercase-hyphenated main query, **no year**.
- `title`: ≤ 60 chars, ends with ` | Dreamz`. `h1` (+ optional `h1_em` for the italic second line).
  The year may appear in title/h1 when the topic is a "best of" list.
- `description` 110–165 chars; `card_excerpt` ~140 chars; `card_title` (optional, shorter h1).
- `category` = pillar name; `published` = today (ISO); `breadcrumb_name` (2–4 words).
- `llms_title`, `llms_summary` (one line: what the article covers).
- `keywords`, `tags` (3–5), `about` (schema.org types such as MedicalCondition, MedicalTherapy, Thing),
  `toc` (short labels per h2 id), `related` (2–3 `../` links).
- `replaces_placeholder`: copy the `#post-N` from the topics line if it has one.

## 4. Build and check

```bash
python3 scripts/build_post.py <slug1> <slug2> <slug3> <slug4> <slug5>
```
It writes `blog/<slug>.html` and updates `dreamz-blog.html`, `sitemap.xml` and `llms.txt`.
Then:
- Confirm every external link in the 5 bodies returns 200 (curl with a browser User-Agent; treat a NCBI
  CAPTCHA page as OK only if E-utilities confirms the ID/title).
- Serve the site (`python3 -m http.server`) and load each page with Playwright at 1440px and 390px:
  no console errors, header/footer render, the table doesn't break the layout.
- Validate the JSON-LD parses, and sitemap.xml parses as XML.
- Re-read each article once against the section 0 rules (Dreamz facts, no treatment claims, sources).
- Update `blog/topics.md`: move the 5 done items to "Published" with slug and date.

## 5. Ship as a pull request (do not push to main)

- Branch `claude/blog-week-<YYYY-MM-DD>`, one commit, push.
- Open a PR to the default branch with `gh api repos/nircaf/dreamz_website/pulls -f title=... -f head=... -f base=... -f body=...`.
  Title: `Blog: 5 new articles (week of <date>)`. Body contains:
  - one row per article: title, slug, pillar, word count, number of sources;
  - **"Claims for a human to double-check"**: every competitor/FDA/medical-number claim, with its source;
  - anything skipped and why;
  - reminder: merging publishes; add a named author/medical reviewer if available.
- If anything in section 0 can't be met for an article, leave that article out rather than weaken it.
