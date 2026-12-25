"""Refresh data.json and img/ from the public Kaggle profile: notebooks, rank, and charts for new projects.

Uses the same public endpoints the Kaggle profile page calls, so no key is needed.
They are undocumented and may change. On any failure the previous data stays in place.
Needs: pip install pillow beautifulsoup4
"""
import base64, http.cookiejar, io, json, pathlib, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from bs4 import BeautifulSoup
from PIL import Image, ImageChops

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from content import P

USER, USER_ID = "oguzuzan", 18266207
OUT, IMG = ROOT / "data.json", ROOT / "img"
BASE = "https://www.kaggle.com"

jar = http.cookiejar.CookieJar()
web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
web.addheaders = [("User-Agent", "Mozilla/5.0 (portfolio-updater)")]


def call(method, body):
    token = next((c.value for c in jar if c.name == "XSRF-TOKEN"), "")
    req = urllib.request.Request(
        f"{BASE}/api/i/{method}", json.dumps(body).encode(),
        {"Content-Type": "application/json", "X-XSRF-TOKEN": urllib.parse.unquote(token)})
    return json.load(web.open(req, timeout=40))


def notebooks():
    docs, page = [], ""
    while True:
        r = call("search.SearchContentService/ListSearchContent", {
            "pageToken": page, "pageSize": 20, "skip": 0,
            "canonicalOrderBy": "LIST_SEARCH_CONTENT_ORDER_BY_VOTES",
            "filters": {"query": "", "documentTypes": ["KERNEL"], "listType": "LIST_TYPE_USER_PROFILE",
                        "privacy": "PUBLIC", "ownerType": "OWNER_TYPE_UNSPECIFIED", "tagIds": [],
                        "competitionIds": [], "sharedViaGroups": [], "ownerUserId": USER_ID}})
        docs += r.get("documents", [])
        page = r.get("nextPageToken", "")
        if not page or not r.get("documents"):
            break
    seen = {d["slug"]: {
        "slug": d["slug"], "title": d["title"], "created": d["createTime"][:10], "updated": d["updateTime"][:10],
        "votes": d.get("votes", 0), "tags": [t["name"] for t in d.get("tags", [])],
        "source": d.get("subtitle", ""),
        "score": d.get("kernelDocument", {}).get("bestPublicScore"),
    } for d in docs if not d.get("isPrivate")}
    return sorted(seen.values(), key=lambda n: n["created"], reverse=True)


def flat(im):
    im = im.convert("RGBA")
    bg = Image.new("RGBA", im.size, "white")
    bg.alpha_composite(im)
    return bg.convert("RGB")


def figures(soup, url):
    """Images the notebook itself produced, in order. Pictures linked from its text are skipped."""
    tags = [i for i in soup.select("img") if not i.find_parent(class_=re.compile("RenderedMarkdown|text_cell_render"))]

    def load(tag):
        try:
            src = tag.get("src", "")
            if src.startswith("data:image"):
                raw = base64.b64decode(src.split(",", 1)[1])
            else:
                full = urllib.parse.urljoin(url, src)
                if urllib.parse.urlsplit(full).hostname != "www.kaggleusercontent.com":
                    return None
                raw = web.open(full, timeout=60).read()
            im = Image.open(io.BytesIO(raw))
            im.load()
            return im if im.width >= 300 else None
        except Exception:
            return None
    with ThreadPoolExecutor(6) as pool:
        return [f for f in pool.map(load, tags) if f]


def trim(im):
    box = ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((0, 0)))).getbbox()
    return im.crop(box) if box else im


def save(im, name, width):
    im = im.copy()
    im.thumbnail((width, width))
    im.save(IMG / name, "WEBP", quality=84, method=5)


def tiles(figs, spec, cols):
    parts = [flat(figs[s]) if isinstance(s, int) else flat(figs[s[0]]).crop(s[1:]) for s in spec]
    if len(parts) == 1:
        return trim(parts[0])
    w = 420 if cols > 1 else 1100
    h = round(w * parts[0].height / parts[0].width)
    rows = -(-len(parts) // cols)
    out = Image.new("RGB", (cols * w + (cols - 1) * 8, rows * h + (rows - 1) * 8), "#0b0e1a")
    for i, p in enumerate(parts):
        out.paste(p.resize((w, h), Image.LANCZOS), (i % cols * (w + 8), i // cols * (h + 8)))
    return out


def pick(figs):
    """For a new project: the first readable figure with a card-friendly shape."""
    good = [i for i, f in enumerate(figs) if f.width >= 550 and 1.1 <= f.width / f.height <= 2.3]
    return good[0] if good else 0


def illustrate(item, old):
    slug, c = item["slug"], P.get(item["slug"], {})
    item.update({k: old[k] for k in ("cover", "still", "more", "about") if k in old})
    if "more" in item:  # already illustrated on an earlier run
        return
    r = call("kernels.LegacyKernelsService/GetKernelViewModel", {"authorUserName": USER, "kernelSlug": slug})
    url = r["kernelRun"]["renderedOutputUrl"]
    soup = BeautifulSoup(web.open(url, timeout=60).read().decode("utf-8", "replace"), "html.parser")
    text = [p.get_text(" ", strip=True) for p in soup.select(".jp-RenderedMarkdown p, .text_cell_render p")]
    item["about"] = next((t[:300].rsplit(" ", 1)[0] + "…" if len(t) > 300 else t for t in text if len(t) > 70), "")
    figs = figures(soup, url)
    cover = c["cover"] if "cover" in c else (pick(figs) if figs else None)
    if cover is not None and figs:
        name = f"{slug}.webp"
        if c.get("animated"):
            gif, frames, times = figs[cover], [], []
            for i in range(0, gif.n_frames, 2):
                gif.seek(i)
                f = flat(gif)
                f.thumbnail((720, 720))
                frames.append(f)
                times.append(max(60, gif.info.get("duration", 60) * 2))
            frames[0].save(IMG / name, "WEBP", save_all=True, append_images=frames[1:], duration=times, loop=0, quality=72)
            save(trim(flat(figs[c["still"]])), f"{slug}-still.webp", 1200)
            item["still"] = f"{slug}-still.webp"
        elif isinstance(cover, list):
            save(tiles(figs, cover, c.get("cols", 3)), name, 1200)
        else:
            save(trim(flat(figs[cover])), name, 1200)
        item["cover"] = name
    item["more"] = []
    extra = c["more"] if "more" in c else [i for i in range(len(figs)) if i != cover and figs[i].width >= 700][:2]
    for n, i in enumerate(extra, 1):
        if i < len(figs):
            save(trim(flat(figs[i])), f"{slug}-{n}.webp", 1500)
            item["more"].append(f"{slug}-{n}.webp")
    print("illustrated", slug)


def main():
    IMG.mkdir(exist_ok=True)
    old = {n["slug"]: n for n in json.loads(OUT.read_text("utf-8"))["notebooks"]} if OUT.exists() else {}
    web.open(f"{BASE}/{USER}", timeout=40).read()  # sets the anonymous session cookie
    items = notebooks()
    ranks = [[p["achievementTime"][:10], p["kernelsRanking"]]
             for p in call("users.RankingService/GetUserRankingHistory", {"userId": USER_ID})["rankingPositions"]
             if p.get("kernelsRanking")]
    if not items or not ranks:
        raise RuntimeError("Kaggle returned an empty list")

    def safe(item):
        try:
            illustrate(item, old.get(item["slug"], {}))
        except Exception as e:  # one bad notebook must not block the rest; retried on the next run
            print(f"::warning::no charts for {item['slug']}: {e!r}")
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(safe, items))
    data = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "rank": ranks[-1][1],
            # weekly points keep the file small; the latest day is always included
            "history": ranks[-1::-7][::-1], "notebooks": items}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(items)} notebooks, rank {data['rank']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"::warning::Kaggle update failed, keeping previous data: {e!r}")
        sys.exit(0 if OUT.exists() else 1)
