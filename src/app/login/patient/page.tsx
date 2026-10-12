import type { Metadata } from "next";
import { RoleLoginPage } from "@/components/auth/RoleLoginPage";

export const metadata: Metadata = { title: "Espace Patient" };

export default function PatientLoginPage() {
  return <RoleLoginPage role="patient" />;
}
