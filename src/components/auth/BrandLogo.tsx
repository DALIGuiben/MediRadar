import Link from "next/link";
import { brandIcon as HeartPulse } from "@/config/roles";

interface BrandLogoProps {
  compact?: boolean;
  inverted?: boolean;
}

export function BrandLogo({ compact = false, inverted = false }: BrandLogoProps) {
  return (
    <Link
      href="/login"
      className="group inline-flex items-center gap-3 rounded-xl focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-4"
      aria-label="MediRadar — retour au choix du profil"
    >
      <span className="flex size-11 items-center justify-center rounded-xl bg-blue-700 text-white shadow-sm transition-transform group-hover:scale-[1.03]">
        <HeartPulse aria-hidden="true" className="size-6" strokeWidth={2.2} />
      </span>
      <span>
        <span className={`block text-lg font-extrabold tracking-[0.12em] ${inverted ? "text-white" : "text-slate-950"}`}>
          MEDI<span className={inverted ? "text-teal-300" : "text-blue-700"}>RADAR</span>
        </span>
        {!compact && (
          <span className={`block text-xs font-medium tracking-wide ${inverted ? "text-slate-300" : "text-slate-500"}`}>
            Anticiper. Informer. Protéger.
          </span>
        )}
      </span>
    </Link>
  );
}
