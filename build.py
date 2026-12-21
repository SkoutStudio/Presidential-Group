"""Builds the site from src/ into the repository root (or --out).

    python3 build.py                       # main site, indexed by search engines
    python3 build.py --site https://skoutstudio.github.io/Presidential-Group-Demo/ \
                     --noindex --out ../presidential-group-demo

Output: index.html, one folder per residence (lemnos-residences/, sotiris-hotel/, beach-villa/,
sea-view/), the same in English under en/ (text from src/i18n/), travel guides (lemnos/, lesvos/, from src/guides.json; off while GUIDES_ENABLED is False), the Beach Villa ad page (villa-gera/, from src/campaign.json, via campaign.py), 404.html, sitemap.xml, robots.txt, assets/ (map textures, icons, share images).
Photos are read from photos/ (JPEG plus -800, -1600 and -2400 WebP next to each; the 2400 files come from the full-size originals).
"""
import argparse, base64, datetime, html, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).parent
GUIDES_ENABLED = False   # travel guides (src/guides.json) are off for now; set True to publish lemnos/ and lesvos/ again
SRC = ROOT / "src"
DEFAULT_SITE = "https://skoutstudio.github.io/Presidential-Group/"
MAIN_SITE = "https://presidentialgroup.gr/"   # the real domain: copies elsewhere (GitHub Pages) point search engines and visitors here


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
    camp = json.loads((SRC / "campaign.json").read_text(encoding="utf-8"))
    pages.append((camp["path"], camp["hero"]))
    if GUIDES_ENABLED:
        pages += [(k, g["hero"]) for k, g in json.loads((SRC / "guides.json").read_text(encoding="utf-8")).items()]
    for slug, img in pages:
        im = Image.open(ROOT / "photos" / img).convert("RGB")
        w, h = im.size
        tw, th = 1200, 630
        sc = max(tw / w, th / h)
        im = im.resize((round(w * sc), round(h * sc)), Image.LANCZOS)
        l, t = (im.width - tw) // 2, (im.height - th) // 2
        im.crop((l, t, l + tw, t + th)).save(og / f"{slug}.jpg", quality=82, optimize=True, progressive=True)


def jsonld(seo, site, slug=None, lang="el"):
    page_site = site + LANG_DIR[lang]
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
            "@type": p["type"], "@id": page_site + s + "/#lodging", "name": p["name"],
            "description": p["description"], "url": page_site + s + "/", "image": photos,
            "telephone": p.get("telephone", seo["phone"]),
            "address": {"@type": "PostalAddress", "streetAddress": p["street"],
                        "addressLocality": p["locality"], "addressRegion": p["region"],
                        "postalCode": p["postal"], "addressCountry": "GR"},
            "geo": {"@type": "GeoCoordinates", "latitude": p["lat"], "longitude": p["lon"]},
            "hasMap": p.get("map") or f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lon']}",
            "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": a, "value": True}
                               for a in p["amenities"]],
            "sameAs": [p["booking"]] + ([p["instagram"]] if p.get("instagram") else []),
            "parentOrganization": {"@id": site + "#org"},
        }

    if slug:
        p = seo["pages"][slug]
        graph = [org, lodging(slug, p), {
            "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": seo["brand"], "item": page_site},
                {"@type": "ListItem", "position": 2, "name": p["name"], "item": page_site + slug + "/"}]}]
    else:
        graph = [org, {"@type": "WebSite", "@id": page_site + "#site", "url": page_site, "name": seo["brand"],
                       "inLanguage": lang, "publisher": {"@id": site + "#org"}}]
        graph += [lodging(s, p) for s, p in seo["pages"].items()]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


LANG_DIR = {"el": "", "en": "en/"}
LOCALE = {"el": "el_GR", "en": "en_GB"}


def head(seo, site, slug, noindex, base_path, lang="el"):
    d = seo["pages"][slug] if slug else seo["home"]
    tail = slug + "/" if slug else ""
    page_site = site + LANG_DIR[lang]
    url = page_site + tail
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{site}{p}{tail}">\n' for l, p in LANG_DIR.items())
    alts += f'<link rel="alternate" hreflang="x-default" href="{site}{tail}">\n'
    other = [l for l in LANG_DIR if l != lang][0]
    img = site + f"assets/og/{slug or 'home'}.jpg"
    robots = "noindex, nofollow" if noindex else "index, follow, max-image-preview:large"
    mirror = ""
    if not noindex and site != MAIN_SITE:                   # a copy of the live site: canonical + redirect to the domain
        url = MAIN_SITE + LANG_DIR[lang] + tail
        mirror = (f'<script>if(/\\.github\\.io$/.test(location.hostname))location.replace({json.dumps(MAIN_SITE)}'
                  f'+location.pathname.replace({json.dumps(base_path)},"")+location.search+location.hash)</script>\n')
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(d['title'])}</title>
<meta name="description" content="{esc(d['description'])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}" data-site="{page_site}">
{mirror}{alts}
<meta name="theme-color" content="#0b1f36">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(seo['brand'])}">
<meta property="og:locale" content="{LOCALE[lang]}">
<meta property="og:locale:alternate" content="{LOCALE[other]}">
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
<script type="application/ld+json">{jsonld(seo, site, slug, lang)}</script>
<style>html,body{{margin:0}}img{{max-width:100%}}[hidden]{{display:none!important}}</style>
</head>
<body>
"""


GUIDE_CSS = """
:root{--navy:#0b1f36;--gold:#c9a45f;--gold-soft:#e7d3a4;--cream:#f3eee5;--ink:#0f2238;--muted:#5d6b7b;--pale:#a9b6c3;--white:#fbf8f2;
--display:'Noto Serif Display',Georgia,serif;--sans:'Manrope',system-ui,-apple-system,'Segoe UI',sans-serif}
*{box-sizing:border-box}
body{background:var(--cream);color:var(--ink);font:16px/1.7 var(--sans);-webkit-font-smoothing:antialiased}
a{color:inherit}
.d{font-family:var(--display);font-stretch:62.5%;font-weight:400;text-transform:uppercase;line-height:.95;letter-spacing:.005em}
.lbl{display:block;font-size:10px;letter-spacing:.36em;text-transform:uppercase;font-weight:700;color:var(--gold)}
.bar{position:absolute;top:0;left:0;right:0;z-index:5;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:18px max(5vw,16px);color:var(--white)}
.bar .logo{font-family:var(--display);font-stretch:62.5%;text-transform:uppercase;font-size:22px;letter-spacing:.06em;text-decoration:none}
.bar nav{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.bar nav a{font-size:10px;letter-spacing:.22em;text-transform:uppercase;font-weight:700;text-decoration:none;padding:9px 14px;border-radius:999px;border:1px solid rgba(251,248,242,.35)}
.bar nav a[aria-current]{background:var(--gold);border-color:var(--gold);color:var(--navy)}
.hero{position:relative;min-height:min(88vh,760px);display:flex;align-items:flex-end;color:var(--white);background:var(--navy);overflow:hidden}
.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,31,54,.55) 0%,rgba(11,31,54,.05) 35%,rgba(11,31,54,.82) 100%)}
.hero .in{position:relative;z-index:1;max-width:1200px;width:100%;margin:0 auto;padding:120px max(5vw,16px) clamp(40px,8vh,80px)}
.crumb{font-size:12px;color:var(--gold-soft);margin-bottom:18px}
.crumb a{text-decoration:none;border-bottom:1px solid rgba(231,211,164,.4)}
.hero h1{font-size:clamp(64px,13vw,170px);margin:.1em 0 .15em}
.hero p{max-width:640px;font-size:clamp(16px,1.6vw,19px);line-height:1.65;color:#e9eef3;margin:0}
.toc{position:sticky;top:0;z-index:4;background:rgba(243,238,229,.94);backdrop-filter:blur(8px);border-bottom:1px solid rgba(15,34,56,.1)}
.toc .in{max-width:1200px;margin:0 auto;padding:12px max(5vw,16px);display:flex;gap:8px;overflow-x:auto;scrollbar-width:none}
.toc a{flex:none;font-size:10.5px;letter-spacing:.18em;text-transform:uppercase;font-weight:700;text-decoration:none;padding:9px 14px;border-radius:999px;background:#fff;color:var(--ink)}
main .lbl{color:#7d5f27}
main section{max-width:1200px;margin:0 auto;padding:clamp(56px,9vh,96px) max(5vw,16px) 0;scroll-margin-top:64px}
main h2{font-size:clamp(40px,6vw,72px);margin:.25em 0 .5em;color:var(--navy)}
.prose{max-width:760px;font-size:17px;color:#24364b;margin:0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;list-style:none;padding:0;margin:0}
.grid li{background:#fff;border-radius:18px;padding:24px 24px 22px;box-shadow:0 1px 0 rgba(15,34,56,.06)}
.grid h3{font-family:var(--display);font-stretch:62.5%;font-weight:500;text-transform:uppercase;font-size:25px;line-height:1.05;margin:0 0 8px;color:var(--navy)}
.grid p{margin:0;font-size:15px;color:#3a4a5c}
.note{font-size:13.5px;color:var(--muted);margin:16px 0 0}
.map{margin-top:8px;border-radius:22px;overflow:hidden;background:#cdd9e3;aspect-ratio:16/9;max-height:560px;width:100%}
.map iframe{width:100%;height:100%;border:0;display:block}
.stays{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:22px}
.stay{background:var(--navy);color:var(--white);border-radius:22px;overflow:hidden;display:flex;flex-direction:column}
.stay img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block}
.stay .tx{padding:22px 24px 26px;display:flex;flex-direction:column;gap:10px;flex:1}
.stay h3{font-family:var(--display);font-stretch:62.5%;font-weight:400;text-transform:uppercase;font-size:30px;line-height:1;margin:0}
.stay p{margin:0;color:#d5dde6;font-size:15px}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto;padding-top:8px}
.pill{display:inline-block;font-size:10.5px;letter-spacing:.2em;text-transform:uppercase;font-weight:700;text-decoration:none;padding:12px 18px;border-radius:999px;background:var(--gold);color:var(--navy)}
.pill.o{background:transparent;color:var(--white);border:1px solid rgba(251,248,242,.45)}
.cta{max-width:1200px;margin:clamp(64px,10vh,110px) auto 0;padding:0 max(5vw,16px)}
.cta .box{background:var(--navy);color:var(--white);border-radius:26px;padding:clamp(32px,6vw,64px);display:grid;gap:18px}
.cta h2{color:var(--white);margin:0;font-size:clamp(36px,5.5vw,64px)}
.cta p{margin:0;color:var(--pale)}
.cta .tel{font-family:var(--display);font-stretch:62.5%;font-size:clamp(30px,5vw,52px);text-decoration:none;color:var(--gold-soft)}
footer{margin-top:clamp(64px,10vh,110px);background:var(--navy);color:var(--pale);padding:36px max(5vw,16px) calc(36px + env(safe-area-inset-bottom,0px));font-size:13px}
footer .in{max-width:1200px;margin:0 auto;display:flex;flex-wrap:wrap;gap:12px 28px;justify-content:space-between}
footer a{color:var(--white);text-decoration:none}
footer .src{flex-basis:100%;font-size:12px;opacity:.85}
@media (max-width:620px){.bar .logo{font-size:18px}.bar nav a.h{display:none}.grid li{padding:20px}}
"""


def guide_page(seo, guides, key, site, noindex, base_path, assets):
    g = guides[key]
    url = site + key + "/"
    img = site + f"assets/og/{key}.jpg"
    robots = "noindex, nofollow" if noindex else "index, follow, max-image-preview:large"
    lat, lon = g["center"]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": site + "#org", "name": seo["brand"], "url": site},
        {"@type": "TouristDestination", "@id": url + "#place", "name": g["name"], "description": g["description"],
         "url": url, "image": site + "photos/" + g["hero"],
         "geo": {"@type": "GeoCoordinates", "latitude": lat, "longitude": lon},
         "containedInPlace": {"@type": "Country", "name": "Ελλάδα"},
         "includesAttraction": [{"@type": "TouristAttraction", "name": i["t"], "description": i["d"]}
                                for s in g["sections"] if s["id"] == "sights" for i in s["items"]]},
        {"@type": "Article", "@id": url + "#article", "headline": g["title"].split(" · ")[0],
         "description": g["description"], "inLanguage": "el", "image": img, "url": url,
         "about": {"@id": url + "#place"}, "author": {"@id": site + "#org"}, "publisher": {"@id": site + "#org"},
         "dateModified": datetime.date.today().isoformat()},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": seo["brand"], "item": site},
            {"@type": "ListItem", "position": 2, "name": "Οδηγός " + g["name"], "item": url}]}]}

    def pic(path, sizes, alt, extra=""):
        b = path[:-4]
        return (f'<img src="{base_path}photos/{path}" srcset="{base_path}photos/{b}-800.webp 800w, '
                f'{base_path}photos/{b}-1600.webp 1600w" sizes="{sizes}" alt="{esc(alt)}" {extra}>')

    secs = []
    for s in g["sections"]:
        body = f'<p class="prose">{esc(s["text"])}</p>' if "text" in s else (
            '<ul class="grid">' + "".join(f'<li><h3>{esc(i["t"])}</h3><p>{esc(i["d"])}</p></li>' for i in s["items"]) + "</ul>")
        if s.get("note"):
            body += f'<p class="note">{esc(s["note"])}</p>'
        secs.append(f'<section id="{s["id"]}"><span class="lbl">{esc(g["name"])}</span><h2 class="d">{esc(s["h"])}</h2>{body}</section>')
    toc = "".join(f'<a href="#{s["id"]}">{esc(s["h"])}</a>' for s in g["sections"])
    toc += '<a href="#map">Χάρτης</a><a href="#stay">Πού να μείνετε</a>'
    stays = ""
    for st in g["stays"]:
        p = seo["pages"][st["slug"]]
        stays += (f'<article class="stay">{pic(assets["HERO"][p["id"]], "(max-width:700px) 100vw, 560px", p["name"], "loading=\"lazy\" decoding=\"async\"")}'
                  f'<div class="tx"><h3>{esc(p["name"])}</h3><p>{esc(st["where"])}</p><p>{esc(p["description"])}</p>'
                  f'<div class="btns"><a class="pill" href="{base_path}{st["slug"]}/">Δείτε την κατοικία</a>'
                  f'<a class="pill o" href="{esc(p["booking"])}" target="_blank" rel="noopener">Booking.com</a></div></div></article>')
    other = [k for k in guides if k != key][0]
    nav = "".join(f'<a href="{base_path}{k}/"{" class=\"h\" aria-current=\"page\"" if k == key else ""}>{esc(v["name"])}</a>' for k, v in guides.items())
    tel = seo["phones"][0]
    return f"""<!doctype html>
<html lang="el">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(g['title'])}</title>
<meta name="description" content="{esc(g['description'])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0b1f36">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{esc(seo['brand'])}">
<meta property="og:locale" content="el_GR">
<meta property="og:title" content="{esc(g['title'])}">
<meta property="og:description" content="{esc(g['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{base_path}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{base_path}assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{base_path}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Display:wdth,wght@62.5,400;62.5,500&family=Manrope:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="{base_path}photos/{g['hero'][:-4]}-1600.webp" imagesrcset="{base_path}photos/{g['hero'][:-4]}-800.webp 800w, {base_path}photos/{g['hero'][:-4]}-1600.webp 1600w" imagesizes="100vw">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>html,body{{margin:0}}img{{max-width:100%}}{GUIDE_CSS}</style>
</head>
<body>
<header class="bar"><a class="logo" href="{base_path}">Presidential Group</a><nav aria-label="Οδηγοί">{nav}<a href="tel:{tel.replace(' ', '')}">Κλήση</a></nav></header>
<div class="hero">{pic(g['hero'], '100vw', g['name'], 'fetchpriority="high"')}
<div class="in"><nav class="crumb" aria-label="Διαδρομή"><a href="{base_path}">Αρχική</a> › Οδηγός {esc(g['name'])}</nav>
<span class="lbl">{esc(g['kicker'])}</span><h1 class="d">{esc(g['h1'])}</h1><p>{esc(g['lead'])}</p></div></div>
<nav class="toc" aria-label="Περιεχόμενα"><div class="in">{toc}</div></nav>
<main>
{''.join(secs)}
<section id="map"><span class="lbl">{esc(g['name'])}</span><h2 class="d">Χάρτης</h2>
<div class="map"><iframe src="https://maps.google.com/maps?q={lat},{lon}&t=k&z=10&hl=el&output=embed" loading="lazy" title="Δορυφορικός χάρτης: {esc(g['name'])}" referrerpolicy="no-referrer-when-downgrade"></iframe></div></section>
<section id="stay"><span class="lbl">Presidential Group</span><h2 class="d">Πού να μείνετε</h2><div class="stays">{stays}</div></section>
</main>
<div class="cta"><div class="box"><span class="lbl">Κρατήσεις &amp; επικοινωνία</span><h2 class="d">Κλείστε απευθείας μαζί μας</h2>
<a class="tel" href="tel:{tel.replace(' ', '')}">{esc(tel)}</a><p>ή στο {esc(seo['phones'][1])} · καθημερινά 09:00 – 22:00</p>
<div class="btns"><a class="pill" href="{base_path}">Όλες οι κατοικίες</a><a class="pill o" href="{base_path}{other}/">Οδηγός {esc(guides[other]['name'])}</a></div></div></div>
<footer><div class="in"><span>© {datetime.date.today().year} Presidential Group · Λήμνος · Λέσβος</span>
<span>{"".join(f'<a href="{base_path}{k}/">Οδηγός {esc(v["name"])}</a> · ' for k, v in guides.items())}<a href="{base_path}">Αρχική</a></span>
<span class="src">Πηγές: {esc(", ".join(g['sources']))}. Ελέγξτε δρομολόγια και ώρες λειτουργίας πριν το ταξίδι.</span></div></footer>
</body>
</html>
"""


GREEK = re.compile(r"[\u0370-\u03FF\u1F00-\u1FFF]")
LANG_SWITCH = {"el": ("en", "EN", "English"), "en": ("el", "ΕΛ", "Ελληνικά")}


def translate(text, lang):
    """The template is written in Greek; other languages swap each Greek phrase from src/i18n/<lang>.json."""
    if lang == "el":
        return text
    table = json.loads((SRC / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))
    for el in sorted(table, key=len, reverse=True):          # longest first, so phrases win over single words
        text = text.replace(el, table[el])
    text = (text.replace('lang="el"', f'lang="{lang}"')
                .replace("document.documentElement.lang = 'el';", f"document.documentElement.lang = '{lang}';"))
    text = re.sub(r"score:'(\d+),(\d)'", r"score:'\1.\2'", text)      # 9,4 -> 9.4 outside Greek
    left = sorted(set(m.group(0) for m in re.finditer(r"[^<>'\"`{}\n]*[\u0370-\u03FF\u1F00-\u1FFF][^<>'\"`{}\n]*", text)))
    left = [x for x in left if x.strip() not in ("ΕΛ", "Ελληνικά")]
    if left:
        raise SystemExit(f"Untranslated text for {lang} (add it to src/i18n/{lang}.json): {left[:10]}")
    return text


def residence_pages(out, lang, seo, site, base_path, hf, noindex):
    """Home page and one page per residence, in one language."""
    alt_lang, alt_label, alt_name = LANG_SWITCH[lang]
    page = translate((SRC / "template.html").read_text(encoding="utf-8"), lang)
    page = (page.replace("__ASSETS__", (SRC / "assets.json").read_text(encoding="utf-8"))
                .replace("__ISLANDS__", (SRC / "islands.json").read_text(encoding="utf-8"))
                .replace("__HF__", hf)
                .replace("__SEO__", json.dumps(seo, ensure_ascii=False))
                .replace("__PATHMODE__", "true")
                .replace("__MAPV__", "B")
                .replace("__GUIDE_BASE__", base_path)
                .replace("__LANG_PREFIX__", LANG_DIR[lang])
                .replace("__ALT_BASE__", base_path + LANG_DIR[alt_lang])
                .replace("__ALT_LANG__", alt_lang)
                .replace("__ALT_LABEL__", alt_label)
                .replace("__ALT_NAME__", alt_name))
    page = page.replace('<link rel="preconnect" href="https://fonts.googleapis.com">\n', "", 1)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(head(seo, site, None, noindex, base_path, lang) + page + "\n</body>\n</html>\n", encoding="utf-8")
    for slug in seo["pages"]:
        body = page
        pre = SRC / "prerender" / LANG_DIR[lang] / f"{slug}.html"
        if pre.exists():                                     # the residence page as static HTML
            frag = pre.read_text(encoding="utf-8").replace("/Presidential-Group/", base_path)
            body = (body.replace(f'<main lang="{lang}" id="home">', f'<main lang="{lang}" id="home" hidden>', 1)
                        .replace(f'<main lang="{lang}" id="prop" hidden></main>', f'<main lang="{lang}" id="prop">{frag}</main>', 1))
            body = body.replace('<h1 class="title">', '<div class="title">', 1).replace('<span class="sc">Group</span></h1>', '<span class="sc">Group</span></div>', 1)  # one h1: the residence name
            body = body.replace(f'class="lang-sw" href="{base_path}{LANG_DIR[alt_lang]}"', f'class="lang-sw" href="{base_path}{LANG_DIR[alt_lang]}{slug}/"')
        (out / slug).mkdir(exist_ok=True)
        (out / slug / "index.html").write_text(head(seo, site, slug, noindex, base_path, lang) + body + "\n</body>\n</html>\n", encoding="utf-8")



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
    seo_en = json.loads((SRC / "i18n" / "seo_en.json").read_text(encoding="utf-8"))
    for lang, s in (("el", seo), ("en", seo_en)):
        residence_pages(out / LANG_DIR[lang], lang, s, site, base_path, hf, args.noindex)

    guides = json.loads((SRC / "guides.json").read_text(encoding="utf-8")) if GUIDES_ENABLED else {}
    for key in ("lemnos", "lesvos"):                        # drop guide pages left by earlier builds
        if not guides and (out / key / "index.html").exists():
            shutil.rmtree(out / key)
        if not guides and (out / "assets" / "og" / f"{key}.jpg").exists():
            (out / "assets" / "og" / f"{key}.jpg").unlink()
    assets = json.loads((SRC / "assets.json").read_text(encoding="utf-8"))
    for key in guides:
        (out / key).mkdir(exist_ok=True)
        (out / key / "index.html").write_text(guide_page(seo, guides, key, site, args.noindex, base_path, assets), encoding="utf-8")

    import campaign                                          # ad landing page, kept out of search results
    camp = json.loads((SRC / "campaign.json").read_text(encoding="utf-8"))
    (out / camp["path"]).mkdir(exist_ok=True)
    (out / camp["path"] / "index.html").write_text(campaign.page(seo, camp, site, base_path, args.noindex), encoding="utf-8")

    (out / "404.html").write_text(f"""<!doctype html><html lang="el"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Η σελίδα δεν βρέθηκε · {esc(seo['brand'])}</title>
<meta name="robots" content="noindex"><link rel="icon" href="{base_path}assets/favicon.svg" type="image/svg+xml">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#0b1f36;color:#fbf8f2;font:16px/1.6 system-ui,sans-serif;text-align:center;padding:24px}}
a{{color:#e7d3a4}}h1{{font-weight:400;font-size:40px;margin:0 0 12px}}</style></head>
<body><div><h1>Η σελίδα δεν βρέθηκε</h1><p><a href="{base_path}">Αρχική σελίδα Presidential Group</a></p>
<p>{''.join(f'<a href="{base_path}{s}/">{esc(p["name"])}</a><br>' for s, p in seo['pages'].items())}{''.join(f'<a href="{base_path}{k}/">Οδηγός {esc(g["name"])}</a><br>' for k, g in guides.items())}</p></div></body></html>
""", encoding="utf-8")

    today = datetime.date.today().isoformat()
    if args.noindex or site != MAIN_SITE:                    # demo or mirror copy: no sitemap, the domain has the real one
        (out / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
        if (out / "sitemap.xml").exists():
            (out / "sitemap.xml").unlink()
    else:
        def entry(u, tail=None):                              # tail: page with a Greek and an English version
            alts = "" if tail is None else "".join(
                f'<xhtml:link rel="alternate" hreflang="{l}" href="{site}{p}{tail}"/>' for l, p in LANG_DIR.items()
            ) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{site}{tail}"/>'
            return f"  <url><loc>{u}</loc><lastmod>{today}</lastmod>{alts}</url>\n"
        tails = [""] + [s + "/" for s in seo["pages"]]
        rows = [entry(site + p + t, t) for p in LANG_DIR.values() for t in tails]
        rows += [entry(site + k + "/") for k in guides]
        (out / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "".join(rows) + "</urlset>\n", encoding="utf-8")
        (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site}sitemap.xml\n", encoding="utf-8")
    print("built", out, "site", site, "noindex" if args.noindex else "indexed")


if __name__ == "__main__":
    main()
