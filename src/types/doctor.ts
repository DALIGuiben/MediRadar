export type AlertLevel = "low" | "moderate" | "high" | "critical";
export interface ShortageEvidence {
  stock: { reports: number; stale_reports: number; low_stock: number; out_of_stock: number; available: number; stock_updates_in_window: number; last_reported_at: string | null };
  community: { independent_reports: number; need_confirmations: number; contrary_confirmations: number; availability_reports: number; availability_confirmations: number; last_reported_at: string | null };
  demand: { current: number; previous: number };
  community_window_days: number;
  prescription_window_days: number;
  stock_freshness_days: number;
}
export interface Medicine {
  id: string;
  uuid: string;
  name: string;
  activeIngredient: string;
  dosage: string;
  form: string;
  therapeuticClass: string;
  rxnormRxcui?: string | null;
  rxnormTty?: "SCD" | "SBD" | null;
  rxnormSource?: string | null;
  rxnormRelease?: string | null;
}
export interface RiskPoint {
  date: string;
  score: number;
}
export interface ShortageAlert {
  id: string;
  medicineId: string;
  medicine: string;
  activeIngredient: string;
  region: string;
  riskScore: number;
  level: AlertLevel;
  stockStatus: string;
  affectedPharmacies: number;
  lowStockPharmacies: number;
  availablePharmacies: number;
  detectedAt: string;
  updatedAt: string;
  signals: { title: string; description: string }[];
  status: "candidate" | "active" | "acknowledged" | "resolved" | "dismissed";
  prescriptionIncrease: number;
  history: RiskPoint[];
  evidence?: ShortageEvidence | null;
  explanation: string[];
  llmExplanation?: { doctor: string; pharmacist: string; patient: string } | null;
  llmModel?: string | null;
  policyVersion?: string | null;
}
export interface Treatment {
  medicineId: string;
  name: string;
}
export interface Patient {
  id: string;
  firstName: string;
  lastName: string;
  age: number | null;
  allergies: string[];
  conditions: string[];
  activeTreatments: Treatment[];
  history: { date: string; description: string }[];
}
export interface Activity {
  id: string;
  description: string;
  date: string;
  href: string;
}
export interface SafetyWarning {
  severity: "info" | "warning" | "critical";
  message: string;
}
export interface Alternative {
  id: string;
  name: string;
  activeIngredient: string;
  therapeuticClass: string;
  reason: string;
  availability: string;
  status: string;
  warnings: SafetyWarning[];
  blocked: boolean;
  decisionStatus: "pending" | "accepted" | "rejected";
}

export interface DoctorContext {
  firstName: string;
  lastName: string;
  specialty: string;
  referenceRegion: string;
  regions: string[];
  criticalAlerts: number;
  dataUpdatedAt: string | null;
}

export interface DoctorDashboard {
  doctor: DoctorContext;
  alerts: ShortageAlert[];
  activities: Activity[];
  monitored: number;
  affectedPatients: number;
  proposedAlternatives: number;
}
