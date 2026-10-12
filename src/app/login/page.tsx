import type { Metadata } from "next";
import { RoleSelector } from "@/components/auth/RoleSelector";

export const metadata: Metadata = {
  title: "Connexion",
};

export default function LoginPage() {
  return <RoleSelector />;
}
