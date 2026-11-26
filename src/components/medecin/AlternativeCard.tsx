"use client";
import { CircleAlert, Info, ShieldAlert } from "lucide-react";
import type { Alternative } from "@/types/doctor";
export function AlternativeCard({
  alternative,
  onSelect,
  onIgnore,
  selected,
  busy = false,
}: {
  alternative: Alternative;
  onSelect: () => void;
  onIgnore: () => void;
  selected: boolean;
  busy?: boolean;
}) {
  return (
    <article
      className={`panel alternative-card ${selected ? "confirmed-card" : ""}`}
    >
      <div className="section-heading">
        <h3>{alternative.name}</h3>
        <span
          className={`risk-badge ${alternative.blocked ? "risk-critical" : "risk-moderate"}`}
        >
          {alternative.status}
        </span>
      </div>
      <p className="alternative-reason">{alternative.reason}</p>
      <dl className="medicine-facts">
        <div>
          <dt>Principe actif</dt>
          <dd>{alternative.activeIngredient}</dd>
        </div>
        <div>
          <dt>Classe</dt>
          <dd>{alternative.therapeuticClass}</dd>
        </div>
        <div>
          <dt>Disponibilité régionale</dt>
          <dd>{alternative.availability}</dd>
        </div>
      </dl>
      <div className="warning-list">
        {alternative.warnings.map((warning) => {
          const Icon =
            warning.severity === "critical"
              ? ShieldAlert
              : warning.severity === "warning"
                ? CircleAlert
                : Info;
          return (
            <div
              className={`notice notice-${warning.severity}`}
              key={warning.message}
            >
              <Icon size={19} aria-hidden="true" />
              <p>
                <strong>
                  {warning.severity === "critical"
                    ? "Critique : "
                    : warning.severity === "warning"
                      ? "Attention : "
                      : "Information : "}
                </strong>
                {warning.message}
              </p>
            </div>
          );
        })}
      </div>
      <div className="button-row">
        <button
          className="button"
          disabled={alternative.blocked || selected || busy}
          onClick={onSelect}
        >
          {selected ? "Décision enregistrée" : "Sélectionner cette alternative"}
        </button>
        <button
          className="button button-secondary"
          onClick={onIgnore}
          disabled={busy}
        >
          Rejeter
        </button>
      </div>
    </article>
  );
}
