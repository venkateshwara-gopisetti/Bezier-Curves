"""A camera's flight path through a scene, with position and colour smoothed together.

    python examples/flythrough_3d.py    # writes flythrough_3d.png

Animation and game tools move cameras along Bézier paths. Here each control
point has six numbers: where the camera is (x, y, z) and the colour of its light
(r, g, b). points() doesn't care how many columns there are, so one call
smooths the flight and the colour fade together; any number of extra channels,
such as zoom, roll or exposure, would ride along the same way. derivative()
gives the direction of travel, drawn as arrows.
"""

from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

import beziervis as bv

#            x    y    z     r    g    b
KEYS = [[-10, -10,  1,  0.27, 0.00, 0.33],   # low, between the first pillars, deep violet
        [-12,   8,  2,  0.23, 0.32, 0.55],
        [  0,  14, 12,  0.13, 0.57, 0.55],   # up and over the far side, teal
        [ 12,   6, 10,  0.37, 0.79, 0.38],
        [ 10, -12,  1,  0.99, 0.91, 0.14],   # back down to the front, yellow
        [  0,  -4,  4,  0.99, 0.91, 0.14]]
PILLARS = [(-6, -4), (5, 8), (6, -6), (-4, 7)]


def main(out_dir=".") -> Path:
    """Draw the path, its direction of travel and the scene; save flythrough_3d.png."""
    path = bv.points(KEYS, n=400)                         # shape (400, 6)
    position, colour = path[:, :3], path[:, 3:]
    velocity = bv.points(bv.derivative(KEYS), n=12)[:, :3]  # direction of travel
    stops = bv.points(KEYS, n=12)[:, :3]

    fig = Figure(figsize=(5, 5), dpi=100, facecolor="white")
    ax = fig.add_subplot(projection="3d")
    for x, y in PILLARS:
        ax.plot([x, x], [y, y], [0, 13], color="0.75", lw=6, solid_capstyle="butt")
    ax.plot(*np.asarray(KEYS)[:, :3].T, "o--", color="0.6", lw=0.8, ms=3)
    for a, b, c in zip(position[:-1], position[1:], colour[:-1]):
        ax.plot(*np.array([a, b]).T, color=np.clip(c, 0, 1), lw=3)
    unit = velocity / np.linalg.norm(velocity, axis=1, keepdims=True)
    ax.quiver(*stops.T, *unit.T, length=3.5, color="0.15", lw=1.2, arrow_length_ratio=0.35)
    ax.plot(position[:, 0], position[:, 1], 0, color="0.8", lw=1.5)   # shadow on the floor
    ax.set_title("A camera path: position and colour in one 6-D curve", fontsize=11)
    ax.set_box_aspect((1, 1, 0.6), zoom=1.35)
    ax.view_init(elev=28, azim=-55)
    ax.set_axis_off()
    out = Path(out_dir) / "flythrough_3d.png"
    fig.savefig(out)
    return out


if __name__ == "__main__":
    print(main())
