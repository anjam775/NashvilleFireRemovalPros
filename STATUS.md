# STATUS: Nashville Fire Removal Pros

**Last updated:** 2026-12-26 · **Latest change:** R-024, internal + external link pass · **History:** [RECORD-REGISTER.md](RECORD-REGISTER.md)

## Next step

1. **You: mark `call_click` as a key event in GA4** (Admin → Data display → Events, or Key events → New key event). Then I record it.
2. **You: send the lead-form email and the LeadSmart form code.** I then build the form on service and location pages (Cloudflare Pages Function, `lead_form_submit` GA4 event, consent wording, privacy-policy update).
3. **When Semrush resets:** keyword research for Nashville neighborhood pages and new blog clusters, then a plan for approval.
4. LeadSmart review of the site (Open items #2).

## How the site is edited

- `public/` is the master copy: pages are edited there directly. The original generator is retired (the ZIP is not available).
- New pages start as a copy of an existing page of the same type, so header, footer, disclosure, schema pattern and GA4 stay identical; then update the sitemap, hub page and internal links.
- Before every push: `python3 tools/audit.py public` must exit with 0 errors.
- `python3 tools/add_ext_links.py public` links named sources to their Sources-box pages; safe to re-run.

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
| Analytics | GA4 G-HJ1W64BYM7, phone taps tracked as `call_click` (not yet a key event); Cloudflare Web Analytics on |
| Search Console | Verified; sitemap 43 pages; 43 indexed, 0 not indexed (user, 2026-12-26) |
| Bing Webmaster Tools | Imported from GSC; sitemap submitted |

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

## Linking

| Type | Count |
| --- | --- |
| Internal in-text links | 627 across 44 pages; every page has 3+ inbound links; every location page links to all 9 services and 2–5 guides |
| In-text external links to credited sources | 86 on 28 pages (max 4 per page), each also in that page's Sources box; new tab, `rel="noopener"` |
| Sources-box external links | 143 |

`tools/add_ext_links.py public` adds the source links; it is safe to re-run (adds nothing when links are already there). Run it after any rebuild.

## Checks (`tools/audit.py`, last run 2026-12-25)

| Check | Result |
| --- | --- |
| Broken links, inbound links (3+ per page), titles/metas/H1s, canonicals, headings, sitemap, GA4, image alt | Pass |
| LeadSmart: disclosure on every page, one phone number, banned words, "availability varies by provider", no hours/address/email | Pass on all 44 (2026-12-25) |
| Schema JSON-LD | Valid; all @ids resolve |
| Layout at 360/768/1280 px, image loads | Pass; 0 overflow (re-checked on the 28 linked pages 2026-12-25) |
| In-text external links (2026-12-25) | All in Sources boxes, correct attributes, no duplicates, none in headings |
| Readability, grade 9 or below | 15 pages above grade 9 (warnings; audit formula, slightly different from the 2026-11-11 tool): about, blog index, locations index, glossary, disclaimer, privacy, terms, 6 location pages, fire-damage-repair, landlord-insurance post |

## Open items

| # | Item | Status |
| --- | --- | --- |
| 1 | Build generator | Closed 2026-12-25: ZIP not available; `public/` is the master copy and `tools/audit.py` replaces the old audit (R-021) |
| 2 | LeadSmart review and approval of the site | **Next step**: not recorded as done |
| 3 | Price ranges in the cost post | On hold until LeadSmart passes the site (user decision 2026-11-11) |
| 4 | GA4: mark `call_click` as key event | **User action** (steps given 2026-12-26). GSC shows 43/43 indexed, so the live site resolves |
| 5 | Social links point to platform home pages | Waiting for real profile URLs |
| 6 | Google Business Profile (service-area, same name and phone) | Not recorded as done |
| 7 | 15 pages above readability grade 9 (see Checks) | Optional rewrite pass |
| 8 | Growth: Nashville neighborhood pages + new blog clusters (earlier candidates: no-insurance post 140/mo, neighbor's-fire post 70/mo). Out-of-county towns dropped for now; user chose Nashville neighborhoods | Waiting for the Semrush limit to reset (user decision 2026-12-26) |

| 9 | Lead form on service + location pages (Cloudflare Pages Function, leads passed to a local provider) | Waiting for delivery email + LeadSmart form code from user. Note: CSP `form-action 'self'` fits a same-site Pages Function; a LeadSmart embed may need CSP changes |

## How these files are kept

- **Register:** after every step or build, a new row is added to `RECORD-REGISTER.md`. Past rows are never edited.
- **Status:** this file is updated to match the current state.
- **Push:** both files are committed and pushed with the work they describe.
- **Not deployed:** both files sit at the repo root, outside `public/`, so they are never served on the website.
