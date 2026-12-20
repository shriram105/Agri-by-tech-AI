export function renderBarChart(items, valueKey = "value", labelKey = "label", unit = "") {
  if (!items || !items.length) return "<p class='kpi-sub'>No chart data available.</p>";
  const maxVal = Math.max(...items.map((d) => Number(d[valueKey]) || 0), 1);
  const barWidth = Math.max(36, Math.floor(480 / items.length) - 16);
  const svgW = Math.max(360, items.length * (barWidth + 16) + 30);
  const svgH = 190;

  const bars = items
    .map((d, i) => {
      const val = Number(d[valueKey]) || 0;
      const h = Math.round((val / maxVal) * 120);
      const x = 20 + i * (barWidth + 16);
      const y = 145 - h;
      const lbl = String(d[labelKey]).slice(0, 12);
      return `
        <g>
          <rect x="${x}" y="${y}" width="${barWidth}" height="${h}" rx="5" fill="#39ff88"></rect>
          <text x="${x + barWidth / 2}" y="${y - 5}" text-anchor="middle" font-size="11" fill="#ffffff">${val}${unit}</text>
          <text x="${x + barWidth / 2}" y="166" text-anchor="middle" font-size="11" fill="#b0bfd0">${lbl}</text>
        </g>
      `;
    })
    .join("");

  return `<div class="table-wrap"><svg width="${svgW}" height="${svgH}" viewBox="0 0 ${svgW} ${svgH}" aria-label="Bar chart">${bars}</svg></div>`;
}

export function renderTempForecastChart(dates, maxTemps, minTemps) {
  if (!dates || !dates.length) return "";
  const w = 540;
  const h = 170;
  const all = [...maxTemps, ...minTemps].filter((v) => v !== null && v !== undefined);
  const minV = Math.min(...all, 10) - 2;
  const maxV = Math.max(...all, 35) + 2;
  const span = Math.max(maxV - minV, 1);

  const toPoints = (arr) =>
    arr
      .map((val, i) => {
        const x = 35 + (i / Math.max(dates.length - 1, 1)) * (w - 60);
        const y = 135 - ((val - minV) / span) * 105;
        return `${x.toFixed(1)},${y.toFixed(1)}`;
      })
      .join(" ");

  const labels = dates
    .map((d, i) => {
      const x = 35 + (i / Math.max(dates.length - 1, 1)) * (w - 60);
      return `<text x="${x}" y="158" text-anchor="middle" font-size="10" fill="#b0bfd0">${String(d).slice(5)}</text>`;
    })
    .join("");

  return `
    <div class="table-wrap">
      <svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-label="Temperature forecast">
        <polyline fill="none" stroke="#ff5c5c" stroke-width="2.5" points="${toPoints(maxTemps)}" />
        <polyline fill="none" stroke="#39ff88" stroke-width="2.5" points="${toPoints(minTemps)}" />
        ${labels}
      </svg>
      <div class="kpi-sub">Red: Max °C &nbsp;|&nbsp; Neon Green: Min °C</div>
    </div>
  `;
}