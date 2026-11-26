"use client";

import { useEffect, useId, useState } from "react";
import { LoaderCircle, Pill, Search, X } from "lucide-react";
import { apiGet } from "@/services/api";
import type { Medicine } from "@/types/doctor";

export function MedicineAutocomplete({
  label,
  placeholder = "Nom du médicament ou principe actif",
  selected,
  onSelect,
}: {
  label: string;
  placeholder?: string;
  selected: Medicine | null;
  onSelect: (medicine: Medicine | null) => void;
}) {
  const inputId = useId();
  const listId = useId();
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Medicine[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [open, setOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(-1);

  useEffect(() => {
    const term = query.trim();
    if (selected || term.length < 2) return;
    let current = true;
    const timer = setTimeout(() => {
      setLoading(true);
      setError("");
      apiGet<Medicine[]>(`/medicines?q=${encodeURIComponent(term)}&limit=20`)
        .then((items) => { if (current) setResults(items); })
        .catch(() => { if (current) { setResults([]); setError("Impossible de rechercher dans le catalogue. Réessayez."); } })
        .finally(() => { if (current) setLoading(false); });
    }, 250);
    return () => { current = false; clearTimeout(timer); };
  }, [query, selected]);

  function choose(medicine: Medicine) {
    onSelect(medicine);
    setQuery(""); setResults([]); setOpen(false); setActiveIndex(-1); setError("");
  }

  function onKeyDown(event: React.KeyboardEvent<HTMLInputElement>) {
    if (event.key === "ArrowDown" && results.length) {
      event.preventDefault(); setOpen(true); setActiveIndex((index) => (index + 1) % results.length);
    } else if (event.key === "ArrowUp" && results.length) {
      event.preventDefault(); setOpen(true); setActiveIndex((index) => (index <= 0 ? results.length - 1 : index - 1));
    } else if (event.key === "Enter" && open && activeIndex >= 0) {
      event.preventDefault(); choose(results[activeIndex]);
    } else if (event.key === "Escape") {
      setOpen(false); setActiveIndex(-1);
    }
  }

  return <div className="medicine-autocomplete">
    <label className="medicine-autocomplete-label" htmlFor={inputId}>{label}</label>
    {selected ? <div className="medicine-selected" aria-live="polite">
      <Pill size={17} aria-hidden="true" />
      <div><strong>{selected.name}</strong><span>{[selected.activeIngredient, selected.dosage, selected.form].filter(Boolean).join(" · ") || "Détails RxNorm disponibles"}</span></div>
      {selected.rxnormTty && <small>{selected.rxnormTty}</small>}
      <button type="button" aria-label="Effacer le médicament sélectionné" onClick={() => { onSelect(null); setQuery(""); setResults([]); setError(""); }}><X size={16} /></button>
    </div> : <>
      <div className="medicine-search-input"><Search size={17} aria-hidden="true" /><input
        id={inputId} role="combobox" aria-autocomplete="list" aria-expanded={open && query.trim().length >= 2}
        aria-controls={listId} aria-activedescendant={activeIndex >= 0 ? `${listId}-option-${activeIndex}` : undefined}
        value={query} onChange={(event) => { setQuery(event.target.value); setResults([]); setError(""); setLoading(false); setActiveIndex(-1); setOpen(true); }}
        onFocus={() => setOpen(true)} onBlur={() => setOpen(false)} onKeyDown={onKeyDown} placeholder={placeholder} autoComplete="off"
      />{loading && <LoaderCircle size={17} className="medicine-search-spinner" aria-label="Recherche en cours" />}</div>
      {open && query.trim().length >= 2 && <div className="medicine-search-popover" id={listId} role="listbox" aria-label="Résultats du catalogue">
        {error ? <div className="medicine-search-message" role="alert">{error}</div>
          : loading && !results.length ? <div className="medicine-search-message" role="status">Recherche en cours…</div>
          : !loading && !results.length ? <div className="medicine-search-message" role="status">Aucun médicament trouvé.</div>
          : results.map((medicine, index) => <div key={medicine.uuid} id={`${listId}-option-${index}`} role="option" aria-selected={activeIndex === index}
            className={`medicine-search-option ${activeIndex === index ? "is-active" : ""}`} onMouseDown={(event) => event.preventDefault()} onClick={() => choose(medicine)}>
            <span className="medicine-option-icon"><Pill size={16} /></span><span className="medicine-option-copy"><strong>{medicine.name}</strong><small>{[medicine.activeIngredient, medicine.dosage, medicine.form].filter(Boolean).join(" · ") || "Nom RxNorm"}</small></span>
            <span className="medicine-option-source">{medicine.rxnormTty === "SCD" ? "Générique" : medicine.rxnormTty === "SBD" ? "Marque" : "MediRadar"}</span>
          </div>)}
      </div>}
      <p className="medicine-autocomplete-hint">Tapez au moins deux caractères. Les concepts d’ingrédient seuls ne sont pas sélectionnables comme médicaments.</p>
    </>}
  </div>;
}
