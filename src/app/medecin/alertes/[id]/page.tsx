import Link from "next/link";
import { notFound } from "next/navigation";
import {
  ArrowLeft,
  ArrowRight,
  ClipboardList,
  Radio,
  Store,
} from "lucide-react";
import { alertService } from "@/services/doctor/alert.service";
import { patientService } from "@/services/doctor/patient.service";
import { substitutionService } from "@/services/doctor/substitution.service";
import { PageHeading, RiskBadge, RiskScore } from "@/components/medecin/ui";
import { RiskChart } from "@/components/medecin/RiskChart";
import { formatDate } from "@/components/medecin/format";
export default async function AlertDetail({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const alert = await alertService.getAlertById(id);
  if (!alert) notFound();
  const [medicine, patients] = await Promise.all([
    substitutionService.getMedicineById(alert.medicineId),
    patientService.getPatients(),
  ]);
  const affected = patients.filter((patient) =>
    patient.activeTreatments.some(
      (treatment) => treatment.medicineId === alert.medicineId,
    ),
  );
  return (
    <div className="page-stack">
      <Link className="back-link" href="/medecin/alertes">
        <ArrowLeft size={16} />
        Toutes les alertes
      </Link>
      <PageHeading
        eyebrow="DÉTAIL DE L’ALERTE"
        title={alert.medicine}
        description={`Détectée le ${formatDate(alert.detectedAt)} · Données fictives`}
      >
        <Link
          className="button"
          href={`/medecin/substitutions?medicine=${alert.medicineId}`}
        >
          Rechercher une alternative <ArrowRight size={17} />
        </Link>
      </PageHeading>
      <section className="panel alert-overview">
        <div>
          <p className="muted">Score de risque</p>
          <RiskScore score={alert.riskScore} />
        </div>
        <div>
          <p className="muted">Statut</p>
          <RiskBadge level={alert.level} />
        </div>
        <div>
          <p className="muted">Région</p>
          <strong>{alert.region}</strong>
        </div>
        <div>
          <p className="muted">Principe actif</p>
          <strong>{alert.activeIngredient}</strong>
        </div>
        <div>
          <p className="muted">Classe thérapeutique</p>
          <strong>{medicine?.therapeuticClass}</strong>
        </div>
      </section>
      <div className="stock-grid">
        {[
          {
            value: alert.affectedPharmacies,
            label: "Pharmacies signalant une rupture",
            kind: "critical",
          },
          {
            value: alert.lowStockPharmacies,
            label: "Pharmacies avec stock faible",
            kind: "high",
          },
          {
            value: alert.availablePharmacies,
            label: "Pharmacies avec disponibilité normale",
            kind: "low",
          },
        ].map((item) => (
          <div className={`stock-stat risk-${item.kind}`} key={item.kind}>
            <strong>{item.value}</strong>
            <span>{item.label}</span>
          </div>
        ))}
      </div>
      <section>
        <div className="section-heading">
          <h2>Pourquoi cette alerte ?</h2>
          <span className="muted small">3 signaux complémentaires</span>
        </div>
        <div className="signal-grid">
          <article className="panel">
            <ClipboardList size={23} />
            <h3>Prescriptions</h3>
            <p>
              +{alert.prescriptionIncrease} % de prescriptions cette semaine
            </p>
            <p className="muted small">Tendance agrégée simulée sur 7 jours.</p>
          </article>
          <article className="panel">
            <Store size={23} />
            <h3>Pharmacies</h3>
            <p>{alert.affectedPharmacies} pharmacies signalent une rupture</p>
            <p className="muted small">
              Disponibilité régionale déclarée, fictive.
            </p>
          </article>
          <article className="panel">
            <Radio size={23} />
            <h3>Signaux publics</h3>
            <p>Augmentation des signalements de non-disponibilité</p>
            <p className="muted small">
              Signaux agrégés croisés avec les autres sources.
            </p>
          </article>
        </div>
      </section>
      <RiskChart
        title="Évolution du risque"
        medicine={alert.medicine}
        points={alert.history}
      />
      <section className="panel">
        <div className="section-heading">
          <h2>Patients potentiellement concernés</h2>
          <span className="count-badge">{affected.length}</span>
        </div>
        {affected.length ? (
          <div className="patient-link-list">
            {affected.map((patient) => (
              <Link href={`/medecin/patients/${patient.id}`} key={patient.id}>
                <span>
                  <strong>
                    {patient.firstName} {patient.lastName}
                  </strong>
                  <span className="muted small">
                    {patient.id} · {patient.age} ans
                  </span>
                </span>
                <ArrowRight size={18} />
              </Link>
            ))}
          </div>
        ) : (
          <p className="muted">
            Aucun patient suivi avec ce traitement dans les dossiers fictifs.
          </p>
        )}
      </section>
    </div>
  );
}
