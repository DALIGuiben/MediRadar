"use client";
import { useRouter } from "next/navigation";
import { useTransition } from "react";
import { InlineError } from "./ui";

export function DataError() {
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  return (
    <div aria-busy={pending}>
      <InlineError
        message={
          pending
            ? "Chargement des données…"
            : "Impossible de charger les données de l’espace médecin."
        }
        onRetry={() => startTransition(() => router.refresh())}
      />
    </div>
  );
}
