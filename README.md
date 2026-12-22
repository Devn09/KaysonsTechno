# Kaysons Techno Equipments Private Limited — website

Version 10, 22 December 2026. Static HTML, CSS and JavaScript for GitHub Pages; no build step and no external libraries. The home page and the About page draw the KJC enclosure live in the browser with WebGL 2.

To look at it on a PC before publishing: extract the whole zip to a folder first, then open `index.html` from that folder. Opening `index.html` from inside the zip shows a bare page, because the stylesheet and scripts are not extracted with it.

Replace the previous website files as a complete set (delete the old files first), keeping the repository's `.git` folder and the `CNAME` file. `GITHUB_DESKTOP_WINDOWS.md` describes the steps.

## Pages

| File | Content |
| --- | --- |
| `index.html` | Opening statement beside the live enclosure, the brand sentence, what Kaysons makes (five groups, each with its own model), how it is made (the enclosure taken apart), approvals and industries as two cards, the works |
| `products.html` | The five product groups as an image accordion; each range opens as a side sheet laid out like a data sheet: highlights, description, technical data |
| `about.html` | The works photograph, Kaysons in four figures, the company, the four-stage process worked by clicking and shown on the live enclosure, quality and approvals |
| `contact.html` | Contacts, the three-step technical enquiry form, a link to the fillable PDF requirements form (`assets/docs/`), map of the works |
| `legal.html`, `404.html` | Privacy and terms (footer link); page not found |

Scripts: `kaysons.js` runs on every page; `stage.js` (the live 3D stage) with `home.js` on the home page and with `about.js` on the About page. The models are in `assets/models/`.

## The look

Dark throughout: a cool graphite ground with light in it (a cool light from the upper right, a red glow from the lower left, film grain on desktop), white type, Kaysons red. Headings are set in Sora, text in Inter. The header is dark glass with the logo for dark grounds. Buttons carry their arrow in a red disc. No picture carries a caption or a series name.

## What moves, and how it degrades

- Opening curtain with the logo, once per visit.
- Home page: the live enclosure assembles itself beside the opening statement, in its own light, on a faint grid, with a shadow under it. Dragging (or swiping) turns it; with a mouse, moving over it shows the inside through a round lens. It steps back behind the brand sentence, then changes into each of the five product groups in turn, and in "Made under one roof" it is seen through and taken apart.
- About page: the four figures count up once. "From drawing to final test" does not follow the scroll: it plays through its four stages by itself (a red line shows the time left) until the visitor clicks a stage, uses the arrows, Play/Pause or the arrow keys, or drags the model.
- The two cards on the home page (approvals, industries) light up under the pointer.
- The model always fits the space it is given, on a phone as well.
- Without WebGL 2 (very old browsers), with "reduce motion" switched on, or if the model cannot load, the pages show still pictures in plain sections instead, and nothing plays by itself.
- Products: the image accordion opens a group on hover, click or with the arrow keys; on a phone the panels stack and open on tap.
- Contact: the enquiry form is taken in three steps (contact, area of application, requirement). Without JavaScript all three are shown at once.
- Everywhere: a floating header that steps aside while reading down, smooth wheel scrolling (switched off by itself on a device that cannot keep up), headings that rise line by line, a page change with a dark sheet and a red edge, pointer companion with labels, magnetic buttons, live local time at the works. With "reduce motion" none of this runs.
- Screen sizes: the design is sized in rem. Up to a 1440 x 768 window the root size is 16 px; above that it grows with the window, so a large monitor shows the same composition as a laptop. Keep new CSS in rem for the same reason.

## Before publishing

1. Enquiry form: it sends directly only after EmailJS and the captcha are set up; `SETUP_EMAILJS_ANALYTICS.md` has the steps. Until then it prepares an email for the visitor to send.
2. Models: the enclosure (`KJC H.step`) and the sensor head (`Type B.step`) come from Kaysons CAD. The enclosure's cover operators, glands and internals are generic stand-ins, and the cable gland, plug and socket and operator panel shown for the other groups are stand-in models until their CAD files or photographs are supplied. On the sensor head, four thread flanks inside the two cable entries could not be converted and are drawn as plain bores. By request, no picture says which of these it is.
3. Technical data on the range sheets (`DATA` and `HIGHLIGHTS` in `tools/catalogue.py`) states only what holds for a whole range. Check each line against the current certificates before publishing, and add model-specific data (marking, IP rating, ambient range, sizes) where a certificate covers it.
4. Approvals on the home and About pages: IECEx, ATEX, JPEx, PESO, DGMS, EIL. Show only those currently held; JPEx is set in type until its artwork is supplied.
5. Seven range sheets on the products page still have black photograph slots; they are labelled "Product photograph". Supply them as described in `CONTENT_GUIDE.md`.

## How the pages are produced

The pages are generated by `tools/build_site.py` from `tools/catalogue.py`. To regenerate, from the site folder: `python tools/build_site.py .` (Python 3, no packages). `tools/render/` holds the scripts that made the enclosure pictures; they are not needed to run the site. `tools/stage/` holds the scripts that turn a STEP file into the models the live stage draws.
