# Enclosure renders

These scripts made the pictures in `assets/hero/` and `assets/products/` from the STEP model of the KJC H enclosure. They are not needed to run or publish the website.

- `step.py` reads the STEP file (ISO 10303-21): entities, placements and the assembly tree.
- `tess.py` turns the B-rep faces (planes, cylinders, cones, tori, spheres, B-spline surfaces) into triangles with exact surface normals.
- `scene.py` builds the scene: the enclosure from the STEP file, plus generic cover operators, cable glands and internal components modelled for the picture. Writes `scene.bin`.
- `rt.c` is a small ray tracer. `gcc -O3 -march=native -ffast-math -fopenmp rt.c -o rt -lm`
- `render.py` runs it twice from one camera: the outside view, and the view with the shell seen through.

```
python scene.py "KJC H.step" scene.bin          # dressed, for the home page
python scene.py "KJC H.step" scene_bare.bin bare
python render.py scene.bin out 1500 4
```

Needs Python 3 with NumPy, SciPy and Pillow, and a C compiler. The STEP file itself is not part of the website package.
