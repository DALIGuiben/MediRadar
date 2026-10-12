"use client";
import Link from "next/link";
import { useState } from "react";
import type { ShortageAlert } from "@/types/doctor";
import {
  EmptyState,
  levelLabels,
  RiskBadge,
  RiskScore,
  ShortageAlertCard,
} from "./ui";
import { formatDate, normalize } from "./format";
import { SearchField } from "./SearchField";
export function AlertTable({
  alerts,
  initialLevel = "",
}: {
  alerts: ShortageAlert[];
  initialLevel?: string;
}) {
  const [query, setQuery] = useState("");
  const [level, setLevel] = useState(initialLevel);
  const [region, setRegion] = useState("");
  const filtered = alerts.filter(
    (alert) =>
      normalize(`${alert.medicine} ${alert.activeIngredient}`).includes(
        normalize(query),
      ) &&
      (!level || alert.level === level) &&
      (!region || alert.region === region),
  );
  return (
    <section>
      <div className="filter-bar">
        <SearchField
          label="Rechercher un médicament"
          value={query}
          onChange={setQuery}
          placeholder="Nom du médicament ou principe actif…"
        />
        <label className="select-field">
          Niveau
          <select
            value={level}
            onChange={(event) => setLevel(event.target.value)}
          >
            <option value="">Tous</option>
            {Object.entries(levelLabels).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <label className="select-field">
          Région
          <select
            value={region}
            onChange={(event) => setRegion(event.target.value)}
          >
            <option value="">Toutes</option>
            {["Tunis", "Ariana", "Ben Arous", "Manouba", "Sousse", "Sfax"].map(
              (value) => (
                <option key={value}>{value}</option>
              ),
            )}
          </select>
        </label>
      </div>
      <p className="result-count" role="status">
        {filtered.length} alerte{filtered.length > 1 ? "s" : ""} · Données
        fictives
      </p>
      {filtered.length ? (
        <>
          <div className="desktop-table">
            <table>
              <caption className="sr-only">Alertes de pénurie filtrées</caption>
              <thead>
                <tr>
                  {[
                    "Médicament",
                    "Principe actif",
                    "Région",
                    "Score",
                    "Niveau",
                    "Pharmacies concernées",
                    "Dernière mise à jour",
                    "Action",
                  ].map((label) => (
                    <th scope="col" key={label}>
                      {label}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filtered.map((alert) => (
                  <tr key={alert.id}>
                    <th scope="row">{alert.medicine}</th>
                    <td>{alert.activeIngredient}</td>
                    <td>{alert.region}</td>
                    <td>
                      <RiskScore score={alert.riskScore} />
                    </td>
                    <td>
                      <RiskBadge level={alert.level} />
                    </td>
                    <td>{alert.affectedPharmacies}</td>
                    <td>
                      <time dateTime={alert.detectedAt}>
                        {formatDate(alert.detectedAt)}
                      </time>
                    </td>
                    <td>
                      <Link
                        className="text-link"
                        href={`/medecin/alertes/${alert.id}`}
                        aria-label={`Consulter ${alert.medicine}`}
                      >
                        Consulter
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mobile-cards">
            {filtered.map((alert) => (
              <ShortageAlertCard key={alert.id} alert={alert} />
            ))}
          </div>
        </>
      ) : (
        <EmptyState
          title="Aucune alerte trouvée."
          description="Essayez un autre médicament, niveau ou région."
        >
          <button
            className="button button-secondary"
            onClick={() => {
              setQuery("");
              setLevel("");
              setRegion("");
            }}
          >
            Réinitialiser les filtres
          </button>
        </EmptyState>
      )}
    </section>
  );
}
