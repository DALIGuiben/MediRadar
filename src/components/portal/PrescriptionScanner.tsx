"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import Image from "next/image";
import { ApiError, apiGet, apiRequest } from "@/services/api";
import { MedicineAutocomplete } from "@/components/medication/MedicineAutocomplete";
import { FileImage, LoaderCircle, MapPin, Navigation, Plus, ScanLine, Trash2, UploadCloud } from "lucide-react";
import type { Medicine } from "@/types/doctor";

type Candidate = { source_text: string; matches: Medicine[]; requires_confirmation: true };
type OcrResponse = { status: string; pages_processed: number; raw_text: string; medication_candidates: Candidate[]; requires_confirmation: true };
type Region = { id: string; name: string };
type ResultMedicine = { medicine_id: string; medicine_name: string; status: "available" | "low_stock" | "out_of_stock" | "stale" | "unknown"; quantity: number | null; updated_at: string | null; freshness: string };
type PharmacyResult = { id: string; name: string; address: string; city: string | null; region: string | null; latitude: number | null; longitude: number | null; distance_km: number | null; distance_method: string | null; directions_url: string | null; medications: ResultMedicine[] };
type SearchResponse = { results: PharmacyResult[]; optimization: { pharmacy_indexes: number[]; covered_medication_ids: string[]; uncovered_medication_ids: string[]; complete: boolean } | null; stock_freshness_hours: number; distance_method: string };
type ReviewRow = { key: number; source: string; matches: Medicine[]; selected: Medicine | null };

function uploadOcr(file: File, signal: AbortSignal, onProgress: (value: number) => void) {
  const send = () => new Promise<OcrResponse>((resolve, reject) => {
    const request = new XMLHttpRequest();
    const abort = () => request.abort();
    signal.addEventListener("abort", abort, { once: true });
    request.open("POST", "/api/backend/patient/prescriptions/ocr");
    request.withCredentials = true;
    request.responseType = "json";
    request.setRequestHeader("Accept", "application/json");
    request.setRequestHeader("Content-Type", file.type || "application/octet-stream");
    request.upload.onprogress = (event) => { if (event.lengthComputable) onProgress(Math.min(99, Math.round(event.loaded / event.total * 100))); };
    request.upload.onload = () => onProgress(100);
    request.onload = () => {
      signal.removeEventListener("abort", abort);
      if (request.status >= 200 && request.status < 300) resolve(request.response as OcrResponse);
      else reject(new ApiError(request.status, request.response?.detail ?? "La lecture a échoué. Réessayez."));
    };
    request.onerror = () => { signal.removeEventListener("abort", abort); reject(new ApiError(0, "Service indisponible. Réessayez dans quelques instants.")); };
    request.onabort = () => { signal.removeEventListener("abort", abort); reject(new DOMException("Aborted", "AbortError")); };
    request.send(file);
  });
  return send().catch(async (error: unknown) => {
    if (error instanceof ApiError && error.status === 401 && !signal.aborted) {
      const refreshed = await fetch("/api/backend/auth/refresh", { method: "POST", credentials: "same-origin" });
      if (refreshed.ok) return send();
    }
    throw error;
  });
}

const labels: Record<ResultMedicine["status"], string> = { available: "Disponible", low_stock: "Stock faible", out_of_stock: "Rupture déclarée", stale: "Information périmée", unknown: "Stock non renseigné" };
const statusClass: Record<ResultMedicine["status"], string> = { available: "stock-available", low_stock: "stock-low", out_of_stock: "stock-out", stale: "stock-stale", unknown: "stock-unknown" };

export function PrescriptionScanner() {
  const inputRef = useRef<HTMLInputElement>(null);
  const controller = useRef<AbortController | null>(null);
  const previewRef = useRef("");
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState("");
  const [ocr, setOcr] = useState<OcrResponse | null>(null);
  const [rows, setRows] = useState<ReviewRow[]>([]);
  const [busy, setBusy] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);
  const [regions, setRegions] = useState<Region[]>([]);
  const [regionId, setRegionId] = useState("");
  const [position, setPosition] = useState<{ latitude: number; longitude: number } | null>(null);
  const [locating, setLocating] = useState(false);
  const [searching, setSearching] = useState(false);
  const [searchResults, setSearchResults] = useState<SearchResponse | null>(null);

  useEffect(() => {
    apiGet<Region[]>("/patient/regions").then(setRegions).catch(() => setRegions([]));
  }, []);
  useEffect(() => () => { if (previewRef.current) URL.revokeObjectURL(previewRef.current); }, []);

  function acceptFile(next: File | undefined) {
    if (!next) return;
    setError(""); setOcr(null); setRows([]); setSearchResults(null);
    if (!(["image/png", "image/jpeg", "application/pdf"].includes(next.type)) || next.size > 12 * 1024 * 1024) {
      setError("Choisissez un fichier PNG, JPEG ou PDF de 12 Mo maximum."); return;
    }
    if (previewRef.current) URL.revokeObjectURL(previewRef.current);
    previewRef.current = next.type.startsWith("image/") ? URL.createObjectURL(next) : "";
    setPreview(previewRef.current);
    setFile(next);
  }

  async function scan() {
    if (!file) return;
    setBusy(true); setUploadProgress(0); setError(""); setOcr(null); setRows([]);
    const abort = new AbortController(); controller.current = abort;
    try {
      const data = await uploadOcr(file, abort.signal, setUploadProgress);
      setOcr(data);
      setRows(data.medication_candidates.map((candidate, index) => ({ key: Date.now() + index, source: candidate.source_text, matches: candidate.matches, selected: null })));
      if (!data.raw_text.trim()) setError("Aucun texte lisible n’a été détecté. Vous pouvez ajouter les médicaments manuellement.");
    } catch (cause) {
      if (!abort.signal.aborted) setError(cause instanceof Error ? cause.message : "La lecture a échoué. Réessayez.");
    } finally { setBusy(false); setUploadProgress(null); controller.current = null; }
  }

  function useGps() {
    if (!navigator.geolocation) { setError("La géolocalisation n’est pas disponible dans ce navigateur."); return; }
    setLocating(true); setError("");
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => { setPosition({ latitude: coords.latitude, longitude: coords.longitude }); setRegionId(""); setLocating(false); },
      (issue) => { setLocating(false); setError(issue.code === issue.PERMISSION_DENIED ? "Autorisez la position dans votre navigateur, ou choisissez une région." : "Position indisponible. Choisissez une région ou réessayez."); },
      { enableHighAccuracy: false, timeout: 12000, maximumAge: 60000 },
    );
  }

  async function find() {
    const selected = rows.flatMap((row) => row.selected ? [row.selected] : []);
    const unique = [...new Map(selected.map((medicine) => [medicine.uuid, medicine])).values()];
    if (!unique.length) { setError("Sélectionnez au moins un médicament du catalogue avant de rechercher."); return; }
    if (!position && !regionId) { setError("Utilisez votre position ou choisissez une région."); return; }
    setSearching(true); setError("");
    try {
      const result = await apiRequest<SearchResponse>("/patient/pharmacies/search", "POST", {
        medication_ids: unique.map((medicine) => medicine.uuid),
        ...(position ?? { region_id: regionId }), radius_km: 25, optimize: true,
      });
      setSearchResults(result);
    } catch (cause) { setError(cause instanceof Error ? cause.message : "La recherche a échoué."); }
    finally { setSearching(false); }
  }

  const chosenIndexes = useMemo(() => new Set(searchResults?.optimization?.pharmacy_indexes ?? []), [searchResults]);
  return <div className="page-stack prescription-page">
    <header className="page-heading"><div><span className="eyebrow">OUTIL DE RECHERCHE PATIENT</span><h1>Scanner mon ordonnance</h1><p>Numérisez localement, vérifiez chaque médicament, puis consultez les stocks déclarés autour de vous.</p></div></header>
    <div className="prescription-notice"><strong>À savoir</strong><span>Ce scan aide à rechercher des pharmacies. Il ne valide pas une ordonnance. Vérifiez chaque résultat et suivez les conseils de votre professionnel de santé.</span></div>

    <section className="panel prescription-card" aria-labelledby="upload-title">
      <div className="prescription-section-title"><span className="prescription-step">1</span><div><h2 id="upload-title">Ajouter une ordonnance</h2><p>PNG, JPEG ou PDF · 12 Mo maximum · 5 pages PDF maximum</p></div></div>
      <input ref={inputRef} className="sr-only" type="file" accept="image/png,image/jpeg,application/pdf" capture="environment" onChange={(event) => acceptFile(event.target.files?.[0])} />
      <div className={`prescription-drop ${dragging ? "is-dragging" : ""}`} onDragOver={(event) => { event.preventDefault(); setDragging(true); }} onDragLeave={() => setDragging(false)} onDrop={(event) => { event.preventDefault(); setDragging(false); acceptFile(event.dataTransfer.files?.[0]); }}>
        {preview ? <Image className="prescription-preview" src={preview} alt="Aperçu temporaire de l’image sélectionnée" width={58} height={70} unoptimized /> : <span className="prescription-upload-icon"><UploadCloud size={27} /></span>}
        <div><strong>{file ? file.name : "Déposez un fichier ici"}</strong><p>{file ? `${(file.size / 1024 / 1024).toFixed(1)} Mo · aperçu conservé dans cette page` : "ou sélectionnez une photo ou un document PDF"}</p></div>
        <button className="button button-secondary" type="button" onClick={() => inputRef.current?.click()}>{file ? "Changer de fichier" : "Choisir un fichier"}</button>
      </div>
      <div className="prescription-actions">
        <span className="muted small"><FileImage size={15} /> Le fichier et le texte OCR ne sont pas conservés sur le serveur.</span>
        <div>{busy && <button className="button button-secondary" type="button" onClick={() => controller.current?.abort()}>Annuler</button>}{file && <button className="button button-primary" type="button" disabled={busy} onClick={scan}>{busy ? <><LoaderCircle className="spin" size={17} /> {uploadProgress === 100 ? "Reconnaissance locale…" : `Envoi ${uploadProgress ?? 0}%`}</> : <><ScanLine size={17} /> Lire le document</>}</button>}</div>
      </div>
      {busy && <div className="prescription-progress" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={uploadProgress ?? 0}><span style={{ width: `${uploadProgress ?? 0}%` }} /></div>}
    </section>

    {error && <div className="prescription-error" role="alert">{error}</div>}
    {ocr && <section className="panel prescription-card" aria-labelledby="review-title">
      <div className="prescription-section-title"><span className="prescription-step">2</span><div><h2 id="review-title">Vérifiez les médicaments détectés</h2><p>{ocr.pages_processed} page(s) lue(s). Les suggestions ne sont jamais confirmées automatiquement.</p></div></div>
      {rows.map((row) => <article className="prescription-review-row" key={row.key}>
        <div className="prescription-source"><span>Texte lu</span><strong>{row.source}</strong></div>
        {row.matches.length > 0 && <div className="prescription-suggestions"><span>Correspondances possibles dans le catalogue</span><div>{row.matches.map((medicine) => <button type="button" key={medicine.uuid} className={`prescription-match ${row.selected?.uuid === medicine.uuid ? "is-selected" : ""}`} onClick={() => setRows((all) => all.map((item) => item.key === row.key ? { ...item, selected: medicine } : item))}>{medicine.name}<small>{[medicine.dosage, medicine.form].filter(Boolean).join(" · ")}</small></button>)}</div></div>}
        <MedicineAutocomplete label="Médicament confirmé par vous" selected={row.selected} onSelect={(medicine) => setRows((all) => all.map((item) => item.key === row.key ? { ...item, selected: medicine } : item))} />
        <button className="icon-button prescription-remove" type="button" aria-label="Retirer cette ligne" onClick={() => setRows((all) => all.filter((item) => item.key !== row.key))}><Trash2 size={17} /></button>
      </article>)}
      <button className="button button-secondary" type="button" onClick={() => setRows((all) => [...all, { key: Date.now(), source: "Ajout manuel", matches: [], selected: null }])}><Plus size={17} /> Ajouter un médicament</button>
      {ocr.raw_text && <details className="prescription-raw"><summary>Afficher tout le texte reconnu</summary><pre>{ocr.raw_text}</pre></details>}
    </section>}

    <section className="panel prescription-card" aria-labelledby="location-title">
      <div className="prescription-section-title"><span className="prescription-step">3</span><div><h2 id="location-title">Où chercher ?</h2><p>Votre position n’est demandée qu’après votre clic et n’est pas enregistrée.</p></div></div>
      <div className="prescription-location-actions"><button className="button button-secondary" type="button" disabled={locating} onClick={useGps}>{locating ? <LoaderCircle size={17} className="spin" /> : <Navigation size={17} />}{position ? "Actualiser ma position" : "Utiliser ma position"}</button><span className="muted">ou</span><label className="prescription-region"><MapPin size={17} /><span className="sr-only">Choisir une région</span><select value={regionId} onChange={(event) => { setRegionId(event.target.value); setPosition(null); }}><option value="">Choisir une région</option>{regions.map((region) => <option key={region.id} value={region.id}>{region.name}</option>)}</select></label>{position && <span className="prescription-location-status">Position prête pour cette recherche</span>}</div>
      <div className="prescription-actions"><span className="muted small">Avec une région seule, les pharmacies ne sont pas classées par distance.</span><button className="button button-primary" type="button" disabled={searching} onClick={find}>{searching ? <><LoaderCircle size={17} className="spin" /> Recherche…</> : "Confirmer et rechercher"}</button></div>
    </section>

    {searchResults && <section className="prescription-results" aria-live="polite">
      <div className="prescription-results-heading"><div><span className="eyebrow">STOCKS DÉCLARÉS PAR LES PHARMACIES</span><h2>Résultats de recherche</h2></div><span>{searchResults.results.length} pharmacie(s)</span></div>
      {searchResults.optimization && <div className="prescription-optimization"><strong>{searchResults.optimization.complete ? "Parcours couvrant tous les médicaments" : "Meilleure couverture trouvée"}</strong><span>{searchResults.optimization.pharmacy_indexes.length} pharmacie(s) · {searchResults.optimization.covered_medication_ids.length}/{searchResults.optimization.covered_medication_ids.length + searchResults.optimization.uncovered_medication_ids.length} médicament(s) couverts</span>{searchResults.optimization.uncovered_medication_ids.length > 0 && <small>Certains médicaments ne sont pas déclarés disponibles dans les pharmacies trouvées.</small>}</div>}
      {!searchResults.results.length ? <div className="panel prescription-empty">Aucune pharmacie avec données correspondantes dans la zone demandée.</div> : <div className="prescription-pharmacy-grid">{searchResults.results.map((pharmacy, index) => <article className={`panel prescription-pharmacy ${chosenIndexes.has(index) ? "is-recommended" : ""}`} key={pharmacy.id}>
        <div className="prescription-pharmacy-heading"><div><h3>{pharmacy.name}</h3><p>{pharmacy.address}{pharmacy.city ? ` · ${pharmacy.city}` : ""}{pharmacy.region ? ` · ${pharmacy.region}` : ""}</p></div>{pharmacy.distance_km !== null ? <span className="prescription-distance">{pharmacy.distance_km} km<span>à vol d’oiseau</span></span> : <span className="prescription-distance muted">Distance inconnue</span>}</div>
        <ul className="prescription-stock-list">{pharmacy.medications.map((med) => <li key={med.medicine_id}><span>{med.medicine_name}</span><span className={`prescription-stock ${statusClass[med.status]}`}>{labels[med.status]}</span><small>{med.updated_at ? `Mis à jour ${new Date(med.updated_at).toLocaleString("fr-TN")}` : "Aucune déclaration de stock"}</small></li>)}</ul>
        <p className="small muted">Stock déclaré · informations susceptibles d’évoluer. Appelez la pharmacie avant de vous déplacer.</p>
        {pharmacy.directions_url && <a className="button button-secondary" href={pharmacy.directions_url} target="_blank" rel="noreferrer">Ouvrir l’itinéraire OpenStreetMap</a>}
      </article>)}</div>}
      <p className="small muted">Distance en ligne droite (formule de Haversine), pas une estimation du trajet. Stocks périmés après {searchResults.stock_freshness_hours} h.</p>
    </section>}
  </div>;
}
