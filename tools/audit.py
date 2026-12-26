"""Site audit for Nashville Fire Removal Pros (static site in public/).

Run before every push:   python3 tools/audit.py public
Exit code 0 = no errors. Warnings are reported but do not fail the audit.

Checks
  links      internal links/images/assets resolve; 3+ inbound content links per indexable page
  meta       one unique <title> (<=65 chars), unique meta description (70-165), one H1,
             canonical = https://DOMAIN + path, no skipped heading levels
  leadsmart  referral disclosure on every page, "vary/varies by provider" wording,
             only the approved phone number, tel: links correct, no mailto,
             banned words, "licensed" only in allowed context, no we/our voice
  schema     JSON-LD parses, @id references resolve, no openingHours / address / telephone mismatch
  sitemap    every indexable page listed once, nothing missing or extra, 404 excluded
  external   in-text external links are in the page's Sources box, open in new tab with noopener
  analytics  GA4 tag + ga.js on every page
  images     alt text present
  reading    Flesch-Kincaid grade of main text (warning above 9)
"""
import glob, json, os, re, sys
from collections import Counter, defaultdict
from urllib.parse import urlparse, unquote
from bs4 import BeautifulSoup

DOMAIN = "https://firedamagerestorationnashvilletn.us"
PHONE_DISPLAY = "(615) 458-0921"
PHONE_TEL = "tel:+16154580921"
GA_ID = "G-HJ1W64BYM7"
READING_MAX = 9.0

BANNED = [
    r"24/7", r"24-hour", r"24 hour ", r"around the clock", r"day or night", r"\bany ?time\b",
    r"\bany hour\b", r"open now", r"live person", r"real person", r"we answer", r"\banswered\b",
    r"\bpicks? up\b", r"our team", r"our crew", r"our technician", r"\bdispatch", r"arrival window",
    r"\bcertified\b", r"licensed technicians", r"insured and bonded", r"5-star", r"award-winning",
    r"minutes away", r"60 minutes", r"free estimate", r"years in business", r"based in",
    r"home base", r"placeholder", r"lorem", r"coming soon", r"example\.com",
]
WE_VOICE = r"\b(we|we're|we'll|we've|our|ours|us)\b"
LICENSED_OK = r"mold|plumb|hvac|contractor|law|regulat|electric|state license|public adjuster|board"
# The privacy policy and terms must speak as the operator, so we/our is allowed there.
WE_ALLOWED = {"/privacy-policy/", "/terms/", "/accessibility/", "/editorial-policy/", "/disclaimer/"}

errors, warnings = [], []
def err(page, check, msg): errors.append((page, check, msg))
def warn(page, check, msg): warnings.append((page, check, msg))


def url_path(f, root):
    rel = os.path.relpath(f, root).replace(os.sep, "/")
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[:-len("index.html")]
    return "/" + rel


def resolve(root, path):
    path = unquote(path.split("#")[0].split("?")[0])
    if not path:
        return True
    full = os.path.join(root, path.lstrip("/"))
    if path.endswith("/"):
        return os.path.isfile(os.path.join(full, "index.html"))
    return os.path.isfile(full) or os.path.isfile(os.path.join(full, "index.html"))


def syllables(w):
    w = w.lower()
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def fk_grade(text):
    """Flesch-Kincaid grade level (dependency-free)."""
    sents = max(1, len(re.findall(r"[.!?]+(?:\s|$)", text)))
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", text)
    if not words:
        return 0.0
    syl = sum(syllables(w) for w in words)
    return 0.39 * len(words) / sents + 11.8 * syl / len(words) - 15.59


def visible_text(soup):
    s = BeautifulSoup(str(soup), "html.parser")
    for t in s(["script", "style", "noscript", "template"]):
        t.decompose()
    return re.sub(r"\s+", " ", s.get_text(" ")).strip()


def main(root):
    files = sorted(glob.glob(os.path.join(root, "**", "*.html"), recursive=True))
    pages = {}
    for f in files:
        pages[url_path(f, root)] = BeautifulSoup(open(f, encoding="utf-8").read(), "html.parser")

    redirects = set()
    rp = os.path.join(root, "_redirects")
    if os.path.isfile(rp):
        for line in open(rp):
            parts = line.split()
            if parts and not parts[0].startswith("#"):
                redirects.add(parts[0])

    indexable = {p for p, s in pages.items()
                 if p != "/404.html" and "noindex" not in (s.find("meta", attrs={"name": "robots"}) or {}).get("content", "")}
    inbound = Counter()
    titles, descs = defaultdict(list), defaultdict(list)
    all_ids, all_refs = set(), []  # @id references may point to another page

    for p, s in pages.items():
        # ---------- links / assets ----------
        for tag, attr in (("a", "href"), ("img", "src"), ("link", "href"), ("script", "src"), ("source", "srcset")):
            for el in s.find_all(tag):
                v = el.get(attr)
                if not v:
                    continue
                for u in ([x.strip().split(" ")[0] for x in v.split(",")] if attr == "srcset" else [v]):
                    if u.startswith(("tel:", "mailto:", "#", "data:", "javascript:")):
                        continue
                    pu = urlparse(u)
                    if pu.scheme in ("http", "https") and not u.startswith(DOMAIN):
                        continue
                    path = pu.path if pu.scheme else u
                    if u.startswith(DOMAIN):
                        path = u[len(DOMAIN):] or "/"
                    if tag == "link" and el.get("rel") and set(el["rel"]) & {"canonical", "preconnect", "dns-prefetch"}:
                        continue
                    if not path.startswith("/"):
                        path = os.path.normpath(os.path.join(os.path.dirname(p) if not p.endswith("/") else p, path))
                    if not resolve(root, path) and path.split("#")[0] not in redirects:
                        err(p, "links", f"broken {tag} {attr}: {u}")
        main_el = s.find("main")
        if main_el:
            seen = set()
            for a in main_el.find_all("a", href=True):
                h = a["href"].split("#")[0]
                if h.startswith(DOMAIN):
                    h = h[len(DOMAIN):]
                if h.startswith("/") and h != p and h not in seen:
                    seen.add(h)
                    inbound[h] += 1

        # ---------- meta ----------
        if p in indexable:
            t = s.find_all("title")
            if len(t) != 1:
                err(p, "meta", f"{len(t)} <title> tags")
            else:
                tt = t[0].get_text(strip=True)
                titles[tt].append(p)
                if len(tt) > 65:
                    warn(p, "meta", f"title {len(tt)} chars")
            d = s.find("meta", attrs={"name": "description"})
            if not d or not d.get("content"):
                err(p, "meta", "missing meta description")
            else:
                descs[d["content"]].append(p)
                if not 70 <= len(d["content"]) <= 165:
                    warn(p, "meta", f"meta description {len(d['content'])} chars")
            h1 = s.find_all("h1")
            if len(h1) != 1:
                err(p, "meta", f"{len(h1)} H1 tags")
            c = s.find("link", rel="canonical")
            if not c or c.get("href") != DOMAIN + p:
                err(p, "meta", f"canonical {c.get('href') if c else None} != {DOMAIN + p}")
            last = 1
            for h in (main_el or s).find_all(re.compile(r"^h[1-6]$")):
                lvl = int(h.name[1])
                if lvl > last + 1:
                    err(p, "meta", f"heading skips h{last}->h{lvl}: {h.get_text(strip=True)[:50]}")
                last = lvl

        # ---------- LeadSmart ----------
        text = visible_text(s)
        low = text.lower()
        if not s.select_one(".disclosure"):
            err(p, "leadsmart", "referral disclosure missing")
        if p == "/" and not re.search(r"var(y|ies) by provider", low):
            err(p, "leadsmart", 'home page lacks "varies by provider" wording')
        for m in re.finditer(r"\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b", text):
            if re.sub(r"\D", "", m.group(0)) != "6154580921":
                err(p, "leadsmart", f"other phone number: {m.group(0)}")
        for a in s.find_all("a", href=True):
            if a["href"].startswith("tel:") and a["href"] != PHONE_TEL:
                err(p, "leadsmart", f"wrong tel link {a['href']}")
            if a["href"].startswith("mailto:"):
                err(p, "leadsmart", "mailto link")
        for pat in BANNED:
            for m in re.finditer(pat, low):
                ctx = low[max(0, m.start() - 40):m.end() + 40]
                err(p, "leadsmart", f'banned "{m.group(0)}": …{ctx}…')
        for m in re.finditer(r"\blicensed\b", low):
            ctx = low[max(0, m.start() - 60):m.end() + 60]
            if not re.search(LICENSED_OK, ctx):
                err(p, "leadsmart", f'"licensed" outside allowed context: …{ctx}…')
        if p not in WE_ALLOWED:
            body = visible_text(main_el) if main_el else ""
            for m in re.finditer(WE_VOICE, body, re.I):
                ctx = body[max(0, m.start() - 40):m.end() + 40]
                if re.search(r"\bU\.?S\.?\b", m.group(0)):
                    continue
                if m.group(0) == "US":
                    continue
                err(p, "leadsmart", f'we/our voice "{m.group(0)}": …{ctx}…')

        # ---------- schema ----------
        ids, refs = set(), []
        for sc in s.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(sc.string)
            except Exception as e:
                err(p, "schema", f"JSON-LD parse error: {e}")
                continue
            def walk(o):
                if isinstance(o, dict):
                    if "@id" in o and len(o) > 1:
                        ids.add(o["@id"])
                    elif "@id" in o:
                        refs.append(o["@id"])
                    for k, v in o.items():
                        if k in ("openingHours", "openingHoursSpecification", "address", "email"):
                            err(p, "schema", f"forbidden property {k}")
                        if k == "telephone" and re.sub(r"\D", "", str(v))[-10:] != "6154580921":
                            err(p, "schema", f"telephone {v}")
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
            walk(data)
        all_ids.update(ids)
        all_refs.extend((p, r) for r in refs)

        # ---------- in-text external links ----------
        prose = s.select_one("main .prose")
        if prose:
            box = prose.select_one(".sources")
            listed = {a["href"] for a in box.select("a[href]")} if box else set()
            hrefs = Counter()
            for a in prose.select('a[href^="http"]'):
                if box and box in a.parents:
                    continue
                hrefs[a["href"]] += 1
                if a["href"] not in listed:
                    err(p, "external", f"in-text link not in Sources: {a['href']}")
                if a.get("target") != "_blank" or "noopener" not in (a.get("rel") or []):
                    err(p, "external", f"missing target/rel: {a['href']}")
            for h, n in hrefs.items():
                if n > 1:
                    warn(p, "external", f"same source linked {n}x in text: {h}")
            if sum(hrefs.values()) > 4:
                warn(p, "external", f"{sum(hrefs.values())} in-text external links (target max 4)")

        # ---------- analytics ----------
        html = str(s)
        if f"gtag/js?id={GA_ID}" not in html or "/assets/js/ga.js" not in html:
            err(p, "analytics", "GA4 tag missing")

        # ---------- images ----------
        for img in s.find_all("img"):
            if img.get("alt") is None:
                err(p, "images", f"img without alt: {img.get('src')}")

        # ---------- reading level ----------
        if p in indexable and prose is not None:
            pr = BeautifulSoup(str(prose), "html.parser")
            for x in pr.select(".sources, .faq, table, nav"):
                x.decompose()
            g = fk_grade(visible_text(pr))
            if g > READING_MAX:
                warn(p, "reading", f"grade {g:.1f}")

    for p, r in all_refs:
        if r not in all_ids:
            err(p, "schema", f"unresolved @id {r}")
    for t, ps in titles.items():
        if len(ps) > 1:
            err(ps[0], "meta", f"duplicate title on {ps}")
    for d, ps in descs.items():
        if len(ps) > 1:
            err(ps[0], "meta", f"duplicate meta description on {ps}")
    for p in indexable:
        if p != "/" and inbound[p] < 3:
            err(p, "links", f"only {inbound[p]} inbound content links (need 3+)")

    # ---------- sitemap ----------
    sm = os.path.join(root, "sitemap.xml")
    if not os.path.isfile(sm):
        err("/sitemap.xml", "sitemap", "missing")
    else:
        locs = re.findall(r"<loc>(.*?)</loc>", open(sm).read())
        paths = [l[len(DOMAIN):] or "/" for l in locs]
        for x, n in Counter(paths).items():
            if n > 1:
                err("/sitemap.xml", "sitemap", f"duplicate {x}")
        for x in set(paths) - indexable:
            err("/sitemap.xml", "sitemap", f"listed but not an indexable page: {x}")
        for x in indexable - set(paths):
            err(x, "sitemap", "indexable page missing from sitemap")

    # ---------- report ----------
    print(f"Pages: {len(pages)} | indexable: {len(indexable)}")
    by = Counter(c for _, c, _ in errors)
    for c in ("links", "meta", "leadsmart", "schema", "sitemap", "external", "analytics", "images"):
        print(f"  {c:10s} {'PASS' if not by[c] else 'FAIL (' + str(by[c]) + ')'}")
    for p, c, m in errors:
        print(f"ERROR  {c:9s} {p}  {m}")
    for p, c, m in warnings:
        print(f"warn   {c:9s} {p}  {m}")
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "public"))
