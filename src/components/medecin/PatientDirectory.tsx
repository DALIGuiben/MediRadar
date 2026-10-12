"use client";
import Link from "next/link";
import { useState } from "react";
import type { Patient } from "@/types/doctor";
import { SearchField } from "./SearchField";
import { EmptyState } from "./ui";
import { normalize } from "./format";
export function PatientDirectory({ patients }: { patients: Patient[] }) {
  const [query, setQuery] = useState("");
  const filtered = patients.filter((patient) =>
    normalize(
      `${patient.firstName} ${patient.lastName} ${patient.id}`,
    ).includes(normalize(query)),
  );
  return (
    <section>
      <div className="filter-bar">
        <SearchField
          label="Rechercher un patient"
          placeholder="Nom ou identifiant patient…"
          value={query}
          onChange={setQuery}
        />
      </div>
      <p className="result-count" role="status">
        {filtered.length} dossier{filtered.length > 1 ? "s" : ""} fictif
        {filtered.length > 1 ? "s" : ""}
      </p>
      {filtered.length ? (
        <>
          <div className="desktop-table">
            <table>
              <caption className="sr-only">
                Patients suivis dans MediRadar
              </caption>
              <thead>
                <tr>
                  {[
                    "Patient",
                    "Identifiant",
                    "Âge",
                    "Traitements actifs",
                    "Action",
                  ].map((label) => (
                    <th key={label} scope="col">
                      {label}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filtered.map((patient) => (
                  <tr key={patient.id}>
                    <th scope="row">
                      <span className="patient-name">
                        <span className="avatar">
                          {patient.firstName[0]}
                          {patient.lastName[0]}
                        </span>
                        {patient.firstName} {patient.lastName}
                      </span>
                    </th>
                    <td>{patient.id}</td>
                    <td>{patient.age} ans</td>
                    <td>{patient.activeTreatments.length}</td>
                    <td>
                      <Link
                        className="text-link"
                        href={`/medecin/patients/${patient.id}`}
                        aria-label={`Consulter ${patient.firstName} ${patient.lastName}`}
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
            {filtered.map((patient) => (
              <article className="panel" key={patient.id}>
                <h3>
                  {patient.firstName} {patient.lastName}
                </h3>
                <p className="muted">
                  {patient.id} · {patient.age} ans
                </p>
                <p>{patient.activeTreatments.length} traitements actifs</p>
                <Link
                  className="text-link"
                  href={`/medecin/patients/${patient.id}`}
                >
                  Consulter
                </Link>
              </article>
            ))}
          </div>
        </>
      ) : (
        <EmptyState
          title="Aucun patient trouvé."
          description="Recherchez un nom ou un identifiant de démonstration."
        >
          <button
            className="button button-secondary"
            onClick={() => setQuery("")}
          >
            Effacer la recherche
          </button>
        </EmptyState>
      )}
    </section>
  );
}
