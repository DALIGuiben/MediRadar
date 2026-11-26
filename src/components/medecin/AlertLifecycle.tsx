"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { apiRequest } from "@/services/api";
export function AlertLifecycle({
  code,
  status,
}: {
  code: string;
  status: string;
}) {
  const router = useRouter();
  const [value, setValue] = useState(status);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  return (
    <form
      className="filter-bar"
      onSubmit={async (e) => {
        e.preventDefault();
        setBusy(true);
        setError("");
        try {
          await apiRequest(
            `/doctor/alerts/${encodeURIComponent(code)}/status`,
            "PATCH",
            { status: value },
          );
          router.refresh();
        } catch (err) {
          setError(
            err instanceof Error ? err.message : "Échec de la mise à jour.",
          );
        } finally {
          setBusy(false);
        }
      }}
    >
      <label className="select-field">
        État de l’alerte
        <select value={value} onChange={(e) => setValue(e.target.value)}>
          {status === "candidate" && <option value="candidate">À examiner</option>}
          <option value="active">Active</option>
          <option value="acknowledged">Prise en compte</option>
          <option value="resolved">Résolue</option>
          <option value="dismissed">Écartée</option>
        </select>
      </label>
      <button
        className="button button-secondary"
        disabled={busy || value === status}
      >
        {busy ? "Enregistrement…" : "Enregistrer l’état"}
      </button>
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
