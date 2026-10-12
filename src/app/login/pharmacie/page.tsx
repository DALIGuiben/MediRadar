import type { Metadata } from "next";
import { RoleLoginPage } from "@/components/auth/RoleLoginPage";

export const metadata: Metadata = { title: "Espace Pharmacie" };

export default function PharmacieLoginPage() {
  return <RoleLoginPage role="pharmacie" />;
}
