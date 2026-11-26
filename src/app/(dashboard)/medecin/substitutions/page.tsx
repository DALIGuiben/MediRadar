import { withDoctorData } from "@/components/medecin/withDoctorData";
import { PageHeading, SafetyNotice } from "@/components/medecin/ui";
import { SubstitutionAssistant } from "@/components/medecin/SubstitutionAssistant";
import { patientService } from "@/services/doctor/patient.service";
import { medicineService } from "@/services/doctor/medicine.service";
async function SubstitutionsPage({
  searchParams,
}: {
  searchParams: Promise<{ medicine?: string; patient?: string }>;
}) {
  const [params, patients] = await Promise.all([
    searchParams,
    patientService.getPatients(),
  ]);
  const medicines = params.medicine
    ? await medicineService.getMedicines({ code: params.medicine, limit: 1 })
    : [];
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

export default withDoctorData(SubstitutionsPage);
