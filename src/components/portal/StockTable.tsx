"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import type { Medicine } from "@/types/doctor";
import type { Stock, StockStatus } from "@/types/platform";
import { apiGet, apiRequest } from "@/services/api";
import { MedicineAutocomplete } from "@/components/medication/MedicineAutocomplete";
import { EmptyState } from "@/components/medecin/ui";
import { formatDate } from "@/components/medecin/format";

const labels = { available: "Disponible", low: "Stock faible", out_of_stock: "Rupture" };

function StockForm({ item, onSaved }: { item: Stock; onSaved: (item: Stock) => void }) {
  const router = useRouter();
  const [quantity, setQuantity] = useState(item.quantity?.toString() ?? "");
  const [status, setStatus] = useState<StockStatus>(item.status ?? "available");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  return <form className="panel stock-form" aria-label={`Stock ${item.medicine.name}`} onSubmit={async (event) => {
    event.preventDefault(); setBusy(true); setError(""); setMessage("");
    try {
      const updated = await apiRequest<Stock>(`/pharmacy/stock/${item.medicine.uuid}`, "PUT", {
        quantity: Number(quantity), status, expected_updated_at: item.updatedAt,
      });
      onSaved(updated); setMessage("Stock enregistré."); router.refresh();
    } catch (err) { setError(err instanceof Error ? err.message : "Enregistrement impossible."); }
    finally { setBusy(false); }
  }}>
    <div><h2>{item.medicine.name}</h2>
      <p className="muted">{[item.medicine.activeIngredient, item.medicine.dosage, item.medicine.form].filter(Boolean).join(" · ")}</p>
      {item.medicine.rxnormTty && <p className="small muted">RxNorm {item.medicine.rxnormRxcui} · {item.medicine.rxnormTty} · {item.medicine.rxnormRelease}</p>}
      <p className="small">{item.status ? labels[item.status] : "Stock non renseigné"}{item.updatedAt ? ` · ${formatDate(item.updatedAt)}` : ""}</p>
    </div>
    <div className="filter-bar">
      <label className="select-field">Quantité<input type="number" min="0" max="1000000" step="1" required value={quantity} onChange={(event) => {
        const value = event.target.value; setQuantity(value);
        setStatus(Number(value) === 0 ? "out_of_stock" : Number(value) <= 10 ? "low" : "available");
      }} /></label>
      <label className="select-field">Disponibilité<select value={status} onChange={(event) => setStatus(event.target.value as StockStatus)}>
        {Object.entries(labels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
      </select></label>
      <button className="button" disabled={busy}>{busy ? "Enregistrement…" : "Enregistrer"}</button>
    </div>
    {message && <p role="status">{message}</p>}
    {error && <div role="alert"><p>{error}</p><button type="button" className="text-link" onClick={() => router.refresh()}>Actualiser le stock</button></div>}
  </form>;
}

export function StockTable({ stocks }: { stocks: Stock[] }) {
  const [selectedMedicine, setSelectedMedicine] = useState<Medicine | null>(null);
  const [selectedStock, setSelectedStock] = useState<Stock | null>(null);
  const [lookupLoading, setLookupLoading] = useState(false);
  const [lookupError, setLookupError] = useState("");
  const [status, setStatus] = useState("");
  const [additionalStocks, setAdditionalStocks] = useState<Stock[]>([]);
  const [loadingMore, setLoadingMore] = useState(false);
  const inventory = [...stocks, ...additionalStocks];
  const filtered = (selectedMedicine ? (selectedStock ? [selectedStock] : []) : inventory)
    .filter((item) => !status || item.status === status);

  async function chooseMedicine(medicine: Medicine | null) {
    setSelectedMedicine(medicine); setSelectedStock(null); setLookupError("");
    if (!medicine) { setLookupLoading(false); return; }
    setLookupLoading(true);
    try { setSelectedStock(await apiGet<Stock>(`/pharmacy/stock/${medicine.uuid}`)); }
    catch { setLookupError("Impossible de charger ce stock. Vérifiez votre connexion et réessayez."); }
    finally { setLookupLoading(false); }
  }

  async function loadMore() {
    setLoadingMore(true);
    try {
      const next = await apiGet<Stock[]>(`/pharmacy/stock?offset=${inventory.length}&limit=100`);
      setAdditionalStocks((current) => [...current, ...next]);
    } catch { setLookupError("Impossible de charger d’autres médicaments."); }
    finally { setLoadingMore(false); }
  }

  return <>
    <div className="filter-bar stock-catalogue-filter">
      <MedicineAutocomplete label="Rechercher un médicament" selected={selectedMedicine} onSelect={(medicine) => void chooseMedicine(medicine)} />
      <label className="select-field">Disponibilité<select value={status} onChange={(event) => setStatus(event.target.value)}>
        <option value="">Toutes</option>{Object.entries(labels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
      </select></label>
    </div>
    {lookupError && <p className="patient-inline-error" role="alert">{lookupError}</p>}
    {lookupLoading && <p role="status">Chargement des données du stock…</p>}
    <p className="result-count">{selectedMedicine ? "Stock du médicament sélectionné" : `${filtered.length} médicaments affichés`}</p>
    <div className="page-stack">{filtered.map((item) => <StockForm key={item.medicine.uuid} item={item} onSaved={setSelectedStock} />)}</div>
    {!filtered.length && !lookupLoading && <EmptyState title="Aucun médicament trouvé." />}
    {!selectedMedicine && !status && inventory.length > 0 && inventory.length % 100 === 0 && <button className="button button-secondary" type="button" disabled={loadingMore} onClick={() => void loadMore()}>{loadingMore ? "Chargement…" : "Charger plus de médicaments"}</button>}
  </>;
}
