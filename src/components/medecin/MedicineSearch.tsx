"use client";

import { useEffect, useState } from "react";
import { LoaderCircle } from "lucide-react";
import type { Medicine } from "@/types/doctor";
import { SearchField } from "./SearchField";
import { EmptyState } from "./ui";
import { apiGet } from "@/services/api";

export function MedicineSearch({
  medicines,
  selectedId,
  onSelect,
}: {
  medicines: Medicine[];
  selectedId: string;
  onSelect: (medicine: Medicine) => void;
}) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Medicine[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const term = query.trim();
    if (term.length < 2) return;
    let current = true;
    const timer = setTimeout(() => {
      setLoading(true);
      setError("");
      apiGet<Medicine[]>(`/doctor/medicines?q=${encodeURIComponent(term)}&limit=20`)
        .then((items) => { if (current) setResults(items); })
        .catch(() => { if (current) { setResults([]); setError("Impossible de charger le catalogue. Réessayez."); } })
        .finally(() => { if (current) setLoading(false); });
    }, 250);
    return () => { current = false; clearTimeout(timer); };
  }, [query]);

  const selected = medicines.find((medicine) => medicine.id === selectedId);
  const options = query.trim().length >= 2
    ? results
    : selected ? [selected] : [];

  return (
    <div className="selection-search">
      <SearchField
        label="Rechercher un médicament"
        value={query}
        onChange={(value) => {
          setQuery(value);
          if (value.trim().length < 2) { setResults([]); setLoading(false); setError(""); }
        }}
      />
      {loading && <p role="status"><LoaderCircle size={15} className="medicine-search-spinner" /> Recherche dans le catalogue…</p>}
      {error && <p role="alert">{error}</p>}
      <fieldset className="selection-list">
        <legend className="sr-only">Médicament indisponible</legend>
        {options.map((medicine) => (
          <label
            className={`selection-option ${selectedId === medicine.id ? "selected" : ""}`}
            key={medicine.id}
          >
            <input
              type="radio"
              name="medicine"
              value={medicine.id}
              checked={selectedId === medicine.id}
              onChange={() => onSelect(medicine)}
            />
            <span>
              <strong>{medicine.name}</strong>
              <span className="muted small">
                {[medicine.activeIngredient, medicine.dosage, medicine.form].filter(Boolean).join(" · ") || "Détails du produit RxNorm"}
              </span>
            </span>
            {medicine.rxnormTty && <span className="small muted">{medicine.rxnormTty === "SCD" ? "Générique RxNorm" : "Marque RxNorm"}</span>}
          </label>
        ))}
      </fieldset>
      {!loading && !error && query.trim().length >= 2 && !options.length && <EmptyState title="Aucun médicament trouvé." />}
      {query.trim().length < 2 && <p className="muted small">Saisissez au moins deux caractères pour rechercher dans le catalogue.</p>}
    </div>
  );
}
