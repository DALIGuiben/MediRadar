import { apiGet, apiRequest } from "@/services/api";
import type { Alternative } from "@/types/doctor";

export const substitutionService = {
  decide(
    medicineId: string,
    patientId: string,
    suggestionId: string,
    status: "accepted" | "rejected",
  ) {
    return apiRequest("/doctor/substitutions/decisions", "POST", {
      medicine_id: medicineId,
      patient_id: patientId,
      suggestion_id: suggestionId,
      status,
    });
  },
  getAlternatives(medicineId: string, patientId: string) {
    const query = new URLSearchParams({
      medicine_id: medicineId,
      patient_id: patientId,
    });
    return apiGet<Alternative[]>(`/doctor/substitutions?${query}`);
  },
};
