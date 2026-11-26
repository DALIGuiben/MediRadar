import Link from "next/link";
import { Pill, TriangleAlert, Package, Bell } from "lucide-react";
import { apiGet } from "@/services/server-api";
import { withDoctorData } from "@/components/medecin/withDoctorData";
import {
  DashboardStatCard,
  EmptyState,
  PageHeading,
} from "@/components/medecin/ui";
import { formatDate } from "@/components/medecin/format";
import { AvailabilityAlerts } from "./AvailabilityAlerts";
import { Notifications } from "./Notifications";
import { StockTable } from "./StockTable";
import { PatientHome } from "./PatientHome";
import { PatientProfileEditor } from "./PatientProfileEditor";
import type { Medicine } from "@/types/doctor";
import type {
  PharmacyDashboard,
  PatientDashboard,
  Stock,
  StockChange,
  AvailabilityAlert,
  Notification,
} from "@/types/platform";

function Treatments({ medicines }: { medicines: Medicine[] }) {
  return medicines.length ? (
    <div className="alerts-grid">
      {medicines.map((m) => (
        <article className="panel" key={m.id}>
          <Pill size={23} />
          <h2>{m.name}</h2>
          <p>{m.activeIngredient}</p>
          {(m.dosage || m.form) && <p className="muted">{[m.dosage, m.form].filter(Boolean).join(" · ")}</p>}
          <p className="small muted">
            Suivez les indications de votre prescripteur.
          </p>
        </article>
      ))}
    </div>
  ) : (
    <EmptyState
      title="Aucun traitement renseigné."
      description="Votre médecin peut renseigner vos traitements."
    />
  );
}
function History({ changes }: { changes: StockChange[] }) {
  const labels = {
    available: "Disponible",
    low: "Stock faible",
    out_of_stock: "Rupture",
  };
  return changes.length ? (
    <ol className="activity-list">
      {changes.map((c) => (
        <li key={c.id}>
          <span className="activity-dot" />
          <div>
            <strong>{c.medicine}</strong>
            <p>
              {c.previousQuantity} → {c.quantity} unités · {labels[c.status]}
            </p>
            <time dateTime={c.createdAt}>{formatDate(c.createdAt)}</time>
          </div>
        </li>
      ))}
    </ol>
  ) : (
    <EmptyState title="Aucune modification de stock." />
  );
}

async function View({
  role,
  view,
}: {
  role: "pharmacy" | "patient";
  view: string;
}) {
  if (view === "notifications")
    return (
      <div className="page-stack">
        <PageHeading
          title="Notifications"
          description="Vos informations et mises à jour."
        />
        <section className="panel">
          <Notifications
            initial={await apiGet<Notification[]>("/notifications")}
          />
        </section>
      </div>
    );
  if (view === "profile" && role === "patient")
    return (
      <div className="page-stack">
        <PageHeading title="Mon profil" description="Gérez les informations de votre compte MediRadar." />
        <PatientProfileEditor />
      </div>
    );
  if (view === "alerts")
    return (
      <div className="page-stack">
        <PageHeading
          title="Alertes de disponibilité"
          description={
            role === "patient"
              ? "Les alertes liées à vos traitements."
              : "Les alertes enregistrées dans votre région."
          }
        />
        <AvailabilityAlerts
          alerts={await apiGet<AvailabilityAlert[]>(`/${role}/alerts`)}
          patient={role === "patient"}
        />
      </div>
    );
  if (view === "stock")
    return (
      <div className="page-stack">
        <PageHeading
          title="Gestion du stock"
          description="Déclarez les quantités et la disponibilité de vos médicaments."
        />
        <StockTable stocks={await apiGet<Stock[]>("/pharmacy/stock")} />
      </div>
    );
  if (view === "history")
    return (
      <div className="page-stack">
        <PageHeading
          title="Historique du stock"
          description="Les dernières modifications enregistrées par votre pharmacie."
        />
        <section className="panel">
          <History changes={await apiGet<StockChange[]>("/pharmacy/history")} />
        </section>
      </div>
    );
  if (view === "treatments")
    return (
      <div className="page-stack">
        <PageHeading
          title="Mes traitements"
          description="Vos traitements actuels. Ne les modifiez pas sans avis médical."
        />
        <Treatments
          medicines={await apiGet<Medicine[]>("/patient/treatments")}
        />
      </div>
    );
  if (role === "pharmacy") {
    const data = await apiGet<PharmacyDashboard>("/pharmacy/dashboard");
    return (
      <div className="page-stack">
        <PageHeading
          eyebrow="DISPONIBILITÉ DES MÉDICAMENTS"
          title={data.name}
          description={data.region ?? "Région non renseignée"}
        />
        <div className="stats-grid">
          <DashboardStatCard
            title="Médicaments en stock"
            value={data.inStock}
            description="Quantité positive"
            icon={Package}
          />
          <DashboardStatCard
            title="Stock faible"
            value={data.lowStock}
            description="À surveiller"
            icon={Pill}
          />
          <DashboardStatCard
            title="Ruptures"
            value={data.outOfStock}
            description="Quantité nulle"
            icon={TriangleAlert}
            alert
          />
          <DashboardStatCard
            title="Alertes régionales"
            value={data.activeAlerts}
            description="Alertes actives"
            icon={Bell}
          />
        </div>
        <section className="panel">
          <div className="section-heading">
            <h2>Dernières modifications</h2>
            <Link className="text-link" href="/pharmacie/stock">
              Gérer mon stock
            </Link>
          </div>
          <History changes={data.recentChanges} />
        </section>
      </div>
    );
  }
  const data = await apiGet<PatientDashboard>("/patient/dashboard");
  return <PatientHome data={data} />;
}
export const PortalView = withDoctorData(View);
