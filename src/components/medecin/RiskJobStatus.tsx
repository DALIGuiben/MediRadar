"use client";
import { useEffect, useState } from "react";
import { apiGet } from "@/services/api";
type Status = { running: boolean; last_success_at: string | null; last_error: string | null; pairs?: number; skipped?: string };
export function RiskJobStatus() {
  const [status, setStatus] = useState<Status | null>(null);
  useEffect(() => { let live = true; const load = () => apiGet<Status>("/doctor/risk-jobs/status").then((value) => { if (live) setStatus(value); }).catch(() => undefined); void load(); const timer = window.setInterval(load, 30_000); return () => { live = false; window.clearInterval(timer); }; }, []);
  return <div className="dashboard-context" role="status"><span><span className={`status-dot ${status?.last_error ? "is-warning" : ""}`} />Calcul automatique déterministe : toutes les 5 min</span><span>{!status ? "État du calcul en chargement…" : status.running ? "Recalcul en cours" : status.last_success_at ? `Dernier calcul : ${new Date(status.last_success_at).toLocaleString("fr-FR")}${status.pairs !== undefined ? ` · ${status.pairs} couples médicament/région` : ""}` : "Premier calcul en attente"}{status?.last_error ? ` · erreur ${status.last_error}` : ""}</span></div>;
}
