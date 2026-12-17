import { withDoctorData } from "@/components/medecin/withDoctorData";
import Link from "next/link";
import {
  ArrowRight,
  CalendarDays,
  MapPin,
  Pill,
  Repeat2,
  TriangleAlert,
  Users,
} from "lucide-react";
import { alertService } from "@/services/doctor/alert.service";
import { ActivityFeed } from "@/components/medecin/ActivityFeed";
import { RiskChart } from "@/components/medecin/RiskChart";
import { formatDate } from "@/components/medecin/format";
import { RiskJobStatus } from "@/components/medecin/RiskJobStatus";
import {
  DashboardStatCard,
  EmptyState,
  PageHeading,
  ShortageAlertCard,
} from "@/components/medecin/ui";

async function DoctorDashboard() {
  const data = await alertService.getDashboard();
  const critical = data.alerts.filter((alert) => alert.level === "critical");
  return (
    <div className="page-stack">
      <PageHeading
        eyebrow="VOTRE VEILLE, EN UN COUP D’ŒIL"
        title={`Bonjour Dr. ${data.doctor.firstName} ${data.doctor.lastName}`}
        description="Voici l’état actuel des médicaments suivis dans votre région."
      >
        <span className="date-label">
          <CalendarDays size={16} />
          {data.doctor.dataUpdatedAt
            ? formatDate(data.doctor.dataUpdatedAt)
            : "Aucune mise à jour"}
        </span>
      </PageHeading>
      <div className="dashboard-context">
        <span>
          <MapPin size={15} />
          {data.doctor.regions.join(", ")}
        </span>
        <span>
          <span className="status-dot" />
          Données de démonstration
        </span>
      </div>
      <RiskJobStatus />
      <div className="stats-grid">
        <DashboardStatCard
          title="Alertes actives"
          value={data.alerts.length}
          description={`${critical.length} critiques à examiner`}
          icon={TriangleAlert}
          alert
        />
        <DashboardStatCard
          title="Médicaments surveillés"
          value={data.monitored}
          description="Dans le catalogue de suivi"
          icon={Pill}
        />
        <DashboardStatCard
          title="Patients concernés"
          value={data.affectedPatients}
          description="Avec un traitement sous surveillance"
          icon={Users}
        />
        <DashboardStatCard
          title="Substitutions proposées"
          value={data.proposedAlternatives}
          description="Options fictives à évaluer"
          icon={Repeat2}
        />
      </div>
      <section>
        <div className="section-heading">
          <div className="inline-heading">
            <h2>Alertes critiques</h2>
            <span className="count-badge">{critical.length}</span>
          </div>
          <Link className="text-link" href="/medecin/alertes">
            Toutes les alertes <ArrowRight size={16} />
          </Link>
        </div>
        <div className="alerts-grid">
          {critical.map((alert) => (
            <ShortageAlertCard key={alert.id} alert={alert} />
          ))}
        </div>
        {!critical.length && (
          <EmptyState title="Aucune alerte critique actuellement." />
        )}
      </section>
      <div className="dashboard-bottom">
        {data.alerts[0] && (
          <RiskChart
            points={data.alerts[0].history}
            medicine={data.alerts[0].medicine}
          />
        )}
        <ActivityFeed activities={data.activities} />
      </div>
      <div className="dashboard-note">
        <Pill size={20} />
        <div>
          <strong>La continuité des soins commence par l’anticipation.</strong>
          <p>
            Consultez les alertes et les dossiers patients avant d’évaluer une
            alternative. Toute substitution nécessite votre validation médicale.
          </p>
        </div>
        <Link className="text-link" href="/medecin/substitutions">
          Ouvrir l’assistant <ArrowRight size={16} />
        </Link>
      </div>
    </div>
  );
}

export default withDoctorData(DoctorDashboard);
