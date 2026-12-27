"""Blend RGB colours along a cubic Bézier curve.

    python examples/colour_gradient.py  # writes colour_gradient.png

Each control point holds red, green and blue values in [0, 1]. Interior control
colours guide the blend; unlike a piecewise-linear blend, the curve need not
pass through them. The two endpoints always match their control colours.
"""

from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

import beziervis as bv

COLOURS = np.array([
    [0.12, 0.25, 0.52],
    [0.09, 0.72, 0.70],
    [0.95, 0.76, 0.23],
    [0.76, 0.21, 0.42],
])


def main(out_dir=".") -> Path:
    """Save the control swatches and two colour gradients as a PNG."""
    gradient = bv.points(COLOURS, n=256)
    steps = np.linspace(0, 1, len(COLOURS))
    samples = np.linspace(0, 1, len(gradient))
    linear = np.column_stack([
        np.interp(samples, steps, channel) for channel in COLOURS.T
    ])

    fig = Figure(figsize=(7, 3), dpi=120, facecolor="white", layout="constrained")
    axes = fig.subplots(3, 1, gridspec_kw={"height_ratios": [1, 2, 2]})
    for ax, strip, title in zip(
        axes, (COLOURS, gradient, linear),
        ("Control colours", "Cubic Bézier blend", "Piecewise-linear blend"),
    ):
        ax.imshow(strip[None, :, :], aspect="auto", interpolation="nearest")
        ax.set_title(title, loc="left", fontsize=10)
        ax.axis("off")

    out = Path(out_dir) / "colour_gradient.png"
    fig.savefig(out)
    return out


if __name__ == "__main__":
    print(main())
