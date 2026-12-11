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
