# STATUS: Nashville Fire Removal Pros

**Last updated:** 2026-12-22 · **Latest site commit:** da94966 (GA4) · **History:** [RECORD-REGISTER.md](RECORD-REGISTER.md)

## Next step

**Restore the build generator into the repo** (see Open items, #1). It needs the `build/` folder from the ZIP delivered on 2026-11-11.

## Site at a glance

| Item | Value |
| --- | --- |
| Brand | Nashville Fire Removal Pros |
| Domain | firedamagerestorationnashvilletn.us |
| Phone (only number on site) | (615) 458-0921, routed by LeadSmart |
| Owner / operator (privacy policy) | Muzzammil Jalal |
| Business type | Referral service, service-area business (no address, email or hours) |
| Primary keyword | fire damage restoration Nashville, TN |
| Hosting | Cloudflare Pages, Git-connected to `main` |
| Deploy config | `wrangler.jsonc` → `pages_build_output_dir: "./public"` |
| Analytics | GA4 G-HJ1W64BYM7, phone taps tracked as `call_click`; GSC and Bing Webmaster Tools set up (reported by user 2026-11-11) |

## Pages published: 44

| Section | Pages |
| --- | --- |
| Home | 1 |
| Index pages (services, locations, blog, glossary) | 4 |
| Services | 9 |
| Locations | 7 |
| Blog posts | 15 |
| Trust and legal | 7 |
| 404 | 1 |

43 URLs are in `sitemap.xml`; the 404 page is excluded. Pages pending in validated plans: **0**.

## Checks (last run 2026-11-11, on the 44-page build)

| Check | Result |
| --- | --- |
| Broken links, inbound links (3+ per page), titles/metas/H1s, headings | Pass |
| LeadSmart: disclosure on every page, one phone number, banned words, "availability varies by provider", no hours/address/email | Pass on all 44 |
| Schema JSON-LD | Valid; all @ids resolve |
| Layout at 360/768/1280 px, image loads | Pass; 0 overflow |
| Readability, grade 9 or below | The 15 blog posts pass. 16 older pages sit at grade 9.1–10.6 |

## Open items

| # | Item | Status |
| --- | --- | --- |
| 1 | Build generator (`build/`: build.py, config.py, glossary.py, content markdown, audit.py) is not in the repo; it is only in the 2026-11-11 ZIP. Future builds need it | **Next step**: needs the ZIP or its `build/` folder re-uploaded |
| 2 | LeadSmart review and approval of the site | Not recorded as done |
| 3 | Price ranges in the cost post | On hold until LeadSmart passes the site (user decision 2026-11-11) |
| 4 | Live site check (domain resolving, GA4 Realtime, `call_click` marked as key event in GA4) | Not verified from here |
| 5 | Social links point to platform home pages | Waiting for real profile URLs |
| 6 | Google Business Profile (service-area, same name and phone) | Not recorded as done |
| 7 | 16 older pages at readability grade 9.1–10.6 | Optional rewrite pass |
| 8 | Candidate topics, not yet validated: no-insurance post (140/mo), neighbor's-fire post (70/mo), Mt. Juliet/Lebanon and Smyrna/La Vergne location pages | Validate in Semrush before planning |

## How these files are kept

- **Register:** after every step or build, a new row is added to `RECORD-REGISTER.md`. Past rows are never edited.
- **Status:** this file is updated to match the current state.
- **Push:** both files are committed and pushed with the work they describe.
- **Not deployed:** both files sit at the repo root, outside `public/`, so they are never served on the website.
