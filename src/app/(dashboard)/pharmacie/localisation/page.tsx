"use client";

import { useEffect, useState } from "react";
import { LoaderCircle, MapPin, Navigation } from "lucide-react";
import { apiGet, apiRequest } from "@/services/api";

type Location = { name: string; address: string; city: string | null; region: string | null; latitude: number | null; longitude: number | null; locationVerified: boolean };

export default function Page() {
  const [profile, setProfile] = useState<Location | null>(null);
  const [address, setAddress] = useState("");
  const [latitude, setLatitude] = useState("");
  const [longitude, setLongitude] = useState("");
  const [city, setCity] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => { apiGet<Location>("/pharmacy/profile/location").then((value) => { setProfile(value); setAddress(value.address); setLatitude(value.latitude?.toString() ?? ""); setLongitude(value.longitude?.toString() ?? ""); setCity(value.city ?? ""); }).catch(() => setMessage("Impossible de charger le profil de la pharmacie.")); }, []);
  function gps() {
    if (!navigator.geolocation) { setMessage("La géolocalisation n’est pas disponible dans ce navigateur."); return; }
    setBusy(true); setMessage("");
    navigator.geolocation.getCurrentPosition(({ coords }) => { setLatitude(coords.latitude.toFixed(6)); setLongitude(coords.longitude.toFixed(6)); setBusy(false); }, () => { setMessage("Position indisponible ou permission refusée."); setBusy(false); }, { enableHighAccuracy: true, timeout: 12000 });
  }
  async function save() {
    setBusy(true); setMessage("");
    try {
      const saved = await apiRequest<Location>("/pharmacy/profile/location", "PUT", { address: address.trim(), city: city.trim() || null, latitude: latitude ? Number(latitude) : null, longitude: longitude ? Number(longitude) : null });
      setProfile(saved); setMessage("Adresse et coordonnées enregistrées. Elles seront utilisées après vérification de la localisation.");
    } catch (error) { setMessage(error instanceof Error ? error.message : "Enregistrement impossible."); }
    finally { setBusy(false); }
  }
  return <div className="page-stack prescription-page"><header className="page-heading"><div><span className="eyebrow">PROFIL PHARMACIE</span><h1>Ma localisation</h1><p>{profile?.name}{profile?.region ? ` · ${profile.region}` : ""}</p></div></header><section className="panel prescription-card"><div className="prescription-section-title"><span className="prescription-step"><MapPin size={19} /></span><div><h2>Adresse et coordonnées</h2><p>La position du navigateur doit être relevée sur place. MediRadar ne géocode pas votre adresse.</p></div></div><label className="pharmacy-city">Adresse<input className="auth-input" value={address} onChange={(event) => setAddress(event.target.value)} maxLength={300} required /></label><label className="pharmacy-city">Ville<input className="auth-input" value={city} onChange={(event) => setCity(event.target.value)} maxLength={120} placeholder="Ville de la pharmacie" /></label><button className="button button-secondary" type="button" disabled={busy} onClick={gps}>{busy ? <LoaderCircle size={17} className="spin" /> : <Navigation size={17} />} Utiliser la position de cet appareil</button><div className="pharmacy-coordinates"><label>Latitude<input className="auth-input" inputMode="decimal" value={latitude} onChange={(event) => setLatitude(event.target.value)} placeholder="Ex. 36.80" /></label><label>Longitude<input className="auth-input" inputMode="decimal" value={longitude} onChange={(event) => setLongitude(event.target.value)} placeholder="Ex. 10.18" /></label></div><p className="small muted">Coordonnées {profile?.locationVerified ? "vérifiées" : "en attente de vérification"}. Une pharmacie non vérifiée n’apparaît pas avec une distance calculée.</p><button className="button button-primary" type="button" disabled={busy} onClick={save}>Enregistrer</button>{message && <p className="prescription-location-status" role="status">{message}</p>}</section></div>;
}
