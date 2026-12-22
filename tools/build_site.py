"""Generates the Kaysons static site (version 10). Usage, from the site folder:

    python tools/build_site.py .

Pages: index.html, products.html, about.html, contact.html (plus legal.html and 404.html).
Product groups and ranges come from tools/catalogue.py. Photograph slots are black
placeholders until an "image" path is given.
"""
import html
import os
import sys

sys.dont_write_bytecode = True
from catalogue import GROUPS, RANGES  # noqa: E402

VER = "10.0"  # appended to the stylesheet and script addresses so browsers fetch the new files after an update
SITE = "https://www.kaysonstechno.com/"
MAPS = "https://maps.app.goo.gl/dc6hkpB1cHCBP7jx9?g_st=ic"
MAP_EMBED = "https://www.google.com/maps?q=Kaysons%20Techno%20Equipments%20Pvt.%20Ltd.%2C%201802%2F7%2C%20Phase%20IV%2C%20GIDC%20Estate%2C%20Vitthal%20Udyognagar%2C%20Gujarat%20388121&output=embed"
COORDS = "22.524° N, 72.920° E"
e = html.escape

ARROW = '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10h14M11 4l6 6-6 6"/></svg>'
UPRIGHT = '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M6 14L14 6M7 6h7v7"/></svg>'
PLUS = '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 4v12M4 10h12"/></svg>'
CLOSE = '<svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5L5 15"/></svg>'

GROUP_TITLE = {g["id"]: g["title"] for g in GROUPS}


def photo(image=None, alt="", label="Product photograph", extra="", tag="span", attrs=""):
    inner = f'<img src="{e(image)}" alt="{e(alt)}" loading="lazy" decoding="async">' if image else f'<span class="ph-label">{e(label)}</span>'
    cls = "ph ph-img" if image else "ph"
    return f'<{tag} class="{cls}"{attrs}>{inner}{extra}</{tag}>'


# --------------------------------------------------------------------------- shell

NAV = [("home", "Home", "index.html"), ("products", "Products", "products.html"), ("about", "About us", "about.html"), ("contact", "Contact", "contact.html")]


def header(current):
    links = ""
    for key, label, href in NAV:
        cur = ' aria-current="page"' if key == current else ""
        cls = ' class="nav-cta"' if key == "contact" else ""
        links += f'<a{cls} href="{href}"{cur}>{label}</a>'
    menu = "".join(f'<li><a href="{href}"{" aria-current=" + chr(34) + "page" + chr(34) if key == current else ""}>{label}</a></li>' for key, label, href in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="intro" aria-hidden="true"><img src="assets/kaysons-logo-dark.png" width="1000" height="186" alt=""><span></span></div>
<div class="progress" aria-hidden="true"></div>
<header class="hdr">
  <div class="hdr-in">
    <a class="brand" href="index.html" aria-label="Kaysons Techno Equipments Private Limited, home"><img src="assets/kaysons-logo-dark.png" width="1000" height="186" alt="Kaysons Techno Equipments Pvt. Ltd."></a>
    <nav class="nav" aria-label="Main">{links}</nav>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
  </div>
</header>
<div class="menu" id="menu">
  <nav aria-label="Menu"><ul>{menu}</ul></nav>
  <div class="menu-foot"><span>Works: Vitthal Udyognagar, Gujarat, India</span><a href="mailto:sales@kaysonstechno.com">sales@kaysonstechno.com</a><a href="tel:+917211116003">+91 72111 16003</a></div>
</div>
<div class="cursor" aria-hidden="true"><i></i><b></b></div>'''


def footer(cta=None):
    cta_html = ""
    if cta:
        title, label, href = cta
        cta_html = f'''<div class="wrap ftr-cta">
    <h2 class="display-2" data-lines>{e(title)}</h2>
    <a class="btn btn-light" href="{href}" data-reveal>{e(label)} {ARROW}</a>
  </div>'''
    pages = "".join(f'<li><a href="{href}">{label}</a></li>' for _, label, href in NAV)
    return f'''<footer class="ftr">
  {cta_html}
  <div class="wrap ftr-grid">
    <div>
      <img class="ftr-logo" src="assets/kaysons-logo-dark.png" width="1000" height="186" alt="Kaysons Techno Equipments Pvt. Ltd." loading="lazy">
      <address>1802/7, Phase IV, G.I.D.C. Estate<br>Vitthal Udyognagar 388 121<br>Dist. Anand, Gujarat, India</address>
    </div>
    <div>
      <h3>Pages</h3>
      <ul>{pages}</ul>
    </div>
    <div>
      <h3>Sales</h3>
      <a href="mailto:sales@kaysonstechno.com">sales@kaysonstechno.com</a>
      <a href="tel:+917211116003">+91 72111 16003</a>
      <a href="tel:+917211116004">+91 72111 16004</a>
      <a href="tel:+917211116005">+91 72111 16005</a>
    </div>
  </div>
  <div class="wrap ftr-base">
    <span>© 2026 Kaysons Techno Equipments Private Limited</span>
    <span class="ftr-live"><i></i>Works time <b data-clock>--:--</b> IST</span>
    <div><a href="legal.html#privacy">Privacy</a><a href="legal.html#terms">Terms</a><button type="button" data-manage-consent hidden>Analytics preference</button></div>
  </div>
</footer>'''


ORG_LD = '''<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","@id":"https://www.kaysonstechno.com/#organization","name":"Kaysons Techno Equipments Private Limited","url":"https://www.kaysonstechno.com/","logo":"https://www.kaysonstechno.com/kaysons-logo.jpg","foundingDate":"1996-02-13","email":"sales@kaysonstechno.com","telephone":"+91-2692-235303","address":{"@type":"PostalAddress","streetAddress":"1802/7, Phase IV, G.I.D.C. Estate","addressLocality":"Vitthal Udyognagar","addressRegion":"Gujarat","postalCode":"388121","addressCountry":"IN"},"geo":{"@type":"GeoCoordinates","latitude":22.524,"longitude":72.9196},"contactPoint":[{"@type":"ContactPoint","contactType":"sales","telephone":"+91-7211116003"},{"@type":"ContactPoint","contactType":"sales","telephone":"+91-7211116004"},{"@type":"ContactPoint","contactType":"sales","telephone":"+91-7211116005"}]}</script>
'''

HEAD_JS = ('<script>(function(){var d=document.documentElement;d.className="js";'
           'try{if(sessionStorage.getItem("k-intro"))d.className+=" seen";else sessionStorage.setItem("k-intro","1")}catch(e){d.className+=" seen"}'
           'try{if(!matchMedia("(prefers-reduced-motion: reduce)").matches)d.className+=" pin-on"}catch(e){}'
           'try{if(sessionStorage.getItem("k-nav")){sessionStorage.removeItem("k-nav");d.className+=" arriving seen"}}catch(e){}'
           'setTimeout(function(){if(!window.KAYSONS_READY)d.className+=" no-anim seen";if(!window.KAYSONS_HOME)d.className=d.className.replace(" pin-on","")},3000)})();</script>')


def page(path, title, description, current, main, cta=None, extra_head="", scripts="", noindex=False):
    canonical = SITE + ("" if path == "index.html" else path)
    robots = '<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{canonical}">'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{robots}
<meta name="theme-color" content="#07090c">
<link rel="icon" href="kaysons-mark.png" type="image/png">
<link rel="apple-touch-icon" href="kaysons-mark.png">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}kaysons-logo.jpg">
<link rel="preload" href="assets/fonts/sora-var.woff" as="font" type="font/woff" crossorigin>
<link rel="preload" href="assets/fonts/inter-400.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="kaysons.css?v={VER}">
{HEAD_JS}
{extra_head}<script src="site-config.js" defer></script>
<script src="kaysons.js?v={VER}" defer></script>
{scripts}</head>
<body class="page-{current}">
{header(current)}
<main id="main">
{main}
</main>
{footer(cta)}
</body>
</html>
'''


def phead(label, h1, lead="", cls="display-2", extra=""):
    lead_html = f'<p class="lead" data-reveal style="--i:2">{lead}</p>' if lead else ""
    return f'''<section class="phead">
  <div class="wrap">
    <h1 class="{cls}" data-lines>{h1}</h1>
    {lead_html}{extra}
  </div>
</section>'''


# --------------------------------------------------------------------------- pages

WORKS_IMG = '''<img src="assets/kaysons-works.webp" srcset="assets/kaysons-works-800.webp 800w, assets/kaysons-works.webp 1600w" sizes="(min-width: 900px) 44vw, 92vw" width="1600" height="1600" alt="The Kaysons works at Vitthal Udyognagar, seen from the entrance drive" loading="lazy" decoding="async">'''


STAGE_OBJECT = {"enclosures": "kjc", "cable-glands-accessories": "gland", "plugs-sockets": "plug", "cover-mounting-accessories": "operators", "sensor-heads": "head"}


def tags(name, items):
    lis = "".join(f'<li data-a="{a}"><i></i><span>{e(t)}</span></li>' for a, t in items)
    return f'<ul class="tags" data-tags="{name}" aria-hidden="true">{lis}</ul>'


def home():
    rows = ""
    for g in GROUPS:
        n = sum(1 for r in RANGES if r["group"] == g["id"])
        rows += f'''<li data-object="{STAGE_OBJECT[g["id"]]}"><a href="products.html#group-{g["id"]}"><span class="rg-title">{e(g["title"])}</span><span class="rg-meta">{n} {"range" if n == 1 else "ranges"} {ARROW}</span></a><div class="rg-lead"><p>{e(g["lead"])}</p></div></li>'''
    sectors = ["Oil and gas", "Refineries", "Petrochemicals", "Chemicals", "Pharmaceuticals", "Mining", "Power", "Process industries"]
    track = "".join(f"<span>{e(s)}</span><i></i>" for s in sectors)
    track_dup = "".join(f'<span aria-hidden="true">{e(s)}</span><i aria-hidden="true"></i>' for s in sectors)
    approvals = "".join(f"<li>{n}</li>" for n in ["IECEx", "ATEX", "JPEx", "PESO", "DGMS", "EIL"])
    main = f'''<div class="stage-wrap" aria-hidden="true"><div class="stage-glow"></div><div class="stage-floor"></div><canvas class="stage" id="stage" data-ver="{VER}"></canvas></div>
<section class="ch ch-hero" id="top">
  <div class="ch-pin" data-cursor="Drag">
    <div class="wrap hero-copy">
      <h1 class="display"><span class="ln"><span>Engineered for</span></span> <span class="ln"><span>hazardous areas.</span></span></h1>
      <p class="hero-sub" data-reveal style="--i:4">Kaysons designs and makes flameproof and increased-safety electrical equipment at its own works in Gujarat, and has done since 1996.</p>
      <div class="btn-row" data-reveal style="--i:5"><a class="btn btn-light" href="products.html">Explore products {ARROW}</a><a class="btn btn-ghost" href="about.html">About Kaysons</a></div>
      <dl class="hero-facts" data-reveal style="--i:6">
        <div><dt>Established</dt><dd>1996</dd></div>
        <div><dt>Works</dt><dd>Vitthal Udyognagar, Gujarat</dd></div>
        <div><dt>Range</dt><dd>Twelve ranges in five groups</dd></div>
      </dl>
    </div>
    <figure class="still still-hero"><img src="assets/hero/kjc-outside.webp" srcset="assets/hero/kjc-outside-900.webp 900w, assets/hero/kjc-outside.webp 1500w" sizes="(min-width: 900px) 46vw, 90vw" width="1500" height="1875" alt="Kaysons flameproof enclosure with indicator lamps, push buttons, a selector switch and an emergency stop fitted in the cover" fetchpriority="high" decoding="async"></figure>
    <div class="wrap hero-hud">
      <p class="hud-hint"><i aria-hidden="true"></i><span data-hint data-fine="Drag to turn it. Move over it to look inside." data-touch="Swipe to turn it."></span></p>
    </div>
  </div>
</section>
<section class="statement" id="statement">
  <div class="statement-stick">
    <div class="wrap cols">
      <p class="statement-text c-main" data-scrub>For more than thirty years, Kaysons has made one thing: electrical equipment that stays safe where gas and dust can ignite.</p>
    </div>
  </div>
</section>
<section class="ch ch-range" id="groups" aria-label="Product groups">
  <div class="ch-pin" data-cursor="Drag">
    <div class="wrap range-in">
      <p class="label">What Kaysons makes</p>
      <ol class="range-list">{rows}</ol>
      <p class="range-foot"><a class="link" href="products.html">All products {ARROW}</a></p>
    </div>
  </div>
</section>
<section class="ch ch-apart" id="made">
  <div class="ch-pin" data-cursor="Drag">
    <div class="wrap ch-copy">
      <h2 class="display-2">Made under one roof.</h2>
      <p class="ch-text">Take one apart. The castings are poured, machined and coated at the Kaysons works, then fitted and tested there before release.</p>
      <p class="ch-link"><a class="link" href="about.html#process">From drawing to final test {ARROW}</a></p>
    </div>
    <figure class="still"><img src="assets/hero/kjc-apart.webp" width="1400" height="1000" alt="A Kaysons enclosure taken apart: fasteners, cover with operators, mounting plate and body" loading="lazy" decoding="async"></figure>
    {tags("apart", [("bolts", "Cover fasteners"), ("cover", "Cover and operators"), ("plate", "Mounting plate"), ("body", "Body")])}
  </div>
</section>
<section class="bento" id="approved" aria-label="Approvals and industries">
  <div class="wrap bento-grid">
    <article class="card" data-spot data-reveal>
      <p class="label">Approvals</p>
      <ul class="approve-list">{approvals}</ul>
      <p class="card-note"><span>Approvals depend on the model and its configuration.</span> <a class="link" href="about.html#approvals">Quality and approvals {ARROW}</a></p>
    </article>
    <article class="card card-ind" data-spot data-reveal style="--i:1">
      <p class="label">Industries served</p>
      <div class="mq" data-marquee><div class="mq-track">{track}{track_dup}</div></div>
      <p class="card-note"><span>Wherever flammable gas, vapour or dust can be present.</span></p>
    </article>
  </div>
</section>
<section class="works" id="works">
  <div class="wrap works-grid">
    <figure class="works-photo" data-reveal="clip"><div class="works-img" data-parallax="5">{WORKS_IMG}</div></figure>
    <div class="works-copy" data-stagger>
      <h2 class="display-2" data-lines>The works in Gujarat.</h2>
      <dl class="works-facts">
        <div><dt>Location</dt><dd>Vitthal Udyognagar, Gujarat, India</dd></div>
        <div><dt>Coordinates</dt><dd>{COORDS}</dd></div>
        <div><dt>Local time</dt><dd><span data-clock>--:--</span> IST</dd></div>
      </dl>
      <div class="btn-row"><a class="btn btn-light" href="about.html">About Kaysons {ARROW}</a><a class="btn btn-ghost" href="{MAPS}" target="_blank" rel="noopener noreferrer">Open in Google Maps {UPRIGHT}</a></div>
    </div>
  </div>
</section>'''
    return page("index.html", "Kaysons Techno Equipments | Electrical equipment for hazardous areas",
                "Flameproof and increased-safety enclosures, cable glands, entry accessories, plugs and sockets and sensor heads for hazardous areas, from Kaysons Techno Equipments Pvt. Ltd., Gujarat.",
                "home", main, cta=("Have a project in a hazardous area?", "Contact the sales office", "contact.html"),
                extra_head=ORG_LD + '<link rel="preload" as="image" href="assets/hero/kjc-outside.webp" imagesrcset="assets/hero/kjc-outside-900.webp 900w, assets/hero/kjc-outside.webp 1500w" imagesizes="(min-width: 900px) 46vw, 90vw" fetchpriority="high">\n',
                scripts=f'<script src="stage.js?v={VER}" defer></script>\n<script src="home.js?v={VER}" defer></script>\n')


def sheet(r):
    feats = "".join(f"<li>{e(f)}</li>" for f in r["features"])
    rows = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in r.get("data", []))
    series = ""
    if r.get("series"):
        items = ""
        for s in r["series"]:
            docs = "".join(f'<a href="{e(d["href"])}">{e(d["label"])}</a>' for d in s.get("documents", []))
            items += f'<li><strong>{e(s["name"])}</strong><span>{e(s.get("note", ""))}</span>{docs}</li>'
        series = f'<div class="series-list"><h3>Series</h3><ul>{items}</ul></div>'
    return f'''<div class="sheet" id="{r["id"]}" role="dialog" aria-modal="true" aria-labelledby="t-{r["id"]}">
  <a class="scrim" href="#_" tabindex="-1" aria-label="Close" data-cursor="Close"></a>
  <div class="sheet-panel">
    <a class="sheet-close" href="#_">Close {CLOSE}</a>
    {photo(r.get("image"), r.get("alt", r["title"]), tag="div")}
    <div class="sheet-body">
      <p class="label">{e(GROUP_TITLE[r["group"]])}</p>
      <h2 id="t-{r["id"]}">{e(r["title"])}</h2>
      <p class="sheet-lead">{e(r["lead"])}</p>
      <h3 class="sheet-h">Highlights</h3>
      <ul class="feat">{feats}</ul>
      <h3 class="sheet-h">Description</h3>
      <p class="sheet-text">{e(r["text"])}</p>
      <h3 class="sheet-h">Technical data</h3>
      <dl class="tdata">{rows}</dl>
      {series}
      <p class="sheet-actions"><a class="btn btn-light" href="contact.html" data-enquire="{e(r["title"])}">Enquire about this range {ARROW}</a><a class="btn btn-ghost" href="assets/docs/Kaysons-Customer-Requirements-Form.pdf" download>Requirements form (PDF)</a></p>
    </div>
  </div>
</div>'''


# on a phone the tiles show the picture with the product in the middle; the wide pictures leave room for text on the left
PHONE_PIC = {k: f"assets/products/sheet-{v}.webp" for k, v in {"enclosures": "enclosure", "cable-glands-accessories": "gland", "plugs-sockets": "plug", "cover-mounting-accessories": "operators", "sensor-heads": "head"}.items()}


def products():
    scope = '''<dl class="scope" data-reveal>
      <div><dt>Types of protection</dt><dd>Ex d, Ex e, Ex t</dd></div>
      <div><dt>Equipment groups</dt><dd>I, IIA, IIB, IIC, IIIC</dd></div>
      <div><dt>Hazardous areas</dt><dd>Zones 1, 2, 21, 22</dd></div>
      <div><dt>Entry threads</dt><dd>Metric and NPT</dd></div>
    </dl>'''
    panels = ""
    for i, g in enumerate(GROUPS):
        rs = [r for r in RANGES if r["group"] == g["id"]]
        links = "".join(f'<li><a href="#{r["id"]}" data-cursor="Open"><span>{e(r["title"])}</span>{PLUS}</a></li>' for r in rs)
        n = len(rs)
        opened = i == 0
        panels += f'''<article class="acc-item{" is-open" if opened else ""}" id="group-{g["id"]}" data-group="{g["id"]}">
      {photo(g.get("image_wide", g.get("image")), g.get("alt", g["title"]), tag="div", attrs=(f' style="{g["style"]}"' if g.get("style") else "")).replace("<img ", f'<picture><source media="(max-width: 899px)" srcset="{PHONE_PIC[g["id"]]}"><img ', 1).replace("</div>", "</picture></div>", 1)}
      <h2 class="acc-h"><button class="acc-head" type="button" aria-expanded="{"true" if opened else "false"}" aria-controls="acc-{g["id"]}"><span class="acc-num">{i + 1:02d}</span><span class="acc-title">{e(g["title"])}</span><span class="acc-count">{n} {"range" if n == 1 else "ranges"}</span></button></h2>
      <div class="acc-body" id="acc-{g["id"]}">
        <div class="acc-body-in">
          <p class="acc-lead">{e(g["lead"])}</p>
          <ul class="acc-ranges">{links}</ul>
        </div>
      </div>
    </article>'''
    sheets = "".join(sheet(r) for r in RANGES)
    main = phead("Products", "From the enclosure to the last blanking plug.",
                 "Five product groups cover the electrical installation in a hazardous area: enclosure, cable entry, connection, control and sensing.")
    main += f'''<section class="acc-wrap" aria-label="Product groups">
  <div class="wrap">
    <div class="acc" data-accordion data-reveal>{panels}</div>
    <p class="acc-note">Select a group, then a range, for its highlights and technical data.</p>
    {scope}
    <p class="fields"><span>Fields of application</span>Oil and gas, refineries, petrochemicals, chemicals, pharmaceuticals, mining, power and the process industries.</p>
  </div>
</section>
{sheets}'''
    return page("products.html", "Products | Kaysons Techno Equipments",
                "Kaysons product range: Ex d and Ex e enclosures, cable glands and entry accessories, plugs and sockets, cover mounting accessories, sensor and connector heads.",
                "products", main, cta=("Not sure which range fits?", "Ask the sales office", "contact.html"))


PROCESS = [
    ("design", "Design", "Each order starts from the specification, the area classification and the cable schedule. A general arrangement drawing is approved before manufacture.",
     "assets/process/design.webp", "Enclosure shown transparent, with the mounting plate and the components inside"),
    ("cast", "Cast and machine", "Aluminium alloy and stainless-steel castings are poured in the Kaysons foundry, every heat verified by spectrometer, then machined on vertical machining centres.",
     "assets/hero/kjc-apart.webp", "Enclosure taken apart: fasteners, cover with operators, mounting plate and body"),
    ("finish", "Finish", "Powder coating, liquid painting, pickling and passivation in the works, in the colour specified.",
     "assets/process/finish.webp", "Enclosure assembled, seen from the hinge side"),
    ("test", "Test", "Joints, threads and coatings are gauged. Assembled equipment is tested for dielectric strength and insulation resistance before release.",
     "assets/process/test.webp", "Enclosure assembled, seen from the front"),
]


def about():
    # a mark without an image file is set in type until its artwork is supplied (assets/approvals/)
    marks = [("iecex.png", "IECEx"), ("atex.webp", "ATEX"), (None, "JPEx"), ("peso.jpg", "PESO"), ("dgms.png", "DGMS"), ("eil.png", "EIL")]
    marks_html = "".join((f'<li><img src="assets/approvals/{f}" alt="" loading="lazy">{n}</li>' if f else f'<li><span class="mark-word" aria-hidden="true">{n}</span>{n}</li>') for f, n in marks)
    years = 30
    steps = ""
    for i, (key, title, text, still, alt) in enumerate(PROCESS):
        on = i == 0
        steps += f'''<li class="proc-item{" is-on" if on else ""}" data-step="{key}" data-still="{still}" data-alt="{e(alt)}">
          <h3><button class="proc-btn" type="button" aria-expanded="{"true" if on else "false"}" aria-controls="proc-{key}"><span class="proc-n">{i + 1:02d}</span><span class="proc-t">{e(title)}</span></button></h3>
          <div class="proc-body" id="proc-{key}"><p>{e(text)}</p></div>
          <i class="proc-bar" aria-hidden="true"></i>
        </li>'''
    main = f'''<section class="phead about-head">
  <div class="wrap about-head-grid">
    <div>
      <h1 class="display" data-lines>One discipline since 1996.</h1>
      <p class="lead" data-reveal style="--i:2">Kaysons Techno Equipments designs and makes electrical equipment for explosive gas and dust atmospheres.</p>
    </div>
    <figure class="about-photo" data-reveal="clip"><div class="works-img" data-parallax="5">{WORKS_IMG.replace('loading="lazy"', 'fetchpriority="high"')}</div></figure>
  </div>
</section>
<section class="facts" aria-label="Kaysons in figures">
  <div class="wrap">
    <dl class="facts-row" data-stagger>
      <div><dt>Established</dt><dd data-count="1996" data-from="1966">1996</dd><p>On 13 February, at Vitthal Udyognagar.</p></div>
      <div><dt>Years</dt><dd data-count="{years}" data-years="1996">{years}</dd><p>Of one discipline: equipment for hazardous areas.</p></div>
      <div><dt>Ranges</dt><dd data-count="{len(RANGES)}">{len(RANGES)}</dd><p>In five product groups, from enclosures to sensor heads.</p></div>
      <div><dt>Site</dt><dd data-count="1">1</dd><p>For design, foundry, machining, finishing, assembly and test.</p></div>
    </dl>
  </div>
</section>
<section class="sec about-story">
  <div class="wrap cols">
    <p class="label c-label" data-reveal>Company</p>
    <div class="story c-main" data-stagger>
      <p>Kaysons was established on 13 February 1996 at Vitthal Udyognagar, in the Anand district of Gujarat. The registered office and the works share one site.</p>
      <p>Design, foundry, machining, finishing, assembly and testing answer to one management, so the certified design and the finished product stay under a single quality system.</p>
    </div>
  </div>
</section>
<section class="theatre" id="process" data-process>
  <div class="wrap theatre-grid">
    <div class="theatre-copy">
      <h2 class="display-2" data-lines>From drawing to final test.</h2>
      <ol class="proc-list" data-reveal style="--i:2">{steps}</ol>
      <div class="proc-nav" data-proc-nav hidden>
        <button class="proc-arrow" type="button" data-proc-prev aria-label="Previous stage"><svg class="ico" viewBox="0 0 20 20" aria-hidden="true"><path d="M17 10H3M9 4l-6 6 6 6"/></svg></button>
        <button class="proc-arrow" type="button" data-proc-next aria-label="Next stage">{ARROW}</button>
        <button class="proc-play" type="button" data-proc-play aria-pressed="true">Pause</button>
        <p class="proc-count" data-proc-count aria-live="polite">01 / 04</p>
      </div>
    </div>
    <div class="viewer" data-viewer="process" data-ver="{VER}" data-cursor="Drag">
      <div class="viewer-glow" aria-hidden="true"></div>
      <img class="viewer-still" data-proc-still src="{PROCESS[0][3]}" width="1200" height="900" alt="{e(PROCESS[0][4])}" loading="lazy" decoding="async">
    </div>
  </div>
</section>
<section class="sec about-quality" id="approvals">
  <div class="wrap quality">
    <div>
      <h2 data-lines>Quality and approvals</h2>
      <p class="lead" data-reveal style="margin-top:28px">Quality processes are structured around ISO 9001:2015 and the requirements of ISO/IEC 80079-34 for the manufacture of Ex equipment.</p>
      <p class="lead muted" data-reveal>The approved drawing, the product specification and the scope of the applicable certificate govern the release of every unit.</p>
    </div>
    <div data-reveal>
      <ul class="marks">{marks_html}</ul>
      <p class="marks-note">Approvals depend on the model and its configuration. The certificate for the selected model is supplied with the offer.</p>
    </div>
  </div>
</section>'''
    return page("about.html", "About us | Kaysons Techno Equipments",
                "Kaysons Techno Equipments Private Limited, established 1996 at Vitthal Udyognagar, Gujarat: the company, how its equipment is made, quality and approvals.",
                "about", main, cta=("Visit the works in Vitthal Udyognagar.", "Find the works", "contact.html#works"),
                scripts=f'<script src="stage.js?v={VER}" defer></script>\n<script src="about.js?v={VER}" defer></script>\n')


def field(fid, name, label, kind="text", required=False, autocomplete="", maxlength=160, extra=""):
    req = " required" if required else ""
    auto = f' autocomplete="{autocomplete}"' if autocomplete else ""
    opt = "" if required else '<span class="opt">optional</span>'
    return (f'<div class="fl"><input id="{fid}" name="{name}" type="{kind}"{auto}{req} maxlength="{maxlength}" placeholder=" "{extra}>'
            f'<label for="{fid}">{label}{opt}</label><p class="field-error" id="{fid}-error"></p></div>')


def chips(name, legend, options, kind="checkbox"):
    items = "".join(f'<label class="chip"><input type="{kind}" name="{name}" value="{e(o)}"><span>{e(o)}</span></label>' for o in options)
    return f'<fieldset class="chips"><legend>{e(legend)}</legend><div class="chips-row">{items}</div></fieldset>'


def contact():
    opts = ""
    for g in GROUPS:
        rs = [r for r in RANGES if r["group"] == g["id"]]
        if len(rs) == 1:
            opts += f'<option value="{rs[0]["id"]}">{e(rs[0]["title"])}</option>'
        else:
            opts += f'<optgroup label="{e(g["title"])}">' + "".join(f'<option value="{r["id"]}">{e(r["title"])}</option>' for r in rs) + "</optgroup>"
    where = f'''<p class="where" data-reveal style="--i:3"><i></i><span>Works: Vitthal Udyognagar, Gujarat, India</span><a class="link" href="#works">Show on map {ARROW}</a></p>'''
    main = phead("Contact", "Talk to the sales office.",
                 "Send the specification, the area classification and the cable schedule. The enquiry form below asks for them step by step.", extra=where)
    step1 = f'''<fieldset class="step" data-step="1">
      <legend><b>1</b>Contact</legend>
      <div class="f-row">{field("company", "company", "Company", required=True, autocomplete="organization")}{field("from-name", "from_name", "Contact person", required=True, autocomplete="name", maxlength=100)}</div>
      <div class="f-row">{field("reply-to", "reply_to", "Email", kind="email", required=True, autocomplete="email", maxlength=254)}{field("phone", "phone", "International phone", kind="tel", required=True, autocomplete="tel", maxlength=40)}</div>
      <div class="f-row">{field("country", "country", "Country", required=True, autocomplete="country-name", maxlength=80)}{field("city", "city", "City", autocomplete="address-level2", maxlength=80)}</div>
      {field("project", "project", "Project or reference")}
    </fieldset>'''
    step2 = f'''<fieldset class="step" data-step="2">
      <legend><b>2</b>Area of application</legend>
      <p class="step-note">Everything in this step is optional. Leave blank what is not yet known.</p>
      <div class="chips-grid">
        {chips("gas_zone", "Gas atmosphere", ["Zone 1", "Zone 2"])}
        {chips("dust_zone", "Dust atmosphere", ["Zone 21", "Zone 22"])}
        {chips("gas_group", "Gas group", ["IIA", "IIB", "IIB + H2", "IIC"], "radio")}
        {chips("temperature_class", "Temperature class", ["T3", "T4", "T5", "T6"], "radio")}
        {chips("ingress_protection", "Ingress protection", ["IP65", "IP66", "Other"], "radio")}
        {chips("installation", "Installation", ["Indoor", "Outdoor"], "radio")}
      </div>
      {field("ambient", "ambient", "Ambient temperature", maxlength=60)}
      <p class="step-note">Needed only if it lies outside −20 °C to +40 °C.</p>
      {chips("certification", "Certification required", ["IECEx", "ATEX", "JPEx", "PESO", "Other"])}
    </fieldset>'''
    step3 = f'''<fieldset class="step" data-step="3">
      <legend><b>3</b>Requirement</legend>
      <div class="fl"><select id="product" name="product"><option value="">Not specified</option>{opts}</select><label for="product">Product</label></div>
      <div class="f-row">{field("quantity", "quantity", "Quantity", maxlength=40, extra=' inputmode="numeric"')}{field("required-by", "required_by", "Delivery required by", maxlength=60)}</div>
      <div class="fl"><textarea id="message" name="message" rows="4" required maxlength="6000" placeholder=" "></textarea><label for="message">Requirement</label><p class="field-error" id="message-error"></p></div>
      <p class="step-note">What the equipment is for, its size, the cable entries and the components to be fitted.</p>
      <details class="tech">
        <summary><span>Add technical details</span>{PLUS}</summary>
        <div class="tech-in">
          <h3>Electrical</h3>
          <div class="f-row f-4">{field("voltage", "rated_voltage", "Rated voltage, V", maxlength=30)}{field("current", "rated_current", "Rated current, A", maxlength=30)}{field("frequency", "frequency", "Frequency, Hz", maxlength=30)}{field("power", "power", "Power, kW", maxlength=30)}</div>
          {chips("supply", "Supply", ["AC", "DC"], "radio")}
          <h3>Enclosure</h3>
          <div class="f-row f-3">{field("size-l", "size_length", "Length, mm", maxlength=20)}{field("size-w", "size_width", "Width, mm", maxlength=20)}{field("size-h", "size_height", "Height, mm", maxlength=20)}</div>
          <p class="step-note">Enclosure size, or the largest space available for it.</p>
          {chips("material", "Material", ["Aluminium alloy", "Stainless steel"], "radio")}
          <h3>Cable entries</h3>
          <div class="f-row f-3">{field("entries", "entries", "Number of entries", maxlength=20)}{field("thread", "thread", "Thread, e.g. M25 or ¾ in NPT", maxlength=60)}{field("cable-dia", "cable_diameter", "Cable outer diameter, mm", maxlength=30)}</div>
          {chips("cable", "Cable", ["Armoured", "Unarmoured"], "radio")}
        </div>
      </details>
      {chips("documents", "Documents you can send by reply", ["Wiring diagram", "Drawings or pictures", "Technical description", "I/O list"])}
      {chips("supplied_before", "Has Kaysons supplied similar equipment to you before?", ["Yes", "No"], "radio")}
      <label class="check" for="privacy-consent"><input id="privacy-consent" type="checkbox" name="privacy_consent" value="Yes" required><span>Kaysons may use these details to reply to this enquiry, as described in the <a href="legal.html#privacy">privacy policy</a>.</span></label>
      <p class="field-error check-error" id="privacy-consent-error"></p>
      <div class="captcha" data-captcha hidden></div>
      <p class="field-error" id="captcha-error"></p>
    </fieldset>'''
    main += f'''<div class="wrap contact">
  <div data-stagger>
    <div class="c-block"><p class="label">Sales</p>
      <a class="big" href="mailto:sales@kaysonstechno.com">sales@kaysonstechno.com</a>
      <a href="tel:+917211116003">+91 72111 16003</a>
      <a href="tel:+917211116004">+91 72111 16004</a>
      <a href="tel:+917211116005">+91 72111 16005</a>
    </div>
    <div class="c-block"><p class="label">Office</p>
      <a href="tel:+912692235303">+91 2692 235303</a>
      <a href="tel:+912692229784">+91 2692 229784</a>
      <p class="muted">Monday to Saturday, 08:30 to 17:15 IST. It is now <span data-clock>--:--</span> at the works.</p>
    </div>
    <div class="c-block"><p class="label">Requirements form</p>
      <p class="muted">The same questions as a PDF, to fill in on screen or on paper and return by email.</p>
      <a class="link" href="assets/docs/Kaysons-Customer-Requirements-Form.pdf" download>Download the form (PDF, 2 pages) {ARROW}</a>
    </div>
  </div>
  <form class="form" id="enquiry-form" novalidate data-reveal>
    <div class="form-top">
      <h2>Enquiry</h2>
      <ol class="form-steps" aria-hidden="true"><li class="on"><b>1</b><span>Contact</span></li><li><b>2</b><span>Application</span></li><li><b>3</b><span>Requirement</span></li></ol>
    </div>
    <div class="honeypot" aria-hidden="true"><label>Leave this field empty<input name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
    {step1}
    {step2}
    {step3}
    <div class="form-nav">
      <button class="btn btn-line" type="button" data-back hidden>Back</button>
      <button class="btn" type="button" data-next hidden>Continue {ARROW}</button>
      <button class="btn form-submit" type="submit"><span>Send enquiry</span> {ARROW}</button>
    </div>
    <p class="form-status" role="status" aria-live="polite"></p>
    <section class="sent" hidden aria-labelledby="sent-heading" tabindex="-1">
      <h3 id="sent-heading">Enquiry sent</h3>
      <p>Thank you. The sales office will reply to <b data-sent-email></b>. If drawings or data sheets would help, send them to sales@kaysonstechno.com and mention your company name.</p>
    </section>
    <section class="prepared" hidden aria-labelledby="prepared-heading">
      <h3 id="prepared-heading">Send this enquiry by email</h3>
      <p data-prepared-note>The enquiry is ready. Send it from your email application, or copy the text into an email to sales@kaysonstechno.com.</p>
      <label class="sr-only" for="prepared-text">Enquiry text</label>
      <textarea id="prepared-text" readonly rows="8"></textarea>
      <div class="btn-row"><a class="btn" id="prepared-mail" href="mailto:sales@kaysonstechno.com">Open email application</a><button class="btn btn-line" id="copy-enquiry" type="button">Copy text</button></div>
    </section>
    <noscript><p>Please email the requirement to sales@kaysonstechno.com.</p></noscript>
  </form>
</div>
<section class="map" id="works">
  <div class="map-frame" data-map="{e(MAP_EMBED)}"><span class="ph-label">Map of the works</span></div>
  <div class="map-card" data-reveal>
    <p class="label">Registered office and works</p>
    <address>Kaysons Techno Equipments Private Limited<br>1802/7, Phase IV, G.I.D.C. Estate<br>Vitthal Udyognagar 388 121<br>Dist. Anand, Gujarat, India</address>
    <p class="map-coords">{COORDS}</p>
    <a class="btn" href="{MAPS}" target="_blank" rel="noopener noreferrer">Open in Google Maps {UPRIGHT}</a>
  </div>
</section>'''
    return page("contact.html", "Contact | Kaysons Techno Equipments",
                "Sales and office contacts, works address with map, and technical enquiry form of Kaysons Techno Equipments Private Limited, Vitthal Udyognagar, Gujarat.",
                "contact", main)


def legal():
    main = phead("Legal", "Privacy policy and website terms")
    main += '''<div class="wrap text-page">
<section id="privacy">
<h2>Privacy policy</h2>
<p><strong>Kaysons Techno Equipments Private Limited</strong> controls personal information submitted through this website. Privacy questions or requests may be sent to <a href="mailto:sales@kaysonstechno.com">sales@kaysonstechno.com</a>.</p>
<h3>Information and purpose</h3>
<p>When you contact us, we may receive your name, company, business email, telephone number and the project or technical information you choose to provide. We use it to respond, evaluate requirements, prepare proposals, coordinate business communications, maintain necessary records and protect the website.</p>
<h3>Sharing and external services</h3>
<p>We do not sell personal information. Information may be processed by service providers used for website hosting, email delivery and consented analytics, or disclosed where required by law. An enquiry sent from the contact page is delivered to our sales office by EmailJS, and the form is protected against automated submissions by Google reCAPTCHA, which loads from Google when the form is used and is governed by Google's terms and privacy practices. The map on the contact page is provided by Google Maps and loads from Google when it comes into view; links to Google Maps open an external service. Both are governed by Google's terms and privacy practices.</p>
<h3>Analytics, retention and security</h3>
<p>Optional analytics activates only after consent. Enquiry information is retained only as reasonably required for the business purpose, legal obligations and dispute management. We apply reasonable organisational and technical safeguards, but no internet transmission can be guaranteed completely secure.</p>
<h3>Your choices</h3>
<p>You may request access, correction or erasure of information, or withdraw consent, subject to applicable Indian law and legitimate record-keeping requirements. Contact the email above and provide enough information to identify the request. This business website is not directed to children.</p>
</section>
<section id="terms">
<h2>Website terms</h2>
<p>By using this website, you agree to these terms. The website provides general company and product information; it is not a certificate, engineering approval, quotation, warranty or substitute for product-specific technical review.</p>
<h3>Technical and certification information</h3>
<p>Product construction, ratings, protection concepts, hazardous-area suitability and certification scope may vary by model and configuration. Only the applicable certificate, approved drawing, datasheet and written Kaysons quotation govern a supplied product.</p>
<h3>Permitted use and ownership</h3>
<p>Website text, branding, graphics and documents belong to Kaysons or their respective owners. They may not be misrepresented, republished commercially or used unlawfully without permission. You must not interfere with the website or submit malicious, misleading or infringing material.</p>
<h3>Availability, links and liability</h3>
<p>We may update or withdraw website content without notice. External links are provided for convenience and are not controlled by Kaysons. To the extent permitted by law, Kaysons is not liable for indirect loss arising solely from reliance on general website content; rights that cannot legally be excluded remain unaffected.</p>
<h3>Law and contact</h3>
<p>These terms are governed by Indian law, with courts having jurisdiction in Gujarat, subject to applicable law. Questions may be sent to <a href="mailto:sales@kaysonstechno.com">sales@kaysonstechno.com</a>.</p>
</section>
</div>'''
    return page("legal.html", "Privacy policy and website terms | Kaysons Techno Equipments",
                "Privacy policy and terms of use of the Kaysons Techno Equipments website.", "legal", main)


def not_found():
    main = phead("Error 404", "This page does not exist.", "The address may have changed when the website was reorganised.")
    main += f'''<div class="wrap" style="padding-bottom:140px"><div class="btn-row"><a class="btn btn-light" id="nf-products" href="/products.html">Products {ARROW}</a><a class="btn btn-ghost" id="nf-home" href="/index.html">Home</a></div></div>
<script>(function(){{var p=location.pathname.split("/");var base=location.hostname.endsWith("github.io")&&p.length>2?"/"+p[1]+"/":"/";document.querySelectorAll("link[rel=stylesheet],link[rel=preload],link[rel=icon],script[src],img[src],a[href]").forEach(function(n){{var a=n.hasAttribute("href")?"href":"src";var v=n.getAttribute(a);if(v&&!/^(https?:|mailto:|tel:|#)/.test(v)){{n.setAttribute(a,base+v.replace(/^\\//,""));}}}});}})();</script>'''
    return page("404.html", "Page not found | Kaysons Techno Equipments", "The requested page was not found.", "none", main, noindex=True)


def build(out):
    pages = {"index.html": home(), "products.html": products(), "about.html": about(),
             "contact.html": contact(), "legal.html": legal(), "404.html": not_found()}
    for path, content in pages.items():
        for x in "det":
            content = content.replace(f"Ex {x},", f"Ex&nbsp;{x},").replace(f"Ex {x}<", f"Ex&nbsp;{x}<")
        with open(os.path.join(out, path), "w", encoding="utf-8") as f:
            f.write(content)
    urls = [p for p in pages if p != "404.html"]
    with open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + "".join(f"  <url><loc>{SITE}{'' if u == 'index.html' else u}</loc></url>\n" for u in urls) + "</urlset>\n")
    with open(os.path.join(out, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
    return sorted(pages)


if __name__ == "__main__":
    for p in build(sys.argv[1]):
        print(p)
