# Adding content

All product content is in `tools/catalogue.py`. Run `python tools/build_site.py .` in the site folder after any change.

## Photographs

A photograph slot is black, with a small label, until an image is given.

- Range photograph (top of its sheet on the Products page): add `"image": "assets/products/<file>.webp"` and `"alt"` to the range. Landscape, about 16:10.
- Group photograph: `"image_wide"` in `GROUPS`, landscape, for the accordion on the Products page; the phone version is set in `PHONE_PIC` in `tools/build_site.py`.
- Works photograph (home page and About page): `assets/kaysons-works.webp` and the 800 px copy `assets/kaysons-works-800.webp`. Replace both files to change it; square, 1600 px or larger.

WebP or JPEG. Pictures on a pure black ground suit this design best: they continue the black of the page.

## Films and pictures

Films are folders of numbered frames in `assets/film/`; product pictures are in `assets/pictures/`. They were calculated from CAD by the scripts in `tools/film/`. A photograph can replace any picture: keep the file name, about 1760 x 990 px on a pure black ground. For the open accordion tile, place the product right of centre: the name and the ranges are written over the left. `*-tall.webp` are the upright versions for phones. To show another product on film, send its STEP file. STEP files are design data: keep them out of the published site folder.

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
