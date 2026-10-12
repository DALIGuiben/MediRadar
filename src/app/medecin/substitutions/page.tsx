import { PageHeading, SafetyNotice } from "@/components/medecin/ui";
import { SubstitutionAssistant } from "@/components/medecin/SubstitutionAssistant";
import { patientService } from "@/services/doctor/patient.service";
import { substitutionService } from "@/services/doctor/substitution.service";
export default async function SubstitutionsPage({
  searchParams,
}: {
  searchParams: Promise<{ medicine?: string; patient?: string }>;
}) {
  const [medicines, patients, params] = await Promise.all([
    substitutionService.getMedicines(),
    patientService.getPatients(),
    searchParams,
  ]);
  return (
    <div className="page-stack">
      <PageHeading
        eyebrow="CONTINUITÉ THÉRAPEUTIQUE"
        title="Assistant de substitution"
        description="Explorez des options à évaluer, en tenant compte des informations du patient."
      />
      <SafetyNotice />
      <SubstitutionAssistant
        key={`${params.medicine ?? ""}-${params.patient ?? ""}`}
        medicines={medicines}
        patients={patients}
        initialMedicine={params.medicine}
        initialPatient={params.patient}
      />
    </div>
  );
}
