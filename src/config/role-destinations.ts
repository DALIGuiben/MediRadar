import type { UserRole } from "@/types/auth";

export const roleDestinations: Record<UserRole, `/${UserRole}`> = {
  admin: "/admin",
  medecin: "/medecin",
  pharmacie: "/pharmacie",
  patient: "/patient",
};
