"use client";
import { useEffect, useRef, useState } from "react";
import { ArrowLeft, ArrowRight, Check, LoaderCircle } from "lucide-react";
import type { Alternative, Medicine, Patient } from "@/types/doctor";
import { substitutionService } from "@/services/doctor/substitution.service";
import { MedicineSearch } from "./MedicineSearch";
import { PatientSearch } from "./PatientSearch";
import { AlternativeCard } from "./AlternativeCard";
import { Modal } from "./Modal";
import { EmptyState, InlineError, PatientSafetySummary } from "./ui";

const steps = [
  "Médicament indisponible",
  "Sélectionner le patient",
  "Alternatives possibles",
];
export function SubstitutionAssistant({
  medicines,
  patients,
  initialMedicine,
  initialPatient,
}: {
  medicines: Medicine[];
  patients: Patient[];
  initialMedicine?: string;
  initialPatient?: string;
}) {
  const [step, setStep] = useState(0);
  const [availableMedicines, setAvailableMedicines] = useState(medicines);
  const [medicineId, setMedicineId] = useState(
    availableMedicines.some((medicine) => medicine.id === initialMedicine)
      ? initialMedicine!
      : "",
  );
  const [patientId, setPatientId] = useState(
    patients.some((patient) => patient.id === initialPatient)
      ? initialPatient!
      : "",
  );
  const [reviewed, setReviewed] = useState(false);
  const [alternatives, setAlternatives] = useState<Alternative[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");
  const [ignored, setIgnored] = useState<string[]>([]);
  const [pending, setPending] = useState<Alternative | null>(null);
  const [confirmed, setConfirmed] = useState<Alternative | null>(null);
  const title = useRef<HTMLHeadingElement>(null);
  const confirmationStatus = useRef<HTMLDivElement>(null);
  const requestId = useRef(0);
  const medicine = availableMedicines.find((item) => item.id === medicineId);
  const patient = patients.find((item) => item.id === patientId);
  useEffect(() => {
    if (confirmed) confirmationStatus.current?.focus();
  }, [confirmed]);
  useEffect(() => {
    if (step > 0) title.current?.focus();
  }, [step]);
  useEffect(
    () => () => {
      requestId.current += 1;
    },
    [],
  );
  function clearResults() {
    setAlternatives([]);
    setConfirmed(null);
    setIgnored([]);
    setError(false);
  }
  async function searchAlternatives() {
    if (!medicine || !patient || !reviewed) return;
    const currentRequest = ++requestId.current;
    setStep(2);
    setLoading(true);
    clearResults();
    try {
      const results = await substitutionService.getAlternatives(
        medicine.id,
        patient.id,
      );
      if (requestId.current === currentRequest) {
        setAlternatives(results);
        setIgnored(
          results
            .filter((a) => a.decisionStatus === "rejected")
            .map((a) => a.id),
        );
        setConfirmed(
          results.find((a) => a.decisionStatus === "accepted") ?? null,
        );
      }
    } catch {
      if (requestId.current === currentRequest) setError(true);
    } finally {
      if (requestId.current === currentRequest) setLoading(false);
    }
  }
  const visible = alternatives.filter(
    (alternative) => !ignored.includes(alternative.id),
  );
  async function recordDecision(
    alternative: Alternative,
    status: "accepted" | "rejected",
  ) {
    if (!medicine || !patient) return;
    setSaving(true);
    setSaveError("");
    try {
      await substitutionService.decide(
        medicine.id,
        patient.id,
        alternative.id,
        status,
      );
      setAlternatives((items) =>
        items.map((item) =>
          item.id === alternative.id
            ? { ...item, decisionStatus: status }
            : item,
        ),
      );
      if (status === "accepted") {
        setConfirmed(alternative);
        setPending(null);
      } else {
        setIgnored((items) => [...items, alternative.id]);
        if (confirmed?.id === alternative.id) setConfirmed(null);
      }
    } catch (err) {
      setSaveError(
        err instanceof Error
          ? err.message
          : "Impossible d’enregistrer la décision.",
      );
    } finally {
      setSaving(false);
    }
  }
  return (
    <div className="assistant">
      <ol className="stepper" aria-label="Étapes de la substitution">
        {steps.map((label, index) => (
          <li
            key={label}
            className={
              index === step ? "current" : index < step ? "complete" : ""
            }
            aria-current={index === step ? "step" : undefined}
          >
            <span>{index < step ? <Check size={17} /> : index + 1}</span>
            <strong>{label}</strong>
          </li>
        ))}
      </ol>
      <section className="panel assistant-panel">
        <div className="section-heading">
          <h2 ref={title} tabIndex={-1}>
            {steps[step]}
          </h2>
          <span className="muted small">Étape {step + 1} sur 3</span>
        </div>
        {step === 0 && (
          <>
            <p className="muted">
              Choisissez le médicament dont la disponibilité est limitée.
            </p>
            <div className="assistant-columns">
              <MedicineSearch
                medicines={availableMedicines}
                selectedId={medicineId}
                onSelect={(selected) => {
                  setAvailableMedicines((items) => items.some((item) => item.id === selected.id) ? items : [selected, ...items]);
                  setMedicineId(selected.id);
                  setReviewed(false);
                  clearResults();
                }}
              />
              <div className="selection-summary">
                <h3>Médicament sélectionné</h3>
                {medicine ? (
                  <>
                    <strong>{medicine.name}</strong>
                    <dl className="medicine-facts">
                      <div>
                        <dt>Principe actif</dt>
                        <dd>{medicine.activeIngredient}</dd>
                      </div>
                      <div>
                        <dt>Dosage</dt>
                        <dd>{medicine.dosage}</dd>
                      </div>
                      <div>
                        <dt>Forme</dt>
                        <dd>{medicine.form}</dd>
                      </div>
                      <div>
                        <dt>Classe</dt>
                        <dd>{medicine.therapeuticClass}</dd>
                      </div>
                    </dl>
                  </>
                ) : (
                  <p className="muted">
                    Sélectionnez un médicament dans le catalogue.
                  </p>
                )}
                <p className="muted small">
                  Les alternatives disponibles proviennent des données de
                  démonstration enregistrées. Aucune proposition clinique n’est
                  générée.
                </p>
              </div>
            </div>
            <div className="step-actions">
              <button
                className="button"
                disabled={!medicine}
                onClick={() => setStep(1)}
              >
                Continuer <ArrowRight size={17} />
              </button>
            </div>
          </>
        )}
        {step === 1 && (
          <>
            <p className="context-strip">
              Médicament : <strong>{medicine?.name}</strong>
            </p>
            <PatientSearch
              patients={patients}
              selectedId={patientId}
              onSelect={(id) => {
                setPatientId(id);
                setReviewed(false);
                clearResults();
              }}
            />
            {patient && (
              <>
                <PatientSafetySummary patient={patient} />
                <label className="review-checkbox">
                  <input
                    type="checkbox"
                    checked={reviewed}
                    onChange={(event) => setReviewed(event.target.checked)}
                  />
                  J’ai consulté les informations du patient. Une vérification
                  clinique reste nécessaire.
                </label>
              </>
            )}
            <div className="step-actions">
              <button
                className="button button-secondary"
                onClick={() => setStep(0)}
              >
                <ArrowLeft size={16} />
                Retour
              </button>
              <button
                className="button"
                disabled={!patient || !reviewed}
                onClick={searchAlternatives}
              >
                Rechercher les alternatives <ArrowRight size={17} />
              </button>
            </div>
          </>
        )}
        {step === 2 && (
          <>
            <div className="context-strip">
              <span>
                Médicament : <strong>{medicine?.name}</strong>
              </span>
              <span>
                Patient :{" "}
                <strong>
                  {patient?.firstName} {patient?.lastName}
                </strong>
              </span>
            </div>
            {patient && (
              <details className="patient-review" open>
                <summary>Rappel des informations du patient</summary>
                <PatientSafetySummary patient={patient} />
              </details>
            )}
            {loading ? (
              <div className="alternatives-loading" role="status">
                <LoaderCircle className="spin" size={25} />
                <p>Recherche des alternatives de démonstration…</p>
                <div className="skeleton skeleton-stat" />
              </div>
            ) : error ? (
              <InlineError
                message="Impossible de charger les alternatives."
                onRetry={searchAlternatives}
              />
            ) : (
              <>
                {confirmed && (
                  <div
                    className="notice notice-success"
                    role="status"
                    ref={confirmationStatus}
                    tabIndex={-1}
                  >
                    <Check size={22} />
                    <div>
                      <strong>{confirmed.name} : décision enregistrée</strong>
                      <p>
                        Pour {patient?.firstName} {patient?.lastName}. Aucune
                        prescription créée automatiquement. La validation
                        clinique reste de votre responsabilité.
                      </p>
                    </div>
                  </div>
                )}
                {visible.length ? (
                  <div className="alternatives-list">
                    {visible.map((alternative) => (
                      <AlternativeCard
                        key={alternative.id}
                        alternative={alternative}
                        selected={confirmed?.id === alternative.id}
                        busy={saving}
                        onSelect={() => setPending(alternative)}
                        onIgnore={() => recordDecision(alternative, "rejected")}
                      />
                    ))}
                  </div>
                ) : (
                  <EmptyState
                    title={
                      alternatives.length
                        ? "Toutes les alternatives ont été rejetées."
                        : "Aucune alternative trouvée."
                    }
                    description="Aucune proposition clinique n’est générée. Vous pouvez choisir un autre médicament ou patient."
                  />
                )}
                {ignored.length > 0 && (
                  <button
                    className="button button-secondary"
                    onClick={() => setIgnored([])}
                  >
                    Réafficher les alternatives rejetées ({ignored.length})
                  </button>
                )}
              </>
            )}
            <div className="step-actions">
              <button
                className="button button-secondary"
                disabled={loading}
                onClick={() => {
                  setStep(1);
                  clearResults();
                }}
              >
                <ArrowLeft size={16} />
                Modifier le patient
              </button>
              <button
                className="button button-secondary"
                disabled={loading}
                onClick={() => {
                  setStep(0);
                  setReviewed(false);
                  clearResults();
                }}
              >
                Nouvelle recherche
              </button>
            </div>
          </>
        )}
      </section>
      {saveError && !pending && (
        <p role="alert" className="notice notice-critical">
          {saveError}
        </p>
      )}
      {pending && (
        <Modal
          title="Confirmer la sélection ?"
          onClose={() => {
            if (!saving) setPending(null);
          }}
        >
          {saveError && (
            <p role="alert" className="notice notice-critical">
              {saveError}
            </p>
          )}
          <p>
            <strong>{pending.name}</strong> pour {patient?.firstName}{" "}
            {patient?.lastName}.
          </p>
          <p>
            Cette action ne constitue pas une prescription automatique. Vérifiez
            les informations cliniques avant de confirmer.
          </p>
          <div className="notice notice-warning">
            <p>
              Validation médicale requise. Votre décision sera enregistrée dans
              le dossier, sans créer ni modifier une prescription.
            </p>
          </div>
          <div className="button-row">
            <button
              className="button button-secondary"
              disabled={saving}
              onClick={() => setPending(null)}
            >
              Annuler
            </button>
            <button
              className="button"
              disabled={saving}
              onClick={() => recordDecision(pending, "accepted")}
            >
              {saving ? "Enregistrement…" : "Confirmer"}
            </button>
          </div>
        </Modal>
      )}
    </div>
  );
}
