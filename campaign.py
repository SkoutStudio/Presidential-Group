"""Ad landing page for Presidential Beach Villa, built from src/campaign.json by build.py.

The page is kept out of search results (noindex, not in the sitemap): it exists for ads and
direct links, and the residence page /beach-villa/ is the one search engines list.
Every enquiry carries the campaign code and the ad source (utm_*), so bookings can be traced.
"""
import html, json

esc = lambda s: html.escape(str(s), quote=True)

CSS = """
:root{--navy:#0b1f36;--navy-2:#102a47;--gold:#c9a45f;--gold-soft:#e7d3a4;--gold-ink:#7d5f27;--cream:#f3eee5;--ink:#0f2238;--muted:#5d6b7b;--pale:#a9b6c3;--white:#fbf8f2;
--display:'Noto Serif Display',Georgia,serif;--sans:'Manrope',system-ui,-apple-system,'Segoe UI',sans-serif}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--cream);color:var(--ink);font:16px/1.7 var(--sans);-webkit-font-smoothing:antialiased}
img{max-width:100%;display:block}
a{color:inherit}
.d{font-family:var(--display);font-stretch:62.5%;font-weight:400;text-transform:uppercase;line-height:.95;letter-spacing:.005em}
.lbl{display:block;font-size:10px;letter-spacing:.36em;text-transform:uppercase;font-weight:700;color:var(--gold)}
.on-light .lbl{color:var(--gold-ink)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;font:700 11px/1 var(--sans);letter-spacing:.22em;text-transform:uppercase;text-decoration:none;padding:17px 26px;border-radius:999px;background:var(--gold);color:var(--navy);border:0;cursor:pointer;transition:transform .2s,background .2s}
.btn:hover{background:var(--gold-soft);transform:translateY(-1px)}
.btn.o{background:transparent;color:var(--white);border:1px solid rgba(251,248,242,.5)}
.btn.o:hover{background:rgba(251,248,242,.1)}
.btn.wa{background:#665cac;color:#fff}
.btn.wa:hover{background:#7360f2}
.bar{position:absolute;top:0;left:0;right:0;z-index:5;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:20px max(5vw,16px);color:var(--white)}
.bar .logo{font-family:var(--display);font-stretch:62.5%;text-transform:uppercase;font-size:21px;letter-spacing:.06em;text-decoration:none}
.bar .btn{padding:12px 18px;font-size:10px}
.hero{position:relative;min-height:100svh;display:flex;align-items:flex-end;color:var(--white);background:var(--navy);overflow:hidden}
.hero>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;animation:kb 18s ease-out both}
@keyframes kb{from{transform:scale(1.08)}to{transform:scale(1)}}
@media (prefers-reduced-motion:reduce){.hero>img{animation:none}}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,31,54,.5) 0%,rgba(11,31,54,0) 22%,rgba(11,31,54,.45) 50%,rgba(11,31,54,.92) 100%)}
.hero .in{text-shadow:0 1px 18px rgba(6,16,28,.45)}
.hero .lbl{color:var(--gold-soft)}
.hero .in{position:relative;z-index:1;max-width:1240px;width:100%;margin:0 auto;padding:130px max(5vw,16px) clamp(44px,9vh,90px)}
.hero h1{font-size:clamp(54px,10.5vw,150px);margin:.15em 0 .2em}
.hero p{max-width:600px;font-size:clamp(16px,1.6vw,19px);line-height:1.65;color:#e9eef3;margin:0 0 28px}
.hero .ctas{display:flex;flex-wrap:wrap;gap:10px}
.score{display:inline-flex;align-items:center;gap:12px;margin-bottom:6px;font-size:12.5px;color:var(--gold-soft)}
.score b{display:grid;place-items:center;width:44px;height:44px;border-radius:12px 12px 12px 2px;background:#003b95;color:#fff;font:700 17px/1 var(--sans)}
.wrap{max-width:1240px;margin:0 auto;padding:clamp(70px,11vh,120px) max(5vw,16px) 0}
h2.d{font-size:clamp(40px,6.4vw,84px);margin:.25em 0 .45em;color:var(--navy)}
.intro{display:grid;grid-template-columns:1.1fr 1fr;gap:clamp(28px,6vw,90px);align-items:end}
.intro p{font-size:clamp(17px,1.5vw,19px);color:#24364b;margin:0 0 14px}
.pillars{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:clamp(40px,7vh,70px)}
.pillars div{background:#fff;border-radius:20px;padding:28px 26px}
.pillars h3{font-family:var(--display);font-stretch:62.5%;font-weight:500;text-transform:uppercase;font-size:27px;line-height:1.05;margin:0 0 10px;color:var(--navy)}
.pillars p{margin:0;font-size:15px;color:#3a4a5c}
.gal{display:grid;grid-auto-flow:dense;grid-template-columns:repeat(4,1fr);grid-auto-rows:clamp(150px,19vw,270px);gap:10px;margin-top:10px}
.gal button{padding:0;border:0;border-radius:14px;overflow:hidden;cursor:zoom-in;background:#d9d2c4}
.gal button:nth-child(1){grid-column:span 2;grid-row:span 2}
.gal button:nth-child(6){grid-column:span 2}
.gal img{width:100%;height:100%;object-fit:cover;transition:transform .6s}
.gal button:hover img{transform:scale(1.04)}
.aerial{position:relative;margin-top:clamp(70px,11vh,120px);min-height:min(80vh,720px);display:flex;align-items:center;color:var(--white);overflow:hidden;background:var(--navy)}
.aerial img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.aerial::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(11,31,54,.35) 0%,rgba(11,31,54,0) 60%)}
.aerial .in{position:relative;z-index:1;max-width:1240px;width:100%;margin:0 auto;padding:60px max(5vw,16px)}
.aerial .card{max-width:520px;background:rgba(11,31,54,.72);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-radius:24px;padding:clamp(26px,4vw,44px)}
.aerial h2.d{color:var(--white);max-width:640px;font-size:clamp(38px,5vw,64px)}
.aerial ul{list-style:none;padding:0;margin:0;max-width:460px}
.aerial li{display:flex;justify-content:space-between;gap:16px;padding:12px 0;border-bottom:1px solid rgba(231,211,164,.22);font-size:15px}
.aerial li b{color:var(--gold-soft);font-weight:600}
.feats{display:grid;grid-template-columns:repeat(3,1fr);gap:0;list-style:none;padding:0;margin:0;border-top:1px solid rgba(15,34,56,.14)}
.feats li{padding:20px 4px;border-bottom:1px solid rgba(15,34,56,.14);font-family:var(--display);font-stretch:62.5%;text-transform:uppercase;font-size:23px;color:var(--navy)}
.feats li::before{content:"— ";color:var(--gold)}
.evening{position:relative;margin-top:clamp(70px,11vh,120px);min-height:70vh;display:grid;place-items:center;text-align:center;color:var(--white);background:var(--navy);overflow:hidden}
.evening img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.75}
.evening blockquote{position:relative;z-index:1;margin:0;padding:40px max(5vw,16px);max-width:900px;font-family:var(--display);font-stretch:62.5%;text-transform:uppercase;font-size:clamp(34px,5.4vw,70px);line-height:1.02;text-shadow:0 2px 30px rgba(0,0,0,.4)}
.book{background:var(--navy);color:var(--white);padding:clamp(70px,11vh,120px) 0 0}
.book .wrap{padding-top:0;display:grid;grid-template-columns:1fr 1.15fr;gap:clamp(30px,6vw,90px);align-items:start}
.book h2.d{color:var(--white)}
.book .copy p{color:var(--pale);margin:0 0 16px;font-size:16.5px}
.book .perk{border:1px solid rgba(231,211,164,.35);border-radius:16px;padding:18px 20px;color:var(--gold-soft);font-size:15px;margin:22px 0}
.book .perk b{display:block;font-size:10px;letter-spacing:.3em;text-transform:uppercase;color:var(--gold);margin-bottom:6px}
.book .alt{margin-top:24px;font-size:14px;color:var(--pale)}
.book .alt a{color:var(--white);text-decoration:none;border-bottom:1px solid rgba(251,248,242,.35)}
form{background:var(--navy-2);border:1px solid rgba(231,211,164,.18);border-radius:24px;padding:clamp(22px,4vw,40px);display:grid;grid-template-columns:1fr 1fr;gap:16px}
form .full{grid-column:1/-1}
label{display:grid;gap:7px;font-size:10px;letter-spacing:.24em;text-transform:uppercase;font-weight:700;color:var(--gold-soft)}
input,select,textarea{font:16px/1.4 var(--sans);color:var(--white);background:rgba(251,248,242,.06);border:1px solid rgba(251,248,242,.22);border-radius:12px;padding:14px 14px;width:100%;color-scheme:dark}
input:focus,select:focus,textarea:focus{outline:2px solid var(--gold);outline-offset:1px;border-color:transparent}
textarea{min-height:96px;resize:vertical}
.nights{font-size:13px;color:var(--pale);min-height:20px}
form .btn{width:100%;padding:19px}
.fine{font-size:12px;color:var(--pale);text-align:center;margin:0}
.err{color:#ffb4a8;font-size:13px;min-height:18px}
footer{background:var(--navy);color:var(--pale);padding:clamp(60px,9vh,100px) max(5vw,16px) calc(30px + env(safe-area-inset-bottom,0px));font-size:13px}
footer .in{max-width:1240px;margin:0 auto;display:flex;flex-wrap:wrap;gap:12px 28px;justify-content:space-between;border-top:1px solid rgba(231,211,164,.15);padding-top:26px}
footer a{color:var(--white);text-decoration:none}
.sticky{position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));z-index:20;display:none;gap:8px;transform:translateY(140%);transition:transform .35s}
.sticky.show{transform:none}
.sticky .btn{flex:1;padding:16px 10px;box-shadow:0 10px 30px rgba(0,0,0,.3)}
dialog{border:0;padding:0;background:transparent;max-width:min(1400px,96vw);max-height:92vh}
dialog::backdrop{background:rgba(6,16,28,.92)}
dialog img{max-height:86vh;width:auto;border-radius:10px;margin:0 auto}
dialog .nav{display:flex;justify-content:center;gap:10px;margin-top:12px}
dialog .nav button{font:700 11px/1 var(--sans);letter-spacing:.2em;text-transform:uppercase;padding:12px 18px;border-radius:999px;border:1px solid rgba(251,248,242,.4);background:transparent;color:#fff;cursor:pointer}
@media (max-width:900px){.intro,.book .wrap{grid-template-columns:1fr}.pillars{grid-template-columns:1fr}.feats{grid-template-columns:1fr 1fr}}
@media (max-width:620px){.bar .logo{font-size:17px}.bar .btn{display:none}.gal{grid-template-columns:1fr 1fr;grid-auto-rows:42vw}.gal button:nth-child(6){grid-column:span 2}
.feats{grid-template-columns:1fr}.feats li{font-size:21px}form{grid-template-columns:1fr}.sticky{display:flex}.aerial{align-items:flex-end;min-height:92vh}.aerial .in{padding:16px}}
"""


def page(seo, cfg, site, base_path, noindex_site):
    p = seo["pages"]["beach-villa"]
    url = site + cfg["path"] + "/"
    ph = lambda f: base_path + "photos/" + f
    wb = lambda f, w: base_path + "photos/" + f[:-4] + f"-{w}.webp"

    def img(f, sizes, alt, extra='loading="lazy" decoding="async"'):
        return (f'<img src="{ph(f)}" srcset="{wb(f, 800)} 800w, {wb(f, 1600)} 1600w, {wb(f, 2400)} 2400w" sizes="{sizes}" '
                f'alt="{esc(alt)}" {extra}>')

    gal_alt = {"pool": "Η infinity πισίνα με θέα στον κόλπο", "outdoor-dining": "Τραπεζαρία δίπλα στην πισίνα",
               "living-room": "Το σαλόνι", "bedroom": "Υπνοδωμάτιο με θέα στη θάλασσα", "dining": "Η τραπεζαρία",
               "bathroom": "Μπάνιο", "terrace": "Βεράντα με θέα στον Κόλπο της Γέρας", "kitchen": "Η κουζίνα",
               "game-room": "Το game room", "gym": "Το γυμναστήριο", "garden": "Ο κήπος με τα ελαιόδεντρα"}

    def alt_for(f):
        n = f.rsplit("/", 1)[-1].replace("presidential-beach-villa-", "")
        return next((v for k, v in gal_alt.items() if n.startswith(k)), "Presidential Beach Villa")

    gal = "".join(
        f'<button type="button" data-i="{i}" aria-label="Μεγέθυνση: {esc(alt_for(f))}">'
        f'{img(f, "(max-width:620px) 50vw, 25vw" if i not in (0, 5) else "(max-width:620px) 100vw, 50vw", alt_for(f))}</button>'
        for i, f in enumerate(cfg["gallery"]))
    big = json.dumps([[wb(f, 2400), alt_for(f)] for f in cfg["gallery"]], ensure_ascii=False)
    feats = ["Infinity πισίνα με θέα", "Πρόσβαση στη θάλασσα", "Αιωνόβιος ελαιώνας", "Γυμναστήριο", "Game room",
             "Τραπεζαρία δίπλα στην πισίνα"]
    dist = [("Αεροδρόμιο Μυτιλήνης", "8 χλμ"), ("Μονή Αγίου Ραφαήλ", "15 χλμ"), ("Πλωμάρι", "45 χλμ"),
            ("Μόλυβος", "62 χλμ")]
    perk = (f'<div class="perk"><b>Προνόμιο απευθείας κράτησης · {esc(cfg["code"])}</b>{esc(cfg["perk"])}</div>'
            if cfg.get("perk") else "")
    tel = cfg["phone"].replace(" ", "")
    mail_btn = (f'<button class="btn o full" type="button" id="viaMail">Αποστολή με email</button>'
                if cfg.get("email") else "")
    tracking = ""
    if cfg.get("meta_pixel_id"):
        tracking += ("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
                     "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;"
                     "s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
                     f"fbq('init','{esc(cfg['meta_pixel_id'])}');fbq('track','PageView');</script>")
    if cfg.get("ga4_id"):
        g = esc(cfg["ga4_id"])
        tracking += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={g}"></script>'
                     f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{g}');</script>")
    robots = "noindex, nofollow" if noindex_site else "noindex, follow"
    js_cfg = json.dumps({"vb": cfg["viber"].replace(" ", "").replace("+", ""), "email": cfg.get("email", ""),
                         "code": cfg["code"], "name": p["name"], "big": json.loads(big)}, ensure_ascii=False)

    return f"""<!doctype html>
<html lang="el">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(cfg['title'])}</title>
<meta name="description" content="{esc(cfg['description'])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{site}beach-villa/">
<meta name="theme-color" content="#0b1f36">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(seo['brand'])}">
<meta property="og:locale" content="el_GR">
<meta property="og:title" content="{esc(cfg['title'])}">
<meta property="og:description" content="{esc(cfg['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}assets/og/{cfg['path']}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{base_path}assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{base_path}assets/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{base_path}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Display:wdth,wght@62.5,400;62.5,500&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="{wb(cfg['hero'], 1600)}" imagesrcset="{wb(cfg['hero'], 800)} 800w, {wb(cfg['hero'], 1600)} 1600w, {wb(cfg['hero'], 2400)} 2400w" imagesizes="(orientation:portrait) 178vh, 100vw">
{tracking}
<style>{CSS}</style>
</head>
<body>
<header class="bar"><a class="logo" href="{base_path}">Presidential Group</a><a class="btn" href="#book">Διαθεσιμότητα</a></header>

<section class="hero">
{img(cfg['hero'], '100vw', 'Η infinity πισίνα της Presidential Beach Villa πάνω από τον Κόλπο της Γέρας', 'fetchpriority="high"')}
<div class="in">
<div class="score"><b>10</b><span>Βαθμολογία επισκεπτών<br>στο Booking.com</span></div>
<span class="lbl">Presidential Beach Villa · Λέσβος</span>
<h1 class="d">Η θάλασσα<br>στα πόδια σας</h1>
<p>Μια ιδιωτική βίλα μέσα σε αιωνόβιο ελαιώνα, ακριβώς πάνω στον Κόλπο της Γέρας. Infinity πισίνα, κανένας γείτονας, μόνο το νερό και ο ορίζοντας.</p>
<div class="ctas"><a class="btn" href="#book">Ζητήστε διαθεσιμότητα</a><a class="btn o" href="#gallery">Δείτε τη βίλα</a></div>
</div>
</section>

<main class="on-light">
<section class="wrap" id="villa">
<div class="intro">
<div><span class="lbl">Για όσους έχουν κουραστεί από τα γνωστά</span><h2 class="d">Το Αιγαίο<br>όπως ήταν</h2></div>
<div><p>Χωρίς ουρές, χωρίς θόρυβο, χωρίς να σας ξέρει κανείς. Η Presidential Beach Villa είναι για όσους θέλουν την πολυτέλεια του χώρου και του χρόνου.</p>
<p>Πρωινό στη βεράντα με θέα τον κόλπο, μπάνιο στη δική σας πισίνα ή στη θάλασσα που ξεκινά από τον κήπο, δείπνο δίπλα στο νερό καθώς πέφτει ο ήλιος.</p></div>
</div>
<div class="pillars">
<div><h3>Πάνω στο κύμα</h3><p>Ο ελαιώνας κατεβαίνει ως τη θάλασσα. Από την πισίνα στο νερό, με λίγα βήματα.</p></div>
<div><h3>Απόλυτη ιδιωτικότητα</h3><p>Ολόκληρη η βίλα μόνο για εσάς και τους δικούς σας. Κανένας άλλος επισκέπτης στον χώρο.</p></div>
<div><h3>Εύκολη πρόσβαση</h3><p>11 χλμ. από το αεροδρόμιο της Μυτιλήνης, με απευθείας πτήσεις από Αθήνα και Θεσσαλονίκη.</p></div>
</div>
</section>

<section class="wrap" id="gallery"><span class="lbl">Η βίλα</span><h2 class="d">Κάθε γωνιά<br>με θέα</h2>
<div class="gal">{gal}</div></section>

<section class="aerial" aria-label="Η τοποθεσία">
{img(cfg['aerial'], '100vw', 'Η βίλα από ψηλά μέσα στον ελαιώνα')}
<div class="in"><div class="card"><span class="lbl">Κόλπος της Γέρας · Μυτιλήνη</span><h2 class="d">Ένας ελαιώνας<br>μόνο για εσάς</h2>
<ul>{''.join(f'<li><span>{esc(a)}</span><b>{esc(b)}</b></li>' for a, b in dist)}</ul></div></div>
</section>

<section class="wrap"><span class="lbl">Τι περιλαμβάνει</span><h2 class="d">Η βίλα</h2>
<ul class="feats">{''.join(f'<li>{esc(f)}</li>' for f in feats)}</ul></section>
</main>

<section class="evening" aria-label="Το ηλιοβασίλεμα από την ακτή της βίλας">
{img(cfg['evening'], '100vw', 'Ηλιοβασίλεμα στον Κόλπο της Γέρας από την ακτή της βίλας')}
<blockquote>«Από την πισίνα στη θάλασσα, μέσα από τα αιωνόβια ελαιόδεντρα»</blockquote>
</section>

<section class="book" id="book">
<div class="wrap">
<div class="copy"><span class="lbl">Απευθείας κράτηση</span><h2 class="d">Ζητήστε<br>διαθεσιμότητα</h2>
<p>Πείτε μας τις ημερομηνίες σας και θα σας απαντήσουμε προσωπικά με διαθεσιμότητα και τιμή, συνήθως μέσα στην ίδια μέρα.</p>
{perk}
<p class="alt">Προτιμάτε τηλέφωνο; <a href="tel:{tel}" data-ev="call">{esc(cfg['phone'])}</a><br>Αναφέρετε τον κωδικό <b>{esc(cfg['code'])}</b>.</p></div>
<form id="enq" novalidate>
<label>Άφιξη<input type="date" name="from" required></label>
<label>Αναχώρηση<input type="date" name="to" required></label>
<div class="nights full" id="nights" aria-live="polite"></div>
<label>Ενήλικες<select name="adults">{''.join(f'<option{" selected" if n == 2 else ""}>{n}</option>' for n in range(1, 13))}</select></label>
<label>Παιδιά<select name="kids">{''.join(f'<option>{n}</option>' for n in range(0, 9))}</select></label>
<label class="full">Ονοματεπώνυμο<input name="name" autocomplete="name" required></label>
<label class="full">Τηλέφωνο<input name="phone" type="tel" autocomplete="tel" inputmode="tel"></label>
<label class="full">Κάτι που θέλετε να γνωρίζουμε<textarea name="msg" placeholder="π.χ. επέτειος, ώρα άφιξης, μεταφορά από το αεροδρόμιο"></textarea></label>
<div class="err full" id="err" role="alert"></div>
<button class="btn full" type="submit">Αποστολή με email</button>
<p class="fine full">Δεν γίνεται χρέωση. Η κράτηση επιβεβαιώνεται μόνο αφού συμφωνήσουμε.</p>
</form>
</div>
<footer><div class="in"><span>© Presidential Group · Λήμνος · Λέσβος · <a href="https://skoutstudio.gr/" target="_blank" rel="noopener">Design by SkoutStudio</a></span>
<span><a href="{base_path}beach-villa/">Η σελίδα της βίλας</a> · <a href="{base_path}">Όλες οι κατοικίες</a></span></div></footer>
</section>

<div class="sticky" id="sticky"><a class="btn" href="#book">Διαθεσιμότητα</a><a class="btn o" style="background:var(--navy)" href="tel:{tel}" data-ev="call">Κλήση</a></div>
<dialog id="lb"><img alt=""><div class="nav"><button type="button" data-d="-1">Προηγ.</button><button type="button" data-d="0">Κλείσιμο</button><button type="button" data-d="1">Επόμ.</button></div></dialog>

<script>
// photos that cover a tall box are drawn wider than the box: ask for a file sharp enough
const fitSizes=new ResizeObserver(es=>es.forEach(({{target:i}})=>{{const r=i.getBoundingClientRect();if(!r.width||!r.height)return;const ar=i.naturalWidth?i.naturalWidth/i.naturalHeight:1.5;const need=Math.ceil(getComputedStyle(i).objectFit==='cover'?Math.max(r.width,r.height*ar):r.width);if(need>(+i.dataset.fit||0)*1.1){{i.dataset.fit=need;i.sizes=need+'px';}}}}));
document.querySelectorAll('img[srcset]').forEach(i=>{{fitSizes.observe(i);i.addEventListener('load',()=>{{fitSizes.unobserve(i);fitSizes.observe(i);}},{{once:true}});}});
const C = {js_cfg};
// remember where the visitor came from (ad, post, link) for the whole visit
const q = new URLSearchParams(location.search), keep = {{}};
['utm_source','utm_medium','utm_campaign','utm_content','fbclid','gclid'].forEach(k => {{ if (q.get(k)) keep[k] = q.get(k); }});
try {{ if (Object.keys(keep).length) sessionStorage.setItem('src', JSON.stringify(keep)); }} catch(e) {{}}
const src = () => {{ try {{ return JSON.parse(sessionStorage.getItem('src') || 'null') || keep; }} catch(e) {{ return keep; }} }};
const track = (ev, extra) => {{ try {{ window.fbq && fbq('track', ev === 'lead' ? 'Lead' : 'Contact', extra || {{}}); window.gtag && gtag('event', ev === 'lead' ? 'generate_lead' : 'contact', extra || {{}}); }} catch(e) {{}} }};
document.querySelectorAll('[data-ev=call]').forEach(a => a.addEventListener('click', () => track('call')));

const f = document.getElementById('enq'), err = document.getElementById('err'), nn = document.getElementById('nights');
const iso = d => d.toISOString().slice(0,10), today = new Date();
f.from.min = iso(today); f.to.min = iso(new Date(+today + 864e5));
const fmt = s => s ? s.split('-').reverse().join('/') : '';
const nights = () => (f.from.value && f.to.value) ? Math.round((new Date(f.to.value) - new Date(f.from.value)) / 864e5) : 0;
f.from.addEventListener('change', () => {{ if (f.from.value) {{ const m = new Date(new Date(f.from.value).getTime() + 864e5); f.to.min = iso(m); if (!f.to.value || f.to.value <= f.from.value) f.to.value = ''; }} upd(); }});
f.to.addEventListener('change', upd);
function upd(){{ const n = nights(); nn.textContent = n > 0 ? n + (n === 1 ? ' νύχτα' : ' νύχτες') : ''; }}
function message(){{
  const s = src(), kids = +f.kids.value;
  const lines = ['Καλησπέρα, ενδιαφέρομαι για την ' + C.name + '.',
    'Άφιξη: ' + fmt(f.from.value) + ' · Αναχώρηση: ' + fmt(f.to.value) + ' (' + nights() + ' νύχτες)',
    'Άτομα: ' + f.adults.value + ' ενήλικες' + (kids ? ', ' + kids + ' παιδιά' : ''),
    'Όνομα: ' + f.name.value.trim() + (f.phone.value.trim() ? ' · Τηλ.: ' + f.phone.value.trim() : '')];
  if (f.msg.value.trim()) lines.push('Σημείωση: ' + f.msg.value.trim());
  lines.push('Κωδικός: ' + C.code + (s.utm_source ? ' · ' + [s.utm_source, s.utm_campaign, s.utm_content].filter(Boolean).join('/') : ''));
  return lines.join('\\n');
}}
function valid(){{
  if (!f.from.value || !f.to.value) return 'Επιλέξτε ημερομηνίες άφιξης και αναχώρησης.';
  if (nights() < 1) return 'Η αναχώρηση πρέπει να είναι μετά την άφιξη.';
  if (!f.name.value.trim()) return 'Γράψτε το όνομά σας.';
  return '';
}}
function send(via){{
  const e = valid(); err.textContent = e; if (e) return;
  track('lead', {{ content_name: C.name, nights: nights(), via }});
  const m = message();
  if (via === 'email') location.href = 'mailto:' + C.email + '?subject=' + encodeURIComponent('Διαθεσιμότητα ' + C.name + ' · ' + C.code) + '&body=' + encodeURIComponent(m);
  else {{ // Viber cannot prefill a message to a number: copy it, then open the chat
    const go = () => {{ err.textContent = 'Το μήνυμα αντιγράφηκε: επικολλήστε το στη συνομιλία Viber που ανοίγει.'; location.href = 'viber://chat?number=%2B' + C.vb; }};
    navigator.clipboard && navigator.clipboard.writeText ? navigator.clipboard.writeText(m).then(go, go) : go(); }}
}}
f.addEventListener('submit', ev => {{ ev.preventDefault(); send(C.email ? 'email' : 'viber'); }});
const vm = document.getElementById('viaMail'); if (vm) vm.addEventListener('click', () => send('email'));

// gallery viewer
const lb = document.getElementById('lb'), li = lb.querySelector('img'); let cur = 0;
const show = i => {{ cur = (i + C.big.length) % C.big.length; li.src = C.big[cur][0]; li.alt = C.big[cur][1]; }};
document.querySelectorAll('.gal button').forEach(b => b.addEventListener('click', () => {{ show(+b.dataset.i); lb.showModal(); }}));
lb.addEventListener('click', e => {{ const d = e.target.dataset.d; if (d === '0' || e.target === lb) lb.close(); else if (d) show(cur + +d); }});
addEventListener('keydown', e => {{ if (!lb.open) return; if (e.key === 'ArrowRight') show(cur + 1); if (e.key === 'ArrowLeft') show(cur - 1); }});

// phone: booking bar appears after the first screen, hides over the form
const st = document.getElementById('sticky'), bk = document.getElementById('book');
const onScroll = () => {{ const r = bk.getBoundingClientRect(); st.classList.toggle('show', scrollY > innerHeight * .8 && r.top > innerHeight * .6); }};
addEventListener('scroll', onScroll, {{ passive: true }}); onScroll();
</script>
</body>
</html>
"""
