import Link from "next/link";
import { EmptyState } from "@/components/medecin/ui";
export default function NotFound() {
  return (
    <EmptyState
      title="Dossier introuvable"
      description="Cet identifiant ne correspond à aucune donnée de démonstration."
    >
      <Link className="button" href="/medecin">
        Retour au tableau de bord
      </Link>
    </EmptyState>
  );
}
