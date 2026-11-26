"use client";
import { useEffect, useState } from "react";
import type { Notification } from "@/types/platform";
import { apiGet, apiRequest } from "@/services/api";
import { EmptyState, InlineError } from "@/components/medecin/ui";
import { formatDate } from "@/components/medecin/format";
export function Notifications({ initial }: { initial?: Notification[] }) {
  const [items, setItems] = useState(initial);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState<string | null>(null);
  async function load() {
    try {
      setItems(await apiGet<Notification[]>("/notifications"));
      setError("");
    } catch {
      setError("Impossible de charger les notifications.");
    }
  }
  useEffect(() => {
    if (initial !== undefined) return;
    let active = true;
    apiGet<Notification[]>("/notifications")
      .then((data) => {
        if (active) setItems(data);
      })
      .catch(() => {
        if (active) setError("Impossible de charger les notifications.");
      });
    return () => {
      active = false;
    };
  }, [initial]);
  if (error) return <InlineError message={error} onRetry={load} />;
  if (!items) return <p role="status">Chargement des notifications…</p>;
  if (!items.length) return <EmptyState title="Aucune notification." />;
  return (
    <ul className="activity-list">
      {items.map((item) => (
        <li key={item.id}>
          <span className="activity-dot" />
          <div>
            <strong>{item.title}</strong>
            <p>{item.message}</p>
            <time dateTime={item.createdAt}>{formatDate(item.createdAt)}</time>
            {item.isRead ? (
              <p className="muted small">Lue</p>
            ) : (
              <button
                className="text-link"
                disabled={busy === item.id}
                onClick={async () => {
                  setBusy(item.id);
                  try {
                    const next = await apiRequest<Notification>(
                      `/notifications/${item.id}`,
                      "PATCH",
                      { is_read: true },
                    );
                    setItems(items.map((n) => (n.id === next.id ? next : n)));
                  } catch {
                    setError(
                      "Impossible de marquer la notification comme lue.",
                    );
                  } finally {
                    setBusy(null);
                  }
                }}
              >
                Marquer comme lue
              </button>
            )}
          </div>
        </li>
      ))}
    </ul>
  );
}
