"use client";

import { useEffect, useRef, useState } from "react";
import { MapPin, TriangleAlert } from "lucide-react";

type Place = { formattedAddress?: string; location?: { lat: () => number; lng: () => number }; addressComponents?: Array<{ longText?: string; types: string[] }>; fetchFields: (options: { fields: string[] }) => Promise<void> };
type Prediction = { toPlace: () => Place };
type Coordinates = { lat: number; lng: number };
type GoogleMapApi = {
  Map: new (element: HTMLElement, options: { center: Coordinates; zoom: number; mapTypeControl: boolean; streetViewControl: boolean }) => { setCenter: (center: Coordinates) => void; setZoom: (zoom: number) => void };
  Marker: new (options: { map: unknown; position: Coordinates; title: string }) => { setPosition: (position: Coordinates) => void };
};

export function PharmacyLocationPicker({ onPick }: { onPick: (place: { address: string; city: string; latitude: number; longitude: number }) => void }) {
  const mount = useRef<HTMLDivElement>(null);
  const mapMount = useRef<HTMLDivElement>(null);
  const mapRef = useRef<InstanceType<GoogleMapApi["Map"]> | null>(null);
  const markerRef = useRef<InstanceType<GoogleMapApi["Marker"]> | null>(null);
  const onPickRef = useRef(onPick);
  const [error, setError] = useState(() => process.env.NEXT_PUBLIC_MAPS_API_KEY ? "" : "La recherche Google Maps n’est pas configurée.");
  const [picked, setPicked] = useState("");
  useEffect(() => { onPickRef.current = onPick; }, [onPick]);
  useEffect(() => {
    let cancelled = false;
    const key = process.env.NEXT_PUBLIC_MAPS_API_KEY;
    if (!key) return;
    const initialize = () => {
      if (cancelled || !mount.current || mount.current.firstChild) return;
      const maps = (window as Window & { google?: { maps?: GoogleMapApi } }).google?.maps;
      if (maps && mapMount.current) {
        mapRef.current = new maps.Map(mapMount.current, { center: { lat: 36.8065, lng: 10.1815 }, zoom: 11, mapTypeControl: false, streetViewControl: false });
      }
      const element = document.createElement("gmp-place-autocomplete") as HTMLElement & { includedRegionCodes?: string[] };
      element.setAttribute("placeholder", "Rechercher l’adresse exacte de la pharmacie");
      element.setAttribute("aria-label", "Rechercher l’adresse exacte de la pharmacie");
      element.includedRegionCodes = ["tn"];
      element.style.width = "100%";
      element.addEventListener("gmp-select", async (event: Event) => {
        try {
          const prediction = (event as Event & { placePrediction?: Prediction }).placePrediction;
          if (!prediction) return;
          const place = prediction.toPlace();
          await place.fetchFields({ fields: ["formattedAddress", "location", "addressComponents"] });
          if (!place.location || !place.formattedAddress) throw new Error("Adresse sans coordonnées précises.");
          const city = place.addressComponents?.find((item) => item.types.includes("locality"))?.longText
            ?? place.addressComponents?.find((item) => item.types.includes("administrative_area_level_1"))?.longText ?? "";
          if (!city) throw new Error("Choisissez une adresse permettant d’identifier la ville.");
          const coordinates = { lat: place.location.lat(), lng: place.location.lng() };
          onPickRef.current({ address: place.formattedAddress, city, latitude: coordinates.lat, longitude: coordinates.lng });
          if (mapRef.current && maps) {
            mapRef.current.setCenter(coordinates);
            mapRef.current.setZoom(17);
            if (markerRef.current) markerRef.current.setPosition(coordinates);
            else markerRef.current = new maps.Marker({ map: mapRef.current, position: coordinates, title: place.formattedAddress });
          }
          setPicked(`${place.formattedAddress} · ${city}`);
          setError("");
        } catch (cause) { setError(cause instanceof Error ? cause.message : "Impossible de lire cette adresse."); }
      });
      mount.current.append(element);
    };
    const existing = document.querySelector<HTMLScriptElement>('script[data-maps-places="true"]');
    if (existing) {
      if (existing.dataset.loaded === "true") initialize();
      else existing.addEventListener("load", initialize, { once: true });
    } else {
      const script = document.createElement("script");
      script.src = `https://maps.googleapis.com/maps/api/js?key=${encodeURIComponent(key)}&v=weekly&libraries=places`;
      script.async = true;
      script.dataset.mapsPlaces = "true";
      script.addEventListener("load", () => { script.dataset.loaded = "true"; initialize(); }, { once: true });
      script.addEventListener("error", () => setError("Google Maps n’a pas pu charger. Vérifiez la clé et les API activées."), { once: true });
      document.head.append(script);
    }
    return () => { cancelled = true; };
  }, []);
  return <div className="space-y-2">
    <label className="auth-label">Position exacte de la pharmacie <span aria-hidden="true">*</span></label>
    <div ref={mount} className="auth-input mt-2 min-h-12 px-3 py-2" />
    <div ref={mapMount} className="mt-3 h-56 w-full overflow-hidden rounded-lg border border-slate-200" aria-label="Carte de la pharmacie" />
    {picked && <p className="text-sm text-emerald-800" role="status"><MapPin size={15} className="mr-1 inline" />{picked}</p>}
    {error && <p className="auth-error" role="alert"><TriangleAlert size={14} className="mr-1 inline" />{error}</p>}
    <p className="text-xs text-slate-600">Sélectionnez une suggestion Google Maps. Les coordonnées seront enregistrées comme déclarées et en attente de vérification.</p>
  </div>;
}
