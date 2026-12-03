"""Builds the site from src/ into the repository root (or --out).

    python3 build.py                       # main site, indexed by search engines
    python3 build.py --site https://skoutstudio.github.io/Presidential-Group-Demo/ \
                     --noindex --out ../presidential-group-demo

Output: index.html, one folder per residence (lemnos-residences/, sotiris-hotel/, beach-villa/,
sea-view/), 404.html, sitemap.xml, robots.txt, assets/ (map textures, icons, share images).
Photos are read from photos/ (JPEG plus -800.webp and -1600.webp next to each).
"""
import argparse, base64, datetime, html, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
DEFAULT_SITE = "https://skoutstudio.github.io/Presidential-Group/"


def esc(s):
    return html.escape(s, quote=True)


def map_textures(out):
    """Write the inlined map textures to assets/map/ and return the same JSON with file paths."""
    hf = json.loads((SRC / "map-textures.json").read_text(encoding="utf-8"))
    d = out / "assets" / "map"
    d.mkdir(parents=True, exist_ok=True)
    for k, v in list(hf.items()):
        if isinstance(v, str) and v.startswith("data:"):
            mime, b64 = v[5:].split(";base64,")
            ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}[mime]
            (d / f"{k}.{ext}").write_bytes(base64.b64decode(b64))
            hf[k] = f"assets/map/{k}.{ext}"
    return json.dumps(hf, ensure_ascii=False)


def icons_and_share_images(out, seo):
    from PIL import Image, ImageDraw
    a = out / "assets"
    a.mkdir(exist_ok=True)
    (a / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<circle cx="32" cy="32" r="32" fill="#0b1f36"/>'
        '<path d="M14 27c6-6 12-6 18 0s12 6 18 0M14 37c6-6 12-6 18 0s12 6 18 0" fill="none" '
        'stroke="#c9a45f" stroke-width="3.4" stroke-linecap="round"/></svg>', encoding="utf-8")
    for size, name in [(180, "apple-touch-icon.png"), (32, "favicon-32.png"), (512, "icon-512.png")]:
        k = 4
        im = Image.new("RGBA", (size * k, size * k), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([0, 0, size * k - 1, size * k - 1], fill="#0b1f36")
        s = size * k / 64
        for y in (27, 37):
            pts = []
            for i in range(0, 37):
                x = 14 + i
                t = (x - 14) / 18
                import math
                pts.append((x * s, (y - 3 * math.sin(t * math.pi)) * s))
            d.line(pts, fill="#c9a45f", width=max(2, int(3.4 * s)), joint="curve")
        im.resize((size, size), Image.LANCZOS).save(a / name)
    # 1200x630 share images (Facebook, WhatsApp, Viber, Messenger, X)
    og = a / "og"
    og.mkdir(exist_ok=True)
    pages = [("home", seo["home"]["image"])] + [
        (slug, json.loads((SRC / "assets.json").read_text(encoding="utf-8"))["HERO"][p["id"]])
        for slug, p in seo["pages"].items()]
    for slug, img in pages:
        im = Image.open(ROOT / "photos" / img).convert("RGB")
        w, h = im.size
        tw, th = 1200, 630
        sc = max(tw / w, th / h)
        im = im.resize((round(w * sc), round(h * sc)), Image.LANCZOS)
        l, t = (im.width - tw) // 2, (im.height - th) // 2
        im.crop((l, t, l + tw, t + th)).save(og / f"{slug}.jpg", quality=82, optimize=True, progressive=True)


def jsonld(seo, site, slug=None):
    org = {
        "@type": "Organization", "@id": site + "#org", "name": seo["brand"], "url": site,
        "logo": site + "assets/icon-512.png",
        "contactPoint": [{"@type": "ContactPoint", "telephone": t, "contactType": "reservations",
                          "areaServed": "GR", "availableLanguage": ["el", "en"]} for t in seo["phones"]],
    }

    def lodging(s, p):
        assets = json.loads((SRC / "assets.json").read_text(encoding="utf-8"))
        photos = [site + "photos/" + f for f in assets["GAL"][p["id"]][:8]]
        return {
            "@type": p["type"], "@id": site + s + "/#lodging", "name": p["name"],
            "description": p["description"], "url": site + s + "/", "image": photos,
            "telephone": p.get("telephone", seo["phone"]),
            "address": {"@type": "PostalAddress", "streetAddress": p["street"],
                        "addressLocality": p["locality"], "addressRegion": p["region"],
                        "postalCode": p["postal"], "addressCountry": "GR"},
            "geo": {"@type": "GeoCoordinates", "latitude": p["lat"], "longitude": p["lon"]},
            "hasMap": f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lon']}",
            "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": a, "value": True}
                               for a in p["amenities"]],
            "sameAs": [p["booking"]],
            "parentOrganization": {"@id": site + "#org"},
        }

    if slug:
        p = seo["pages"][slug]
        graph = [org, lodging(slug, p), {
            "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": seo["brand"], "item": site},
                {"@type": "ListItem", "position": 2, "name": p["name"], "item": site + slug + "/"}]}]
    else:
        graph = [org, {"@type": "WebSite", "@id": site + "#site", "url": site, "name": seo["brand"],
                       "inLanguage": "el", "publisher": {"@id": site + "#org"}}]
        graph += [lodging(s, p) for s, p in seo["pages"].items()]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def head(seo, site, slug, noindex, base_path):
    d = seo["pages"][slug] if slug else seo["home"]
    url = site + (slug + "/" if slug else "")
    img = site + f"assets/og/{slug or 'home'}.jpg"
    robots = "noindex, nofollow" if noindex else "index, follow, max-image-preview:large"
    return f"""<!doctype html>
<html lang="el">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(d['title'])}</title>
<meta name="description" content="{esc(d['description'])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}" data-site="{site}">
<meta name="theme-color" content="#0b1f36">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(seo['brand'])}">
<meta property="og:locale" content="el_GR">
<meta property="og:title" content="{esc(d['title'])}">
<meta property="og:description" content="{esc(d['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{base_path}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{base_path}assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{base_path}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<script type="application/ld+json">{jsonld(seo, site, slug)}</script>
<style>html,body{{margin:0}}img{{max-width:100%}}[hidden]{{display:none!important}}</style>
</head>
<body>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=DEFAULT_SITE, help="public address of the site, ending in /")
    ap.add_argument("--noindex", action="store_true", help="ask search engines not to list it (demo copies)")
    ap.add_argument("--out", default=str(ROOT), help="output folder")
    args = ap.parse_args()
    site = args.site if args.site.endswith("/") else args.site + "/"
    out = Path(args.out).resolve()
    base_path = re.sub(r"^https?://[^/]+", "", site)          # e.g. /Presidential-Group/
    seo = json.loads((SRC / "seo.json").read_text(encoding="utf-8"))

    if out != ROOT.resolve():
        if (out / "photos").exists():
            shutil.rmtree(out / "photos")
        shutil.copytree(ROOT / "photos", out / "photos")

    hf = map_textures(out)
    icons_and_share_images(out, seo)
    page = (SRC / "template.html").read_text(encoding="utf-8")
    page = (page.replace("__ASSETS__", (SRC / "assets.json").read_text(encoding="utf-8"))
                .replace("__ISLANDS__", (SRC / "islands.json").read_text(encoding="utf-8"))
                .replace("__HF__", hf)
                .replace("__SEO__", json.dumps(seo, ensure_ascii=False))
                .replace("__PATHMODE__", "true")
                .replace("__MAPV__", "B"))
    page = page.replace('<link rel="preconnect" href="https://fonts.googleapis.com">\n', "", 1)

    (out / "index.html").write_text(head(seo, site, None, args.noindex, base_path) + page + "\n</body>\n</html>\n", encoding="utf-8")
    for slug in seo["pages"]:
        body = page
        pre = SRC / "prerender" / f"{slug}.html"
        if pre.exists():                                     # the residence page as static HTML
            frag = pre.read_text(encoding="utf-8").replace("/Presidential-Group/", base_path)
            body = (body.replace('<main lang="el" id="home">', '<main lang="el" id="home" hidden>', 1)
                        .replace('<main lang="el" id="prop" hidden></main>', f'<main lang="el" id="prop">{frag}</main>', 1))
        (out / slug).mkdir(exist_ok=True)
        (out / slug / "index.html").write_text(head(seo, site, slug, args.noindex, base_path) + body + "\n</body>\n</html>\n", encoding="utf-8")

    (out / "404.html").write_text(f"""<!doctype html><html lang="el"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Η σελίδα δεν βρέθηκε · {esc(seo['brand'])}</title>
<meta name="robots" content="noindex"><link rel="icon" href="{base_path}assets/favicon.svg" type="image/svg+xml">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#0b1f36;color:#fbf8f2;font:16px/1.6 system-ui,sans-serif;text-align:center;padding:24px}}
a{{color:#e7d3a4}}h1{{font-weight:400;font-size:40px;margin:0 0 12px}}</style></head>
<body><div><h1>Η σελίδα δεν βρέθηκε</h1><p><a href="{base_path}">Αρχική σελίδα Presidential Group</a></p>
<p>{''.join(f'<a href="{base_path}{s}/">{esc(p["name"])}</a><br>' for s, p in seo['pages'].items())}</p></div></body></html>
""", encoding="utf-8")

    today = datetime.date.today().isoformat()
    if args.noindex:
        (out / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
        if (out / "sitemap.xml").exists():
            (out / "sitemap.xml").unlink()
    else:
        urls = [site] + [site + s + "/" for s in seo["pages"]]
        (out / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
            + "</urlset>\n", encoding="utf-8")
        (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site}sitemap.xml\n", encoding="utf-8")
    print("built", out, "site", site, "noindex" if args.noindex else "indexed")


if __name__ == "__main__":
    main()
