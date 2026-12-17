"use client";

import { useEffect, useState } from "react";
import { MapPin, Navigation, Search } from "lucide-react";
import { apiGet, apiRequest } from "@/services/api";
import { MedicineAutocomplete } from "@/components/medication/MedicineAutocomplete";
import type { Medicine } from "@/types/doctor";

type Region = { id: string; name: string };
type Match = { medicine_id: string; medicine_name: string; status: "available" | "low_stock" | "out_of_stock" | "stale" | "unknown"; quantity: number | null; updated_at: string | null; freshness: string };
type Pharmacy = { id: string; name: string; address: string; city: string | null; region: string | null; distance_km: number | null; directions_url: string | null; medications: Match[] };
type Result = { results: Pharmacy[]; stock_freshness_hours: number };
const labels: Record<Match["status"], string> = { available: "Disponible · stock récent", low_stock: "Stock faible · stock récent", out_of_stock: "Rupture déclarée", stale: "Stock ancien", unknown: "Stock non renseigné" };

export function PharmacyFinder() {
  const [medicine, setMedicine] = useState<Medicine | null>(null);
  const [regions, setRegions] = useState<Region[]>([]);
  const [regionId, setRegionId] = useState("");
  const [position, setPosition] = useState<{ latitude: number; longitude: number } | null>(null);
  const [busy, setBusy] = useState(false);
  const [locating, setLocating] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  useEffect(() => { apiGet<Region[]>("/patient/regions").then(setRegions).catch(() => setRegions([])); }, []);
  function locate() {
    if (!navigator.geolocation) { setError("La géolocalisation n’est pas disponible dans ce navigateur."); return; }
    setLocating(true); setError("");
    navigator.geolocation.getCurrentPosition((value) => {
      setPosition({ latitude: value.coords.latitude, longitude: value.coords.longitude });
      setRegionId(""); setLocating(false);
    }, () => { setError("Position non autorisée ou indisponible. Choisissez une région pour continuer."); setLocating(false); }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 60000 });
  }
  async function search(event: React.FormEvent) {
    event.preventDefault();
    if (!medicine || (!position && !regionId)) { setError("Choisissez un médicament et une position ou une région."); return; }
    setBusy(true); setError(""); setResult(null);
    try {
      setResult(await apiRequest<Result>("/patient/pharmacies/search", "POST", {
        medication_ids: [medicine.uuid], ...(position ?? { region_id: regionId }), radius_km: 25, optimize: false,
      }));
    } catch (cause) { setError(cause instanceof Error ? cause.message : "La recherche a échoué."); }
    finally { setBusy(false); }
  }
  const matches = result?.results.flatMap((pharmacy) => pharmacy.medications.some((item) => item.status === "available" || item.status === "low_stock") ? [pharmacy] : []) ?? [];
  const other = result?.results.filter((pharmacy) => !matches.includes(pharmacy)) ?? [];
  return <section className="page-stack">
    <header className="page-heading"><div><p className="eyebrow">DISPONIBILITÉ LOCALE</p><h1>Trouver une pharmacie</h1><p>Recherchez un médicament par position ou par région.</p></div></header>
    <div className="dashboard-note"><MapPin size={20}/><div><strong>Résultats de démonstration</strong><p>Les pharmacies et les stocks affichés peuvent être fictifs. Vérifiez la disponibilité par téléphone avant de vous déplacer. Ne modifiez pas votre traitement sur la base de ces informations.</p></div></div>
    <form className="panel space-y-5 p-5" onSubmit={search}>
      <MedicineAutocomplete label="Médicament recherché" selected={medicine} onSelect={setMedicine}/>
      <div className="flex flex-wrap items-center gap-3">
        <button type="button" className="button" onClick={locate} disabled={locating}><Navigation size={16}/>{locating ? "Localisation…" : "Utiliser ma position GPS"}</button>
        {position && <span className="text-sm text-emerald-800" role="status">Position reçue · rayon de 25 km</span>}
        <span className="text-sm text-slate-500">ou</span>
        <label className="text-sm">Région <select className="auth-input ml-2 px-3" value={regionId} onChange={(event) => { setRegionId(event.target.value); setPosition(null); }}><option value="">Choisir une région</option>{regions.map((region) => <option key={region.id} value={region.id}>{region.name}</option>)}</select></label>
      </div>
      <button type="submit" className="button" disabled={busy || !medicine}><Search size={16}/>{busy ? "Recherche…" : "Rechercher"}</button>
      {error && <p role="alert" className="auth-error">{error}</p>}
    </form>
    {result && <section className="panel space-y-4 p-5"><div><h2 className="text-lg font-semibold">Stock récent déclaré</h2><p className="text-sm text-slate-600">Les rapports de plus de {result.stock_freshness_hours} h sont classés anciens.</p></div>
      {matches.length ? matches.map((pharmacy) => <PharmacyCard key={pharmacy.id} pharmacy={pharmacy}/>) : <p>Aucun stock récent disponible ou faible dans ce rayon.</p>}
      {!!other.length && <details><summary className="cursor-pointer font-medium">Autres informations de stock ({other.length})</summary><div className="mt-3 space-y-3">{other.map((pharmacy) => <PharmacyCard key={pharmacy.id} pharmacy={pharmacy}/>)}</div></details>}
    </section>}
  </section>;
}

function PharmacyCard({ pharmacy }: { pharmacy: Pharmacy }) {
  const item = pharmacy.medications[0];
  return <article className="rounded-xl border border-slate-200 p-4"><div className="flex flex-wrap items-start justify-between gap-3"><div><h3 className="font-semibold">{pharmacy.name}</h3><p className="text-sm text-slate-600">{pharmacy.address}{pharmacy.city ? ` · ${pharmacy.city}` : ""}</p></div>{pharmacy.distance_km !== null && <span className="text-sm">{pharmacy.distance_km.toFixed(1)} km</span>}</div>
    {item && <p className="mt-2 text-sm">{item.status === "available" || item.status === "low_stock" ? "✓ " : "• "}{labels[item.status]}{item.updated_at ? ` · ${new Date(item.updated_at).toLocaleString("fr-FR")}` : ""}</p>}
    {pharmacy.directions_url && <a className="mt-3 inline-flex items-center gap-2 text-sm text-emerald-800 underline" href={pharmacy.directions_url} target="_blank" rel="noreferrer"><MapPin size={15}/>Itinéraire (OpenStreetMap)</a>}
  </article>;
}
