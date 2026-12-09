#!/usr/bin/env python3
"""Tâm Nhi site builder:  database.xlsx  ->  dist/  (static, SEO-ready website).

You normally never run this by hand: GitHub runs it automatically every time you
upload a new database.xlsx (see .github/workflows/deploy.yml and README.md).
"""
import datetime as dt, html, json, re, shutil, sys, unicodedata
from pathlib import Path
import openpyxl

# ───────────── SETTINGS (change only if your domain / brand changes) ─────────────
SITE_URL   = "https://www.tamnhi.com"
SITE_NAME  = "Tâm Nhi"
SITE_TITLE = "Tâm Nhi · A Library of Remarkable People"
SITE_DESC  = ("Tâm Nhi — a research library of remarkable people with detailed profiles, life stories, "
              "timelines, ideas, quotations, and source-annotated books, talks, interviews, podcasts, and documents.")
FOOTER     = "Made with love for Tâm Nhi by Daddy."
CONTACT    = "clatis@proton.me"
# ────────────────────────────────────────────────────────────────────────────────

ROOT, DIST = Path(__file__).resolve().parent, Path(__file__).resolve().parent / "dist"
TODAY = dt.date.today().isoformat()
e = lambda s: html.escape(str(s), quote=True)
WARN = []

# ───────────────────────────── helpers ─────────────────────────────
def clean(v):
    if v is None: return ""
    if isinstance(v, dt.datetime): return v.date().isoformat()
    if isinstance(v, dt.date): return v.isoformat()
    if isinstance(v, float) and v.is_integer(): return str(int(v))
    return str(v).strip()

def read(wb, name):
    if name not in wb.sheetnames:
        sys.exit(f"ERROR: sheet '{name}' is missing from database.xlsx. Never rename or delete the sheets.")
    rows = wb[name].iter_rows(values_only=True)
    head = [clean(h) for h in next(rows, [])]
    out = []
    for r in rows:
        d = {h: clean(v) for h, v in zip(head, r) if h}
        if any(d.values()): out.append(d)
    return out

def slug(s):
    s = unicodedata.normalize("NFD", s).replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def safe(u):
    u = (u or "").strip()
    return u if re.match(r"https?://", u, re.I) else ""

def splitlist(v): return [x.strip() for x in re.split(r"[;|]", v or "") if x.strip()]
def year(v):
    m = re.search(r"\d{4}", v or ""); return m.group(0) if m else ""

def life(p):
    b, d = year(p.get("born")), year(p.get("died"))
    return f"{b}–{d}" if b and d else (f"born {b}" if b else "")

def fmt_date(v):
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", v or "")
    if not m: return v or ""
    try: d = dt.date(int(m[1]), int(m[2]), int(m[3]))
    except ValueError: return v
    return f"{d:%B} {d.day}, {d.year}"

def snippet(text, limit=158):
    t = re.sub(r"\s+", " ", text or "").strip()
    if len(t) <= limit: return t
    out = ""
    for s in re.split(r"(?<=[.!?])\s+", t):
        if len(out) + len(s) + 1 > limit: break
        out = (out + " " + s).strip()
    return out or t[:limit - 1].rsplit(" ", 1)[0] + "…"

def rich(t):
    """Excel text -> HTML. Lines starting with '•' become bullet lists, other lines paragraphs."""
    out, ul = [], []
    def flush():
        nonlocal ul
        if ul: out.append("<ul>" + "".join(f"<li>{x}</li>" for x in ul) + "</ul>"); ul = []
    for line in (t or "").replace("\r", "").split("\n"):
        line = line.strip()
        if not line: continue
        if re.match(r"[•·]\s*", line): ul.append(e(re.sub(r"^[•·]\s*", "", line)))
        else: flush(); out.append(f"<p>{e(line)}</p>")
    flush()
    return "".join(out)

def intro(t):
    out = []
    for line in (t or "").split("\n"):
        if line.strip().startswith("•"): break
        if line.strip(): out.append(line.strip())
    return "\n".join(out)

def first_para(t):
    for line in (t or "").split("\n"):
        if line.strip() and not line.strip().startswith("•"): return line.strip()
    return ""

def group(rows, key="person_id"):
    g = {}
    for r in rows: g.setdefault(r.get(key, ""), []).append(r)
    return g

def num(v):
    try: return float(v)
    except (TypeError, ValueError): return 0.0

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"

# ───────────────────────── page scaffolding ─────────────────────────
def seo_head(title, desc, path, image=None, ldjson=(), noindex=False, og_type="website"):
    url, t, d = SITE_URL + path, e(title), e(desc)
    image = image or SITE_URL + "/assets/og-default.png"
    robots = "noindex,follow" if noindex else "index,follow,max-image-preview:large,max-snippet:-1"
    s = (f'<title>{t}</title>\n<meta name="description" content="{d}">\n<meta name="robots" content="{robots}">\n'
         f'<link rel="canonical" href="{e(url)}">\n<meta property="og:site_name" content="{e(SITE_NAME)}">\n'
         f'<meta property="og:type" content="{og_type}">\n<meta property="og:title" content="{t}">\n'
         f'<meta property="og:description" content="{d}">\n<meta property="og:url" content="{e(url)}">\n'
         f'<meta property="og:image" content="{e(image)}">\n<meta name="twitter:card" content="summary_large_image">\n'
         f'<meta name="twitter:title" content="{t}">\n<meta name="twitter:description" content="{d}">\n'
         f'<meta name="twitter:image" content="{e(image)}">\n')
    return s + "".join(ld(o) for o in ldjson)

ASSETS_HEAD = """<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#fbf6f8">
<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=Fraunces:opsz,wght@9..144,500;9..144,600&display=swap">
<link rel="stylesheet" href="/assets/site.css">
<script>try{var t=localStorage.getItem('tnTheme');if(t)document.documentElement.dataset.theme=t}catch(e){}</script>
"""
HEART = '<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8l1.1 1.1L12 21l7.8-7.5 1.1-1.1a5.5 5.5 0 0 0-.1-7.8Z"/></svg>'

def shell(head, body):
    return (f'<!doctype html>\n<html lang="en">\n<head>\n{ASSETS_HEAD}{head}</head>\n<body>\n'
            f'<header class="top"><div class="wrap bar"><a class="brand" href="/"><span class="mark">{HEART}</span>{e(SITE_NAME)}</a>'
            f'<nav aria-label="Main"><a href="/">Library</a><a href="/people/">All people</a></nav></div></header>\n'
            f'{body}\n<footer class="foot"><div class="wrap"><p>{e(FOOTER)}</p><p>{e(CONTACT)} | All rights reserved</p></div></footer>\n</body>\n</html>\n')

def write(path, text):
    p = DIST / path.lstrip("/"); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding="utf8")

# ───────────────────────── person page ─────────────────────────
def portrait(p, av):
    img, name = safe(p.get("image_url")), p["display_name"]
    ini = "".join(w[0] for w in name.split()[:2]).upper()
    pos = re.sub(r"[^0-9% .]", "", p.get("avatar_object_position") or "") or "50% 20%"
    if not img: return f'<div class="portrait"><span>{e(ini)}</span></div>'
    cap = ""
    if av.get("image_credit"):
        lic = re.search(r"CC BY(?:-SA)?(?: \d\.\d)?|Public domain", av.get("rights_or_license_status", ""))
        src = safe(av.get("source_page_url"))
        cap = (f'<figcaption>Photo: {e(snippet(av["image_credit"], 120))}' + (f' · {e(lic.group(0))}' if lic else "")
               + (f' · <a href="{e(src)}" rel="noopener" target="_blank">source</a>' if src else "") + "</figcaption>")
    return (f'<figure class="pf"><div class="portrait"><span>{e(ini)}</span><img src="{e(img)}" alt="Portrait of {e(name)}" '
            f'width="320" height="320" referrerpolicy="no-referrer" onerror="this.remove()" style="object-position:{e(pos)}"></div>{cap}</figure>')

def person_page(p, D, everyone):
    pid, name = p["_id"], p["display_name"]
    path = f"/people/{pid}/"
    rid = p["person_id"]          # the id exactly as typed in Excel (used to find rows in other sheets)
    secs = sorted(D["sections"].get(rid, []), key=lambda r: num(r.get("sort_order")))
    tl, vals, quotes = D["timeline"].get(rid, []), D["values"].get(rid, []), D["quotes"].get(rid, [])
    res = sorted(D["resources"].get(rid, []), key=lambda r: num(r.get("sequence")))
    av = D["avatars"].get(rid, {})
    S = []
    def add(i, title, body):
        if body: S.append((i, title, f'<section id="{i}"><h2>{e(title)}</h2>{body}</section>'))

    add("why", f"Why {name} matters", rich(p.get("why_famous")))
    if tl:
        ol = "".join(f'<li><time>{e(fmt_date(r.get("date")))}</time><div><strong>{e(r.get("title"))}</strong>'
                     + (f' <span class="tag">{e(r["category"])}</span>' if r.get("category") else "")
                     + (f'<p>{e(r["description"])}</p>' if r.get("description") else "")
                     + (f'<p class="muted">{e(r["significance"])}</p>' if r.get("significance") else "") + "</div></li>" for r in tl)
        add("story", "Life story & timeline", rich(intro(p.get("story"))) + f'<ol class="tl">{ol}</ol>')
    else:
        add("story", "Life story", rich(p.get("story")))
    add("education", "Education", rich(p.get("education_summary")))
    add("career", "Career", rich(p.get("career_summary")))
    add("organizations", "Organizations & roles", rich(p.get("organizations")))
    add("in-depth", "In depth", "".join(
        f'<article class="deep">' + (f'<p class="kicker">{e(r["section_label"])}</p>' if r.get("section_label") else "")
        + f'<h3>{e(r.get("section_title"))}</h3>{rich(r.get("content"))}'
        + (f'<p class="note">{e(r["source_note"])}</p>' if r.get("source_note") else "") + "</article>" for r in secs))
    add("ideas", "Ideas & principles", "<ul class='cards'>" + "".join(
        f'<li><strong>{e(r.get("name"))}</strong>' + (f' <span class="tag">{e(r["type"])}</span>' if r.get("type") else "")
        + f'<p>{e(r.get("description"))}</p></li>' for r in vals) + "</ul>" if vals else "")
    add("quotes", "Quotations", "".join(
        f'<blockquote><p>“{e(r.get("quote"))}”</p><footer>— {e(r.get("speaker") or name)}'
        + (f', {e(r["credit"])}' if r.get("credit") else (f' ({e(r["year"])})' if r.get("year") else ""))
        + (f'<br><span class="muted">{e(r["context"])}</span>' if r.get("context") else "")
        + (f'<br><span class="note">Attribution: {e(r["attribution_status"])}</span>' if r.get("attribution_status") else "")
        + "</footer></blockquote>" for r in quotes))
    add("legacy", "Legacy", rich(p.get("legacy")))
    if res:
        cats, html_res = {}, ""
        for r in res: cats.setdefault(r.get("category") or "Sources", []).append(r)
        for cat, items in cats.items():
            html_res += f"<h3>{e(cat)}</h3><ul class='res'>"
            for r in items:
                u, t = safe(r.get("url")), e(r.get("title") or "Untitled")
                link = f'<a href="{e(u)}" rel="noopener" target="_blank">{t}</a>' if u else t
                meta = " · ".join(x for x in [snippet(r.get("creator") or r.get("credit"), 90), r.get("year")] if x)
                html_res += (f"<li>{link}" + (f'<span class="muted"> — {e(meta)}</span>' if meta else "")
                             + (f'<p>{e(first_para(r["description"]))}</p>' if first_para(r.get("description")) else "") + "</li>")
            html_res += "</ul>"
        add("sources", "Books, talks, interviews & sources", html_res)

    mine = {x.lower() for x in splitlist(p.get("tags"))}
    rel = sorted((q for q in everyone if q is not p), key=lambda q: (-len(mine & {x.lower() for x in splitlist(q.get("tags"))}), q["display_name"]))[:4]
    if rel:
        add("related", "Related people", "<ul class='cards'>" + "".join(
            f'<li><a href="/people/{q["_id"]}/"><strong>{e(q["display_name"])}</strong></a><p>{e(snippet(q.get("one_liner"), 130))}</p></li>' for q in rel) + "</ul>")

    facts = [("Born", " · ".join(x for x in [fmt_date(p.get("born")), p.get("birthplace")] if x)),
             ("Died", fmt_date(p.get("died"))), ("Nationality", p.get("nationality")), ("Known for", p.get("fields"))]
    dl = "".join(f"<div><dt>{k}</dt><dd>{e(v)}</dd></div>" for k, v in facts if v)
    links = " ".join(f'<a class="btn" href="{e(u)}" rel="noopener" target="_blank">{l}</a>' for l, u in
                     [("Wikipedia", safe(p.get("wikipedia_url"))), ("Official website", safe(p.get("website_url")))] if u)
    chips = "".join(f'<span class="chip">{e(t)}</span>' for t in splitlist(p.get("tags"))[:12])
    toc = "".join(f'<a href="#{i}">{e(t if i != "why" else "Why they matter")}</a>' for i, t, _ in S)

    body = (f'<main class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/people/">People</a> › <span>{e(name)}</span></nav>\n'
            f'<article><header class="hero">{portrait(p, av)}<div>'
            + (f'<p class="eyebrow">{e(p["profession"])}</p>' if p.get("profession") else "")
            + f'<h1>{e(name)}</h1><p class="lead">{e(p.get("one_liner"))}</p><dl class="facts">{dl}</dl>'
            f'<p class="links">{links} <a class="btn primary" href="/#{e(pid)}">Open in the interactive library</a></p></div></header>\n'
            f'<div class="chips">{chips}</div><nav class="toc" aria-label="On this page">{toc}</nav>\n' + "\n".join(s for _, _, s in S) + "</article></main>")

    title = f"{name} ({life(p)}): Life, Ideas & Quotes | {SITE_NAME}" if life(p) else f"{name}: Life, Ideas & Quotes | {SITE_NAME}"
    desc = snippet(p.get("one_liner") or p.get("why_famous") or f"Profile of {name}.")
    img = safe(p.get("image_url")); og_img = img if img.startswith("https://upload.wikimedia.org/") else None
    person = {"@type": "Person", "@id": SITE_URL + path + "#person", "name": name, "description": desc, "url": SITE_URL + path}
    if p.get("full_name") and p["full_name"] != name: person["alternateName"] = p["full_name"]
    for k, f in (("birthDate", "born"), ("deathDate", "died")):
        if re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", p.get(f, "")): person[k] = p[f]
    if p.get("birthplace"): person["birthPlace"] = {"@type": "Place", "name": p["birthplace"]}
    if p.get("nationality"): person["nationality"] = p["nationality"]
    if p.get("profession"): person["jobTitle"] = p["profession"]
    if splitlist(p.get("fields")): person["knowsAbout"] = splitlist(p["fields"])
    if og_img: person["image"] = og_img
    same = [u for u in (safe(p.get("wikipedia_url")), safe(p.get("website_url"))) if u]
    if same: person["sameAs"] = same
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
        {"@type": "ListItem", "position": 2, "name": "People", "item": SITE_URL + "/people/"},
        {"@type": "ListItem", "position": 3, "name": name, "item": SITE_URL + path}]}
    page = {"@context": "https://schema.org", "@type": "ProfilePage", "dateModified": p["_lastmod"], "mainEntity": person}
    write(path + "index.html", shell(seo_head(title, desc, path, og_img, [page, crumbs], og_type="profile"), body))

# ───────────────────────── other pages ─────────────────────────
def people_index(people):
    items = "".join(f'<li><a href="/people/{p["_id"]}/"><strong>{e(p["display_name"])}</strong>'
                    + (f' <span class="muted">({e(life(p))})</span>' if life(p) else "") + f'</a><p>{e(snippet(p.get("one_liner"), 190))}</p></li>' for p in people)
    body = (f'<main class="wrap"><nav class="crumbs"><a href="/">Home</a> › <span>People</span></nav><h1>All people in the {e(SITE_NAME)} library</h1>'
            f'<p class="lead">{len(people)} profiles with life stories, timelines, ideas, quotations and sources.</p><ul class="cards plist">{items}</ul></main>')
    desc = f"Browse all {len(people)} profiles in the {SITE_NAME} library of remarkable people: life stories, timelines, ideas, quotations and sources."
    lst = {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"All people · {SITE_NAME}", "url": SITE_URL + "/people/",
           "mainEntity": {"@type": "ItemList", "numberOfItems": len(people), "itemListElement": [
               {"@type": "ListItem", "position": i + 1, "url": f'{SITE_URL}/people/{p["_id"]}/', "name": p["display_name"]} for i, p in enumerate(people)]}}
    write("/people/index.html", shell(seo_head(f"All people · {SITE_NAME}", desc, "/people/", ldjson=[lst]), body))

def home(people, lastmod):
    s = (ROOT / "src" / "index.html").read_text(encoding="utf8")
    s = re.sub(r"<title>.*?</title>", "", s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description"[^>]*>', "", s, count=1)
    site = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": SITE_URL + "/", "description": SITE_DESC, "inLanguage": "en"}
    coll = {"@context": "https://schema.org", "@type": "CollectionPage", "name": SITE_TITLE, "url": SITE_URL + "/", "dateModified": lastmod,
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(people), "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": f'{SITE_URL}/people/{p["_id"]}/', "name": p["display_name"]} for i, p in enumerate(people)]}}
    style = ("<style>.tn-dir{padding:34px 0 10px}.tn-dir h2{font:600 26px/1.2 Georgia,serif;margin:0 0 6px}.tn-dir p{color:var(--muted);margin:0 0 14px}"
             ".tn-dir ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}.tn-dir a{display:inline-block;padding:7px 14px;border:1px solid var(--line);"
             "border-radius:999px;background:var(--surface);font-size:13px;font-weight:600}.tn-dir a:hover{border-color:var(--accent);color:var(--accent-2)}</style>\n")
    s = s.replace("</head>", seo_head(SITE_TITLE, SITE_DESC, "/", ldjson=[site, coll]) + style + "</head>", 1)
    chips = "".join(f'<li><a href="/people/{p["_id"]}/">{e(p["display_name"])}</a></li>' for p in people)
    directory = (f'<section class="tn-dir" id="all-profiles" aria-labelledby="tn-dir-h"><div class="shell"><h2 id="tn-dir-h">Browse all profiles</h2>'
                 f'<p>{len(people)} people · <a href="/people/" style="border:0;padding:0;background:none;text-decoration:underline">see the full list with summaries</a></p><ul>{chips}</ul></div></section>\n')
    i = s.find("<footer"); assert i > 0, "src/index.html needs a <footer> element"
    write("/index.html", s[:i] + directory + s[i:])

# ───────────────────────────── main ─────────────────────────────
def main():
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir()
    wb = openpyxl.load_workbook(ROOT / "database.xlsx", read_only=True, data_only=True)
    people = [p for p in read(wb, "People") if p.get("display_name") or p.get("full_name")]
    D = {"sections": group(read(wb, "Profile Sections")), "timeline": group(read(wb, "Timeline")), "values": group(read(wb, "Values")),
         "quotes": group(read(wb, "Quotes")), "resources": group(read(wb, "Resources")),
         "avatars": {r["person_id"]: r for r in (read(wb, "Avatar Sources") if "Avatar Sources" in wb.sheetnames else []) if r.get("person_id")}}
    seen = set()
    for p in people:
        p["display_name"] = p.get("display_name") or p["full_name"]
        p["_id"] = slug(p.get("person_id", "")) or "person-" + slug(p["display_name"])
        if p["_id"] in seen: sys.exit(f"ERROR: duplicate person_id '{p['_id']}' in sheet People. Every person_id must be unique.")
        seen.add(p["_id"])
        lm = (p.get("last_researched") or p.get("last_updated") or "")[:10]
        p["_lastmod"] = lm if re.fullmatch(r"\d{4}-\d{2}-\d{2}", lm) else TODAY
        if not p.get("one_liner"): WARN.append(f"{p['_id']}: 'one_liner' is empty (used for Google snippet)")
        if not p.get("story") and not D["timeline"].get(p.get("person_id")): WARN.append(f"{p['_id']}: no story or timeline")
    for sheet in ("sections", "timeline", "values", "quotes", "resources"):
        for pid in D[sheet]:
            if pid not in {p.get("person_id") for p in people}: WARN.append(f"sheet '{sheet}': unknown person_id '{pid}' (row ignored)")
    for p in people: p["person_id"] = p.get("person_id") or p["_id"]
    people.sort(key=lambda p: slug(p["display_name"]))

    shutil.copytree(ROOT / "assets", DIST / "assets")
    shutil.copy(ROOT / "database.xlsx", DIST / "database.xlsx")      # the live app reads this file
    for f in ("CNAME",):
        if (ROOT / f).exists(): shutil.copy(ROOT / f, DIST / f)
    (DIST / ".nojekyll").write_text("")
    for p in people: person_page(p, D, people)
    lastmod = max((p["_lastmod"] for p in people), default=TODAY)
    people_index(people); home(people, lastmod)
    write("/404.html", shell(seo_head("Page not found · " + SITE_NAME, "This page does not exist.", "/404.html", noindex=True),
          '<main class="wrap"><h1>Page not found</h1><p class="lead">Sorry, we could not find that page.</p><p><a class="btn primary" href="/">Back to the library</a> '
          '<a class="btn" href="/people/">Browse all people</a></p></main>'))
    urls = [("/", lastmod), ("/people/", lastmod)] + [(f"/people/{p['_id']}/", p["_lastmod"]) for p in people]
    write("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{SITE_URL}{u}</loc><lastmod>{m}</lastmod></url>\n" for u, m in urls) + "</urlset>\n")
    write("/robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"OK  built {len(people)} profile pages + home + people index + sitemap ({len(urls)} URLs) -> dist/")
    for w in WARN: print("WARNING:", w)

if __name__ == "__main__":
    main()
