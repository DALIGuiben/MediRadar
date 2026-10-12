import { LoaderCircle } from "lucide-react";

interface SubmitButtonProps {
  isSubmitting: boolean;
  idleLabel?: string;
  loadingLabel?: string;
}

export function SubmitButton({
  isSubmitting,
  idleLabel = "Créer mon compte",
  loadingLabel = "Création...",
}: SubmitButtonProps) {
  return (
    <button
      type="submit"
      disabled={isSubmitting}
      className="inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-xl bg-blue-700 px-5 text-sm font-bold text-white shadow-sm transition hover:bg-blue-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:bg-blue-400"
    >
      {isSubmitting && (
        <LoaderCircle aria-hidden="true" className="size-5 animate-spin" />
      )}
      {isSubmitting ? loadingLabel : idleLabel}
    </button>
  );
}
