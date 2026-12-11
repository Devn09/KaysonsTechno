# Adding content

All product content is in `tools/catalogue.py`. Run `python tools/build_site.py .` in the site folder after any change.

## Photographs

A photograph slot is black, with a small label, until an image is given.

- Range photograph (top of its sheet on the Products page): add `"image": "assets/products/<file>.webp"` and `"alt"` to the range. Landscape, about 16:10.
- Group photograph: in `GROUPS`, `"image"` is the upright 4:5 picture for the home page; `"image_wide"` is the landscape 16:10 picture for the Products page accordion. In the wide picture place the product right of centre on black: the group name and its ranges are written over the left and the bottom, and a closed panel shows a vertical slice through the product.
- Works photograph (home page and About page): `assets/kaysons-works.webp` and the 800 px copy `assets/kaysons-works-800.webp`. Replace both files to change it; square, 1600 px or larger.

WebP or JPEG. Photographs on a black or very dark background suit this design best: they continue the black of the page.

## The enclosure on the home page

The two pictures in `assets/hero/` are renders of the KJC H enclosure made from its STEP file: one from outside, one seen through. They must show exactly the same view, because the lens on the home page lays one over the other.

The STEP file holds the casting, the cover, the plates and the bolts. The cover operators, the cable glands and everything inside are generic stand-ins modelled for the picture, and the home page says so in its caption. `tools/render/` holds the scripts that made the pictures; with STEP models of the real operators and internal components the scene can be rebuilt accurately.

The four callouts shown when the enclosure is fully opened are in `XR_NOTES` in `tools/build_site.py` (position in per cent of the picture, side, text).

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
