"use client";
import { useState } from "react";
import type { Medicine } from "@/types/doctor";
import { SearchField } from "./SearchField";
import { EmptyState } from "./ui";
import { normalize } from "./format";
export function MedicineSearch({
  medicines,
  selectedId,
  onSelect,
}: {
  medicines: Medicine[];
  selectedId: string;
  onSelect: (id: string) => void;
}) {
  const [query, setQuery] = useState("");
  const filtered = medicines.filter((medicine) =>
    normalize(`${medicine.name} ${medicine.activeIngredient}`).includes(
      normalize(query),
    ),
  );
  return (
    <div className="selection-search">
      <SearchField
        label="Rechercher un médicament"
        value={query}
        onChange={setQuery}
      />
      <fieldset className="selection-list">
        <legend className="sr-only">Médicament indisponible</legend>
        {filtered.map((medicine) => (
          <label
            className={`selection-option ${selectedId === medicine.id ? "selected" : ""}`}
            key={medicine.id}
          >
            <input
              type="radio"
              name="medicine"
              value={medicine.id}
              checked={selectedId === medicine.id}
              onChange={() => onSelect(medicine.id)}
            />
            <span>
              <strong>{medicine.name}</strong>
              <span className="muted small">
                {medicine.therapeuticClass} · {medicine.form}
              </span>
            </span>
          </label>
        ))}
      </fieldset>
      {!filtered.length && <EmptyState title="Aucun médicament trouvé." />}
    </div>
  );
}
