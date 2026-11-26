import { withDoctorData } from "@/components/medecin/withDoctorData";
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
import { medicineService } from "@/services/doctor/medicine.service";
import { PageHeading, RiskBadge, RiskScore } from "@/components/medecin/ui";
import { RiskChart } from "@/components/medecin/RiskChart";
import { formatDate } from "@/components/medecin/format";
import { AlertLifecycle } from "@/components/medecin/AlertLifecycle";
async function AlertDetail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const alert = await alertService.getAlertById(id);
  if (!alert) notFound();
  const [medicine, patients] = await Promise.all([
    medicineService.getMedicineById(alert.medicineId),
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
        description={`Signal calculé le ${formatDate(alert.detectedAt)} · ${alert.policyVersion ?? "indice non confirmé"}`}
      >
        <Link
          className="button"
          href={`/medecin/substitutions?medicine=${alert.medicineId}`}
        >
          Rechercher une alternative <ArrowRight size={17} />
        </Link>
      </PageHeading>
      <AlertLifecycle code={alert.id} status={alert.status}/>
      <p className="muted small">Dernière mise à jour : {formatDate(alert.updatedAt)} · Dosage : {medicine?.dosage} · Forme : {medicine?.form}</p>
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
            label: "Pharmacies avec stock faible ou nul",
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
          <span className="muted small">
            {alert.signals.length} signaux complémentaires
          </span>
        </div>
        <div className="signal-grid">
          {alert.signals.map((signal, index) => {
            const Icon = [ClipboardList, Store, Radio][index] ?? Radio;
            return (
              <article className="panel" key={signal.title}>
                <Icon size={23} />
                <h3>{signal.title}</h3>
                <p>{signal.description}</p>
              </article>
            );
          })}
        </div>
        {alert.llmExplanation?.doctor ? <p className="panel">{alert.llmExplanation.doctor}</p> : null}
        {alert.explanation.map((line, index) => <p className="muted" key={`${index}-${line}`}>{line}</p>)}
        {alert.evidence ? <div className="signal-grid">
          <article className="panel"><h3>Stock déclarant (données récentes)</h3><p>{alert.evidence.stock.reports} pharmacies déclarantes, {alert.evidence.stock.low_stock} en stock faible ou nul et {alert.evidence.stock.out_of_stock} sans stock.</p><p className="muted small">{alert.evidence.stock.stale_reports} déclarations anciennes exclues · {alert.evidence.stock.stock_updates_in_window} mises à jour récentes</p></article>
          <article className="panel"><h3>Communauté</h3><p>{alert.evidence.community.independent_reports} auteurs distincts signalent un besoin; {alert.evidence.community.availability_reports} signalent une disponibilité.</p><p className="muted small">Confirmations de besoin: {alert.evidence.community.need_confirmations} · confirmations de disponibilité: {alert.evidence.community.availability_confirmations} · contradictions: {alert.evidence.community.contrary_confirmations}</p></article>
          <article className="panel"><h3>Prescriptions enregistrées</h3><p>{alert.evidence.demand.current} sur les {alert.evidence.prescription_window_days} derniers jours, contre {alert.evidence.demand.previous} sur la période précédente.</p><p className="muted small">Une prescription ne confirme ni délivrance ni stock.</p></article>
        </div> : null}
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

export default withDoctorData(AlertDetail);
