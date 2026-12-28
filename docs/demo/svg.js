(() => {
  const number = (value) => Number(value).toFixed(2);

  const pointsAttribute = (points) =>
    points.map(([x, y]) => `${number(x)},${number(y)}`).join(" ");

  window.beziervisBuildSvg = function buildSvg({
    width,
    height,
    curve,
    controlPolygon,
    head,
    colors,
  }) {
    const w = number(width);
    const h = number(height);
    return [
      '<?xml version="1.0" encoding="UTF-8"?>',
      `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="Bezier curve">`,
      `  <rect width="${w}" height="${h}" fill="${colors.stage}"/>`,
      `  <polyline points="${pointsAttribute(controlPolygon)}" fill="none" stroke="${colors.polygon}" stroke-width="1.5" stroke-dasharray="6 6" stroke-linecap="round" stroke-linejoin="round"/>`,
      `  <polyline points="${pointsAttribute(curve)}" fill="none" stroke="${colors.fg}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>`,
      `  <circle cx="${number(head[0])}" cy="${number(head[1])}" r="7.5" fill="${colors.head}" stroke="#16181d" stroke-width="2"/>`,
      "</svg>",
      "",
    ].join("\n");
  };
})();
