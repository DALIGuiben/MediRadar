export type AlertLevel = "low" | "moderate" | "high" | "critical";
export interface Medicine {
  id: string;
  name: string;
  activeIngredient: string;
  dosage: string;
  form: string;
  therapeuticClass: string;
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
  prescriptionIncrease: number;
  history: RiskPoint[];
}
export interface Treatment {
  medicineId: string;
  name: string;
}
export interface Patient {
  id: string;
  firstName: string;
  lastName: string;
  age: number;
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
}
