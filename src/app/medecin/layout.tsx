import type { Metadata } from "next";
import { DoctorShell } from "@/components/medecin/DoctorShell";
import "./doctor.css";
export const metadata: Metadata = {
  title: "Espace médecin",
  icons: { icon: "/doctor-icon.svg" },
};
export default function DoctorLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <DoctorShell>{children}</DoctorShell>;
}
