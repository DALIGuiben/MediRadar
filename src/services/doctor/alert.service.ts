import { apiGet, apiFind } from "@/services/server-api";
import type { DoctorDashboard, ShortageAlert } from "@/types/doctor";

export const alertService = {
  getAlerts: () => apiGet<ShortageAlert[]>("/doctor/alerts"),
  getAlertById: (id: string) =>
    apiFind<ShortageAlert>(`/doctor/alerts/${encodeURIComponent(id)}`),
  getDashboard: () => apiGet<DoctorDashboard>("/doctor/dashboard"),
};
