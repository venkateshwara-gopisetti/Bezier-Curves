"""How a Bézier surface is built, step by step: curves of curves.

    python examples/surface_3d_animation.py    # writes surface_3d.gif (needs Pillow)

A curve needs one number, t, to say where you are on it. A surface needs two,
u and v, like latitude and longitude. A cubic Bézier surface (a "patch", as in
CAD tools and 3-D graphics) is built from 16 control points in 4 rows of 4, and
the animation walks through the recipe:

1. Each row is the control polygon of an ordinary cubic curve: a rail. The
   outer two rails are edges of the surface; the middle two are only guides
   that pull on it, exactly as a curve's middle control points pull on it
   without being touched.
2. Pick a u and go that fraction along every rail. That gives four points.
3. Those four points are the control polygon of a new cubic. Build it with
   de Casteljau's algorithm as v runs from 0 to 1: that curve is one slice of
   the surface.
4. Do it for every u from 0 to 1. The slices together are the surface.

points_batch() evaluates all four rails at once; points() and casteljau_steps()
build each slice.
"""

from pathlib import Path

import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.figure import Figure

import beziervis as bv

# 4 rows of 4 control points: x along a row, y between rows. The middle rows are
# lifted high, so every slice arches up toward them without reaching them.
_Z = np.array([[0.0, 0.8, 0.4, 0.0],
               [3.0, 4.0, 2.0, 1.0],
               [1.0, 2.0, 4.0, 3.0],
               [0.0, -0.4, 0.4, 1.0]])
_ROW, _COL = np.meshgrid(np.arange(4), np.arange(4), indexing="ij")
NET = np.stack([_COL * 2.0, _ROW * 2.0, _Z], axis=-1)      # NET[row] is one rail's control polygon
U_PICK = 0.35
RAIL, SLICE, LEVELS = "#21918c", "#e07b00", ["#e3a000", "#b5b500"]

TITLES = {
    "net": "16 control points: 4 rows of 4",
    "rails": "each row is an ordinary cubic curve, a rail\n"
             "outer rails = edges; middle rails (dashed) only pull",
    "pick": "pick u = {u:.2f}: go that far along every rail\n(the 4 red points)",
    "slice": "the 4 red points are a new control polygon:\n"
             "build its curve as v goes 0 to 1 (v = {v:.2f})",
    "sweep": "that curve is one slice of the surface;\nnow slide u from 0 to 1 (u = {u:.2f})",
    "done": "the Bézier surface: all the slices together\n"
            "it runs along the outer rails, pulled by the middle two",
}


def surface(net, n=30):
    """Evaluate the patch on an n x n grid: all rails at each u, then the slice through them."""
    rails = bv.points_batch(net, n=n)                      # (4 rails, n, 3)
    return np.stack([bv.points(rails[:, k], n=n) for k in range(n)])


def ease(a, b, n):
    """n values from a to b that start and stop gently (smoothstep)."""
    x = np.linspace(0, 1, n)
    return a + (b - a) * x * x * (3 - 2 * x)


def script():
    """The storyboard: one (stage, value) pair per frame (at 25 frames a second)."""
    frames = [("net", 0.0)] * 30
    for rail in range(4):
        frames += [("rails", rail + s) for s in ease(0, 1, 22)[1:]]
        frames += [("rails", rail + 1.0)] * 4
    frames += [("rails", 4.0)] * 40
    frames += [("pick", u) for u in ease(0, U_PICK, 30)] + [("pick", U_PICK)] * 40
    frames += [("slice", v) for v in ease(0, 1, 70)] + [("slice", 1.0)] * 45
    frames += [("sweep", u) for u in ease(U_PICK, 0, 25)] + [("sweep", 0.0)] * 6
    frames += [("sweep", u) for u in ease(0, 1, 90)] + [("sweep", 1.0)] * 10
    frames += [("done", 1.0)] * 60
    return frames


def main(out_dir=".", frames=None) -> Path:  # pylint: disable=too-many-locals,too-many-statements
    """Animate the recipe and save surface_3d.gif. ``frames`` shortens it (for tests)."""
    story = script()
    if frames:
        story = story[:: max(1, len(story) // frames)]
    rail_curves = bv.points_batch(NET, n=60)               # (4, 60, 3)
    grid = surface(NET)
    trail_u = np.linspace(0, 1, 40)
    trail_curves = [bv.points(bv.points_batch(NET, t=[u])[:, 0], n=40) for u in trail_u]

    fig = Figure(figsize=(4.3, 4.3), dpi=100, facecolor="white")
    ax = fig.add_subplot(projection="3d")
    lo, hi = NET.reshape(-1, 3).min(axis=0), NET.reshape(-1, 3).max(axis=0)
    ax.set_xlim(lo[0], hi[0])
    ax.set_ylim(lo[1], hi[1])
    ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect((1, 1, 0.55), zoom=0.92)
    ax.set_axis_off()
    title = ax.set_title("", fontsize=10)

    for row in NET:                                        # the control net, faint
        ax.plot(*row.T, color="0.8", lw=0.8)
    for col in NET.transpose(1, 0, 2):
        ax.plot(*col.T, color="0.8", lw=0.8)
    ax.plot(*NET.reshape(-1, 3).T, "o", color="0.5", ms=3.5)

    rails, tags = [], []
    for i, curve in enumerate(rail_curves):
        edge = i in (0, 3)
        rails.append(ax.plot([], [], [], color=RAIL, lw=2.2 if edge else 1.6,
                             ls="-" if edge else "--")[0])
        tags.append(ax.text(*(curve[-1] + [0.3, 0, 0]), "edge" if edge else "guide",
                            fontsize=8, color=RAIL))
    patch = ax.plot_surface(*grid.transpose(2, 0, 1), cmap="viridis", alpha=0.8, linewidth=0)
    trail = [ax.plot(*c.T, color="0.45", lw=0.6, alpha=0.7)[0] for c in trail_curves]
    polygon = ax.plot([], [], [], "-", color=SLICE, lw=1.4)[0]
    levels = [(ax.plot([], [], [], "-", color=c, lw=1.1)[0],
               ax.plot([], [], [], "o", color=c, ms=3)[0]) for c in LEVELS]
    feet = ax.plot([], [], [], "o", color="crimson", ms=6)[0]
    cross = ax.plot([], [], [], color="black", lw=2.6)[0]
    head = ax.plot([], [], [], "o", color="black", ms=5)[0]
    dynamic = [patch, polygon, feet, cross, head, *trail,
               *(artist for pair in levels for artist in pair)]

    def update(k):  # pylint: disable=too-many-locals
        stage, value = story[k]
        for artist in dynamic:
            artist.set_visible(False)
        shown = value if stage == "rails" else (0.0 if stage == "net" else 4.0)
        for i, (line, curve) in enumerate(zip(rails, rail_curves)):
            part = float(np.clip(shown - i, 0, 1))
            line.set_data_3d(*curve[: int(round(part * 59)) + 1].T)
            line.set_visible(part > 0)
        for tag in tags:
            tag.set_visible(shown >= 4 and stage != "sweep")
        u = {"pick": value, "slice": U_PICK, "sweep": value}.get(stage)
        if u is not None:
            ctrl = bv.points_batch(NET, t=[u])[:, 0]       # one point on each rail
            feet.set_data_3d(*ctrl.T)
            polygon.set_data_3d(*ctrl.T)
            feet.set_visible(True)
            polygon.set_visible(True)
            v = value if stage == "slice" else 1.0
            cross.set_data_3d(*bv.points(ctrl, t=np.linspace(0, v, 40)).T)
            cross.set_visible(stage != "pick")
            if stage == "slice" and v < 1:
                steps = bv.casteljau_steps(ctrl, v)
                for (line, dots), pts in zip(levels, steps[1:-1]):
                    line.set_data_3d(*pts.T)
                    dots.set_data_3d(*pts.T)
                    line.set_visible(True)
                    dots.set_visible(True)
                head.set_data_3d(*steps[-1].T)
                head.set_visible(True)
            if stage == "sweep":
                for line, tu in zip(trail, trail_u):
                    line.set_visible(tu <= u)
        patch.set_visible(stage == "done")
        title.set_text(TITLES[stage].format(u=u if u is not None else 0.0, v=value))
        ax.view_init(elev=30, azim=-55 + 15 * np.sin(2 * np.pi * k / len(story)))
        return []

    anim = FuncAnimation(fig, update, frames=len(story), interval=1000 / 25)
    out = Path(out_dir) / "surface_3d.gif"
    anim.save(str(out), writer=PillowWriter(fps=25))
    return out


if __name__ == "__main__":
    print(main())
