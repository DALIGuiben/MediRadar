import { apiGet, apiFind } from "@/services/server-api";
import type { Patient } from "@/types/doctor";

export const patientService = {
  getPatients: () => apiGet<Patient[]>("/doctor/patients"),
  getPatientById: (id: string) =>
    apiFind<Patient>(`/doctor/patients/${encodeURIComponent(id)}`),
};
