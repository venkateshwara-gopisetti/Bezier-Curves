// beziervis playground: drag control points and watch de Casteljau's algorithm.
// No dependencies; world coordinates have y pointing up and match the Python snippet.
(() => {
  "use strict";

  const MIN_POINTS = 2;
  const MAX_POINTS = 12;
  const SWEEP_SECONDS = 4;
  const HOLD_SECONDS = 0.9;
  const VIEW = { w: 220, h: 150 };   // world units always visible

  const PRESETS = {
    Cubic: [[-80, -45], [-45, 55], [45, 55], [80, -45]],
    Quartic: [[-85, -40], [-50, 55], [10, 60], [45, -55], [85, 30]],
    Loop: [[-85, -14], [-12, 50], [85, 20], [34, -50], [-34, -50], [-85, 20], [12, 50], [85, -14]],
    Wave: [[-90, 0], [-60, 60], [-30, -60], [0, 60], [30, -60], [60, 60], [90, 0]],
  };
  const DEFAULT_PRESET = "Quartic";

  // matplotlib's viridis, sampled at quarters.
  const VIRIDIS = [[68, 1, 84], [59, 82, 139], [33, 145, 140], [94, 201, 98], [253, 231, 37]];

  const $ = (id) => document.getElementById(id);
  const canvas = $("stage");
  const ctx = canvas.getContext("2d");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const state = {
    pts: [],
    t: reduceMotion ? 0.5 : 0,
    playing: !reduceMotion,
    speed: 1,
    hold: 0,
    hover: -1,
    selected: -1,
    drag: null,
    preset: DEFAULT_PRESET,
    show: { construction: true, polygon: true, ghost: true },
  };

  let view = { W: 0, H: 0, s: 1, cx: 0, cy: 0, dpr: 1 };
  let colors = {};

  // ---------- maths ----------

  function viridis(x) {
    const f = Math.min(Math.max(x, 0), 1) * (VIRIDIS.length - 1);
    const i = Math.min(Math.floor(f), VIRIDIS.length - 2);
    const u = f - i;
    const c = VIRIDIS[i].map((a, k) => Math.round(a + (VIRIDIS[i + 1][k] - a) * u));
    return `rgb(${c[0]}, ${c[1]}, ${c[2]})`;
  }

  function levelColor(k, n) {
    // Rounds 1..n-1 spread over the readable middle of viridis.
    return viridis(n <= 2 ? 0.5 : 0.2 + (0.65 * (k - 1)) / (n - 2));
  }

  /** All de Casteljau rounds at t: levels[0] is the control polygon, the last is [B(t)]. */
  function casteljau(pts, t) {
    const levels = [pts];
    let cur = pts;
    while (cur.length > 1) {
      const next = [];
      for (let i = 0; i < cur.length - 1; i++) {
        next.push([cur[i][0] + (cur[i + 1][0] - cur[i][0]) * t, cur[i][1] + (cur[i + 1][1] - cur[i][1]) * t]);
      }
      levels.push(next);
      cur = next;
    }
    return levels;
  }

  function pointAt(pts, t) {
    const levels = casteljau(pts, t);
    return levels[levels.length - 1][0];
  }

  function sampleCurve(pts, t0, t1, n) {
    const out = [];
    for (let i = 0; i <= n; i++) out.push(pointAt(pts, t0 + ((t1 - t0) * i) / n));
    return out;
  }

  function polyLength(line) {
    let len = 0;
    for (let i = 1; i < line.length; i++) len += Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]);
    return len;
  }

  function distToSegment(p, a, b) {
    const dx = b[0] - a[0], dy = b[1] - a[1];
    const len2 = dx * dx + dy * dy || 1;
    const u = Math.min(Math.max(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / len2, 0), 1);
    return Math.hypot(p[0] - (a[0] + u * dx), p[1] - (a[1] + u * dy));
  }

  // ---------- view ----------

  function readColors() {
    const css = getComputedStyle(document.documentElement);
    for (const name of ["stage", "fg", "muted", "polygon", "accent", "point", "point-ring", "head"]) {
      colors[name] = css.getPropertyValue(`--${name}`).trim();
    }
  }

  function resize() {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(rect.width * dpr);
    canvas.height = Math.round(rect.height * dpr);
    view = {
      W: rect.width,
      H: rect.height,
      s: Math.min(rect.width / VIEW.w, rect.height / VIEW.h),
      cx: rect.width / 2,
      cy: rect.height / 2,
      dpr,
    };
    draw();
  }

  const toScreen = (p) => [view.cx + p[0] * view.s, view.cy - p[1] * view.s];
  const toWorld = (x, y) => [(x - view.cx) / view.s, (view.cy - y) / view.s];

  function clampToView(p) {
    const mx = (view.W / 2 - 12) / view.s, my = (view.H / 2 - 12) / view.s;
    return [Math.min(Math.max(p[0], -mx), mx), Math.min(Math.max(p[1], -my), my)];
  }

  // ---------- drawing ----------

  function strokeLine(line, color, width, dash) {
    ctx.beginPath();
    line.forEach((p, i) => {
      const [x, y] = toScreen(p);
      if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y);
    });
    ctx.setLineDash(dash || []);
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.stroke();
    ctx.setLineDash([]);
  }

  function dot(p, r, fill, stroke, strokeWidth) {
    const [x, y] = toScreen(p);
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fillStyle = fill;
    ctx.fill();
    if (stroke) {
      ctx.strokeStyle = stroke;
      ctx.lineWidth = strokeWidth;
      ctx.stroke();
    }
  }

  function draw() {
    if (!view.W) return;
    const { pts, t } = state;
    const n = pts.length - 1;
    ctx.setTransform(view.dpr, 0, 0, view.dpr, 0, 0);
    ctx.fillStyle = colors.stage;
    ctx.fillRect(0, 0, view.W, view.H);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    if (state.show.ghost) {
      ctx.globalAlpha = 0.22;
      strokeLine(sampleCurve(pts, 0, 1, 240), colors.fg, 2.5);
      ctx.globalAlpha = 1;
    }
    if (state.show.polygon) strokeLine(pts, colors.polygon, 1.5, [6, 6]);

    if (t > 0) strokeLine(sampleCurve(pts, 0, t, Math.max(2, Math.ceil(240 * t))), colors.fg, 3.5);

    const levels = casteljau(pts, t);
    if (state.show.construction) {
      for (let k = 1; k < n; k++) {
        const color = levelColor(k, n);
        strokeLine(levels[k], color, 1.8);
        levels[k].forEach((p) => dot(p, 3.6, color));
      }
    }

    pts.forEach((p, i) => {
      const big = i === state.hover || (state.drag && state.drag.index === i);
      if (i === state.selected) dot(p, 13, "transparent", colors.accent, 2);
      dot(p, big ? 9 : 7, colors.point, colors["point-ring"], 2);
    });
    if (pts.length <= 10) {
      ctx.fillStyle = colors.muted;
      ctx.font = "12px system-ui, sans-serif";
      pts.forEach((p, i) => {
        const [x, y] = toScreen(p);
        ctx.fillText(`P${i}`, x + 11, y - 10);
      });
    }

    dot(levels[n][0], 7.5, colors.head, "#16181d", 2);
  }

  // ---------- text panels ----------

  const fmt = (v) => (Math.abs(v) < 0.05 ? "0.0" : v.toFixed(1)).replace("-", "−");
  const ints = () => state.pts.map((p) => [Math.round(p[0]), Math.round(p[1])]);

  function updateText() {
    const n = state.pts.length - 1;
    const b = pointAt(state.pts, state.t);
    const len = polyLength(sampleCurve(state.pts, 0, 1, 400));
    $("t").value = state.t;
    $("t-out").textContent = state.t.toFixed(2);
    $("readout").textContent =
      `Degree ${n} · ${n + 1} control points · B(${state.t.toFixed(2)}) = (${fmt(b[0])}, ${fmt(b[1])}) · length ≈ ${len.toFixed(1)}`;
    $("add").disabled = state.pts.length >= MAX_POINTS;
    $("remove").disabled = state.pts.length <= MIN_POINTS;
  }

  function updateStatic() {
    const n = state.pts.length - 1;
    const rows = ints().map((p) => `[${p[0]}, ${p[1]}]`);
    const lines = [];
    for (let i = 0; i < rows.length; i += 4) lines.push("    " + rows.slice(i, i + 4).join(", ") + ",");
    $("code").textContent = [
      "import beziervis as bv",
      "",
      "ctrl = [",
      ...lines,
      "]",
      "",
      "bv.animate(ctrl).show()            # or .save(\"curve.gif\")",
      `print(bv.points(ctrl, t=[0.5]))    # B(0.5)`,
    ].join("\n");

    const legend = $("legend");
    legend.replaceChildren();
    const item = (color, text) => {
      const li = document.createElement("li");
      const sw = document.createElement("i");
      sw.style.background = color;
      li.append(sw, text);
      legend.append(li);
    };
    item(colors.polygon, `Control points (${n + 1})`);
    for (let k = 1; k < n; k++) item(levelColor(k, n), `Round ${k} (${n + 1 - k})`);
    item(colors.head, "B(t), on the curve");

    for (const btn of $("presets").children) {
      btn.setAttribute("aria-pressed", String(btn.dataset.name === state.preset));
    }
    saveHash();
  }

  function changed(isEdit) {
    if (isEdit) state.preset = null;
    updateStatic();
    updateText();
    draw();
  }

  // ---------- shareable state in the URL ----------

  let hashTimer = 0;
  function saveHash() {
    clearTimeout(hashTimer);
    hashTimer = setTimeout(() => {
      const enc = ints().map((p) => p.join(",")).join(";");
      history.replaceState(null, "", `#p=${enc}`);
    }, 250);
  }

  function loadHash() {
    const m = location.hash.match(/^#p=([-\d.,;]+)$/);
    if (!m) return null;
    const pts = m[1].split(";").map((s) => s.split(",").map(Number));
    const ok = pts.length >= MIN_POINTS && pts.length <= MAX_POINTS &&
      pts.every((p) => p.length === 2 && p.every((v) => Number.isFinite(v) && Math.abs(v) <= 200));
    return ok ? pts : null;
  }

  // ---------- editing ----------

  function setPoints(pts, preset) {
    state.pts = pts.map((p) => [p[0], p[1]]);
    state.preset = preset;
    state.selected = -1;
    state.hover = -1;
    changed(false);
  }

  function randomPoints() {
    const n = 3 + Math.floor(Math.random() * 4);
    return Array.from({ length: n + 1 }, (_, i) => [
      Math.round(-85 + (170 * i) / n + (Math.random() - 0.5) * 30),
      Math.round((Math.random() - 0.5) * 110),
    ]);
  }

  function insertAt(p) {
    if (state.pts.length >= MAX_POINTS) return;
    const pts = state.pts;
    let best = 0, bestD = Infinity;
    for (let i = 0; i < pts.length - 1; i++) {
      const d = distToSegment(p, pts[i], pts[i + 1]);
      if (d < bestD) { bestD = d; best = i; }
    }
    // Beyond either end of the polygon: extend it rather than splitting a segment.
    const dFirst = Math.hypot(p[0] - pts[0][0], p[1] - pts[0][1]);
    const dLast = Math.hypot(p[0] - pts[pts.length - 1][0], p[1] - pts[pts.length - 1][1]);
    let index = best + 1;
    if (best === 0 && dFirst <= bestD + 0.5 && dFirst < dLast) index = 0;
    if (best === pts.length - 2 && dLast <= bestD + 0.5 && dLast < dFirst) index = pts.length;
    pts.splice(index, 0, clampToView(p));
    state.selected = index;
    changed(true);
  }

  function removeAt(i) {
    if (state.pts.length <= MIN_POINTS || i < 0) return;
    state.pts.splice(i, 1);
    state.selected = -1;
    state.hover = -1;
    changed(true);
  }

  function addPointButton() {
    const pts = state.pts;
    let best = 0, bestLen = -1;
    for (let i = 0; i < pts.length - 1; i++) {
      const len = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
      if (len > bestLen) { bestLen = len; best = i; }
    }
    const a = pts[best], b = pts[best + 1];
    const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    // Nudge sideways so the new point does not sit on the polygon (which would not change the curve visibly).
    const nx = -(b[1] - a[1]), ny = b[0] - a[0], nl = Math.hypot(nx, ny) || 1;
    pts.splice(best + 1, 0, clampToView([mid[0] + (18 * nx) / nl, mid[1] + (18 * ny) / nl]));
    state.selected = best + 1;
    changed(true);
  }

  function removePointButton() {
    if (state.selected >= 0) return removeAt(state.selected);
    return removeAt(Math.floor(state.pts.length / 2));
  }

  // ---------- pointer input ----------

  function hit(x, y, pointerType) {
    const r = pointerType === "touch" ? 26 : 15;
    let best = -1, bestD = r;
    state.pts.forEach((p, i) => {
      const [sx, sy] = toScreen(p);
      const d = Math.hypot(sx - x, sy - y);
      if (d < bestD) { bestD = d; best = i; }
    });
    return best;
  }

  const local = (e) => {
    const rect = canvas.getBoundingClientRect();
    return [e.clientX - rect.left, e.clientY - rect.top];
  };

  let lastTap = { time: 0, x: 0, y: 0 };
  let pressTimer = 0;

  canvas.addEventListener("pointerdown", (e) => {
    const [x, y] = local(e);
    const i = hit(x, y, e.pointerType);
    canvas.focus({ preventScroll: true });
    if (e.button === 2) return;   // handled by contextmenu
    if (i >= 0) {
      const [sx, sy] = toScreen(state.pts[i]);
      state.drag = { index: i, dx: sx - x, dy: sy - y, x0: x, y0: y, moved: false };
      state.selected = i;
      canvas.setPointerCapture(e.pointerId);
      canvas.classList.add("dragging");
      if (e.pointerType === "touch") {
        pressTimer = setTimeout(() => {
          if (state.drag && !state.drag.moved) {
            state.drag = null;
            canvas.classList.remove("dragging");
            removeAt(i);
          }
        }, 600);
      }
      draw();
      return;
    }
    state.selected = -1;
    if (e.pointerType === "touch") {
      const now = performance.now();
      if (now - lastTap.time < 320 && Math.hypot(x - lastTap.x, y - lastTap.y) < 30) {
        insertAt(toWorld(x, y));
        lastTap.time = 0;
        return;
      }
      lastTap = { time: now, x, y };
    }
    draw();
  });

  canvas.addEventListener("pointermove", (e) => {
    const [x, y] = local(e);
    if (state.drag) {
      const d = state.drag;
      if (Math.hypot(x - d.x0, y - d.y0) > 4) d.moved = true;
      if (!d.moved) return;
      clearTimeout(pressTimer);
      state.pts[d.index] = clampToView(toWorld(x + d.dx, y + d.dy));
      state.preset = null;
      updateText();
      draw();
      return;
    }
    const i = hit(x, y, e.pointerType);
    if (i !== state.hover) {
      state.hover = i;
      canvas.classList.toggle("over-point", i >= 0);
      draw();
    }
  });

  function endDrag() {
    clearTimeout(pressTimer);
    if (!state.drag) return;
    const moved = state.drag.moved;
    state.drag = null;
    canvas.classList.remove("dragging");
    if (moved) changed(true); else draw();
  }
  canvas.addEventListener("pointerup", endDrag);
  canvas.addEventListener("pointercancel", endDrag);
  canvas.addEventListener("pointerleave", () => {
    if (!state.drag && state.hover >= 0) {
      state.hover = -1;
      canvas.classList.remove("over-point");
      draw();
    }
  });

  canvas.addEventListener("dblclick", (e) => {
    const [x, y] = local(e);
    const i = hit(x, y, "mouse");
    if (i >= 0) removeAt(i); else insertAt(toWorld(x, y));
  });

  canvas.addEventListener("contextmenu", (e) => {
    const [x, y] = local(e);
    const i = hit(x, y, e.pointerType || "mouse");
    if (i >= 0) {
      e.preventDefault();
      removeAt(i);
    }
  });

  canvas.addEventListener("keydown", (e) => {
    const step = e.shiftKey ? 10 : 1;
    const moves = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] };
    if (e.key === " ") {
      setPlaying(!state.playing);
    } else if (moves[e.key] && state.selected >= 0) {
      const p = state.pts[state.selected];
      state.pts[state.selected] = clampToView([p[0] + moves[e.key][0], p[1] + moves[e.key][1]]);
      changed(true);
    } else if ((e.key === "ArrowLeft" || e.key === "ArrowRight") && state.selected < 0) {
      setPlaying(false);
      state.t = Math.min(Math.max(state.t + (e.key === "ArrowRight" ? 0.01 : -0.01) * step, 0), 1);
      updateText();
      draw();
    } else if (e.key === "Tab" && !e.ctrlKey && !e.altKey) {
      // Tab cycles through the points, then leaves the canvas.
      const next = state.selected + (e.shiftKey ? -1 : 1);
      if (next < 0 || next >= state.pts.length) { state.selected = -1; draw(); return; }
      state.selected = next;
      draw();
    } else if (e.key === "Delete" || e.key === "Backspace") {
      removeAt(state.selected);
    } else if (e.key === "Escape") {
      state.selected = -1;
      draw();
    } else {
      return;
    }
    e.preventDefault();
  });

  // ---------- controls ----------

  function setPlaying(on) {
    state.playing = on;
    $("play").textContent = on ? "Pause" : "Play";
    $("play").setAttribute("aria-pressed", String(on));
    if (on && state.t >= 1) state.t = 0;
    state.hold = 0;
  }

  $("play").addEventListener("click", () => setPlaying(!state.playing));
  $("t").addEventListener("input", (e) => {
    setPlaying(false);
    state.t = Number(e.target.value);
    updateText();
    draw();
  });
  $("speed").addEventListener("change", (e) => { state.speed = Number(e.target.value); });
  $("add").addEventListener("click", addPointButton);
  $("remove").addEventListener("click", removePointButton);
  $("download-svg").addEventListener("click", () => {
    const width = view.W || VIEW.w;
    const height = view.H || VIEW.h;
    const curve = sampleCurve(state.pts, 0, 1, 240).map(toScreen);
    const controlPolygon = state.pts.map(toScreen);
    const head = toScreen(pointAt(state.pts, state.t));
    const blob = new Blob(
      [
        window.beziervisBuildSvg({
          width,
          height,
          curve,
          controlPolygon,
          head,
          colors,
        }),
      ],
      { type: "image/svg+xml" },
    );
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "beziervis-curve.svg";
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 0);
  });
  for (const [id, key] of [["show-construction", "construction"], ["show-polygon", "polygon"], ["show-ghost", "ghost"]]) {
    $(id).addEventListener("change", (e) => { state.show[key] = e.target.checked; draw(); });
  }

  for (const name of [...Object.keys(PRESETS), "Random"]) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = name;
    btn.dataset.name = name;
    btn.addEventListener("click", () =>
      name === "Random" ? setPoints(randomPoints(), null) : setPoints(PRESETS[name], name));
    $("presets").append(btn);
  }

  $("copy").addEventListener("click", async () => {
    const btn = $("copy");
    try {
      await navigator.clipboard.writeText($("code").textContent);
      btn.textContent = "Copied";
    } catch {
      const range = document.createRange();
      range.selectNodeContents($("code"));
      getSelection().removeAllRanges();
      getSelection().addRange(range);
      btn.textContent = "Press Ctrl+C";
    }
    setTimeout(() => { btn.textContent = "Copy"; }, 1500);
  });

  // ---------- loop ----------

  let last = performance.now();
  function frame(now) {
    const dt = Math.min((now - last) / 1000, 0.1);
    last = now;
    if (state.playing && !state.drag) {
      if (state.t >= 1) {
        state.hold += dt;
        if (state.hold >= HOLD_SECONDS) { state.t = 0; state.hold = 0; }
      } else {
        state.t = Math.min(1, state.t + (dt * state.speed) / SWEEP_SECONDS);
      }
      updateText();
      draw();
    }
    requestAnimationFrame(frame);
  }

  // ---------- start ----------

  readColors();
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    readColors();
    updateStatic();
    draw();
  });
  new ResizeObserver(resize).observe(canvas);
  setPlaying(state.playing);
  const fromHash = loadHash();
  setPoints(fromHash || PRESETS[DEFAULT_PRESET], fromHash ? null : DEFAULT_PRESET);
  resize();
  requestAnimationFrame(frame);
})();
