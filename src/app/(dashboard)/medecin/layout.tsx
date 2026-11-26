import type { Metadata } from "next";
import { DoctorShell } from "@/components/medecin/DoctorShell";
import { contextService } from "@/services/doctor/context.service";
import { DataError } from "@/components/medecin/DataError";
import type { DoctorContext } from "@/types/doctor";
import { requireRole } from "@/services/server-api";
export const metadata: Metadata = {
  title: "Espace médecin",
  icons: { icon: "/doctor-icon.svg" },
};
export default async function DoctorLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  await requireRole("doctor");
  let doctor: DoctorContext;
  try {
    doctor = await contextService.getContext();
  } catch {
    return (
      <DoctorShell>
        <DataError />
      </DoctorShell>
    );
  }
  return <DoctorShell doctor={doctor}>{children}</DoctorShell>;
}
