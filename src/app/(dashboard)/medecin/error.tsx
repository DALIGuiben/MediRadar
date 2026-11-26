"use client";
import { InlineError } from "@/components/medecin/ui";
export default function ErrorPage({ reset }: { reset: () => void }) {
  return (
    <InlineError
      message="Impossible de charger les données de l’espace médecin."
      onRetry={reset}
    />
  );
}
