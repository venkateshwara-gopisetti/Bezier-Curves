# Examples

Each script is self-contained and writes one image or GIF to the current directory:

```bash
pip install "beziervis[anim]"
python examples/heart.py          # -> heart.png
```

To regenerate every image in [`docs/assets/gallery/`](../docs/assets/gallery), run `python docs/make_assets.py`. For an interactive tour, open [`quickstart.ipynb`](quickstart.ipynb).

| script | shows | uses |
|---|---|---|
| [`loop_animation.py`](loop_animation.py) | a degree-7 curve tying a loop, with all seven construction levels | `animate(verbose=True)` |
| [`generative_art.py`](generative_art.py) | 3,000 swirling cubics evaluated in a single call | `points_batch()` |
| [`calligraphy.py`](calligraphy.py) | an "S" written with a broad-nib pen along smoothly joined cubic segments | `points()` |
| [`heart.py`](heart.py) | a heart from two mirrored cubics, as in fonts and vector graphics | `points()` |
| [`colour_gradient.py`](colour_gradient.py) | a cubic Bézier blend through RGB space, compared with a piecewise-linear blend | `points()` |
| [`easing.py`](easing.py) | CSS `cubic-bezier()` timing functions, and how to evaluate them | `points()` |
| [`curvature_comb.py`](curvature_comb.py) | a CAD-style curvature comb | `derivative()` |
| [`arc_length.py`](arc_length.py) | equal steps in t compared with equal steps in distance | `arc_length()`, `split()` |
| [`subdivision.py`](subdivision.py) | splitting a curve in half again and again | `split()` |
| [`degree_elevation.py`](degree_elevation.py) | the same curve with more and more control points | `elevate()` |
| [`coaster_3d_animation.py`](coaster_3d_animation.py) | a roller-coaster loop built by de Casteljau's construction in 3-D, with a floor shadow and a swaying camera | `animate()` with 3-D points |
| [`helix_3d.py`](helix_3d.py) | a 3-D spring of twelve quarter-turn cubics, all built at once with one shared t, then measured against the exact helix | 3-D `points_batch()`, `casteljau_steps()`, `arc_length()` |
| [`surface_3d_animation.py`](surface_3d_animation.py) | how a Bézier surface is built, step by step: four rail curves, a point picked on each, the slice curve through them, then the sweep | `points_batch()`, `points()`, `casteljau_steps()` |
| [`flythrough_3d.py`](flythrough_3d.py) | a camera path whose position and light colour are smoothed together as one 6-D curve, with arrows for the direction of travel | `points()` and `derivative()` in 6-D |

<p>
  <img src="../docs/assets/gallery/loop.gif" width="260" alt="Animated degree-7 curve tying a loop">
  <img src="../docs/assets/gallery/generative_art.png" width="260" alt="Thousands of swirling curves">
  <img src="../docs/assets/gallery/calligraphy.png" width="260" alt="Calligraphic letter S">
  <img src="../docs/assets/gallery/heart.png" width="260" alt="Heart from two cubic curves">
  <img src="../docs/assets/gallery/curvature_comb.png" width="260" alt="Curvature comb">
  <img src="../docs/assets/gallery/coaster_3d.gif" width="260" alt="Animated 3-D roller-coaster construction">
  <img src="../docs/assets/gallery/helix_3d.gif" width="260" alt="3-D helix: twelve cubic pieces built at once">
  <img src="../docs/assets/gallery/surface_3d.gif" width="260" alt="How a Bézier surface is built, step by step">
  <img src="../docs/assets/gallery/flythrough_3d.png" width="260" alt="Camera fly-through path coloured by its light">
</p>

Have a nice example? Pull requests are welcome; see [CONTRIBUTING.md](../CONTRIBUTING.md). Each new script needs a `main(out_dir=".")` function (animations may add a `frames` argument, which the tests set low) that saves its image and returns the path, so the gallery builder and the tests can run it.
