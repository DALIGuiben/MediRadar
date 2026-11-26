"use client";

import Link from "next/link";
import { useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowRight, Bell, Check, Clock3, MapPin, MessageSquareText, Pill,
  Radar, ShieldCheck, TriangleAlert, UserRound,
} from "lucide-react";
import { apiGet } from "@/services/api";
import { communityService } from "@/services/community.service";
import type { CommunityPost } from "@/types/community";
import type { Medicine } from "@/types/doctor";
import type { PatientDashboard } from "@/types/platform";
import { formatDate } from "@/components/medecin/format";
import { MedicineAutocomplete } from "@/components/medication/MedicineAutocomplete";

const kindLabels: Record<string, string> = {
  not_found: "Introuvable", available: "Disponible", low_stock: "Stock limité", other: "Information",
};
interface MedicineAvailability { region: string; reportingPharmacies: number; available: number; lowStock: number; outOfStock: number; updatedAt: string | null }

export function PatientHome({ data }: { data: PatientDashboard }) {
  const [posts, setPosts] = useState<CommunityPost[] | null>(null);
  const [postsError, setPostsError] = useState(false);
  const [selectedMedicine, setSelectedMedicine] = useState<Medicine | null>(null);
  const [availability, setAvailability] = useState<MedicineAvailability[] | null>(null);
  const [availabilityLoading, setAvailabilityLoading] = useState(false);
  const [availabilityError, setAvailabilityError] = useState(false);
  const availabilityRequest = useRef(0);

  useEffect(() => {
    let active = true;
    communityService.getPosts().then((items) => { if (active) setPosts(items.slice(0, 3)); })
      .catch(() => { if (active) setPostsError(true); });
    return () => { active = false; };
  }, []);

  const treatmentIds = useMemo(() => new Set(data.treatments.map((medicine) => medicine.uuid)), [data.treatments]);
  async function selectMedicine(medicine: Medicine | null) {
    const requestId = ++availabilityRequest.current;
    setSelectedMedicine(medicine); setAvailability(null); setAvailabilityError(false);
    if (!medicine) { setAvailabilityLoading(false); return; }
    setAvailabilityLoading(true);
    try {
      const results = await apiGet<MedicineAvailability[]>(`/medicines/${medicine.uuid}/availability`);
      if (availabilityRequest.current === requestId) setAvailability(results);
    } catch {
      if (availabilityRequest.current === requestId) setAvailabilityError(true);
    } finally {
      if (availabilityRequest.current === requestId) setAvailabilityLoading(false);
    }
  }

  const isNew = data.treatments.length === 0;
  return (
    <div className="page-stack patient-home">
      <section className="patient-welcome">
        <div className="patient-welcome-copy">
          <span className="patient-eyebrow"><ShieldCheck size={15} /> VOTRE ESPACE SANTÉ</span>
          <h1>{isNew ? `Bienvenue sur MediRadar, ${data.firstName} !` : `Bonjour ${data.firstName} ${data.lastName}`}</h1>
          <p>{isNew
            ? "Votre espace personnel pour suivre la disponibilité de vos médicaments et rester informé des éventuelles pénuries."
            : "Retrouvez vos traitements, les informations de disponibilité et les nouvelles de votre communauté."}</p>
          <div className="patient-welcome-actions">
            <Link className="patient-primary-action" href={isNew ? "#medicine-catalogue" : "/patient/traitements"}>
              <Pill size={17} /> {isNew ? "Rechercher un médicament" : "Consulter mes traitements"} <ArrowRight size={16} />
            </Link>
            <Link className="patient-secondary-action" href="/communaute">Explorer la communauté</Link>
          </div>
        </div>
        <div className="patient-radar-art" aria-hidden="true">
          <div className="radar-ring radar-ring-outer" /><div className="radar-ring radar-ring-middle" /><div className="radar-ring radar-ring-inner" />
          <span className="radar-sweep" /><span className="radar-center"><Radar size={25} /></span><span className="radar-ping" />
        </div>
      </section>

      {isNew ? <section className="patient-section">
        <div className="patient-section-heading"><div><span className="patient-eyebrow">POUR BIEN COMMENCER</span><h2>Commencez en quelques étapes</h2></div><span className="patient-step-count">3 actions utiles</span></div>
        <div className="patient-onboarding-grid">
          <article className="patient-onboarding-card is-complete"><span className="patient-step-icon"><UserRound size={20} /></span><span className="patient-step-state"><Check size={14} /> Compte créé</span><h3>Votre profil est prêt</h3><p>Vérifiez ou mettez à jour votre nom et prénom.</p><Link href="/patient/profil">Gérer mon profil <ArrowRight size={15} /></Link></article>
          <article className="patient-onboarding-card"><span className="patient-step-icon"><Pill size={20} /></span><span className="patient-step-number">ÉTAPE 2</span><h3>Suivre un traitement</h3><p>Vos traitements sont ajoutés à votre dossier par votre professionnel de santé.</p><Link href="/patient/traitements">Consulter mes traitements <ArrowRight size={15} /></Link></article>
          <article className="patient-onboarding-card"><span className="patient-step-icon"><MessageSquareText size={20} /></span><span className="patient-step-number">À DÉCOUVRIR</span><h3>Rejoindre la communauté</h3><p>Consultez les signalements ou partagez une observation dans votre région.</p><Link href="/communaute">Explorer la communauté <ArrowRight size={15} /></Link></article>
        </div>
      </section> : <section className="patient-section">
        <div className="patient-section-heading"><div><span className="patient-eyebrow">VOTRE SUIVI</span><h2>Mes traitements</h2></div><Link className="patient-inline-link" href="/patient/traitements">Tous mes traitements <ArrowRight size={15} /></Link></div>
        <div className="patient-treatment-grid">{data.treatments.slice(0, 3).map((medicine) => {
          const alert = data.alerts.find((item) => item.medicineId === medicine.id);
          return <article className="patient-treatment-card" key={medicine.uuid}><span className="patient-treatment-icon"><Pill size={19} /></span><div className="patient-treatment-main"><h3>{medicine.name}</h3><p>{medicine.activeIngredient} · {medicine.dosage} · {medicine.form}</p>{alert ? <span className="patient-alert-label"><TriangleAlert size={14} /> Information de disponibilité à consulter</span> : <span className="patient-quiet-label"><Check size={14} /> Aucune alerte pertinente à afficher actuellement</span>}</div></article>;
        })}</div>
        <p className="patient-medical-note">Ne modifiez jamais un traitement sans en parler à un professionnel de santé.</p>
      </section>}

      <section id="medicine-catalogue" className="patient-section patient-search-section">
        <div className="patient-section-heading"><div><span className="patient-eyebrow">CATALOGUE MEDIRADAR</span><h2>Explorer les médicaments</h2><p>Recherchez un médicament pour consulter les informations disponibles.</p></div></div>
        <MedicineAutocomplete label="Rechercher dans le catalogue" selected={selectedMedicine} onSelect={(medicine) => void selectMedicine(medicine)} />
        {selectedMedicine && <div className="patient-search-results" aria-live="polite"><article><Pill size={17} /><div><strong>{selectedMedicine.name}</strong><span>{[selectedMedicine.activeIngredient, selectedMedicine.dosage, selectedMedicine.form].filter(Boolean).join(" · ")}</span>{treatmentIds.has(selectedMedicine.uuid) && <small>Dans vos traitements</small>}</div><div className="patient-availability-data">{availabilityLoading ? <span>Lecture des données de disponibilité…</span> : availabilityError ? <span role="alert">Impossible de charger les données de disponibilité. Réessayez.</span> : availability?.length ? availability.map((report) => <span key={report.region}><strong>{report.region}</strong> · {report.available} disponible(s), {report.lowStock} stock faible, {report.outOfStock} indisponible(s) ({report.reportingPharmacies} pharmacie(s) ayant renseigné leur stock) · actualisé {report.updatedAt ? formatDate(report.updatedAt) : "date inconnue"}</span>) : <span>Aucune donnée de disponibilité disponible pour ce médicament.</span>}</div></article></div>}
      </section>

      <section className="patient-community-section">
        <div className="patient-community-heading"><div><span className="patient-community-icon"><MessageSquareText size={21} /></span><div><span className="patient-eyebrow">ENSEMBLE, SUR LE TERRAIN</span><h2>La communauté MediRadar</h2><p>Partagez vos expériences et découvrez les signalements de disponibilité.</p></div></div><Link className="patient-community-link" href="/communaute">Voir les signalements <ArrowRight size={16} /></Link></div>
        {postsError ? <div className="patient-community-empty"><MessageSquareText size={21} /><strong>Les signalements ne sont pas disponibles pour le moment.</strong><Link href="/communaute">Ouvrir la communauté <ArrowRight size={15} /></Link></div> : posts === null ? <div className="patient-community-loading" role="status"><span />Chargement des signalements récents…</div> : posts.length ? <div className="patient-report-list">{posts.map((post) => <article className="patient-report" key={post.id}><div className="patient-report-top"><strong>{post.medicine?.name ?? "Observation de la communauté"}</strong><time dateTime={post.createdAt}><Clock3 size={13} /> {formatDate(post.createdAt)}</time></div><div className="patient-report-meta">{post.region && <span><MapPin size={13} /> {post.region}</span>}<span className={`patient-report-tag report-${post.postType}`}>{kindLabels[post.postType]}</span></div><p>{post.text}</p></article>)}</div> : <div className="patient-community-empty"><MessageSquareText size={21} /><strong>Soyez parmi les premiers à contribuer.</strong><p>Partagez une information de disponibilité pour aider d’autres personnes.</p></div>}
        <Link className="patient-community-compose" href="/communaute#community-composer">Publier un signalement <ArrowRight size={16} /></Link>
      </section>

      <div className="patient-bottom-grid">
        <section className="patient-compact-card"><div className="patient-section-heading"><div><span className="patient-eyebrow">À SURVEILLER</span><h2>Alertes pertinentes</h2></div><Link className="patient-inline-link" href="/patient/alertes">Voir tout <ArrowRight size={14} /></Link></div>{data.alerts.length ? <ul className="patient-alert-list">{data.alerts.slice(0, 3).map((alert) => <li key={alert.id}><TriangleAlert size={17} /><div><strong>{alert.medicine}</strong><span>{alert.region} · Mise à jour {formatDate(alert.updatedAt)}</span></div></li>)}</ul> : <p className="patient-compact-empty">{isNew ? "Ajoutez un traitement à votre dossier pour recevoir les alertes qui le concernent." : "Aucune alerte pertinente à afficher actuellement."}</p>}</section>
        <section className="patient-compact-card"><div className="patient-section-heading"><div><span className="patient-eyebrow">VOTRE ACTIVITÉ</span><h2>Notifications récentes</h2></div><Link className="patient-inline-link" href="/patient/notifications">Tout voir <ArrowRight size={14} /></Link></div>{data.notifications.length ? <ul className="patient-alert-list">{data.notifications.slice(0, 3).map((item) => <li key={item.id}><Bell size={17} /><div><strong>{item.title}</strong><span>{item.message}</span></div>{!item.isRead && <i aria-label="Non lue" />}</li>)}</ul> : <p className="patient-compact-empty">Aucune notification pour le moment.</p>}</section>
      </div>
    </div>
  );
}
