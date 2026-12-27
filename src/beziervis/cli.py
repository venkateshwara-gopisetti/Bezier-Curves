"""Command-line interface: ``beziervis`` (or ``python -m beziervis``).

Examples::

    beziervis --points "0,0 5,10 9,7 4,3" --verbose --save curve.gif
    beziervis -n 5 --seed 42
    beziervis --points "0,0,0 4,0,8 8,8,8 8,8,0" --save curve3d.gif
    beziervis -n 5 --dim 3 --verbose
"""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

import numpy as np

from . import __version__
from .core import random_control_points


def parse_points(text: str) -> np.ndarray:
    """Parse ``"x0,y0 x1,y1 ..."`` (or ``"x,y,z ..."`` in 3-D) into a (k, d) array."""
    try:
        pts = [[float(v) for v in pair.split(",")] for pair in text.split()]
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"could not parse points {text!r}: {exc}") from exc
    if not pts:
        raise argparse.ArgumentTypeError("no points given")
    if len(pts[0]) not in (2, 3) or any(len(p) != len(pts[0]) for p in pts):
        raise argparse.ArgumentTypeError(
            "each point must be 'x,y' (or 'x,y,z' for 3-D, the same for every point),"
            f" with points separated by spaces; got {text!r}"
        )
    return np.array(pts)


def build_parser() -> argparse.ArgumentParser:
    """Return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="beziervis",
        description="Animate a Bézier curve being built by de Casteljau's algorithm.",
        epilog='Example: beziervis --points "0,0 5,10 9,7 4,3" --verbose --save curve.gif',
    )
    src = parser.add_mutually_exclusive_group()
    src.add_argument("--points", "-p", type=parse_points, metavar='"x,y x,y ..."',
                     help="control points, space-separated")
    src.add_argument("-n", type=int, default=4, metavar="N",
                     help="number of random control points (default: 4)")
    parser.add_argument("--dim", type=int, choices=(2, 3), default=2,
                        help="dimension of the random points: 2 or 3 (default: 2)")
    parser.add_argument("--seed", type=int, help="random seed, for reproducible points")
    parser.add_argument("--elev", type=float, default=22.0,
                        help="3-D camera elevation in degrees (default: %(default)g)")
    parser.add_argument("--azim", type=float, default=-60.0,
                        help="3-D camera azimuth in degrees (default: %(default)g)")
    parser.add_argument("--spin", type=float, default=70.0,
                        help="3-D camera sway in degrees, 0 for still (default: %(default)g)")
    parser.add_argument("--start", type=float, default=0.0,
                        help="initial fraction of the loop, in [0, 1) (default: %(default)g)")
    parser.add_argument("-f", "--frames", type=int, default=100,
                        help="number of animation steps (default: 100)")
    parser.add_argument("--fps", type=int, default=30, help="frames per second (default: 30)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="draw the intermediate construction lines")
    parser.add_argument("--no-labels", action="store_true", help="hide point labels")
    parser.add_argument("--size", type=int, default=600,
                        help="figure size in pixels (default: 600)")
    parser.add_argument("-s", "--save", metavar="FILE",
                        help="save to .gif or .mp4 instead of opening a window")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Entry point. Returns the process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.points is None and args.n < 1:
        parser.error("-n must be at least 1")

    try:
        from .animation import BezierAnimation  # pylint: disable=import-outside-toplevel
    except ImportError as exc:
        print(f"beziervis: {exc}", file=sys.stderr)
        return 1

    ctrl = args.points
    if ctrl is None:
        ctrl = random_control_points(args.n, args.seed, dim=args.dim)
    try:
        anim = BezierAnimation(
            ctrl, frames=args.frames, verbose=args.verbose,
            labels=False if args.no_labels else None, fps=args.fps, size=args.size,
            elev=args.elev, azim=args.azim, spin=args.spin, start=args.start,
        )
        if args.save:
            anim.save(args.save)
            print(f"saved {args.save}")
        else:
            anim.show()
    except (ValueError, RuntimeError) as exc:
        print(f"beziervis: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
