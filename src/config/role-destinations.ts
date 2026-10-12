import type { UserRole } from "@/types/auth";

export const roleDestinations: Record<UserRole, `/${UserRole}`> = {
  medecin: "/medecin",
  pharmacie: "/pharmacie",
  patient: "/patient",
};
