"""A 3-D spring of twelve cubic pieces, all traced at once by de Casteljau's algorithm.

    python examples/helix_3d.py    # writes helix_3d.gif (needs Pillow)

A quarter circle is very nearly a cubic Bézier curve whose handles have length
k = 4/3 * (sqrt(2) - 1) ≈ 0.5523 times the radius, which is how vector graphics
draw circles. Giving each quarter a rise in z turns the chain into a helix.

Why twelve pieces: three turns of four quarter circles each. A Bézier curve is
a polynomial, so it can never be an exact circle; the question is only how
close it gets, and that depends on how much arc each cubic covers. The worst
gap from the true circle, as a share of the radius:

    pieces per turn   each covers   worst gap
    1                 360°          impossible (the handles become infinite)
    2                 180°          1.8%
    3                 120°          0.15%
    4                 90°           0.027%
    8                 45°           0.0004%

Four per turn is where the error stops being visible, which is why SVG, PDF and
fonts draw circles that way.

Each piece is its own Bézier curve with its own t, so all twelve can be built
at the same time, exactly as one curve is in the 2-D animations: the control
handles (teal) and the two inner levels (green, yellow) of every piece move
together as t runs from 0 to 1, and twelve red points trace the twelve pieces.
Evaluating many curves at the same t is what points_batch() does in one call.
The faint dashed line is the exact helix; at the end arc_length() measures the
spring and compares it with the exact helix length.
"""

from pathlib import Path

import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.figure import Figure

import beziervis as bv

TURNS, RISE = 3, 1.0                       # number of turns; height gained per turn
K = 4 / 3 * (np.sqrt(2) - 1)
LEVEL_COLORS = ["#21918c", "#5ec962", "#e3c800"]      # control handles, level 1, level 2


def quarter_turns():
    """Cubic segments, shape (4 * TURNS, 4, 3), each tracing a quarter turn of the helix."""
    segments = []
    for q in range(4 * TURNS):
        a0, a1 = q * np.pi / 2, (q + 1) * np.pi / 2
        z0, z1 = q * RISE / 4, (q + 1) * RISE / 4
        p0 = np.array([np.cos(a0), np.sin(a0), z0])
        p3 = np.array([np.cos(a1), np.sin(a1), z1])
        # Handles: K along the circle's tangent, and a third of the rise in z.
        t0 = np.array([-np.sin(a0) * K, np.cos(a0) * K, (z1 - z0) / 3])
        t1 = np.array([-np.sin(a1) * K, np.cos(a1) * K, (z1 - z0) / 3])
        segments.append([p0, p0 + t0, p3 - t1, p3])
    return np.array(segments)


def joined(polylines):
    """Stack polylines into one (n, 3) array with NaN gaps, so one artist draws them all."""
    gap = np.full((1, 3), np.nan)
    return np.vstack([np.vstack([p, gap]) for p in polylines])


def main(out_dir=".", frames=60) -> Path:  # pylint: disable=too-many-locals
    """Animate all twelve constructions together and save helix_3d.gif."""
    segments = quarter_turns()
    length = sum(bv.arc_length(seg) for seg in segments)
    exact = TURNS * np.hypot(2 * np.pi, RISE)
    ts = np.linspace(0, 1, frames)
    hold = max(2, frames // 3)
    total = frames + hold

    fig = Figure(figsize=(4.2, 4.6), dpi=100, facecolor="white")
    ax = fig.add_subplot(projection="3d")
    ax.set_xlim(-1.1, 1.1)
    ax.set_ylim(-1.1, 1.1)
    ax.set_zlim(0, TURNS * RISE)
    ax.set_box_aspect((1, 1, 1.4), zoom=1.15)
    ax.set_axis_off()
    title = ax.set_title("", fontsize=10)

    angle = np.linspace(0, 2 * np.pi * TURNS, 600)
    ax.plot(np.cos(angle), np.sin(angle), RISE * angle / (2 * np.pi),
            ls="--", color="0.82", lw=1)                   # the exact helix
    ax.plot(*np.vstack([segments[:, 0], segments[-1:, 3]]).T, "s", color="#e0245e", ms=3.5)
    levels = [(ax.plot([], [], [], "-", color=col, lw=1.1)[0],
               ax.plot([], [], [], "o", color=col, ms=2.5)[0]) for col in LEVEL_COLORS]
    trace = ax.plot([], [], [], color="black", lw=2.2)[0]
    heads = ax.plot([], [], [], "o", color="crimson", ms=4.5)[0]

    def update(frame):
        frame = (frame + frames // 2) % total             # frame 0, the GIF's preview, at t = 0.5
        t = ts[min(frame, frames - 1)]
        finished = frame >= frames
        steps = [bv.casteljau_steps(seg, t) for seg in segments]
        for level, (line, dots) in enumerate(levels):
            pts = joined(s[level] for s in steps)
            line.set_data_3d(*pts.T)
            dots.set_data_3d(*pts.T)
            line.set_visible(level == 0 or not finished)
            dots.set_visible(level == 0 or not finished)
        # The same t on every piece: one points_batch() call traces all twelve.
        trace.set_data_3d(*joined(bv.points_batch(segments, t=np.linspace(0, t, 30))).T)
        heads.set_data_3d(*np.array([s[-1][0] for s in steps]).T)
        heads.set_visible(not finished)
        if finished:
            title.set_text(f"{len(segments)} cubic pieces, 4 per turn: a cubic can't be an\n"
                           "exact circle, but a quarter circle is within 0.03%\n"
                           f"length {length:.4f}  (exact helix {exact:.4f})")
        else:
            title.set_text(f"all {len(segments)} pieces at once\nt = {t:.2f}")
        ax.view_init(elev=34, azim=-60 + 20 * np.sin(2 * np.pi * frame / total))
        return []

    anim = FuncAnimation(fig, update, frames=total, interval=1000 / 20)
    out = Path(out_dir) / "helix_3d.gif"
    anim.save(str(out), writer=PillowWriter(fps=20))
    return out


if __name__ == "__main__":
    print(main())
