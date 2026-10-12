import { CheckCircle2 } from "lucide-react";
import Link from "next/link";
import { BrandLogo } from "./BrandLogo";

interface WelcomePlaceholderProps {
  label: string;
}

export function WelcomePlaceholder({ label }: WelcomePlaceholderProps) {
  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 px-5">
      <div className="w-full max-w-lg rounded-3xl border border-slate-200 bg-white p-8 text-center shadow-[0_18px_60px_-30px_rgba(15,23,42,0.35)] sm:p-12">
        <BrandLogo />
        <CheckCircle2 aria-hidden="true" className="mx-auto mt-10 size-12 text-emerald-600" strokeWidth={1.8} />
        <h1 className="mt-5 text-2xl font-bold tracking-tight text-slate-950 sm:text-3xl">
          Bienvenue dans l’espace {label}
        </h1>
        <Link href="/login" className="mt-8 inline-flex min-h-11 items-center justify-center rounded-xl bg-blue-700 px-5 text-sm font-bold text-white transition hover:bg-blue-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2">
          Retour à la connexion
        </Link>
      </div>
    </main>
  );
}
