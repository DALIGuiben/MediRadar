"use client";
import { useEffect, useState } from "react";
import { apiRequest } from "@/services/api";
import { roleDestinations } from "@/config/role-destinations";
import type { LoginResponse } from "@/types/auth";

let refreshing: Promise<LoginResponse> | null = null;
export default function RefreshSession() {
  const [error, setError] = useState(false);
  useEffect(() => {
    refreshing ??= apiRequest<LoginResponse>("/auth/refresh", "POST").finally(() => { refreshing = null; });
    refreshing.then(data => { window.location.replace(roleDestinations[data.user.role]); }).catch(() => setError(true));
  }, []);
  return <main className="mx-auto max-w-xl p-8"><h1 className="text-2xl font-bold">Votre session</h1>{error ? <><p className="my-4">Votre session a expiré. Reconnectez-vous pour continuer.</p><a href="/login" className="text-blue-700 underline">Se connecter</a></> : <p role="status" className="my-4">Renouvellement de votre session…</p>}</main>;
}
