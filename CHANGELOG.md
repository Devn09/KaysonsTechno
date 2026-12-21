# Version 8 — 22 December 2026

Requested: the Type B sensor head from its STEP file; a fillable PDF form like BARTEC's; something other than scroll-driven motion for the About page; a better colour scheme and style throughout. Astryx and the unslop skill were named as references.

- New look on every page. Light, neutral surfaces with the greys, radii and typeface (Figtree) of the Astryx neutral theme. The live models sit in dark viewer windows; the product tiles and the footer are the only other dark surfaces. Kaysons red is kept for the logo and for a small lamp dot beside what is selected; a green dot marks what is live.
- Header is a plain white bar. Buttons are rectangles with a 10 px radius. Headings and buttons no longer end with a period.
- Removed: opening curtain, pointer companion, magnetic buttons, ember under picture slots, scroll progress line, wheel smoothing, parallax, drifting industries line, reveal-on-scroll, page-to-page transition, the count-up on the About figures, the large grey sentence in the footer.
- Home page: the enclosure has its own viewer with three buttons (Assembled, Inside, Apart). "Made under one roof" and "Everything under one roof" are merged into one section with the works photograph. Approvals and industries are plain lists.
- About page rebuilt without scroll-driven motion: the four stages of manufacture are chosen by clicking, with Previous and Next, or with the arrow keys.
- Sensor head: `assets/models/head.js` and `assets/products/group-head.webp` are now made from `Type B.step` (body, screw cover on its inclined joint, seal ring). Captions changed from "Illustration" to "Type B head, from Kaysons CAD".
- `stage.js`: new `KStage.viewer()` (a viewer window with its own canvas, drawn only while on screen and only when something moves) and a `local` option that fits the model to the canvas instead of the window.
- Contact page: boxed form fields; link to the new fillable PDF, `assets/docs/Kaysons-Customer-Requirements-Form.pdf` (two pages, 139 fields).
- Fonts: Figtree replaces Inter (`assets/fonts/`, licence included).
- `tools/render/tess.py` can now convert files with long trimmed B-spline faces without running out of memory.

# Version 7 — 11 December 2026

Requested: the home page revolved around the enclosure and did not read as a home page for Kaysons; make it central; enhance the About page; the products page is good.

- Home page reordered around Kaysons: opening statement about the company with three facts, the brand sentence, "What Kaysons makes" (five groups, each with its model, link to Products), "Made under one roof" (the enclosure taken apart, link to the process on the About page), approvals (link to About), industries, the works, contact. The separate "See straight through it" chapter is gone; the see-through view is now a short moment before the enclosure comes apart, and the mouse lens stays on the first screen.
- About page rebuilt: dark like the rest of the site; head with the works photograph; Kaysons in four figures (1996, years since, twelve ranges, one site) that count up; the company text; "From drawing to final test" as a pinned section in which the live enclosure follows the four steps; quality and approvals as before.
- New file `about.js`. The About page now also loads `stage.js` and the KJC model.
- Products and Contact pages unchanged.

# Version 6 — 11 December 2026

Requested: the site did not flow as a whole, the products page looked unchanged, and the phone showed half of the render.

- Home page rebuilt around a live 3D model of the KJC enclosure (WebGL 2, no libraries, `stage.js`). One model stays on screen from the first screen to the product groups: it assembles on opening, turns when dragged, shows its inside under the mouse, turns see-through, comes apart into fasteners, cover, mounting plate and body, reassembles behind the statement, and gives way to a model for each product group.
- The model is fitted to the free space on every frame, so the whole enclosure is visible on a phone; on a phone the parts lift upwards, on a wide window they lay out sideways.
- The old picture lens, the sideways product strip and the white statement section are gone; the home page is one dark piece from top to bottom.
- Products page: every group panel of the image accordion now has a picture (the KJC sizes side by side from CAD; illustrations for the other four groups), the page opens dark, and the accordion sits on the first screen. Four range sheets gained the same pictures.
- Inner pages open with a dark head so that every page starts the same way as the home page.
- Models: `assets/models/kjc.js` from `KJC H.step`; `gland.js`, `plug.js`, `operators.js`, `head.js` are illustrative. Light is baked into each model for the assembled and the taken-apart state.
- Fallback: still pictures and plain sections without WebGL 2, with reduced motion, or without JavaScript.
- Fixed: the captcha message on the enquiry form now appears directly under the captcha.

# Version 5 — 11 December 2026

- Home page: the explosion scene and the line "Inside, an explosion. Outside, nothing." are gone. The hero is now the KJC H enclosure, rendered from its STEP file with cover operators fitted, and a lens that shows the inside; scrolling opens it fully. Headline: "Engineered for hazardous areas."
- The "Reading the nameplate" section is removed.
- Works photograph added on the home page and the About page (supplied photo, cleaned and enlarged).
- Products page: an image accordion of the five groups replaces the filter and the grid of twelve tiles. The range sheets are unchanged.
- Enquiry form: rebuilt as a three-step technical enquiry (contact; area of application; requirement, with optional electrical, enclosure and cable-entry details). It sends directly through EmailJS with a reCAPTCHA v2 check once `site-config.js` is filled in; until then it prepares an email as before.
- Approvals: CE and CIMFR removed, JPEx added.
- Fixed: a photograph revealed by clipping never appeared, because a fully clipped element is not counted as in view.

# Version 4.1 — 27 November 2026

Fixes after the first run on a phone and on a 2560 x 1440 desktop monitor.

- Large screens: the whole design now scales with the window above 1440 x 768 (sizes moved from pixels to rem; the root size grows with the window). A large monitor shows the same composition as a laptop instead of a small page in a large frame. Phones and laptops render exactly as before.
- Speed: the enclosure scene is drawn with small pre-rendered images, one per spark, instead of long stroked paths. Measured on Intel Iris Xe at 2545 x 1300, drawing a peak frame fell from 25–42 ms to 6–8 ms.
- The scene now watches its own frame time and steps its detail down by itself on a slow device. If frames stay slow, mouse-wheel smoothing switches off and the browser scrolls natively.
- Wheel smoothing applies only to notched mouse wheels; trackpads and touch scroll natively.
- Pacing: held chapters are about a quarter shorter, the opening curtain lifts sooner, reveals are quicker.
- The words under the small enclosure are placed from the enclosure itself, so they cannot collide at any window size. The scroll cue moved level with the counters.
- Stylesheet and script addresses carry a version tag (?v=4.1) so browsers fetch the new files after an update.

# Version 4 — 27 November 2026

- New brand idea carried through the site: "Inside, an explosion. Outside, nothing."
- Home page rebuilt as a scroll story: interactive enclosure scene, camera pull-back, statement, sideways product groups, the example marking read part by part, the works frame, industries.
- Header is now a floating white bar, so the logo is on white and visible at every scroll position and on every background.
- The works location is shown on the home page (place, coordinates, live local time), at the top of the contact page, in the phone menu, and on a map on the contact page.
- Added: opening curtain, pointer companion, magnetic buttons, ember under photograph slots, scroll-speed industries line, new page transition, footer signature.
- Stock refinery photograph removed. Scripts restructured so that features fail independently.
