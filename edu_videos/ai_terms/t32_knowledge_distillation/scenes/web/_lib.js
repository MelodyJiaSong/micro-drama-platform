const D = window.SCENE.data;
const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

function network(svg, id, x, y, w, h, counts, color = "--ink") {
  const root = svg.append("g").attr("id", id);
  const layers = counts.map((n, i) => ({ x: x + i * w / (counts.length - 1), n }));
  const nodes = layers.map((layer, li) => d3.range(layer.n).map(i => ({
    x: layer.x, y: y + h * (i + 1) / (layer.n + 1), li
  })));
  root.selectAll("line.link").data(nodes.slice(0, -1).flatMap((a, li) => a.flatMap(p => nodes[li + 1].map(q => [p, q]))))
    .join("line").attr("class", "link").attr("x1", d => d[0].x).attr("y1", d => d[0].y)
    .attr("x2", d => d[1].x).attr("y2", d => d[1].y).attr("stroke", css("--hair")).attr("stroke-width", 2);
  root.selectAll("circle.node").data(nodes.flat()).join("circle").attr("class", "node")
    .attr("cx", d => d.x).attr("cy", d => d.y).attr("r", counts[1] > 8 ? 12 : 16)
    .attr("fill", css(color)).attr("opacity", .86);
  return root;
}

function digit(svg, id, image, x, y, cell) {
  const root = svg.append("g").attr("id", id);
  const data = image.flatMap((row, r) => row.map((v, c) => ({ r, c, v })));
  root.selectAll("rect").data(data).join("rect").attr("x", d => x + d.c * cell).attr("y", d => y + d.r * cell)
    .attr("width", cell + .5).attr("height", cell + .5).attr("rx", cell * .12)
    .attr("fill", css("--ink")).attr("opacity", d => d.v === 0 ? 0 : .12 + d.v * .88);
  return root;
}

function formatProbability(value) {
  return value < 0.05 ? "<0.1%" : value.toFixed(1) + "%";
}

function probabilityBars(svg, id, x, y, w, rowH, classes, values) {
  const root = svg.append("g").attr("id", id);
  const rows = classes.map((c, i) => {
    const g = root.append("g").attr("transform", `translate(${x},${y + i * rowH})`);
    g.append("text").attr("x", 0).attr("y", 0).attr("font-size", 44).attr("font-weight", 700).attr("fill", css("--ink")).text(c);
    g.append("rect").attr("x", 150).attr("y", -30).attr("width", w).attr("height", 38).attr("rx", 19).attr("fill", css("--surface2"));
    const bar = g.append("rect").attr("class", "bar").attr("x", 150).attr("y", -30).attr("width", Math.max(3, w * values[i] / 100))
      .attr("height", 38).attr("rx", 19).attr("fill", css(i === 0 ? "--accent" : i === 1 ? "--ink2" : "--faint"));
    const n = g.append("text").attr("class", "num").attr("x", 170 + w).attr("y", 0).attr("text-anchor", "end")
      .attr("font-size", 32).attr("font-weight", 600).attr("fill", css("--ink2")).text(formatProbability(values[i]));
    return { g, bar, n };
  });
  return { root, rows };
}

function arrow(svg, id, d, color = "--accent") {
  const g = svg.append("g").attr("id", id);
  const p = g.append("path").attr("d", d).attr("fill", "none").attr("stroke", css(color)).attr("stroke-width", 6)
    .attr("stroke-linecap", "round").attr("stroke-dasharray", "8 14");
  return { g, p };
}

function setBars(bars, values, at) {
  const w = 650;
  bars.rows.forEach((row, i) => {
    EDU.tl.to(row.bar.node(), { attr: { width: Math.max(3, w * values[i] / 100) }, duration: 1.1, ease: "power3.inOut" }, at);
    const obj = { v: parseFloat(row.n.text()) || values[i] };
    EDU.tl.to(obj, { v: values[i], duration: 1.1, onUpdate: () => row.n.text(formatProbability(obj.v)) }, at);
  });
}
