import { withDoctorData } from "@/components/medecin/withDoctorData";
import { AlertTable } from "@/components/medecin/AlertTable";
import { PageHeading, levelLabels } from "@/components/medecin/ui";
import { alertService } from "@/services/doctor/alert.service";
async function AlertsPage({
  searchParams,
}: {
  searchParams: Promise<{ level?: string }>;
}) {
  const [alerts, params] = await Promise.all([
    alertService.getAlerts(),
    searchParams,
  ]);
  const level =
    params.level && Object.hasOwn(levelLabels, params.level)
      ? params.level
      : "";
  return (
    <div className="page-stack">
      <PageHeading
        eyebrow="VEILLE RÉGIONALE"
        title="Alertes de pénurie"
        description="Surveillez les médicaments présentant un risque de rupture dans votre région."
      />
      <AlertTable key={level} alerts={alerts} initialLevel={level} />
    </div>
  );
}

export default withDoctorData(AlertsPage);
