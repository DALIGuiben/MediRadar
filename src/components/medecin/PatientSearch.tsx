"use client";
import { useState } from "react";
import type { Patient } from "@/types/doctor";
import { SearchField } from "./SearchField";
import { EmptyState } from "./ui";
import { normalize } from "./format";
export function PatientSearch({
  patients,
  selectedId,
  onSelect,
}: {
  patients: Patient[];
  selectedId: string;
  onSelect: (id: string) => void;
}) {
  const [query, setQuery] = useState("");
  const filtered = patients.filter((patient) =>
    normalize(
      `${patient.firstName} ${patient.lastName} ${patient.id}`,
    ).includes(normalize(query)),
  );
  return (
    <div className="selection-search">
      <SearchField
        label="Nom ou identifiant patient"
        value={query}
        onChange={setQuery}
      />
      <fieldset className="selection-list">
        <legend className="sr-only">Sélectionner le patient</legend>
        {filtered.map((patient) => (
          <label
            className={`selection-option ${selectedId === patient.id ? "selected" : ""}`}
            key={patient.id}
          >
            <input
              type="radio"
              name="patient"
              value={patient.id}
              checked={selectedId === patient.id}
              onChange={() => onSelect(patient.id)}
            />
            <span>
              <strong>
                {patient.firstName} {patient.lastName}
              </strong>
              <span className="muted small">
                {patient.id} · {patient.age} ans
              </span>
            </span>
          </label>
        ))}
      </fieldset>
      {!filtered.length && <EmptyState title="Aucun patient trouvé." />}
    </div>
  );
}
