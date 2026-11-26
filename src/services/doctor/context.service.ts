import { apiGet } from "@/services/server-api";
import type { DoctorContext } from "@/types/doctor";

export const contextService = {
  getContext: () => apiGet<DoctorContext>("/doctor/context"),
};
