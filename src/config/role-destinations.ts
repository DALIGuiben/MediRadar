import type { UserRole } from "@/types/auth";

export const roleDestinations: Record<UserRole, string> = {
  doctor: "/medecin",
  pharmacy: "/pharmacie",
  patient: "/patient",
};
