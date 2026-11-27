"""Generates the Kaysons static site (version 4). Usage, from the site folder:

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

VER = "4.1"  # appended to the stylesheet and script addresses so browsers fetch the new files after an update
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
    inner = f'<img src="{e(image)}" alt="{e(alt)}" loading="lazy">' if image else f'<span class="ph-label">{e(label)}</span>'
    return f'<{tag} class="ph"{attrs}>{inner}{extra}</{tag}>'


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
    <a class="brand" href="index.html" aria-label="Kaysons Techno Equipments Private Limited, home"><img src="kaysons-logo.jpg" width="500" height="93" alt="Kaysons Techno Equipments Pvt. Ltd."></a>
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
    <h2 class="display-2" data-reveal>{e(title)}</h2>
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
  <p class="wrap ftr-sign" aria-hidden="true">Inside, an explosion. <b>Outside, nothing.</b></p>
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
<meta name="theme-color" content="#0a0a0a">
<link rel="icon" href="kaysons-mark.png" type="image/png">
<link rel="apple-touch-icon" href="kaysons-mark.png">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}kaysons-logo.jpg">
<link rel="preload" href="assets/fonts/inter-display-500.woff" as="font" type="font/woff" crossorigin>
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
    <p class="label" data-reveal>{e(label)}</p>
    <h1 class="{cls}" data-reveal style="--i:1">{h1}</h1>
    {lead_html}{extra}
  </div>
</section>'''


# --------------------------------------------------------------------------- pages

def home():
    items = ""
    for g in GROUPS:
        n = sum(1 for r in RANGES if r["group"] == g["id"])
        ph = photo(g.get("image"), g["title"], extra=f'<span class="ph-open">{ARROW}</span>')
        items += f'''<a class="hz-item" href="products.html#group-{g["id"]}" data-cursor="View">{ph}<span class="hz-cap"><h3>{e(g["title"])}</h3><span>{n} {"range" if n == 1 else "ranges"}</span></span></a>'''
    items += f'''<a class="hz-item hz-end" href="products.html" data-cursor="View"><span class="hz-end-in"><span>All twelve ranges</span>{ARROW}</span></a>'''
    sectors = ["Oil and gas", "Refineries", "Petrochemicals", "Chemicals", "Pharmaceuticals", "Mining", "Power", "Process industries"]
    track = "".join(f"<span>{e(s)}</span><i></i>" for s in sectors)
    track_dup = "".join(f'<span aria-hidden="true">{e(s)}</span><i aria-hidden="true"></i>' for s in sectors)
    decode = [
        ("Ex", "Explosion protection", "The equipment is built and certified to the IEC 60079 series for use in explosive atmospheres."),
        ("db", "Flameproof enclosure", "An ignition inside is contained. The gases that escape are cooled in the joints until they can no longer ignite the atmosphere outside."),
        ("IIC", "Gas group", "Suitable for every gas group up to IIC, which includes hydrogen and acetylene, the most easily ignited."),
        ("T6", "Temperature class", "No surface exceeds 85 °C in service."),
        ("Gb", "Equipment protection level", "A high level of protection, for use in Zone 1 and Zone 2."),
    ]
    marks = " ".join(f"<span>{t}</span>" for t, _, _ in decode)
    decode_items = "".join(f'<li><span class="dec-tok">{t}</span><div><h3>{e(h)}</h3><p>{e(p)}</p></div></li>' for t, h, p in decode)
    main = f'''<section class="hero" id="top">
  <div class="hero-stick" data-cursor="Ignite">
    <canvas class="hero-canvas" aria-hidden="true"></canvas>
    <div class="hero-frame" aria-hidden="true"></div>
    <h1 class="sr-only">Inside, an explosion. Outside, nothing. Kaysons flameproof and increased-safety equipment for hazardous areas.</h1>
    <div class="hero-a" aria-hidden="true">
      <p class="display"><span class="ln"><span>Inside,</span></span><span class="ln"><span>an explosion.</span></span></p>
    </div>
    <div class="hero-hud">
      <span class="hud-hint">Click to ignite</span>
      <span class="hud-count">Ignitions <b data-ignitions>000</b><i></i>Escaped <b>000</b></span>
    </div>
    <div class="hero-b">
      <p class="display-2" aria-hidden="true">Outside, nothing.</p>
      <p class="hero-sub">That is the principle of a flameproof enclosure, and what Kaysons has built since 1996: electrical equipment for hazardous areas.</p>
      <div class="btn-row"><a class="btn btn-light" href="products.html" data-cursor="">Explore products {ARROW}</a><a class="btn btn-ghost" href="about.html" data-cursor="">About Kaysons</a></div>
    </div>
    <p class="hero-cue" aria-hidden="true"><span>Scroll to step outside</span><i></i></p>
  </div>
</section>
<section class="statement" id="statement">
  <div class="statement-stick">
    <div class="wrap cols">
      <p class="label c-label" data-reveal>Kaysons</p>
      <p class="statement-text c-main" data-scrub>For more than thirty years, Kaysons has made one thing: electrical equipment that stays safe where gas and dust can ignite.</p>
    </div>
  </div>
</section>
<section class="hz" id="groups" aria-label="Product groups">
  <div class="hz-stick">
    <div class="wrap hz-head"><h2 data-reveal>Five product groups</h2><p class="hz-count" aria-hidden="true"><b>01</b><span>/ 05</span></p></div>
    <div class="hz-track" data-hz>{items}</div>
    <div class="wrap"><div class="hz-bar" aria-hidden="true"><i></i></div></div>
  </div>
</section>
<section class="dec" aria-label="How to read an Ex marking">
  <div class="dec-stick">
    <div class="wrap">
      <p class="label" data-reveal>Reading the nameplate. Example marking</p>
      <p class="dec-mark" aria-hidden="true">{marks}<i class="dec-line"></i></p>
      <ol class="dec-list">{decode_items}</ol>
    </div>
  </div>
</section>
<section class="works" id="works">
  <div class="works-stick">
    {photo(None, label="Works film or photograph", tag="div", attrs="")}
    <div class="wrap works-copy">
      <p class="label">The works</p>
      <h2 class="display-2">Everything under one roof.</h2>
      <dl class="works-facts">
        <div><dt>Location</dt><dd>Vitthal Udyognagar, Gujarat, India</dd></div>
        <div><dt>Coordinates</dt><dd>{COORDS}</dd></div>
        <div><dt>Local time</dt><dd><span data-clock>--:--</span> IST</dd></div>
      </dl>
      <div class="btn-row"><a class="btn btn-light" href="about.html">About Kaysons {ARROW}</a><a class="btn btn-ghost" href="{MAPS}" target="_blank" rel="noopener noreferrer">Open in Google Maps {UPRIGHT}</a></div>
    </div>
  </div>
</section>
<section class="mq-wrap" aria-label="Industries served">
  <div class="wrap"><p class="label" data-reveal>Industries served</p></div>
  <div class="mq" data-marquee><div class="mq-track">{track}{track_dup}</div></div>
</section>'''
    return page("index.html", "Kaysons Techno Equipments | Inside, an explosion. Outside, nothing.",
                "Flameproof and increased-safety enclosures, cable glands, entry accessories, plugs and sockets and sensor heads for hazardous areas, from Kaysons Techno Equipments Pvt. Ltd., Gujarat.",
                "home", main, cta=("Have a project in a hazardous area?", "Contact the sales office", "contact.html"),
                extra_head=ORG_LD, scripts=f'<script src="home.js?v={VER}" defer></script>\n')


def sheet(r):
    feats = "".join(f"<li>{e(f)}</li>" for f in r["features"])
    series = ""
    if r.get("series"):
        rows = ""
        for s in r["series"]:
            docs = "".join(f'<a href="{e(d["href"])}">{e(d["label"])}</a>' for d in s.get("documents", []))
            rows += f'<li><strong>{e(s["name"])}</strong><span>{e(s.get("note", ""))}</span>{docs}</li>'
        series = f'<div class="series-list"><h3>Series</h3><ul>{rows}</ul></div>'
    return f'''<div class="sheet" id="{r["id"]}" role="dialog" aria-modal="true" aria-labelledby="t-{r["id"]}">
  <a class="scrim" href="#_" tabindex="-1" aria-label="Close" data-cursor="Close"></a>
  <div class="sheet-panel">
    <a class="sheet-close" href="#_">Close {CLOSE}</a>
    {photo(r.get("image"), r["title"], tag="div")}
    <div class="sheet-body">
      <p class="label">{e(GROUP_TITLE[r["group"]])}</p>
      <h2 id="t-{r["id"]}">{e(r["title"])}</h2>
      <p class="sheet-lead">{e(r["lead"])} {e(r["text"])}</p>
      <ul class="feat">{feats}</ul>
      {series}
      <p class="sheet-actions"><a class="btn" href="contact.html" data-enquire="{e(r["title"])}">Enquire about this range {ARROW}</a></p>
    </div>
  </div>
</div>'''


def products():
    scope = '''<dl class="scope" data-reveal style="--i:3">
      <div><dt>Types of protection</dt><dd>Ex d, Ex e, Ex t</dd></div>
      <div><dt>Equipment groups</dt><dd>I, IIA, IIB, IIC, IIIC</dd></div>
      <div><dt>Hazardous areas</dt><dd>Zones 1, 2, 21, 22</dd></div>
      <div><dt>Entry threads</dt><dd>Metric and NPT</dd></div>
    </dl>'''
    buttons = '<button type="button" data-filter="all" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" data-filter="{g["id"]}" aria-pressed="false">{e(g["title"])}</button>' for g in GROUPS)
    tiles = ""
    for r in RANGES:
        ph = photo(r.get("image"), r["title"], extra=f'<span class="ph-open">{PLUS}</span>')
        tiles += f'''<li data-group="{r["group"]}"><a class="tile" href="#{r["id"]}" data-cursor="Open">{ph}<span class="tile-group">{e(GROUP_TITLE[r["group"]])}</span><h2 class="tile-title">{e(r["title"])}</h2></a></li>'''
    sheets = "".join(sheet(r) for r in RANGES)
    main = phead("Products", "From the enclosure to the last blanking plug.",
                 "Five product groups cover the electrical installation in a hazardous area: enclosure, cable entry, connection, control and sensing.", extra=scope)
    main += f'''<div class="filter">
  <div class="filter-in">{buttons}<span class="filter-count" aria-live="polite">{len(RANGES)} ranges</span></div>
</div>
<div class="wrap">
  <ul class="grid" data-stagger>{tiles}</ul>
</div>
{sheets}'''
    return page("products.html", "Products | Kaysons Techno Equipments",
                "Kaysons product range: Ex d and Ex e enclosures, cable glands and entry accessories, plugs and sockets, cover mounting accessories, sensor and connector heads.",
                "products", main, cta=("Not sure which range fits?", "Ask the sales office", "contact.html"))


def about():
    marks = [("iecex.png", "IECEx"), ("atex.webp", "ATEX"), ("ce.webp", "CE"), ("peso.jpg", "PESO"), ("cimfr.png", "CIMFR"), ("dgms.png", "DGMS"), ("eil.png", "EIL")]
    marks_html = "".join(f'<li><img src="assets/approvals/{f}" alt="" loading="lazy">{n}</li>' for f, n in marks)
    main = phead("About us", "One discipline since 1996.",
                 "Kaysons Techno Equipments designs and makes electrical equipment for explosive gas and dust atmospheres.", cls="display")
    main += f'''<section class="bleed" data-reveal="clip"><div class="bleed-in" data-parallax="7">{photo(None, label="Works photograph", tag="div")}</div></section>
<section class="sec">
  <div class="wrap cols">
    <p class="label c-label" data-reveal>Company</p>
    <div class="story c-main" data-stagger>
      <p>Kaysons was established on 13 February 1996 at Vitthal Udyognagar, in the Anand district of Gujarat. The registered office and the works share one site.</p>
      <p>Design, foundry, machining, finishing, assembly and testing answer to one management, so the certified design and the finished product stay under a single quality system.</p>
    </div>
  </div>
</section>
<section class="sec sec-dark">
  <div class="wrap">
    <div class="sec-head"><h2 data-reveal>From drawing to final test</h2></div>
    <div class="draw" data-draw></div>
    <ol class="steps" data-stagger>
      <li><h3>Design</h3><p>Each order starts from the specification, the area classification and the cable schedule. A general arrangement drawing is approved before manufacture.</p></li>
      <li><h3>Cast and machine</h3><p>Aluminium alloy and stainless-steel castings are poured in the Kaysons foundry, every heat verified by spectrometer, then machined on vertical machining centres.</p></li>
      <li><h3>Finish</h3><p>Powder coating, liquid painting, pickling and passivation in the works, in the colour specified.</p></li>
      <li><h3>Test</h3><p>Joints, threads and coatings are gauged. Assembled equipment is tested for dielectric strength and insulation resistance before release.</p></li>
    </ol>
  </div>
</section>
<section class="sec" id="approvals">
  <div class="wrap quality">
    <div>
      <h2 data-reveal>Quality and approvals</h2>
      <p class="lead" data-reveal style="margin-top:28px">Quality processes are structured around ISO 9001:2015 and the requirements of ISO/IEC 80079-34 for the manufacture of Ex equipment.</p>
      <p class="lead muted" data-reveal>The approved drawing, the product specification and the scope of the applicable certificate govern the release of every unit.</p>
    </div>
    <div data-reveal>
      <ul class="marks">{marks_html}<li aria-hidden="true"></li></ul>
      <p class="marks-note">Approvals depend on the model and its configuration. The certificate for the selected model is supplied with the offer.</p>
    </div>
  </div>
</section>'''
    return page("about.html", "About us | Kaysons Techno Equipments",
                "Kaysons Techno Equipments Private Limited, established 1996 at Vitthal Udyognagar, Gujarat: the company, how its equipment is made, quality and approvals.",
                "about", main, cta=("Visit the works in Vitthal Udyognagar.", "Find the works", "contact.html#works"))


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
                 "Send the specification, the area classification and the cable schedule. Drawings and data sheets can be attached to the email.", extra=where)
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
  </div>
  <form class="form" id="enquiry-form" novalidate data-reveal>
    <h2>Enquiry</h2>
    <p class="form-intro">The form prepares an email to the sales office, which you send from your own email application.</p>
    <div class="honeypot" aria-hidden="true"><label>Leave this field empty<input name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
    <div class="f-row">
      <div class="fl"><input id="from-name" name="from_name" autocomplete="name" required maxlength="100" placeholder=" "><label for="from-name">Name</label><p class="field-error" id="from-name-error"></p></div>
      <div class="fl"><input id="company" name="company" autocomplete="organization" required maxlength="160" placeholder=" "><label for="company">Company</label><p class="field-error" id="company-error"></p></div>
    </div>
    <div class="f-row">
      <div class="fl"><input id="reply-to" name="reply_to" type="email" autocomplete="email" required maxlength="254" placeholder=" "><label for="reply-to">Email</label><p class="field-error" id="reply-to-error"></p></div>
      <div class="fl"><input id="phone" name="phone" type="tel" autocomplete="tel" required maxlength="40" placeholder=" "><label for="phone">Telephone, with country code</label><p class="field-error" id="phone-error"></p></div>
    </div>
    <div class="fl"><select id="product" name="product"><option value="">Not specified</option>{opts}</select><label for="product">Product</label></div>
    <div class="fl"><textarea id="message" name="message" rows="4" required maxlength="6000" placeholder=" "></textarea><label for="message">Requirement</label><p class="field-error" id="message-error"></p></div>
    <label class="check" for="privacy-consent"><input id="privacy-consent" type="checkbox" name="privacy_consent" value="Yes" required><span>Kaysons may use these details to reply to this enquiry, as described in the <a href="legal.html#privacy">privacy policy</a>.</span></label>
    <p class="field-error check-error" id="privacy-consent-error"></p>
    <button class="btn form-submit" type="submit"><span>Prepare enquiry email</span> {ARROW}</button>
    <p class="form-status" role="status" aria-live="polite"></p>
    <section class="prepared" hidden aria-labelledby="prepared-heading">
      <h3 id="prepared-heading">Prepared enquiry</h3>
      <p>Send it from your email application, or copy the text into an email to sales@kaysonstechno.com.</p>
      <label class="sr-only" for="prepared-text">Prepared enquiry text</label>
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
                "Sales and office contacts, works address with map, and enquiry form of Kaysons Techno Equipments Private Limited, Vitthal Udyognagar, Gujarat.",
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
<p>We do not sell personal information. Information may be processed by service providers used for website hosting, email delivery and consented analytics, or disclosed where required by law. The map on the contact page is provided by Google Maps and loads from Google when it comes into view; links to Google Maps open an external service. Both are governed by Google's terms and privacy practices.</p>
<h3>Analytics, retention and security</h3>
<p>Optional analytics activates only after consent. Enquiry information is retained only as reasonably required for the business purpose, legal obligations and dispute management. We apply reasonable organisational and technical safeguards, but no internet transmission can be guaranteed completely secure.</p>
<h3>Your choices</h3>
<p>You may request access, correction or erasure of information, or withdraw consent, subject to applicable Indian law and legitimate record-keeping requirements. Contact the email above and provide enough information to identify the request. This business website is not directed to children.</p>
</section>
<section id="terms">
<h2>Website terms</h2>
<p>By using this website, you agree to these terms. The website provides general company and product information; it is not a certificate, engineering approval, quotation, warranty or substitute for product-specific technical review.</p>
<h3>Technical and certification information</h3>
<p>Product construction, ratings, protection concepts, hazardous-area suitability and certification scope may vary by model and configuration. Only the applicable certificate, approved drawing, datasheet and written Kaysons quotation govern a supplied product. Markings shown as examples on this website describe how a marking is read and are not the rating of a particular product.</p>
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
    main = phead("Error 404", "Nothing here. Not even a spark.", "The address may have changed when the website was reorganised.")
    main += f'''<div class="wrap" style="padding-bottom:140px"><div class="btn-row"><a class="btn" id="nf-products" href="/products.html">Products {ARROW}</a><a class="btn btn-line" id="nf-home" href="/index.html">Home</a></div></div>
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
