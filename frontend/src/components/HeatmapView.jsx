import { useMemo } from 'react';

const LOW_COLOR = '#e0f2fe';
const MID_COLOR = '#facc15';
const HIGH_COLOR = '#dc2626';

function hexToRgb(hex) {
  const value = hex.replace('#', '');

  return {
    r: Number.parseInt(value.slice(0, 2), 16),
    g: Number.parseInt(value.slice(2, 4), 16),
    b: Number.parseInt(value.slice(4, 6), 16),
  };
}

function mixColors(startHex, endHex, amount) {
  const start = hexToRgb(startHex);
  const end = hexToRgb(endHex);
  const ratio = Math.max(0, Math.min(1, amount));
  const r = Math.round(start.r + (end.r - start.r) * ratio);
  const g = Math.round(start.g + (end.g - start.g) * ratio);
  const b = Math.round(start.b + (end.b - start.b) * ratio);

  return `rgb(${r}, ${g}, ${b})`;
}

function getHeatColor(value, maxValue) {
  if (maxValue <= 0) {
    return '#f8fafc';
  }

  const normalizedValue = Math.sqrt(Math.max(0, Number(value)) / maxValue);

  if (normalizedValue < 0.5) {
    return mixColors(LOW_COLOR, MID_COLOR, normalizedValue / 0.5);
  }

  return mixColors(MID_COLOR, HIGH_COLOR, (normalizedValue - 0.5) / 0.5);
}

function normalizeHeatmap(heatmap) {
  const rows = heatmap.length;
  const cols = Math.max(...heatmap.map((row) => row.length));
  const cells = [];

  heatmap.forEach((row, rowIndex) => {
    for (let colIndex = 0; colIndex < cols; colIndex += 1) {
      const numericValue = Number(row[colIndex] || 0);

      cells.push({
        colIndex,
        rowIndex,
        value: Number.isFinite(numericValue) ? numericValue : 0,
      });
    }
  });

  return { cells, cols, rows };
}

function HeatmapView({ heatmap }) {
  const preparedHeatmap = useMemo(() => {
    if (!heatmap.length) {
      return null;
    }

    return normalizeHeatmap(heatmap);
  }, [heatmap]);

  if (!preparedHeatmap) {
    return <div className="empty-state">No heatmap data</div>;
  }

  const { cells, cols, rows } = preparedHeatmap;
  const maxValue = Math.max(...cells.map((cell) => cell.value), 0);

  return (
    <div className="heatmap-view">
      <svg
        className="heatmap-svg"
        role="img"
        style={{ aspectRatio: `${cols} / ${rows}` }}
        viewBox={`0 0 ${cols} ${rows}`}
        aria-label="Heatmap of movement density"
      >
        <rect x="0" y="0" width={cols} height={rows} className="heatmap-bg" />
        {cells.map((cell) => (
          <rect
            className="heatmap-cell"
            fill={getHeatColor(cell.value, maxValue)}
            height="0.94"
            key={`${cell.rowIndex}-${cell.colIndex}`}
            width="0.94"
            x={cell.colIndex + 0.03}
            y={cell.rowIndex + 0.03}
          >
            <title>{`row ${cell.rowIndex + 1}, col ${cell.colIndex + 1}: ${cell.value}`}</title>
          </rect>
        ))}
      </svg>

      <div className="heatmap-legend">
        <span>Low</span>
        <div className="heatmap-legend-scale" />
        <span>High</span>
      </div>
    </div>
  );
}

export default HeatmapView;
