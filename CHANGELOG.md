# Changelog

All notable changes are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- RGB colour gradient example: control swatches, a cubic Bézier blend and a piecewise-linear comparison (`examples/colour_gradient.py`).

## [1.1.0] - 2026-12-01

### Added
- 3-D animation: `animate()` accepts 3-D control points and draws the construction on a 3-D axis, with a floor shadow and a drop line for depth and a camera that sways around the curve so GIFs loop seamlessly (`elev`, `azim`, `spin`). Tick labels and the legend are left out of 3-D views to keep them clean. The CLI takes `x,y,z` points and `--dim 3`.
- `animate(start=...)`: begin the loop part-way through, so a GIF's first frame (its still preview on GitHub and elsewhere) shows the construction half-built.
- 3-D examples: `coaster_3d_animation.py` (a roller-coaster loop built in 3-D), `surface_3d_animation.py` (how a Bézier surface is built, step by step) and `flythrough_3d.py` (a camera path whose position and colour are one 6-D curve). `helix_3d.py` is now an animation: the spring's twelve cubic pieces are built at once, with one shared t, as `points_batch()` evaluates them.
- Quickstart notebook: a 3-D cell.
- `docs/make_assets.py` re-encodes gallery GIFs with one shared palette, roughly halving their size.
- Interactive playground on GitHub Pages (`docs/demo/`): drag, add and remove control points, scrub or play `t`, see every de Casteljau round, and copy the matching Python code. Shapes can be shared by link.
- README: fuller Contributing and Citation sections, with BibTeX and APA entries.

### Changed
- Requires Python 3.11 or newer. Python 3.10 reached end of life in October 2026 and no longer gets security fixes. CI tests 3.11 with NumPy alone and 3.13 with everything installed.

## [1.0.0] - 2026-11-30

The repository is relaunched as the `beziervis` package.

### Added
- `points()`: Bernstein-matrix evaluation, switching to vectorised de Casteljau above degree 30. Works in any dimension and accepts lists or arrays.
- `points_batch()`, `casteljau_steps()`, `split()`, `derivative()`, `elevate()`, `arc_length()`.
- Optional Numba backend, with serial and parallel kernels, chosen automatically. Override it with `BEZIERVIS_BACKEND` or `set_backend()`.
- `animate()` / `BezierAnimation`, built on matplotlib's `FuncAnimation`: `.show()`, `.save()` to GIF or MP4, and inline display in Jupyter. Saving works without a display.
- `beziervis` command (also `python -m beziervis`), with `--points`, `--seed`, `--frames`, `--fps`, `--save` and more.
- Test suite (backend parity, edge cases, CLI), benchmarks, quickstart notebook, and CI on Linux, macOS and Windows for Python 3.10–3.13.
- Examples gallery: ten scripts in `examples/` (loop animation, generative art, calligraphy, CSS easing, curvature comb, 3-D helix, heart, arc-length spacing, subdivision, degree elevation), shown in the README. `docs/make_assets.py` regenerates the images, and a test runs every example.

### Changed
- **The license changed from GPL-3.0 to MIT.**
- matplotlib is now optional (`pip install beziervis[anim]`).
- Animation axes fit the control points instead of a fixed ±100 window.

### Fixed
- The first point of the curve is no longer duplicated.

### Removed
- The `bezier.py` script and `src/bezier_curve.py`, replaced by the `beziervis` command and package.

[Unreleased]: https://github.com/venkateshwara-gopisetti/Bezier-Curves/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/venkateshwara-gopisetti/Bezier-Curves/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/venkateshwara-gopisetti/Bezier-Curves/releases/tag/v1.0.0
