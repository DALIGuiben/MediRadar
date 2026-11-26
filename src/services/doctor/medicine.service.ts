import { apiGet } from "@/services/server-api";
import type { Medicine } from "@/types/doctor";
export const medicineService = {
  getMedicines: (params: { q?: string; code?: string; offset?: number; limit?: number } = {}) => {
    const query = new URLSearchParams();
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined) query.set(key, String(value));
    }
    return apiGet<Medicine[]>(`/doctor/medicines?${query.toString()}`);
  },
  async getMedicineById(id: string) {
    return (await this.getMedicines({ code: id, limit: 1 }))[0];
  },
};
