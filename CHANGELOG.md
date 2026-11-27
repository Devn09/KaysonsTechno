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
