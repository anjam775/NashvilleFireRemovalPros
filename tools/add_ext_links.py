"""Add contextual in-text external links to published pages.

Links the first mention of a credited source in each page's body text to the
exact page listed in that page's Sources box. Rules:
- only URLs already in the page's Sources list (plus EXTRA, which is added there too)
- first matching mention only, max MAX_PER_PAGE new links per page
- never inside headings, existing links, the Sources box, buttons or CTAs
- target="_blank" rel="noopener" (no nofollow for gov/edu/standards sources)

Usage: python3 tools/add_ext_links.py public [--dry]
"""
import glob, html as H, os, re, sys
from bs4 import BeautifulSoup, NavigableString

MAX_PER_PAGE = 4

U = dict(
    tdci="https://www.tn.gov/news/2014/2/19/rebuilding-after-a-loss-managing-the-claims-experience.html",
    tdci21="https://www.tn.gov/commerce/news/2021/3/29/tdci-shares-tips-on-filing-insurance-claims--home-safety--hiring-contractors-and-avoiding-scammers-after-additional-march-storms.html",
    tdci_complaint="https://www.tn.gov/commerce/insurance/consumer-resources/file-a-complaint.html",
    tdci_2025="https://www.tn.gov/commerce/news/2026/7/30/tdci-shares-insurance-tips-for-back-to-school-season.html",
    blc="https://tn.gov/commerce/regboards/hi/home-improvement-licensing-requirements.html",
    blc_class="https://www.tn.gov/commerce/regboards/contractors/license/classification-outline.html",
    codes="https://nashville.gov/departments/codes/construction-and-permits/building-permits-central/renovate-single-family-residence",
    usfa="https://usfa.fema.gov/prevention/home-fires/after-a-fire/",
    nfpa_cook="https://content.nfpa.org/-/media/Project/Storefront/Catalog/Files/Research/NFPA-Research/US-Fire-Problem/Fire-causes/oscooking.pdf",
    nfpa_heat="https://content.nfpa.org/-/media/Project/Storefront/Catalog/Files/Research/NFPA-Research/US-Fire-Problem/Fire-causes/osHeating.pdf",
    nfpa_struct="https://content.nfpa.org/-/media/Project/Storefront/Catalog/Files/Research/NFPA-Research/Building-and-life-safety/oshomes.pdf",
    epa_mold="https://www.epa.gov/mold/brief-guide-mold-moisture-and-your-home",
    epa_mold10="https://www.epa.gov/mold/what-are-ten-things-i-need-know-about-mold",
    epa_course4="https://www.epa.gov/mold/mold-course-chapter-4",
    epa_ozone="https://www.epa.gov/indoor-air-quality-iaq/ozone-generators-are-sold-air-cleaners",
    iicrc="https://iicrc.org/category/standards",
    s66_28_503="https://law.justia.com/codes/tennessee/2019/title-66/chapter-28/part-5/section-66-28-503/",
    s66_5_202="https://law.justia.com/codes/tennessee/2021/title-66/chapter-5/part-2/section-66-5-202",
    s66_5_210="https://law.justia.com/codes/tennessee/2020/title-66/chapter-5/part-2/section-66-5-210/",
    s56_8_105="https://law.justia.com/codes/tennessee/2010/title-56/chapter-8/part-1/56-8-105",
    s56_7_105="https://law.justia.com/codes/tennessee/2010/title-56/chapter-7/part-1/56-7-105",
    rc_recovery="https://www.redcross.org/get-help/how-to-prepare-for-emergencies/types-of-emergencies/fire/home-fire-recovery.html",
    rc_checking="https://www.redcross.org/get-help/how-to-prepare-for-emergencies/types-of-emergencies/fire/checking-home-after-fire.html",
    rc_cleaning="https://www.redcross.org/get-help/how-to-prepare-for-emergencies/types-of-emergencies/fire/cleaning-up-after-fire.html",
    rc_pieces="https://www.redcross.org/content/dam/redcross/atg/PDF_s/Preparedness___Disaster_Recovery/General_Preparedness___Recovery/Home/picking-up-the-pieces-after-a-fire.pdf",
    okstate="https://extension.okstate.edu/articles/2024/wildfire_smoke_smell_removal",
    uga="https://site.extension.uga.edu/textiles/care/stain-removal/remove-stains-from-smoke-soot/",
    usu="https://extension.usu.edu/preparedness/articles-and-research/cleaning-up-after-a-fire-disaster",
    tamu="https://texashelp.tamu.edu/?p=3978",
    suny="https://suny.oneonta.edu/sites/default/files/SUNY-Oneonta-laundry_essenitals.pdf",
    fsis="https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/emergencies/fires-and-food-safety",
    nfd="https://www.nashville.gov/departments/fire/services/obtain-fire-report",
    dos="https://www.tn.gov/safety/driver-services/helpful-information/dlduplicate.html",
    vital="https://vitalrecords.tn.gov/hc/en-us/articles/36323891148435-How-do-I-get-my-certificate-In-Person-Local-County-Health-Department-Mail-or-Online",
    nws="https://www.weather.gov/ohx/20231209",
    getalarmed="https://www.tn.gov/commerce/fire/prevention-education-and-outreach/get-alarmed-tn.html",
    wiki_soda="https://en.wikipedia.org/wiki/Soda_blasting",
    wiki_antioch="https://en.wikipedia.org/wiki/Antioch,_Nashville",
    wiki_brentwood="https://en.wikipedia.org/wiki/Brentwood,_Tennessee",
    wiki_eastnash="https://en.wikipedia.org/wiki/East_Nashville,_Tennessee",
    wiki_franklin="https://en.wikipedia.org/wiki/Franklin,_Tennessee",
    wiki_goodlettsville="https://en.wikipedia.org/wiki/Goodlettsville,_Tennessee",
    wiki_madison="https://en.wikipedia.org/wiki/Madison,_Tennessee",
    wiki_hendersonville="https://en.wikipedia.org/wiki/Hendersonville,_Tennessee",
    wiki_murfreesboro="https://en.wikipedia.org/wiki/Murfreesboro,_Tennessee",
)

# Sources that may be linked even if missing from a page's Sources box;
# they are appended to the box so every in-text link is listed there.
EXTRA = {
    "getalarmed": "TDCI: Get Alarmed, Tennessee! smoke alarm program",
    "tdci": "TDCI: Rebuilding after a loss, managing the claims experience",
    "nfpa_cook": "NFPA: Home Cooking Fires report",
}

# (anchor regex, candidate URL keys in preference order, paragraph-context regex or None)
# Order = priority (most specific first).
RULES = [
    (r"Tenn\. Code Ann\. § 66-28-503", ["s66_28_503"], None),
    (r"Tenn\. Code Ann\. § 56-8-105", ["s56_8_105"], None),
    (r"Tenn\. Code Ann\. § 56-7-105", ["s56_7_105"], None),
    (r"Tennessee's Residential Property Disclosure Act", ["s66_5_202"], None),
    (r"(?<=The )state form", ["s66_5_210"], None),
    (r"file a complaint with the Tennessee Department of Commerce and Insurance", ["tdci_complaint"], None),
    (r"TDCI reports it returned more than \$15\.67 million", ["tdci_2025"], None),
    (r"Obtain a Fire Report page", ["nfd"], None),
    (r"Tennessee Department of Safety", ["dos"], None),
    (r"Tennessee Vital Records", ["vital"], None),
    (r"EF-2 tornado", ["nws"], r"December 9, 2023"),
    (r"(?<!H)EPA\b", ["epa_ozone"], r"ozone"),
    (r"(?<!H)EPA\b", ["epa_mold", "epa_mold10", "epa_course4"], r"mold|24 to 48"),
    (r"Oklahoma State University Extension", ["okstate"], None),
    (r"University of Georgia Extension|UGA Extension", ["uga"], None),
    (r"Utah State University Extension", ["usu"], None),
    (r"Texas A&M AgriLife Extension", ["tamu"], None),
    (r"SUNY Oneonta laundry guide|SUNY Oneonta guide", ["suny"], None),
    (r"\bUSDA\b", ["fsis"], None),
    (r"(?:American )?Red Cross", ["rc_checking"], r"warning signs|sparks|breaker"),
    (r"(?:American )?Red Cross", ["rc_recovery", "rc_cleaning", "rc_pieces"], None),
    (r"ANSI/IICRC S700|IICRC S700|IICRC S760", ["iicrc"], None),
    (r"(?:the )?Tennessee Board for Licensing Contractors", ["blc", "blc_class"], None),
    (r"(?:National Fire Protection Association|NFPA)", ["nfpa_cook"], r"cook"),
    (r"(?:National Fire Protection Association|NFPA)", ["nfpa_heat"], r"heat|space heater"),
    (r"(?:National Fire Protection Association|NFPA)", ["nfpa_struct"], None),
    (r"U\.S\. Fire Administration|\bUSFA\b", ["usfa"], None),
    (r"(?:the )?Tennessee(?:'s)? Department of Commerce (?:and|&) Insurance", ["tdci", "tdci21"], None),
    (r"\bTDCI\b", ["tdci", "tdci21"], None),
    (r"Metro (?:Nashville )?Codes", ["codes"], None),
    (r"(?i:soda blasting)", ["wiki_soda"], None),
    (r"fire and smoke odor management", ["iicrc"], None),
    (r"Get Alarmed, Tennessee!(?: program)?", ["getalarmed"], None),
    # entity links: first body mention of the place a location page is about
    (r"\bAntioch\b", ["wiki_antioch"], None),
    (r"\bBrentwood\b", ["wiki_brentwood"], None),
    (r"\bEast Nashville\b", ["wiki_eastnash"], None),
    (r"\bFranklin\b", ["wiki_franklin"], None),
    (r"\bGoodlettsville\b", ["wiki_goodlettsville"], None),
    (r"\bMadison\b", ["wiki_madison"], None),
    (r"\bHendersonville\b", ["wiki_hendersonville"], None),
    (r"\bMurfreesboro\b", ["wiki_murfreesboro"], None),
]

SKIP_TAGS = {"a", "h1", "h2", "h3", "h4", "h5", "h6", "button", "script", "style", "summary"}
SKIP_CLASSES = {"sources", "cta", "btn", "callbar", "faq-q", "quick", "breadcrumb", "pills", "area-pills"}
BLOCKS = ("p", "li", "td", "dd")


def skipped(node, prose):
    for par in node.parents:
        if par is prose:
            return False
        if par.name in SKIP_TAGS:
            return True
        if SKIP_CLASSES & set(par.get("class") or []):
            return True
    return True


def process(path, dry=False):
    raw = open(path, encoding="utf-8").read()
    soup = BeautifulSoup(raw, "html.parser")
    edits = []
    prose = soup.select_one("main .prose")
    if not prose:
        return []
    box = prose.select_one(".sources")
    listed = {a["href"] for a in box.select('a[href^="http"]')} if box else set()
    linked = {a["href"] for a in prose.select('a[href^="http"]')
              if not (box and box in a.parents)}
    added = []
    start_linked = set(linked)
    for pat, keys, ctx in RULES:
        if len(added) + len(start_linked) >= MAX_PER_PAGE:
            break
        if any(U[k] in start_linked for k in keys):
            continue  # this rule already fired on an earlier run
        cands = [k for k in keys if U[k] in listed or (k in EXTRA and box)]
        cands = [k for k in cands if U[k] not in linked]
        cands.sort(key=lambda k: U[k] not in listed)  # listed sources before EXTRA ones
        if not cands:
            continue
        key = cands[0]
        rx = re.compile(pat)
        done = False
        for tn in list(prose.find_all(string=rx)):
            if done:
                break
            if not isinstance(tn, NavigableString) or skipped(tn, prose):
                continue
            block = tn.find_parent(BLOCKS)
            if ctx and not (block and re.search(ctx, block.get_text(" "), re.I)):
                continue
            m = rx.search(str(tn))
            s = str(tn)
            edits.append((s, m.start(), m.end(), U[key]))
            a = soup.new_tag("a", href=U[key])
            a.string = m.group(0)
            tn.replace_with(NavigableString(s[:m.start()]), a, NavigableString(s[m.end():]))
            linked.add(U[key])
            added.append((m.group(0), key))
            if key in EXTRA and U[key] not in listed:
                edits.append(("__SOURCE__", 0, 0, U[key]))
                listed.add(U[key])
            done = True
    if added and not dry:
        out = raw
        main_at = out.index("<main")
        for text, a0, a1, url in edits:
            tag = f'<a href="{H.escape(url)}" target="_blank" rel="noopener">'
            if text == "__SOURCE__":
                label = H.escape(EXTRA[[k for k in EXTRA if U[k] == url][0]], quote=False)
                i = out.index('class="sources"', main_at)
                j = out.index("</ul>", i)
                out = out[:j] + f"<li>{tag}{label}</a></li>" + out[j:]
                continue
            variants = (lambda t: H.escape(t, quote=False), H.escape, lambda t: t,
                        lambda t: t.replace("&", "&amp;").replace("'", "&#x27;").replace("<", "&lt;").replace(">", "&gt;"),
                        lambda t: t.replace("&", "&amp;").replace("'", "&#39;").replace("<", "&lt;").replace(">", "&gt;"))
            for f in variants:
                k = out.find(f(text), main_at)
                if k != -1:
                    break
            else:
                raise SystemExit(f"cannot locate text in {path}: {text[:60]!r}")
            at = k + len(f(text[:a0]))
            mid = f(text[a0:a1])
            assert out[at:at + len(mid)] == mid, (path, mid)
            out = out[:at] + tag + mid + "</a>" + out[at + len(mid):]
        open(path, "w", encoding="utf-8").write(out)
    return added


if __name__ == "__main__":
    root = sys.argv[1]
    dry = "--dry" in sys.argv
    total = 0
    for f in sorted(glob.glob(os.path.join(root, "**/index.html"), recursive=True)):
        res = process(f, dry)
        total += len(res)
        rel = os.path.relpath(f, root)
        print(f"{rel:62s} +{len(res)}  " + "; ".join(f"{t} -> {k}" for t, k in res))
    print("total new in-text external links:", total)
