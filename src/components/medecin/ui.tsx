import Link from "next/link";
import { ArrowUpRight, CircleAlert, Search, ShieldCheck } from "lucide-react";
import type { LucideIcon } from "lucide-react";
import type { ReactNode } from "react";
import type { AlertLevel, Patient, ShortageAlert } from "@/types/doctor";
import { formatDate } from "./format";
export const levelLabels: Record<AlertLevel, string> = {
  critical: "Critique",
  high: "Élevé",
  moderate: "Modéré",
  low: "Faible",
};
export function RiskBadge({ level }: { level: AlertLevel }) {
  return (
    <span className={`risk-badge risk-${level}`}>
      <span aria-hidden="true" className="risk-dot" />
      {levelLabels[level]}
    </span>
  );
}
export function RiskScore({ score }: { score: number }) {
  const level =
    score >= 80
      ? "critical"
      : score >= 60
        ? "high"
        : score >= 40
          ? "moderate"
          : "low";
  return (
    <div className={`risk-score risk-${level}`}>
      <span>
        <strong>{score}</strong>
        <span className="muted"> / 100</span>
      </span>
      <div
        role="meter"
        aria-label="Score de risque de pénurie"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={score}
        className="risk-track"
      >
        <div style={{ width: `${score}%` }} />
      </div>
    </div>
  );
}
export function PageHeading({
  eyebrow,
  title,
  description,
  children,
}: {
  eyebrow?: string;
  title: string;
  description?: string;
  children?: ReactNode;
}) {
  return (
    <div className="page-heading">
      <div>
        {eyebrow && <p className="eyebrow">{eyebrow}</p>}
        <h1>{title}</h1>
        {description && <p className="muted">{description}</p>}
      </div>
      {children}
    </div>
  );
}
export function DashboardStatCard({
  title,
  value,
  description,
  icon: Icon,
  alert = false,
}: {
  title: string;
  value: number;
  description: string;
  icon: LucideIcon;
  alert?: boolean;
}) {
  return (
    <article className="stat-card">
      <div className="stat-top">
        <span>{title}</span>
        <Icon size={19} aria-hidden="true" />
      </div>
      <strong className="stat-number">
        {value.toString().padStart(2, "0")}
      </strong>
      <span className={alert ? "stat-critical" : "muted"}>{description}</span>
    </article>
  );
}
export function ShortageAlertCard({ alert }: { alert: ShortageAlert }) {
  return (
    <article className="shortage-card">
      <div className="section-heading">
        <RiskBadge level={alert.level} />
        <span className="muted">{alert.region}</span>
      </div>
      <h3>{alert.medicine}</h3>
      <p className="muted">{alert.activeIngredient}</p>
      <RiskScore score={alert.riskScore} />
      <p className="stock-label">{alert.stockStatus}</p>
      <p className="muted small">
        {alert.affectedPharmacies} pharmacies signalent une rupture
      </p>
      <div className="card-footer">
        <time dateTime={alert.detectedAt}>{formatDate(alert.detectedAt)}</time>
        <Link
          aria-label={`Voir les détails : ${alert.medicine}`}
          href={`/medecin/alertes/${alert.id}`}
        >
          Voir les détails <ArrowUpRight size={15} aria-hidden="true" />
        </Link>
      </div>
    </article>
  );
}
export function EmptyState({
  title,
  description,
  children,
}: {
  title: string;
  description?: string;
  children?: ReactNode;
}) {
  return (
    <div className="empty-state" role="status">
      <Search size={26} aria-hidden="true" />
      <h3>{title}</h3>
      {description && <p className="muted">{description}</p>}
      {children}
    </div>
  );
}
export function InlineError({
  message,
  onRetry,
}: {
  message: string;
  onRetry: () => void;
}) {
  return (
    <div className="notice notice-critical" role="alert">
      <CircleAlert size={20} aria-hidden="true" />
      <div>
        <p>{message}</p>
        <button className="button button-secondary" onClick={onRetry}>
          Réessayer
        </button>
      </div>
    </div>
  );
}
export function SafetyNotice() {
  return (
    <div className="notice notice-info">
      <ShieldCheck size={22} aria-hidden="true" />
      <div>
        <strong>Aide à la décision · Validation médicale requise</strong>
        <p>
          MediRadar fournit une aide à la décision. Toute substitution doit être
          validée par un professionnel de santé.
        </p>
        <p className="small">
          Prototype : données fictives, aucune analyse clinique ni prescription
          automatique.
        </p>
      </div>
    </div>
  );
}
export function PatientSafetySummary({ patient }: { patient: Patient }) {
  return (
    <section className="safety-summary">
      <h3>Informations à vérifier</h3>
      <div className="safety-grid">
        <div>
          <h4>Allergies connues</h4>
          <ul>
            {(patient.allergies.length
              ? patient.allergies
              : ["Aucune allergie renseignée — à vérifier"]
            ).map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
        <div>
          <h4>Traitements actuels</h4>
          <ul>
            {patient.activeTreatments.map((item) => (
              <li key={item.medicineId}>{item.name}</li>
            ))}
          </ul>
        </div>
        <div>
          <h4>Conditions pertinentes</h4>
          <ul>
            {patient.conditions.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
export function PageSkeleton() {
  return (
    <div className="page-stack" role="status" aria-label="Chargement en cours">
      <span className="sr-only">Chargement en cours…</span>
      <div className="skeleton skeleton-heading" />
      <div className="stats-grid">
        {[1, 2, 3, 4].map((id) => (
          <div className="skeleton skeleton-stat" key={id} />
        ))}
      </div>
      <div className="skeleton skeleton-panel" />
    </div>
  );
}
