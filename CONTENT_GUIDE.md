# Adding content

All product content is in `tools/catalogue.py`. Run `python tools/build_site.py .` in the site folder after any change.

## Photographs

A photograph slot is black, with a small label, until an image is given.

- Range photograph (top of its sheet on the Products page): add `"image": "assets/products/<file>.webp"` and `"alt"` to the range. Landscape, about 16:10.
- Group photograph: in `GROUPS`, `"image"` is the upright 4:5 picture for the home page; `"image_wide"` is the landscape 16:10 picture for the Products page accordion. In the wide picture place the product right of centre: the group name and its ranges are written over the left and the bottom, and a closed panel shows a vertical slice through the product.
- Works photograph (home page and About page): `assets/kaysons-works.webp` and the 800 px copy `assets/kaysons-works-800.webp`. Replace both files to change it; square, 1600 px or larger.

WebP or JPEG. Product pictures with a transparent background suit this design best: the page puts the sky of the hour behind them.

## The live models on the home page

`assets/models/kjc.js` is made from `KJC H.step` by `tools/stage/webmodel.py`. The casting, cover, base plate, lugs and the fourteen cover bolts are the CAD geometry; the two cable glands are the M20B from its STEP file; the operators on the cover and the devices and terminals on the mounting plate are generic stand-ins added by the script.

`assets/models/head.js` is made from `Type B.step` the same way: body, screw cover and seal ring, with the cover unscrewing along its inclined joint. The STEP file is first converted once to a cache (`tess.load`, chord tolerance 0.45 mm, `KAYSONS_DROP_BAD=1`), which `head()` in the script then reads.

`assets/models/gland.js` is made from `M20B.step`: `tools/stage/step_to_npz.py` converts the STEP file once (fine for the gland itself, coarse for the entries of the enclosure and the plug), `gland()` places its ten parts.

The models for the other two groups (`plug.js`, `operators.js`) are stand-ins built from simple shapes in the same script. To replace any of them with the real product, send its STEP file: the script reads STEP directly, splits the parts into groups and bakes the light. Each group in a model carries its own direction and distance of travel, which is what the "take it apart" movement uses.

The pictures on the products page (`assets/products/group-*.webp`) and the fallback picture `assets/hero/kjc-apart.webp` are taken from the same stage by `tools/stage/stills.py`. A photograph can replace any of them: keep the file name, 1800 x 1125 px, transparent background, subject right of centre (the page puts the sky behind it). The range sheets use `assets/products/sheet-*.webp` (1600 x 1100 px, subject in the middle). Pictures carry no caption or credit. STEP files are design data: keep them out of the published site folder.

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

## Range sheets

Each range sheet on the products page is laid out like a data sheet. Its content comes from `tools/catalogue.py`: `lead` (the line under the title), `HIGHLIGHTS` (three or four short points), `text` (the description) and `DATA` (the technical data rows, as pairs of name and value). Keep to facts that hold for the whole range; model-specific values belong to the offer.
