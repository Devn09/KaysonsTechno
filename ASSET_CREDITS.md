# Asset provenance

- Company logo, compact mark and approval marks (`assets/approvals/`): retained from the supplied Kaysons website package. `assets/kaysons-logo-dark.png` is the same logo recoloured for dark backgrounds (opening curtain and footer). JPEx is set in type until its artwork is supplied. Show only the marks for which current approvals are held.
- Enclosure pictures (`assets/hero/`, `assets/products/`): rendered from the Kaysons STEP model "KJC H" with the scripts in `tools/render/`. Cover operators, cable glands and internal components in the home page picture are generic models made for the picture.
- Works photograph (`assets/kaysons-works*.webp`): supplied by Kaysons (640 px original), cleaned, enlarged and lightly toned.
- Figtree (`assets/fonts/`), by The Figtree Project Authors: SIL Open Font License 1.1, licence in `assets/fonts/Figtree-LICENSE.txt`. The files are those shipped with the Astryx neutral theme (`@astryxdesign/theme-neutral`, MIT). Hosted locally; no font request leaves the site.
- Colours, radii and type scale follow the Astryx neutral theme (Meta Platforms, MIT licence). No Astryx code is included.
- No stock photography. Third-party services load only when used: the Google map on the contact page when it comes into view, Google reCAPTCHA on the last step of the enquiry form once it is configured, and EmailJS when an enquiry is sent.

## Version 6

- `assets/models/kjc.js`: tessellated from `KJC H.step` supplied by Kaysons on 11 December 2026; cover operators, internal devices and cable glands are generic shapes made for this site.
- `assets/models/head.js`: made from Kaysons CAD (`Type B.step`), simplified for the browser.
- `assets/models/gland.js`, `plug.js`, `operators.js`: illustrative models made for this site from simple shapes; they do not show a particular Kaysons product.
- `assets/products/group-enclosures.webp`: KJC sizes A to H, tessellated from the STEP files supplied by Kaysons and drawn by the site's own stage.
- `assets/products/group-gland.webp`, `group-plug.webp`, `group-operators.webp`, `group-head.webp`, `assets/hero/kjc-apart.webp`, `assets/process/*.webp`: pictures of the models above, drawn by the site's own stage.
- `stage.js`: written for this site; no third-party code.
