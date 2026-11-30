"""A roller-coaster loop drawn by de Casteljau's algorithm in 3-D.

    python examples/coaster_3d_animation.py    # writes coaster_3d.gif (needs Pillow)

Eight control points pull a single degree-7 curve up a lift hill, round a loop and
out along the run. Passing 3-D points to animate() is all it takes: every level
of the construction is drawn in 3-D, the track casts a shadow on the floor, and
the camera sways back and forth so the GIF loops without a jump.
"""

from pathlib import Path

import beziervis as bv

TRACK = [[-14, -10, 0], [-14, 14, 26], [12, 16, 22], [18, -6, -14],
         [-2, -18, 24], [-14, -2, -10], [0, 10, 4], [14, 2, 10]]


def main(out_dir=".", frames=60) -> Path:
    """Animate the coaster and save it as coaster_3d.gif."""
    anim = bv.animate(TRACK, frames=frames, verbose=True, labels=False, size=400, fps=24,
                      hold=20, start=0.45, title="A roller-coaster loop, built in 3-D")
    out = Path(out_dir) / "coaster_3d.gif"
    anim.save(str(out))
    return out


if __name__ == "__main__":
    print(main())
