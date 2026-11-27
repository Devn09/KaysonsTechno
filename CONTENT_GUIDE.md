# Adding content

All product content is in `tools/catalogue.py`. Run `python tools/build_site.py .` in the site folder after any change.

## Photographs

Every photograph slot is black until an image is given.

- Range photograph (tile on the Products page and top of its sheet): add `"image": "assets/products/<file>.webp"` to the range.
- Group photograph (card in the sideways-travelling row on the home page): add `"image"` to the group in `GROUPS`.
- Works photograph on the About page and the works frame on the home page: pass the path as the first argument of `photo(...)` in `about()` and `home()` in `tools/build_site.py`.

Tiles and cards are portrait 4:5; the sheet crops the same photograph to 16:11, so keep the product centred with margin. WebP or JPEG, about 1400 px on the long side. Photographs on a black or very dark background suit this design best: they continue the black of the page.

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

## Text

Range text: `lead`, `text` and `features` in `tools/catalogue.py`. Text of Home, About and Contact: the functions of the same names in `tools/build_site.py`. The lines that appear in the home scene after 5, 10, 20 and 40 ignitions are in `LINES` in `home.js`.

## Location

The works coordinates and the map are set at the top of `tools/build_site.py` (`COORDS`, `MAP_EMBED`, `MAPS`).
