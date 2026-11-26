"use client";

import { useCallback, useEffect, useState } from "react";
import { Check, Save, UserRound } from "lucide-react";
import { apiGet, apiRequest } from "@/services/api";

interface PatientProfile { firstName: string; lastName: string; email: string }

export function PatientProfileEditor() {
  const [profile, setProfile] = useState<PatientProfile | null>(null);
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);

  const load = useCallback(async () => {
    setLoading(true); setError("");
    try {
      const result = await apiGet<PatientProfile>("/patient/profile");
      setProfile(result); setFirstName(result.firstName); setLastName(result.lastName);
    } catch { setError("Impossible de charger votre profil. Vérifiez votre connexion et réessayez."); }
    finally { setLoading(false); }
  }, []);
  // eslint-disable-next-line react-hooks/set-state-in-effect -- profile loading is an asynchronous request with a retry action.
  useEffect(() => { void load(); }, [load]);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setSaving(true); setError(""); setSaved(false);
    try {
      const result = await apiRequest<PatientProfile>("/patient/profile", "PATCH", {
        first_name: firstName.trim(), last_name: lastName.trim(),
      });
      setProfile(result); setFirstName(result.firstName); setLastName(result.lastName); setSaved(true);
    } catch { setError("Votre profil n’a pas pu être enregistré. Réessayez."); }
    finally { setSaving(false); }
  }

  return <div className="patient-profile-card">
    <div className="patient-profile-intro"><span className="patient-step-icon"><UserRound size={21} /></span><div><h2>Informations du compte</h2><p>Seules les informations utiles à votre compte sont demandées.</p></div></div>
    {loading ? <div className="patient-profile-loading" role="status">Chargement de votre profil…</div> : profile && <form className="patient-profile-form" onSubmit={submit}>
      <label>Prénom<input required maxLength={100} autoComplete="given-name" value={firstName} onChange={(event) => setFirstName(event.target.value)} /></label>
      <label>Nom<input required maxLength={100} autoComplete="family-name" value={lastName} onChange={(event) => setLastName(event.target.value)} /></label>
      <label>Adresse e-mail<input type="email" value={profile.email} readOnly aria-describedby="patient-email-note" /></label>
      <p id="patient-email-note" className="patient-profile-note">L’adresse e-mail de connexion ne peut pas être modifiée ici.</p>
      {error && <p className="patient-inline-error" role="alert">{error}</p>}
      {saved && <p className="patient-profile-success" role="status"><Check size={16} /> Profil enregistré.</p>}
      <button className="patient-profile-save" type="submit" disabled={saving || !firstName.trim() || !lastName.trim()}><Save size={16} />{saving ? "Enregistrement…" : "Enregistrer les changements"}</button>
    </form>}
    {!loading && !profile && <div className="patient-profile-error" role="alert"><p>{error}</p><button className="patient-profile-save" onClick={() => void load()}>Réessayer</button></div>}
  </div>;
}
