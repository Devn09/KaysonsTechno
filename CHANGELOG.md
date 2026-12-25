# Version 13 — 25 December 2026

Requested: the 3D models of version 12 looked computer-made, the site too plain, its layout and text not good enough; make it dark and cinematic, on the level of apple.com. The look was approved from still pictures and a short clip before the site was built.

- The products are no longer drawn live by the browser. They are photo-real film frames, calculated from the Kaysons CAD files with a light simulation (Blender Cycles): the enclosure, the M20B cable gland and the Type B sensor head.
- Home: the scroll moves the films. From the first screen into the glowing lamps; the cover screws come out and the enclosure opens on its wiring; the gland comes apart into its ten parts. Then the plug, the sensor head, the works, approvals. One short line of text per screen. On the first screen, a mouse still looks inside the enclosure.
- About: the five process stages play short films: a design screen, a pour, a face mill at work, powder coating, an insulation test.
- Products: the picture accordion stays, with the new pictures.
- Black, white and Kaysons red; Inter as the only typeface; Apple-like spacing, round buttons, short text.
- No WebGL any more: `stage.js`, `process.js` and `assets/models/` are gone, `film.js` plays the frames. It runs on every phone and PC browser, and from a folder.
- Upright films of their own for phones.

# Version 12 — 25 December 2026

Requested: version 11 was too bold; the way one product becomes the next was liked, but quieter; a different concept; the supplied M20B cable gland to be used on the site; the process stages to show the work they describe.

- New idea: a day. Flameproof equipment is on duty at every hour, so the home page passes from night through dawn, morning, noon, afternoon and dusk, and each product stands in the light of its hour. One product still turns into the next, now slowly and in plain satin metal, without fire, sparks or giant words.
- New look on every page: slate and white, one small red mark, colours taken from the sky; Barlow as the only typeface; sentence case; thin lines; quiet buttons. By day the page writes in ink and the header shows the logo for light grounds.
- The real cable gland: `M20B.step` (ten parts) replaces the stand-in on the home page and the products page, and is fitted to the entries of the enclosure and the plug.
- About, "From drawing to final test": five live scenes instead of four poses. Design: the enclosure on a design screen with grid, dimensions and a moving section plane. Cast: a ladle pours, the mould opens, the casting comes out. Machine: a face mill runs round the joint face. Finish: a powder gun coats the bare metal. Test: an insulation tester is connected and its reading builds up, then the cover closes. New files `process.js` and `assets/models/tools.js`.
- Home: the first screen, the five groups, the enclosure opening ("Made under one roof"), the works, approvals and industries. The four forging stages moved to the About page as the scenes above, so nothing is told twice.
- Products: every tile of the accordion and every range sheet stands in the light of its hour.
- Corrected: the cover screws now turn the right way when they come out; small grey text has a contrast of at least 4.5 to 1 at every hour.

# Version 11 — 23 December 2026

Requested: forget the skills and references used before, start from one goal (a website for Kaysons, a maker of flameproof products) and go all the way with it.

- One idea carries the site: the metal. The enclosure on the home page starts as a drop of molten metal, takes shape and cools into the finished product; each product melts into the next; "Made under one roof" pours, machines, coats and opens one enclosure step by step as the page scrolls. The light on the page comes from the metal: the giant words glow where they stand near it.
- `stage.js`: heat (glow, crust, cooling front), melting into a ball, bare metal and a coating front, a glowing edge on the look-inside circle. `home.js` rewritten, with bloom and sparks that run only while the metal is hot.
- New stylesheet written from scratch (`kaysons.css`), replacing ten versions of additions. One typeface, Archivo, narrow and heavy for headings and normal for text. Warm black, bone white, Kaysons red, and the orange of hot metal for what is active.
- Home: first screen with FLAMEPROOF beside the enclosure; the works on a sheet that slides over it; five full-screen product groups with a bar to jump between them; the four forging stages; approvals and industries in large type.
- About: the four stages now show the enclosure seen through, cast and glowing, being coated, and squared up for test.
- Product pictures re-lit to match. Contact form dark. Opening curtain, film grain, cards, marquee and the pill-shaped header removed.

# Version 10 — 22 December 2026

Requested: a more professional finish while keeping the character of version 9, with transitions and smooth scrolling where they help.

- Page change: a dark sheet with a red edge rises, the next page opens as it leaves, and the header stays in place. It works from a folder as well as on a server, and replaces the browser's own page transition.
- Headings rise line by line; range sheets, product tiles and the steps of the enquiry form move in from the side they lie on.
- Smooth scrolling: a longer, softer glide for mouse wheels, kept on at lower frame rates than before; links within a page travel in one movement that starts and ends gently.
- The header lines up with the content, steps aside while reading down and returns when the page moves up.
- Home: the brand sentence has its own side of the screen instead of lying over the enclosure; each product group shows its description while it is in view; the parts leave with their section, so there is no empty stretch before the approvals.
- Products: the whole accordion fits the first screen; closed tiles are darker and wake under the pointer.
- About: each approval mark stands on its own plaque on the dark ground. Contact: dark map.
- Phones: product tiles use pictures with the product in the middle (`sheet-*.webp`) instead of the wide desktop pictures; the live models are balanced so that what is seen is centred; closed tiles fade to dark behind their titles.
- Removed: repeated lines ("Everything under one roof", the large footer sentence, "Twelve ranges in five groups" on the group list), labels above headings that said the same as the heading, the caption on the works photograph, the blinking dot in the footer.

# Version 9 — 22 December 2026

Requested: version 8 (the light redesign) looked worse than version 7; go back to something bold and make it look professionally designed; no "KJC" or "illustration" captions on pictures; one enclosure instead of the whole series; present and describe the products the way BARTEC, R. STAHL and CMP do.

- Built on version 7, not on version 8. The light theme of version 8 is dropped.
- New art direction on every page: cool graphite ground lit from the upper right with a red glow from the lower left, film grain on desktop, Sora for headings, a dark glass header with the logo for dark grounds, arrows in red discs on the buttons, tracked labels with a red rule.
- The live model now stands in its own light on a faint measuring grid, with a shadow under it.
- Every picture caption and credit is removed ("KJC series, from Kaysons CAD", "Illustration", "drawn live from Kaysons CAD", "Internal layout shown for illustration"), and the series name is gone from the text and the picture descriptions.
- Products: the Enclosures tile shows one enclosure instead of the series. Range sheets are dark and laid out like a data sheet (highlights, description, technical data), after the product pages of BARTEC, R. STAHL and CMP, with a centred picture where a model exists and a link to the PDF requirements form.
- Home: approvals and industries are two cards that light up under the pointer.
- About: "From drawing to final test" no longer follows the scroll. It plays through four stages by itself and is worked by clicking, arrows, Play/Pause or the arrow keys.
- Kept from version 8: the sensor head made from `Type B.step`, the fillable PDF form (linked from the Contact page and the range sheets), the viewer in `stage.js`, the converter fixes.
- Contact, legal and error pages are dark like the rest; the enquiry form stays a light sheet.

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
