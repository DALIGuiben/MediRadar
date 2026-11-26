import type { RiskPoint } from "@/types/doctor";
export function RiskChart({
  points,
  title = "Évolution du risque de pénurie",
  medicine,
}: {
  points: RiskPoint[];
  title?: string;
  medicine: string;
}) {
  const label = (value: string) =>
    new Intl.DateTimeFormat("fr-FR", {
      day: "2-digit",
      month: "short",
      timeZone: "UTC",
    }).format(new Date(value));
  if (!points.length)
    return (
      <section className="panel chart-panel">
        <h2>{title}</h2>
        <p className="muted">Aucun historique disponible.</p>
      </section>
    );
  const coordinates = points
    .map(
      (point, index) =>
        `${45 + (index * 510) / Math.max(points.length - 1, 1)},${170 - point.score * 1.4}`,
    )
    .join(" ");
  return (
    <section className="panel chart-panel">
      <div className="section-heading">
        <div>
          <h2>{title}</h2>
          <p className="muted small">
            {medicine} · {label(points[0].date)} – {label(points.at(-1)!.date)}
          </p>
        </div>
        <span className="chart-legend">
          <span />
          Risque
        </span>
      </div>
      <svg
        viewBox="0 0 600 215"
        role="img"
        aria-label={`${medicine} : ${points.map((point) => `${point.date}, ${point.score} sur 100`).join(" ; ")}`}
      >
        {[0, 25, 50, 75, 100].map((value) => (
          <g key={value}>
            <line
              x1="45"
              y1={170 - value * 1.4}
              x2="555"
              y2={170 - value * 1.4}
              stroke="#e8edf2"
              strokeDasharray="4 5"
            />
            <text x="10" y={174 - value * 1.4} fill="#64748b" fontSize="11">
              {value}
            </text>
          </g>
        ))}
        <polygon points={`45,170 ${coordinates} 555,170`} fill="#eef7f8" />
        <polyline
          points={coordinates}
          fill="none"
          stroke="#16858b"
          strokeWidth="3"
          strokeLinejoin="round"
        />
        {points.map((point, index) => (
          <g key={point.date}>
            <circle
              cx={45 + (index * 510) / Math.max(points.length - 1, 1)}
              cy={170 - point.score * 1.4}
              r="4"
              fill="white"
              stroke="#16858b"
              strokeWidth="2"
            >
              <title>{`${point.date} : ${point.score} / 100`}</title>
            </circle>
            <text
              x={45 + (index * 510) / Math.max(points.length - 1, 1)}
              y="200"
              fill="#64748b"
              fontSize="11"
              textAnchor="middle"
            >
              {label(point.date)}
            </text>
          </g>
        ))}
      </svg>
      <p className="muted small">
        Indice simulé de {points[0]?.score} à {points.at(-1)?.score} / 100.
        Faible : 0–39 · Modéré : 40–59 · Élevé : 60–79 · Critique : 80–100.
      </p>
    </section>
  );
}
