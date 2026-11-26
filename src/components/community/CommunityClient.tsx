"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Image from "next/image";
import { ImagePlus, MapPin, MessageSquareText, Send, Users, X } from "lucide-react";
import { ApiError } from "@/services/api-error";
import { communityService } from "@/services/community.service";
import { MedicineAutocomplete } from "@/components/medication/MedicineAutocomplete";
import type { Medicine } from "@/types/doctor";
import type { CommunityPost, CommunityPostType, ConfirmationType } from "@/types/community";

const types: { value: CommunityPostType; label: string }[] = [
  { value: "not_found", label: "Je n'ai pas trouvé un médicament" },
  { value: "available", label: "Médicament disponible" },
  { value: "low_stock", label: "Stock limité" },
  { value: "other", label: "Autre" },
];
const roleLabel: Record<string, string> = { patient: "Patient", doctor: "Médecin", pharmacy: "Pharmacie" };
const aiLabel: Record<string, string> = {
  NEED: "Besoin ou difficulté à trouver mentionné",
  Available: "Disponibilité mentionnée",
  NR: "Aucune information de disponibilité détectée",
};
const timeAgo = (value: string) => {
  const minutes = Math.max(1, Math.floor((Date.now() - new Date(value).getTime()) / 60000));
  if (minutes < 60) return `il y a ${minutes} min`;
  const hours = Math.floor(minutes / 60);
  return hours < 24 ? `il y a ${hours} h` : `il y a ${Math.floor(hours / 24)} j`;
};

export function CommunityClient() {
  const [posts, setPosts] = useState<CommunityPost[]>([]);
  const [loading, setLoading] = useState(true);
  const [hasMore, setHasMore] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState("");
  const [regionFilter, setRegionFilter] = useState("");
  const [medicineFilter, setMedicineFilter] = useState("");
  const [filterMedicine, setFilterMedicine] = useState<Medicine | null>(null);
  const [typeFilter, setTypeFilter] = useState("");
  const [message, setMessage] = useState("");
  const [photo, setPhoto] = useState<File | null>(null);
  const [photoPreview, setPhotoPreview] = useState("");
  const [photoError, setPhotoError] = useState("");
  const [composerOpen, setComposerOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const photoInput = useRef<HTMLInputElement>(null);

  const load = useCallback(async () => {
    try {
      const result = await communityService.getPosts({
        region: regionFilter || undefined,
        medicine_id: medicineFilter || undefined,
        post_type: (typeFilter || undefined) as CommunityPostType | undefined,
      });
      setPosts(result);
      setHasMore(result.length === 20);
      setError("");
    } catch {
      setError("Impossible de charger les publications. Réessayez.");
    } finally {
      setLoading(false);
    }
  }, [regionFilter, medicineFilter, typeFilter]);

  // eslint-disable-next-line react-hooks/set-state-in-effect -- list refresh follows async API results.
  useEffect(() => { void load(); }, [load]);

  async function loadMore() {
    setLoadingMore(true);
    try {
      const result = await communityService.getPosts({
        region: regionFilter || undefined,
        medicine_id: medicineFilter || undefined,
        post_type: (typeFilter || undefined) as CommunityPostType | undefined,
        offset: posts.length,
      });
      setPosts(current => [...current, ...result]);
      setHasMore(result.length === 20);
    } catch {
      setError("Impossible de charger les publications suivantes.");
    } finally {
      setLoadingMore(false);
    }
  }

  function choosePhoto(file?: File) {
    setPhotoError("");
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setPhoto(null); setPhotoPreview(""); setPhotoError("Choisissez une photo JPG, PNG ou WebP.");
      if (photoInput.current) photoInput.current.value = "";
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setPhoto(null); setPhotoPreview(""); setPhotoError("La photo doit faire 5 Mo maximum.");
      if (photoInput.current) photoInput.current.value = "";
      return;
    }
    setPhoto(file);
    const reader = new FileReader();
    reader.onload = () => setPhotoPreview(typeof reader.result === "string" ? reader.result : "");
    reader.readAsDataURL(file);
  }

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    if (!message.trim()) return;
    setSubmitting(true); setError("");
    try {
      await communityService.createPost({ text: message.trim() }, photo ?? undefined);
      setMessage(""); setPhoto(null); setPhotoPreview(""); setComposerOpen(false);
      if (photoInput.current) photoInput.current.value = "";
      await load();
    } catch (cause) {
      setError(cause instanceof ApiError ? cause.message : "La publication n'a pas pu être envoyée. Réessayez.");
    } finally {
      setSubmitting(false);
    }
  }

  async function confirm(post: CommunityPost, kind: ConfirmationType) {
    try { await communityService.addConfirmation(post.id, kind); await load(); }
    catch { setError("Cette confirmation n'a pas pu être enregistrée. Vous l'avez peut-être déjà ajoutée."); }
  }

  return <main className="community-page">
    <header className="community-heading">
      <div className="community-heading-icon"><MessageSquareText /></div>
      <div><p className="community-kicker">OBSERVATIONS DE LA COMMUNAUTÉ</p><h1>Communauté MediRadar</h1><p>Partagez ce que vous observez sur la disponibilité des médicaments.</p></div>
    </header>
    <p className="community-disclaimer">Les publications sont informatives. Elles ne confirment pas à elles seules une pénurie ou une disponibilité.</p>
    <div className="community-layout"><section className="community-main-column">
      <button className="community-compose-card" type="button" onClick={() => { setError(""); setComposerOpen(true); }}>
        <span className="community-avatar">M</span>
        <span className="community-compose-prompt">Partager une observation avec la communauté…</span>
        <span className="community-compose-photo"><ImagePlus size={19}/><span>Photo</span></span>
      </button>

      <div className="community-feed-heading"><div><h2>Publications récentes</h2><p>Les observations de la communauté</p></div><span>{posts.length} publications</span></div>
      <div className="community-panel community-filters">
        <div className="community-filter-medicine"><MedicineAutocomplete label="Filtrer par médicament" placeholder="Tous les médicaments" selected={filterMedicine} onSelect={medicine => { setFilterMedicine(medicine); setMedicineFilter(medicine?.uuid ?? ""); }} /></div>
        <label><MapPin size={16}/><span className="sr-only">Filtrer par région</span><input placeholder="Toutes les régions" value={regionFilter} onChange={event => setRegionFilter(event.target.value)} /></label>
        <label><span className="sr-only">Filtrer par type</span><select value={typeFilter} onChange={event => setTypeFilter(event.target.value)}><option value="">Tous les types</option>{types.map(item => <option key={item.value} value={item.value}>{item.label}</option>)}</select></label>
      </div>
      {error && !composerOpen && <p className="community-error" role="alert">{error}</p>}
      {loading ? <div className="community-panel community-state">Chargement des publications…</div>
        : posts.length === 0 ? <div className="community-panel community-state"><MessageSquareText/><strong>{medicineFilter || regionFilter || typeFilter ? "Aucun résultat pour ces filtres." : "Aucune publication pour le moment."}</strong><span>Vous pouvez partager la première observation.</span></div>
        : <div className="community-feed">{posts.map(post => <article className="community-panel community-post" key={post.id}>
          <div className="community-post-meta"><span className="community-avatar">{post.author.displayName.slice(0, 1)}</span><div className="community-author"><strong>{post.author.displayName}</strong><span>{roleLabel[post.author.role] ?? post.author.role}</span></div><time dateTime={post.createdAt}>{timeAgo(post.createdAt)}</time></div>
          <div className="community-tags">{post.medicine && <span className="community-medicine-tag">{post.medicine.name}</span>}{post.region && <span className="community-region-tag"><MapPin size={13}/>{post.region}</span>}{post.postType !== "other" && <span className="community-type-tag">{types.find(item => item.value === post.postType)?.label}</span>}</div>
          <p className="community-post-text">{post.text}</p>
          {post.hasPhoto && <Image className="community-post-photo" src={`/api/backend/community/posts/${post.id}/photo`} alt="Photo jointe à la publication" width={1200} height={900} unoptimized />}
          {post.analysis && <div className={`community-ai-note community-ai-${post.analysis.status}`}>
            <strong>Interprétation automatique</strong>
            {post.analysis.label ? <span>{aiLabel[post.analysis.label]}{post.analysis.confidence !== null ? ` · confiance ${Math.round(post.analysis.confidence * 100)} %` : ""}</span>
              : <span>{post.analysis.status === "pending" ? "Analyse en attente." : post.analysis.status === "failed" ? "Analyse indisponible pour le moment." : post.analysis.status === "unsupported_language" ? "Langue non prise en charge par cette analyse (anglais uniquement)." : "Langue ou résultat incertain, vérification humaine nécessaire."}</span>}
            {(post.analysis.status === "requires_review" || post.analysis.label) && <small>Cette interprétation n&apos;est pas une confirmation de pénurie.</small>}
          </div>}
          <div className="community-confirmations"><span><Users size={15}/>{post.sameProblemCount} {post.sameProblemCount === 1 ? "personne a rencontré" : "personnes ont rencontré"} le même problème</span><span>{post.foundAvailableCount} {post.foundAvailableCount === 1 ? "personne l'a trouvée" : "personnes l'ont trouvée"} disponible</span></div>
          <div className="community-actions"><button onClick={() => void confirm(post, "same_problem")}>J&apos;ai rencontré le même problème</button><button onClick={() => void confirm(post, "found_available")}>Je l&apos;ai trouvée disponible</button></div>
        </article>)}</div>}
      {!loading && hasMore && <button className="community-load-more" onClick={() => void loadMore()} disabled={loadingMore}>{loadingMore ? "Chargement…" : "Voir plus de publications"}</button>}
    </section>
      <aside className="community-side-note"><div><Users size={19}/><strong>Un signal utile</strong></div><p>Chaque observation aide à mieux comprendre la disponibilité des médicaments sur le terrain.</p><span>Partagez uniquement ce que vous avez constaté. N&apos;ajoutez pas d&apos;informations médicales personnelles.</span></aside>
    </div>

    {composerOpen && <div className="community-modal-backdrop" onMouseDown={event => { if (event.target === event.currentTarget && !submitting) setComposerOpen(false); }}>
      <section className="community-composer-modal" role="dialog" aria-modal="true" aria-labelledby="community-composer-title" onKeyDown={event => { if (event.key === "Escape" && !submitting) setComposerOpen(false); }}>
        <header><h2 id="community-composer-title">Nouvelle publication</h2><button type="button" aria-label="Fermer" disabled={submitting} onClick={() => setComposerOpen(false)}><X size={19}/></button></header>
        <div className="community-composer-author"><span className="community-avatar">M</span><div><strong>Communauté MediRadar</strong><span>Partagez ce que vous avez observé</span></div></div>
        <form className="community-compose-form" onSubmit={submit}>
          <textarea autoFocus required maxLength={5000} rows={6} value={message} onChange={event => setMessage(event.target.value)} placeholder="Qu’avez-vous observé ? Écrivez librement…" />
          <p className="community-compose-hint">L’analyse porte sur le texte : le modèle ne reconnaît pas automatiquement les médicaments et ne lit pas les photos. Si utile, mentionnez le nom dans votre message et vérifiez que la photo ne révèle aucune donnée personnelle.</p>
          {photoPreview && <div className="community-photo-preview"><Image src={photoPreview} alt="Aperçu de la photo" width={1000} height={700} unoptimized/><button type="button" aria-label="Retirer la photo" onClick={() => { setPhoto(null); setPhotoPreview(""); setPhotoError(""); if (photoInput.current) photoInput.current.value = ""; }}><X size={17}/></button></div>}
          <input ref={photoInput} className="community-photo-input" type="file" accept="image/jpeg,image/png,image/webp" onChange={event => choosePhoto(event.target.files?.[0])}/>
          {photoError && <p className="community-error" role="alert">{photoError}</p>}
          {composerOpen && error && <p className="community-error" role="alert">{error}</p>}
          <div className="community-compose-toolbar"><button type="button" className="community-photo-button" onClick={() => photoInput.current?.click()}><ImagePlus size={19}/> Ajouter une photo</button><span>{message.length}/5000</span></div>
          <button className="community-submit" disabled={submitting || !message.trim()}><Send size={16}/>{submitting ? "Publication…" : "Publier"}</button>
        </form>
      </section>
    </div>}
  </main>;
}
