# Adding content

All product content is in `tools/catalogue.py`. Run `python tools/build_site.py .` in the site folder after any change.

## Photographs

A photograph slot is black, with a small label, until an image is given.

- Range photograph (top of its sheet on the Products page): add `"image": "assets/products/<file>.webp"` and `"alt"` to the range. Landscape, about 16:10.
- Group photograph: in `GROUPS`, `"image"` is the upright 4:5 picture for the home page; `"image_wide"` is the landscape 16:10 picture for the Products page accordion. In the wide picture place the product right of centre on black: the group name and its ranges are written over the left and the bottom, and a closed panel shows a vertical slice through the product.
- Works photograph (home page and About page): `assets/kaysons-works.webp` and the 800 px copy `assets/kaysons-works-800.webp`. Replace both files to change it; square, 1600 px or larger.

WebP or JPEG. Photographs on a near-black background (#1b1b1b) suit this design best: they match the dark product tiles and viewer windows.

## The live models

`assets/models/kjc.js` is made from `KJC H.step` by `tools/stage/webmodel.py`. The casting, cover, base plate, lugs and the fourteen cover bolts are the CAD geometry; the operators on the cover, the devices and terminals on the mounting plate and the two cable glands are generic stand-ins added by the script.

`assets/models/head.js` is made from `Type B.step` the same way: body, screw cover and seal ring, with the cover unscrewing along its inclined joint. The STEP file is first converted once to a cache (`tess.load`, chord tolerance 0.45 mm, `KAYSONS_DROP_BAD=1`), which `head()` in the script then reads. Four thread flanks in the two cable entries cannot be converted and are replaced by plain bores.

The models for the other three groups (`gland.js`, `plug.js`, `operators.js`) are illustrative and built from simple shapes in the same script. To replace any of them with the real product, send its STEP file: the script reads STEP directly, splits the parts into groups and bakes the light. Each group in a model carries its own direction and distance of travel, which is what the "take it apart" movement uses.

The pictures on the products page (`assets/products/group-*.webp`), the fallback picture `assets/hero/kjc-apart.webp` and the About page stage pictures (`assets/process/`) are taken from the same stage by `tools/stage/stills.py`. STEP files are design data: keep them out of the published site folder. A photograph can replace any of them: keep the file name, 1800 x 1125 px, subject right of centre on a near-black ground, and remove the `credit` entry for that group in `tools/catalogue.py`.

## Series within a range

Add a `"series"` list to a range; it appears in the sheet under the features:

```python
"series": [
    {"name": "Series designation", "note": "Ex marking, sizes or other key data in one line",
     "documents": [{"label": "Datasheet", "href": "assets/documents/<file>.pdf"},
                   {"label": "Certificate", "href": "assets/documents/<file>.pdf"}]},
],
```

State only the marking, approvals and certificate numbers that apply to that series.

## Approvals

The list is in `about()` in `tools/build_site.py`. A mark with a file in `assets/approvals/` is shown as its artwork; a mark without one (JPEx at present) is set in type. To use artwork, save it in `assets/approvals/` and put the file name in place of `None`. Show only approvals that are currently held.

## Text

Range text: `lead`, `text` and `features` in `tools/catalogue.py`; group text: `lead` in `GROUPS`. Text of Home, About and Contact: the functions of the same names in `tools/build_site.py`. The enquiry form's questions are in `contact()`.

## Location

The works coordinates and the map are set at the top of `tools/build_site.py` (`COORDS`, `MAP_EMBED`, `MAPS`).
