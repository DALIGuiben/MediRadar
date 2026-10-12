import type { Metadata } from "next";
import { RoleLoginPage } from "@/components/auth/RoleLoginPage";

export const metadata: Metadata = { title: "Espace Médecin" };

export default function MedecinLoginPage() {
  return <RoleLoginPage role="medecin" />;
}
