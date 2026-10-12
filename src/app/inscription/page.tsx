import type { Metadata } from "next";
import { RegistrationPage } from "@/components/auth/register/RegistrationPage";

export const metadata: Metadata = {
  title: "Créer un compte",
};

export default function InscriptionPage() {
  return <RegistrationPage />;
}
