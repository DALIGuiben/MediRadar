import type { Medicine, AlertLevel } from "./doctor";
export type StockStatus = "available" | "low" | "out_of_stock";
export interface Stock {
  medicine: Medicine;
  quantity: number | null;
  status: StockStatus | null;
  updatedAt: string | null;
}
export interface StockChange {
  id: string;
  medicine: string;
  previousQuantity: number;
  quantity: number;
  status: StockStatus;
  createdAt: string;
}
export interface AvailabilityAlert {
  id: string;
  medicine: string;
  medicineId: string;
  region: string;
  riskScore: number;
  level: AlertLevel;
  updatedAt: string;
  explanation: string;
}
export interface Notification {
  id: string;
  kind: string;
  title: string;
  message: string;
  isRead: boolean;
  createdAt: string;
}
export interface PharmacyDashboard {
  name: string;
  region: string | null;
  inStock: number;
  lowStock: number;
  outOfStock: number;
  activeAlerts: number;
  recentChanges: StockChange[];
}
export interface PatientDashboard {
  firstName: string;
  lastName: string;
  treatments: Medicine[];
  alerts: AvailabilityAlert[];
  notifications: Notification[];
}
export interface Prescription {
  id: string;
  code: string;
  prescribedAt: string;
  status: "active" | "completed" | "cancelled";
  items: { medicine: Medicine; instructions: string }[];
}
