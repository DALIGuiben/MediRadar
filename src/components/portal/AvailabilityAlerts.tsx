"use client";
import { useState } from "react";
import type { AvailabilityAlert } from "@/types/platform";
import { RiskBadge, EmptyState } from "@/components/medecin/ui";
import { SearchField } from "@/components/medecin/SearchField";
import { normalize, formatDate } from "@/components/medecin/format";
export function AvailabilityAlerts({
  alerts,
  patient = false,
}: {
  alerts: AvailabilityAlert[];
  patient?: boolean;
}) {
  const [query, setQuery] = useState("");
  const filtered = alerts.filter((a) =>
    normalize(a.medicine).includes(normalize(query)),
  );
  return (
    <>
      <SearchField
        label="Rechercher une alerte"
        placeholder="Nom du médicament…"
        value={query}
        onChange={setQuery}
      />
      {patient && (
        <div className="notice notice-warning">
          <p>
            Votre traitement pourrait être affecté par un problème de
            disponibilité. Contactez votre médecin ou votre pharmacie pour
            obtenir plus d’informations. Ne modifiez pas votre traitement seul.
          </p>
        </div>
      )}
      <div className="alerts-grid">
        {filtered.map((a) => (
          <article className="panel" key={a.id}>
            <RiskBadge level={a.level} />
            <h2>{a.medicine}</h2>
            <p className="muted">{a.region}</p>
            <p>{a.explanation}</p>
            <time className="small muted" dateTime={a.updatedAt}>
              {formatDate(a.updatedAt)}
            </time>
          </article>
        ))}
      </div>
      {!filtered.length && (
        <EmptyState
          title="Aucune alerte de disponibilité."
          description="Aucune alerte enregistrée ne correspond à cette recherche."
        />
      )}
    </>
  );
}
