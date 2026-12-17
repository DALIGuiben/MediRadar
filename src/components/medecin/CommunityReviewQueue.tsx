"use client";
import { useEffect, useState } from "react";
import { Check, RefreshCw, X } from "lucide-react";
import { apiGet, apiRequest } from "@/services/api";
type Review = { id: string; text: string; region: string | null; created_at: string; model_version: string | null; confidence: number | null; reason: string | null; can_confirm: boolean };
export function CommunityReviewQueue() {
  const [rows, setRows] = useState<Review[]>([]); const [busy, setBusy] = useState(""); const [error, setError] = useState("");
  async function load() { setError(""); try { setRows(await apiGet<Review[]>("/doctor/community/review-queue")); } catch (cause) { setError(cause instanceof Error ? cause.message : "Impossible de charger la file."); } }
  useEffect(() => {
    let active = true;
    apiGet<Review[]>("/doctor/community/review-queue").then((items) => { if (active) setRows(items); })
      .catch((cause: unknown) => { if (active) setError(cause instanceof Error ? cause.message : "Impossible de charger la file."); });
    return () => { active = false; };
  }, []);
  async function decide(id: string, decision: "confirm_need" | "reject") {
    setBusy(id); setError("");
    try { await apiRequest(`/doctor/community/${encodeURIComponent(id)}/review?decision=${decision}`, "POST"); setRows((current) => current.filter((row) => row.id !== id)); }
    catch (cause) { setError(cause instanceof Error ? cause.message : "La décision n’a pas été enregistrée."); }
    finally { setBusy(""); }
  }
  return <div className="page-stack"><header className="page-heading"><div><p className="eyebrow">VALIDATION CLINIQUE</p><h1>Révision des signalements</h1><p>Les résultats incertains restent hors du calcul des pénuries jusqu’à validation d’un médecin de votre région.</p></div><button className="button" onClick={() => void load()}><RefreshCw size={16}/>Actualiser</button></header>
    {error && <p className="auth-error" role="alert">{error}</p>}
    {!rows.length ? <div className="panel p-6">Aucun signalement en attente dans vos régions suivies.</div> : <div className="space-y-4">{rows.map((row) => <article className="panel space-y-3 p-5" key={row.id}><div className="flex flex-wrap justify-between gap-2"><strong>{row.region || "Région à vérifier"}</strong><span className="text-sm text-slate-600">{row.model_version || "Analyse locale"}{row.confidence !== null ? ` · confiance ${(row.confidence * 100).toFixed(0)} %` : ""}</span></div><p>{row.text}</p>{row.reason && <p className="text-sm text-slate-600">Motif de revue : {row.reason}</p>}{!row.can_confirm && <p className="text-sm text-amber-800">Ce signalement ne comporte pas encore de médicament et de région résolus; il ne peut pas alimenter les alertes.</p>}<p className="text-xs text-slate-500">{new Date(row.created_at).toLocaleString("fr-FR")} · Une déclaration ne confirme pas seule une rupture.</p><div className="flex flex-wrap gap-2"><button className="button" disabled={busy === row.id || !row.can_confirm} onClick={() => void decide(row.id, "confirm_need")}><Check size={16}/>Confirmer comme besoin</button><button className="button-secondary" disabled={busy === row.id} onClick={() => void decide(row.id, "reject")}><X size={16}/>Écarter</button></div></article>)}</div>}
  </div>;
}
