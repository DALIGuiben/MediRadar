import { withDoctorData } from "@/components/medecin/withDoctorData";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { patientService } from "@/services/doctor/patient.service";
import { alertService } from "@/services/doctor/alert.service";
import {
  EmptyState,
  PageHeading,
  ShortageAlertCard,
} from "@/components/medecin/ui";
import { formatDate } from "@/components/medecin/format";
import { apiGet } from "@/services/server-api";
import type { Prescription } from "@/types/platform";
async function PatientDetail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const [patient, alerts] = await Promise.all([
    patientService.getPatientById(id),
    alertService.getAlerts(),
  ]);
  if (!patient) notFound();
  const prescriptions = await apiGet<Prescription[]>(`/doctor/patients/${encodeURIComponent(id)}/prescriptions`);
  const related = alerts.filter((alert) =>
    patient.activeTreatments.some(
      (treatment) => treatment.medicineId === alert.medicineId,
    ),
  );
  return (
    <div className="page-stack">
      <Link className="back-link" href="/medecin/patients">
        <ArrowLeft size={16} />
        Tous les patients
      </Link>
      <PageHeading
        eyebrow="DOSSIER FICTIF · INFORMATIONS ESSENTIELLES"
        title={`${patient.firstName} ${patient.lastName}`}
        description={`${patient.id} · ${patient.age === null ? "Âge non renseigné" : `${patient.age} ans`}`}
      />
      <div className="detail-columns">
        <section className="panel">
          <div className="section-heading">
            <h2>Traitements actuels</h2>
            <span className="count-badge">
              {patient.activeTreatments.length}
            </span>
          </div>
          <ul className="treatment-list">
            {patient.activeTreatments.map((treatment) => (
              <li key={treatment.medicineId}>
                <strong>{treatment.name}</strong>
                <Link
                  className="text-link"
                  href={`/medecin/substitutions?medicine=${treatment.medicineId}&patient=${patient.id}`}
                >
                  Évaluer une alternative <ArrowRight size={15} />
                </Link>
              </li>
            ))}
          </ul>
          <p className="muted small">
            Liste fictive à vérifier avec le patient. Aucune posologie
            recommandée.
          </p>
        </section>
        <section className="panel">
          <h2>Allergies</h2>
          <ul className="allergy-list">
            {(patient.allergies.length
              ? patient.allergies
              : ["Aucune allergie renseignée — à vérifier"]
            ).map((allergy) => (
              <li key={allergy}>{allergy}</li>
            ))}
          </ul>
          <h3>Conditions pertinentes</h3>
          <p className="muted">{patient.conditions.join(" · ")}</p>
        </section>
      </div>
      <section>
        <div className="section-heading">
          <h2>Alertes liées aux traitements</h2>
          <span className="count-badge">{related.length}</span>
        </div>
        {related.length ? (
          <div className="alerts-grid">
            {related.map((alert) => (
              <ShortageAlertCard key={alert.id} alert={alert} />
            ))}
          </div>
        ) : (
          <EmptyState title="Aucune alerte liée aux traitements." />
        )}
      </section>
      <section className="panel">
        <h2>Prescriptions</h2>
        {prescriptions.length ? prescriptions.map(p => <article key={p.id}><h3>{p.code}</h3><p className="muted">{p.prescribedAt} · {p.status === "active" ? "Active" : p.status === "completed" ? "Terminée" : "Annulée"}</p><ul>{p.items.map(item => <li key={item.medicine.id}><strong>{item.medicine.name}</strong><p>{item.instructions}</p></li>)}</ul></article>) : <p className="muted">Aucune prescription renseignée.</p>}
      </section>
      <section className="panel">
        <h2>Historique récent</h2>
        <ol className="activity-list">
          {patient.history.map((event) => (
            <li key={event.date}>
              <span className="activity-dot" aria-hidden="true" />
              <div>
                <p>{event.description}</p>
                <time dateTime={event.date}>{formatDate(event.date)}</time>
              </div>
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}

export default withDoctorData(PatientDetail);
