"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { authService } from "@/services/auth.service";
export function LogoutButton() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  return (
    <>
      <button
        className="button button-secondary"
        disabled={busy}
        onClick={async () => {
          setBusy(true);
          setError("");
          try {
            await authService.logout();
            router.replace("/login");
            router.refresh();
          } catch {
            setError("Déconnexion impossible. Réessayez.");
            setBusy(false);
          }
        }}
      >
        {busy ? "Déconnexion…" : "Se déconnecter"}
      </button>
      {error && <p role="alert">{error}</p>}
    </>
  );
}
