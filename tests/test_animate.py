import os
import subprocess
import sys

import numpy as np
import pytest

pytest.importorskip("matplotlib")
PIL = pytest.importorskip("PIL.Image")

import beziervis as bv  # noqa: E402
from beziervis.animation import BezierAnimation  # noqa: E402
from beziervis.cli import main, parse_points  # noqa: E402

CUBIC = [[0, 0], [5, 10], [9, 7], [4, 3]]
CUBIC_3D = [[0, 0, 0], [4, 0, 8], [8, 8, 8], [8, 8, 0]]


def _gif_info(path):
    """Return (total duration in ms, size). Pillow merges identical frames, so count time."""
    with PIL.open(path) as img:
        total = 0
        for i in range(img.n_frames):
            img.seek(i)
            total += img.info["duration"]
        return total, img.size


@pytest.mark.parametrize("verbose", [False, True])
def test_save_gif(tmp_path, verbose):
    out = tmp_path / "curve.gif"
    bv.animate(CUBIC, frames=12, hold=3, fps=10, verbose=verbose, size=200).save(str(out))
    duration, size = _gif_info(out)
    assert duration == pytest.approx(1500, abs=20)  # 15 frames at 10 fps
    assert size == (200, 200)


def test_degenerate_curves_render(tmp_path):
    for ctrl in ([[1, 1]], [[0, 0], [1, 1]], [[2, 2], [2, 2], [2, 2]]):
        bv.animate(ctrl, frames=3, hold=0, verbose=True, size=100).save(str(tmp_path / "d.gif"))


def test_many_points_without_labels(tmp_path):
    anim = bv.animate(bv.random_control_points(30, seed=0), frames=3, hold=0, size=100)
    assert anim.labels is False
    anim.save(str(tmp_path / "many.gif"))


def test_trace_follows_curve():
    anim = BezierAnimation(CUBIC, frames=20)
    np.testing.assert_allclose(anim.curve, bv.points(CUBIC, n=20))


def test_jupyter_repr():
    html = bv.animate(CUBIC, frames=4, hold=0, size=100)._repr_html_()
    assert "<script" in html


@pytest.mark.parametrize("verbose", [False, True])
def test_save_gif_3d(tmp_path, verbose):
    out = tmp_path / "curve3d.gif"
    anim = bv.animate(CUBIC_3D, frames=12, hold=3, fps=10, verbose=verbose, size=200)
    assert anim.dim == 3
    anim.save(str(out))
    duration, size = _gif_info(out)
    assert duration == pytest.approx(1500, abs=20)
    assert size == (200, 200)


def test_3d_camera_sways_and_loops():
    anim = BezierAnimation(CUBIC_3D, frames=40, hold=20, azim=-60, spin=90)
    total = anim.frames + anim.hold
    assert anim._camera(0) == pytest.approx(-60)
    assert anim._camera(total) == pytest.approx(-60)        # seamless loop
    swing = [anim._camera(f) for f in range(total)]
    assert max(swing) - min(swing) == pytest.approx(90, abs=0.5)
    still = BezierAnimation(CUBIC_3D, spin=0)
    assert {still._camera(f) for f in range(10)} == {-60}


def test_3d_degenerate_and_labels(tmp_path):
    for ctrl in ([[1, 1, 1]], [[0, 0, 0], [1, 2, 3]], [[2, 2, 2]] * 3):
        bv.animate(ctrl, frames=3, hold=0, verbose=True, size=100).save(str(tmp_path / "d.gif"))
    bv.animate(CUBIC_3D, frames=3, hold=0, verbose=True, labels=True, size=100).to_jshtml()


def test_3d_trace_follows_curve():
    anim = BezierAnimation(CUBIC_3D, frames=20)
    np.testing.assert_allclose(anim.curve, bv.points(CUBIC_3D, n=20))


def test_rejects_other_dims_and_bad_ext(tmp_path):
    with pytest.raises(ValueError, match="2-D or 3-D"):
        bv.animate([[0, 0, 0, 0], [1, 1, 1, 1]])
    with pytest.raises(ValueError):
        bv.animate([[0], [1]])
    with pytest.raises(ValueError):
        bv.animate(CUBIC, frames=3).save(str(tmp_path / "x.png"))


def test_save_does_not_import_pyplot(tmp_path):
    """Saving must work without a display, so it must never touch pyplot."""
    out = tmp_path / "x.gif"
    code = (
        "import sys, beziervis as bv;"
        f"bv.animate({CUBIC}, frames=4, hold=0, size=100).save(r'{out}');"
        f"bv.animate({CUBIC_3D}, frames=4, hold=0, size=100).save(r'{out}');"
        "assert 'matplotlib.pyplot' not in sys.modules"
    )
    env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "MPLBACKEND")}
    subprocess.run([sys.executable, "-c", code], env=env, check=True)
    assert out.exists()


# --------------------------------------------------------------------------- CLI

def test_parse_points():
    np.testing.assert_allclose(parse_points("0,0 5,10 9.5,-7"), [[0, 0], [5, 10], [9.5, -7]])
    np.testing.assert_allclose(parse_points("0,0,1 5,10,2"), [[0, 0, 1], [5, 10, 2]])


@pytest.mark.parametrize("bad", ["", "1,2 3,4,5", "1,2,3,4", "a,b", "1"])
def test_parse_points_rejects(bad):
    with pytest.raises(Exception):
        parse_points(bad)


def test_cli_save_points(tmp_path, capsys):
    out = tmp_path / "c.gif"
    code = main(["--points", "0,0 5,10 9,7 4,3", "-v", "-f", "5", "--size", "100",
                 "--save", str(out)])
    assert code == 0
    assert out.exists()
    assert "saved" in capsys.readouterr().out


def test_cli_seed_is_reproducible(tmp_path):
    a, b = tmp_path / "a.gif", tmp_path / "b.gif"
    for path in (a, b):
        assert main(["-n", "5", "--seed", "42", "-f", "4", "--size", "100", "-s", str(path)]) == 0
    assert a.read_bytes() == b.read_bytes()


def test_cli_3d(tmp_path):
    out = tmp_path / "r3.gif"
    assert main(["-n", "4", "--dim", "3", "--seed", "1", "-f", "3", "--size", "100",
                 "-s", str(out)]) == 0
    assert out.exists()
    out = tmp_path / "p3.gif"
    assert main(["-p", "0,0,0 4,0,8 8,8,8", "-f", "3", "--size", "100", "-s", str(out)]) == 0
    assert out.exists()


def test_cli_camera_and_start(monkeypatch):
    shown = []
    monkeypatch.setattr(BezierAnimation, "show", lambda anim: shown.append(anim))
    args = ["-n", "4", "--dim", "3", "--seed", "1"]
    assert main(args) == 0
    default = bv.animate(CUBIC_3D)
    assert (shown[0].elev, shown[0].azim, shown[0].spin, shown[0].start) == (
        default.elev, default.azim, default.spin, default.start
    )
    assert main(args + ["--elev", "30.5", "--azim", "-45", "--spin", "0", "--start", "0.5"]) == 0
    anim = shown[1]
    assert (anim.elev, anim.azim, anim.spin, anim.start) == (30.5, -45, 0, 0.5)


@pytest.mark.parametrize("start", ["-0.1", "1"])
def test_cli_invalid_start(start, capsys):
    assert main(["--start", start]) == 2
    assert "start must be in [0, 1)" in capsys.readouterr().err


def test_cli_bad_extension(tmp_path):
    assert main(["-n", "3", "-f", "3", "--save", str(tmp_path / "x.txt")]) == 2


def test_cli_module_entry_point(tmp_path):
    out = tmp_path / "m.gif"
    subprocess.run(
        [sys.executable, "-m", "beziervis", "-n", "3", "--seed", "1", "-f", "3",
         "--size", "100", "--save", str(out)],
        check=True, capture_output=True,
    )
    assert out.exists()


def _trace(anim):
    ax = anim.animation._fig.axes[0]
    return next(line for line in ax.lines if line.get_label() == "Bézier curve"), ax


def _length(anim):
    line = _trace(anim)[0]
    return len(getattr(line, "get_data_3d", line.get_data)()[0])


@pytest.mark.filterwarnings("ignore:Animation was deleted")
@pytest.mark.parametrize("ctrl", [CUBIC, CUBIC_3D])
def test_start_offsets_first_frame(ctrl):
    begin = bv.animate(ctrl, frames=20, hold=0)
    begin._offscreen()
    assert _length(begin) == 1         # t = 0: only the first point
    mid = bv.animate(ctrl, frames=20, hold=0, start=0.5)
    mid._offscreen()
    assert _length(mid) == 11          # half-way through
    for bad in (-0.1, 1, 2):
        with pytest.raises(ValueError, match="start"):
            bv.animate(ctrl, start=bad)


@pytest.mark.filterwarnings("ignore:Animation was deleted")
def test_3d_view_is_uncluttered():
    anim = bv.animate(CUBIC_3D, frames=5)
    anim._offscreen()
    _, ax = _trace(anim)
    assert ax.get_legend() is None
    anim.animation._fig.canvas.draw()
    assert all(not t.get_text() for t in ax.xaxis.get_ticklabels())
    flat = bv.animate(CUBIC, frames=5)
    flat._offscreen()
    assert _trace(flat)[1].get_legend() is not None
