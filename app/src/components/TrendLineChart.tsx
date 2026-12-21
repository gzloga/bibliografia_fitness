export interface TrendPoint {
  label: string;
  value: number;
}

interface Props {
  points: TrendPoint[];
  unit: string;
  ariaLabel: string;
  referenceValue?: number;
  referenceLabel?: string;
  emptyText?: string;
}

export function TrendLineChart({
  points,
  unit,
  ariaLabel,
  referenceValue,
  referenceLabel,
  emptyText = 'Necesitas al menos 2 registros para mostrar la tendencia.',
}: Props) {
  if (points.length < 2) {
    return (
      <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
        {emptyText}
      </p>
    );
  }

  const width = 640;
  const height = 176;
  const padL = 48;
  const padR = 16;
  const padT = 16;
  const padB = 28;
  const innerW = width - padL - padR;
  const innerH = height - padT - padB;

  const vals = points.map((p) => p.value);
  if (referenceValue !== undefined && Number.isFinite(referenceValue)) {
    vals.push(referenceValue);
  }
  const rawMin = Math.min(...vals);
  const rawMax = Math.max(...vals);
  const span = Math.max(1, rawMax - rawMin);
  const minY = Math.floor(rawMin - span * 0.15);
  const maxY = Math.ceil(rawMax + span * 0.15);

  const xPos = (i: number) => padL + (i / (points.length - 1)) * innerW;
  const yPos = (v: number) => padT + ((maxY - v) / (maxY - minY)) * innerH;

  const path = points
    .map((p, i) => `${i === 0 ? 'M' : 'L'} ${xPos(i).toFixed(1)} ${yPos(p.value).toFixed(1)}`)
    .join(' ');

  const gridVals = [minY, (minY + maxY) / 2, maxY];

  return (
    <div className="chart-box">
      <svg className="chart-svg" viewBox={`0 0 ${width} ${height}`} role="img" aria-label={ariaLabel}>
        {gridVals.map((gv, i) => {
          const y = yPos(gv);
          return (
            <g key={i}>
              <line x1={padL} y1={y} x2={width - padR} y2={y} className="chart-grid-line" />
              <text x={padL - 8} y={y + 4} textAnchor="end" className="chart-label">
                {Math.round(gv)}
              </text>
            </g>
          );
        })}
        {referenceValue !== undefined && Number.isFinite(referenceValue) && (
          <line
            x1={padL}
            y1={yPos(referenceValue)}
            x2={width - padR}
            y2={yPos(referenceValue)}
            className="chart-series-secondary"
          />
        )}
        <path d={path} className="chart-series-primary" />
        <text x={padL} y={height - 6} textAnchor="start" className="chart-label">
          {points[0].label}
        </text>
        <text x={width - padR} y={height - 6} textAnchor="end" className="chart-label">
          {points[points.length - 1].label}
        </text>
      </svg>
      <div className="row-wrap" style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)', marginTop: 'var(--space-2xs)' }}>
        <span>
          Línea verde: {ariaLabel} ({unit})
        </span>
        {referenceValue !== undefined && referenceLabel && (
          <span>
            Línea gris: {referenceLabel} ({Math.round(referenceValue)} {unit})
          </span>
        )}
      </div>
    </div>
  );
}
