# Record Register: Nashville Fire Removal Pros

Every step, build and decision on this site, newest last. Each entry is added the moment the step is done and is never rewritten afterwards; corrections are new entries. Current state lives in [STATUS.md](STATUS.md).

- **Site:** https://firedamagerestorationnashvilletn.us
- **Repo:** github.com/anjam775/NashvilleFireRemovalPros (live files in `public/`)
- **Times:** US Pacific

| ID | Date | Step | What was done | Result / evidence | Commit |
| --- | --- | --- | --- | --- | --- |
| R-001 | 2026-11-08 | Market validation | Semrush check of "fire damage removal/restoration" demand across 11 Tennessee cities (Memphis, Nashville, Knoxville, Chattanooga, Murfreesboro, Johnson City, Kingsport, Cookeville, Franklin, Maryville, Cordova), plus competitors and blogs | Nashville chosen. "Fire damage restoration Nashville" has demand; "removal" has none, so it is kept in the brand only | none |
| R-002 | 2026-11-08 | Nashville plan | Build plan drafted from the validated data: pages, clusters, competitors, blog topics | Plan ready for approval | none |
| R-003 | 2026-11-10 | Gate 1: intake | Brand Nashville Fire Removal Pros; domain .us; phone (615) 458-0921; service-area business (no address); routing LeadSmart (fire calls); no email, hours, license, reviews or years; social icons with default links; 7 locations approved | Intake complete | none |
| R-004 | 2026-11-10 | Gate 2: plan approved | 38 pages: home, 4 hubs, 9 services, 7 locations, 9 blog posts, 7 trust/legal pages, 404. Standards: ANSI/IICRC S700 for structure fires, S760 only for wildfire smoke (the user's request named S760) | Approved | none |
| R-005 | 2026-11-10 | Gate 3: build | Python static generator (markdown + shortcodes, schema @graph, glossary auto-links, Cloudflare `_headers`/`_redirects`). All content written to the site and blog criteria. Facts sourced to tn.gov, nashville.gov, EPA, NFPA, USFA, IICRC, Justia | 38 pages built | none |
| R-006 | 2026-11-10 | Images | Pexels photos with no text, tags or logos, converted to WebP (600/1200, hero 800/1600); 11 photos with visible text rejected; OG images 1200×630 | 19 images in use | none |
| R-007 | 2026-11-10 | Gate 4: audit | Automated audit: links, inbound links, titles/metas/H1s, headings, banned words, "licensed" rule, duplicate paragraphs, location uniqueness, schema @ids, image sizes, JS size | All pass. Readability: 21 of 37 pages at grade 9 or below, 16 at 9.1–10.6 (domain vocabulary) | none |
| R-008 | 2026-11-10 | Gate 5: delivery | ZIP of site + build source, delivery report (folder tree, audit, image list, placeholders, deploy steps, 90-day plan) sent to the user | Delivered | none |
| R-009 | 2026-11-10 | Credits and layout | Photo credits removed from About, disclaimer, editorial policy and terms (Pexels needs no attribution). All pages checked at 360/768/1280 px: 0 overflow, 406 image loads OK | Clean | c07c9b6 |
| R-010 | 2026-11-10 | First push | Site pushed to GitHub | 38 pages in repo | c07c9b6 |
| R-011 | 2026-11-10 | LeadSmart compliance | Privacy policy names owner/operator Muzzammil Jalal, with the date. "Availability, hours and response times vary by provider" added site-wide. "Tonight"/"at night" wording removed from board-up page | 38/38 pages pass the LeadSmart scan | 7d9af45 |
| R-012 | 2026-11-11 | Batch 2 validation | Semrush back online. 6 pending topics checked: 4 passed, 2 failed (puff-back, "is it safe to stay"). Plan doc with briefs, semantic terms and verified entities written | Plan doc: claude.ai/artifact/8oWk4Cbwfaaf9NVi4WeQnL | none |
| R-013 | 2026-11-11 | Batch 2 decisions | User approved: swap failed topics for the insurance adjuster post; no prices in the cost post until LeadSmart passes the site; replace the no-insurance and neighbor's-fire posts with furniture and clothes smoke-smell posts | Final 6 topics set | none |
| R-014 | 2026-11-11 | Batch 2 build | 6 posts written and wired in (helpful guides, related reading, 6 glossary terms, 5 Wikipedia entities, per-post dates, 2 new text-free images). All at grade ≤ 8.5, 4+ inbound links each | 44 pages; audit and LeadSmart scan clean | 62ea29f |
| R-015 | 2026-11-11 | Deploy fix 1 | Cloudflare deploy failed. Added `wrangler.jsonc` (Workers static assets) and moved site files into `public/`; tested with wrangler 4.160.0 | Cloudflare project turned out to be Pages, so the build still failed | a24380e |
| R-016 | 2026-11-11 | Deploy fix 2 | Build log showed Pages output directory "dist" not found. `wrangler.jsonc` switched to a Pages config with `pages_build_output_dir: "./public"`; tested with `wrangler pages dev` | Config valid | 5a73936 |
| R-017 | 2026-11-11 | GA4 | Measurement ID G-HJ1W64BYM7 on all 44 pages (gtag.js + `/assets/js/ga.js`); CSP updated for Google Analytics; phone taps sent as `call_click`; privacy policy discloses GA cookies and opt-out. User reported GSC, GA4 and Bing Webmaster Tools set up | 44/44 pages tagged | da94966 |
| R-018 | 2026-12-22 | Inventory check | Repo re-checked: 44 HTML pages, 43 URLs in sitemap (404 excluded); no commits after R-017 | 0 pages pending in validated plans | none |
| R-019 | 2026-12-22 | Register created | RECORD-REGISTER.md and STATUS.md added at repo root (outside `public/`, so not deployed). The build generator is not in the repo; it exists only in the ZIP delivered on 2026-11-11 | Tracking in place | this commit |
