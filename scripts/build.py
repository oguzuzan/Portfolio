"""Turn data.json + content.py + img/ into the finished site in _site/.
Usage: python scripts/build.py [public address, e.g. https://name.github.io] [output folder]"""
import html, json, pathlib, re, shutil, sys
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from content import P, BIO, GOOGLE_VERIFICATION
from scenes import scene, CSS
from PIL import Image

SITE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8123").rstrip("/")
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "_site"
NAME = "Oguz Enver Uzan"
KAGGLE, LINKEDIN, MEDIUM = "https://www.kaggle.com/oguzuzan", "https://www.linkedin.com/in/oguzenveruzan/", "https://medium.com/@oguzenveruzan"
UI = dict(work="Projects", contact="Contact", cta="Let’s talk", rank="Kaggle notebook rank", score="Kaggle score", new="New",
    fresh="Projects and rank come from Kaggle. Last updated", open="Read the notebook on Kaggle", chart="Chart from the project notebook", locale="en-GB",
    title=f"{NAME} | Data scientist", all="All", vision="Vision", language="Language and audio", tabular="Tabular", experiment="Experiments")
MONTHS = "January February March April May June July August September October November December".split()
esc = lambda s: html.escape(str(s), quote=True)


def day(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


def clean(title):
    title = re.sub(r"[\U0001F000-\U0001FFFF\u2600-\u27BF\u2B00-\u2BFF\u200d\ufe0f]", "", title)
    return re.sub(r"\s+", " ", re.sub(r"\s*\|\s*", ": ", title)).strip(" :")


def guess(n):
    s = " ".join([n["title"], *n["tags"], n["source"]]).lower()
    for pattern, group in [(r"audio|voice|speech|music|nlp|text|language|llm|\brag\b|question", "language"),
                           (r"image|vision|segment|detection|satellite|diffusion|\bgan|x-ray|\bct\b|mri", "vision"),
                           (r"reinforcement|robot|simulat|causal|experiment", "experiment")]:
        if re.search(pattern, s):
            return group
    return "tabular"


def load():
    data = json.loads((ROOT / "data.json").read_text("utf-8"))
    now = date.fromisoformat(data["updated"])
    for n in data["notebooks"]:
        c = P.get(n["slug"], {})
        n["group"], n["big"] = c.get("group") or guess(n), c.get("big", 99)
        n["credit"] = c.get("credit")
        about = n.get("about", "")
        auto = [clean(n["title"]), about[:120].rsplit(" ", 1)[0] + "…" if len(about) > 120 else about, "", about]
        n["text"] = c.get("text", auto)
        n["fresh"] = (now - date.fromisoformat(n["created"])).days < 30
    data["notebooks"].sort(key=lambda n: n["created"], reverse=True)
    data["notebooks"].sort(key=lambda n: n["big"])
    return data


def size(name):
    with Image.open(ROOT / "img" / name) as im:
        return f'width="{im.width}" height="{im.height}"'


def cover(n):
    bg, svg = scene(n["slug"], n["group"])
    return f'<div class="cover" style="--mat:{bg}">{svg}%s</div>'


def figure(n, up, f, k):
    img = f'<img src="{up}img/{f}" {size(f)} loading="lazy" decoding="async" alt="{esc(n["text"][0])}: {esc(UI["chart"].lower())} {k}">'
    if f == n.get("cover") and n.get("still"):  # animated figure: standing version for reduced motion
        return f'<picture><source media="(prefers-reduced-motion:reduce)" srcset="{up}img/{n["still"]}">{img}</picture>'
    return img


def facts(n):
    u = UI
    score = f'{n["score"]:.3f}'.rstrip("0") if n.get("score") else ""
    return ", ".join(filter(None, [u[n["group"]], n["created"][:4], f'{u["score"]} {score}' if score else ""]))


path = lambda slug="": f"projects/{slug}/" if slug else ""


def page(slug, title, desc, body, ld, image, home=False):
    here, up = path(slug), "../" * path(slug).count("/")
    verify = f'<meta name="google-site-verification" content="{esc(GOOGLE_VERIFICATION)}">\n' if GOOGLE_VERIFICATION and home else ""
    ld = json.dumps(ld, ensure_ascii=False).replace("</", "<" + chr(92) + "/")
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="{NAME}">
<meta name="robots" content="index,follow,max-image-preview:large">
{verify}<link rel="canonical" href="{SITE}/{here}">
<meta property="og:type" content="{'website' if home else 'article'}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}/{here}">
<meta property="og:image" content="{SITE}/img/{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%231c3cff'/%3E%3Cpath d='M5 22l8-3 5 2 8-13' fill='none' stroke='%23ffd60a' stroke-width='4' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400..900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}style.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
{body}
<script src="{up}app.js"></script>
</body>
</html>
'''
    f = OUT / here / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out, encoding="utf-8", newline="\n")


def footer(u, extra=""):
    return f'''<footer id="contact"><div class="in">
<h2>{u["cta"]}</h2>
<div class="links"><a href="{LINKEDIN}">LinkedIn</a><a href="{KAGGLE}">Kaggle</a><a href="{MEDIUM}">Medium</a></div>
{extra}</div></footer>'''


def home(data):
    u, items, up = UI, data["notebooks"], "../" * path().count("/")
    k, words = 0, []
    for w in ["Oguz Enver", "Uzan"]:
        s = ""
        for ch in w:
            s += " " if ch == " " else f'<i style="--i:{k}">{ch}</i>'
            k += 1
        words.append(f'<span aria-hidden="true">{s}</span>')
    cards = ""
    for i, n in enumerate(items):
        t, say, res = n["text"][:3]
        badge = f'<span class="new">{u["new"]}</span>' if n["fresh"] else ""
        cards += (f'<a class="card{" big" if n["big"] < 99 else ""}" data-g="{n["group"]}" href="{up}{path(n["slug"])}" style="view-transition-name:p{i}">'
                  + cover(n).replace("%s", badge) + f'<div class="txt"><h3><span>{esc(t)}</span></h3>'
                  + (f'<p class="say">{esc(say)}</p>' if say else "") + f'<p class="{"res" if res else "meta"}">{esc(res or facts(n))}</p></div></a>\n')
    chips = "".join(f'<button type="button" data-f="{g}" aria-pressed="{"true" if g == "all" else "false"}">{u[g]}</button>' for g in ["all", "vision", "language", "tabular", "experiment"])
    rank = json.dumps({"history": data["history"], "label": u["rank"], "locale": u["locale"]}, ensure_ascii=False)
    body = f'''<header id="hero">
<div class="in"><nav><a href="#work">{u["work"]}</a><a href="#contact">{u["contact"]}</a></nav></div>
<div class="in intro">
<h1 aria-label="{NAME}">{"".join(words)}</h1>
<p>{esc(BIO)}</p>
<div class="links"><a href="{KAGGLE}">Kaggle</a><a href="{LINKEDIN}">LinkedIn</a></div>
</div>
<svg id="climb" aria-hidden="true"><path id="land" fill="var(--bg)"/><path id="ridge" fill="none" stroke="#ffd60a" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/><circle id="halo" r="20" fill="#ffd60a" opacity=".3"/><circle id="dot" r="9" fill="#ffd60a"/></svg>
<div id="tag"><b>{data["rank"]}</b><span>{u["rank"]}</span></div>
</header>
<main id="work" class="in">
<div class="top"><h2>{u["work"]}<sup>{len(items)}</sup></h2><div id="filters" hidden>{chips}</div></div>
<div id="grid">
{cards}</div>
</main>
{footer(u, f'<p>{u["fresh"]}: {day(data["updated"])}.</p>')}
<script type="application/json" id="rank">{rank}</script>'''
    ld = {"@context": "https://schema.org", "@type": "ProfilePage", "inLanguage": "en", "dateModified": data["updated"],
          "mainEntity": {"@type": "Person", "name": NAME, "jobTitle": "Data Scientist", "url": f"{SITE}/", "description": BIO,
                         "address": {"@type": "PostalAddress", "addressLocality": "Warsaw", "addressCountry": "PL"}, "sameAs": [KAGGLE, LINKEDIN, MEDIUM]},
          "hasPart": [{"@type": "CreativeWork", "name": n["text"][0], "url": f"{SITE}/{path(n['slug'])}"} for n in items]}
    page("", u["title"], BIO, body, ld, next(n["cover"] for n in items if n.get("cover")), True)


def project(data, i):
    items, u = data["notebooks"], UI
    n, prev, nxt = items[i], items[i - 1], items[(i + 1) % len(items)]
    slug, up = n["slug"], "../" * path(n["slug"]).count("/")
    t, say, res, text = n["text"]
    link = lambda m: f'<a href="{up}{path(m["slug"])}">{esc(m["text"][0])}</a>'
    figs = "".join(figure(n, up, f, k) for k, f in enumerate(filter(None, [n.get("cover"), *n.get("more", [])]), 1))
    body = f'''<div class="bar"><div class="in">
<nav><a href="{up}{path() or "./"}">{NAME}</a><a href="{up}{path()}#work">{u["work"]}</a></nav>
<div class="lead"><h1>{esc(t)}</h1><p>{esc(say)}</p></div>
</div></div>
<main class="in">
<div class="shot">{cover(n).replace("%s", "")}</div>
<div class="body"><div>{f"<strong>{esc(res)}</strong>" if res else ""}<p class="meta">{esc(facts(n))}</p></div>
<div><p>{esc(text)}</p>{f'<p class="meta">{esc(n["credit"])}</p>' if n["credit"] else ""}<a class="go" href="https://www.kaggle.com/code/oguzuzan/{slug}">{u["open"]}</a></div></div>
{f'<div class="figs">{figs}</div>' if figs else ""}
<div class="next">{link(prev)}{link(nxt)}</div>
</main>
{footer(u)}'''
    desc = text if len(text) <= 158 else text[:157].rsplit(" ", 1)[0].rstrip(".,") + "…"
    img = n.get("cover") or next(m["cover"] for m in items if m.get("cover"))
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": t, "description": say or desc, "inLanguage": "en", "datePublished": n["created"], "dateModified": n["updated"],
           "url": f"{SITE}/{path(slug)}", "image": f"{SITE}/img/{img}", "author": {"@type": "Person", "name": NAME, "url": f"{SITE}/"},
           "isBasedOn": f"https://www.kaggle.com/code/oguzuzan/{slug}"},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": NAME, "item": f"{SITE}/{path()}"}, {"@type": "ListItem", "position": 2, "name": t}]}]
    page(slug, f"{t} | {NAME}", desc, body, ld, img)


def main():
    data = load()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "img", OUT / "img")
    shutil.copy(ROOT / "app.js", OUT)
    (OUT / "style.css").write_text((ROOT / "style.css").read_text("utf-8") + CSS, encoding="utf-8")
    urls = [("", data["updated"])] + [(n["slug"], n["updated"]) for n in data["notebooks"]]
    home(data)
    for i in range(len(data["notebooks"])):
        project(data, i)
    rows = ""
    for slug, mod in urls:
        rows += f"<url><loc>{SITE}/{path(slug)}</loc><lastmod>{mod}</lastmod></url>\n"
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print(f"built {len(urls)} pages for {SITE}")


main()
