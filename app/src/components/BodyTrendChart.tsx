import type { BodyLog } from '../types';

interface Props {
  logs: BodyLog[];
}

export function BodyTrendChart({ logs }: Props) {
  const ordered = [...logs].sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : 0)).slice(-16);
  if (ordered.length < 2) {
    return (
      <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
        Añade al menos dos registros de peso para ver la gráfica de tendencia.
      </p>
    );
  }

  const width = 640;
  const height = 170;
  const padL = 44;
  const padR = 16;
  const padT = 16;
  const padB = 28;
  const innerW = width - padL - padR;
  const innerH = height - padT - padB;

  const weights = ordered.map((l) => l.weightKg);
  const leanVals = ordered.map((l) => l.leanMassKg).filter((v): v is number => v !== null);
  const allVals = [...weights, ...leanVals];
  const rawMin = Math.min(...allVals);
  const rawMax = Math.max(...allVals);
  const span = Math.max(2, rawMax - rawMin);
  const minY = Math.floor(rawMin - span * 0.15);
  const maxY = Math.ceil(rawMax + span * 0.15);

  const xPos = (i: number) => padL + (i / (ordered.length - 1)) * innerW;
  const yPos = (v: number) => padT + ((maxY - v) / (maxY - minY)) * innerH;

  const weightPath = ordered
    .map((l, i) => `${i === 0 ? 'M' : 'L'} ${xPos(i).toFixed(1)} ${yPos(l.weightKg).toFixed(1)}`)
    .join(' ');

  const leanPoints = ordered
    .map((l, i) => (l.leanMassKg !== null ? { x: xPos(i), y: yPos(l.leanMassKg) } : null))
    .filter((p): p is { x: number; y: number } => p !== null);

  const leanPath = leanPoints
    .map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`)
    .join(' ');

  const gridVals = [minY, (minY + maxY) / 2, maxY];

  return (
    <div className="chart-box">
      <svg
        className="chart-svg"
        viewBox={`0 0 ${width} ${height}`}
        role="img"
        aria-label="Evolución de peso corporal y masa magra"
      >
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
        <path d={weightPath} className="chart-series-primary" />
        {leanPoints.length >= 2 && <path d={leanPath} className="chart-series-secondary" />}
        <text x={padL} y={height - 6} textAnchor="start" className="chart-label">
          {ordered[0].date.slice(5)}
        </text>
        <text x={width - padR} y={height - 6} textAnchor="end" className="chart-label">
          {ordered[ordered.length - 1].date.slice(5)}
        </text>
      </svg>
      <div className="row-wrap" style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)', marginTop: '4px' }}>
        <span>Línea verde: peso corporal (kg)</span>
        {leanPoints.length >= 2 && <span>Línea gris: masa magra (kg)</span>}
      </div>
    </div>
  );
}
