import { PatientDirectory } from "@/components/medecin/PatientDirectory";
import { PageHeading } from "@/components/medecin/ui";
import { patientService } from "@/services/doctor/patient.service";
export default async function PatientsPage() {
  const patients = await patientService.getPatients();
  return (
    <div className="page-stack">
      <PageHeading
        eyebrow="CONTINUITÉ DES SOINS"
        title="Patients"
        description="Retrouvez les informations utiles à la vérification des traitements. Tous les dossiers présentés sont fictifs."
      />
      <PatientDirectory patients={patients} />
    </div>
  );
}
