"""A 3-D curve built by de Casteljau's algorithm, with the camera swaying around it.

    python examples/spiral_3d_animation.py    # writes spiral_3d.gif (needs Pillow)

Six control points climb a spiral staircase, and the curve smooths them into a
twisting path. Passing 3-D points to animate() is all it takes: the construction
is drawn in 3-D, the curve casts a shadow on the floor, and the camera sways back
and forth so the GIF loops smoothly.
"""

from pathlib import Path

import numpy as np

import beziervis as bv

ANGLES = np.radians(np.arange(6) * 110)
SPIRAL = np.column_stack([10 * np.cos(ANGLES), 10 * np.sin(ANGLES), 4 * np.arange(6)])


def main(out_dir=".", frames=60) -> Path:
    """Animate the spiral and save it as spiral_3d.gif."""
    anim = bv.animate(SPIRAL, frames=frames, verbose=True, labels=False, size=400, fps=24,
                      hold=20, spin=70, title="The same construction, in 3-D")
    out = Path(out_dir) / "spiral_3d.gif"
    anim.save(str(out))
    return out


if __name__ == "__main__":
    print(main())
