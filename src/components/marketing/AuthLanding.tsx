import { ArrowRight, HeartPulse, ShieldCheck, UsersRound } from "lucide-react";
import Link from "next/link";
import { PublicHeader } from "./PublicHeader";

export function AuthLanding() {
  return (
    <main className="relative min-h-screen overflow-hidden bg-slate-50">
      <PublicHeader />
      <div aria-hidden="true" className="absolute -right-36 top-24 size-96 rounded-full border-[64px] border-blue-100/70" />
      <div aria-hidden="true" className="absolute -bottom-44 -left-40 size-[30rem] rounded-full border-[72px] border-teal-100/70" />

      <section className="relative mx-auto grid min-h-[calc(100vh-81px)] max-w-6xl items-center gap-14 px-5 py-16 sm:px-8 lg:grid-cols-[1.1fr_0.9fr] lg:py-20">
        <div className="max-w-2xl">
          <div className="inline-flex items-center gap-2 rounded-full border border-blue-100 bg-blue-50 px-3 py-1.5 text-xs font-bold text-blue-800">
            <ShieldCheck aria-hidden="true" className="size-4" />
            Une connexion simple et sécurisée
          </div>
          <h1 className="mt-6 text-balance text-4xl font-bold tracking-tight text-slate-950 sm:text-5xl lg:text-6xl">
            Anticiper les pénuries, mieux protéger les patients.
          </h1>
          <p className="mt-6 max-w-xl text-pretty text-base leading-8 text-slate-600 sm:text-lg">
            MediRadar réunit patients, médecins et pharmacies autour d’une information fiable sur la disponibilité des médicaments.
          </p>
          <div className="mt-9 flex flex-col gap-3 sm:flex-row">
            <Link
              href="/inscription"
              className="inline-flex min-h-12 items-center justify-center gap-2 rounded-xl bg-blue-700 px-6 text-sm font-bold text-white shadow-sm transition hover:bg-blue-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2"
            >
              Créer un compte
              <ArrowRight aria-hidden="true" className="size-4" />
            </Link>
            <Link
              href="/login"
              className="inline-flex min-h-12 items-center justify-center rounded-xl border border-slate-300 bg-white px-6 text-sm font-bold text-slate-700 transition hover:border-blue-300 hover:text-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2"
            >
              J’ai déjà un compte
            </Link>
          </div>
        </div>

        <div className="relative mx-auto w-full max-w-md">
          <div className="rounded-[2rem] border border-slate-200 bg-white p-7 shadow-[0_24px_80px_-34px_rgba(15,23,42,0.38)] sm:p-9">
            <div className="flex items-center justify-between">
              <span className="flex size-14 items-center justify-center rounded-2xl bg-blue-700 text-white">
                <HeartPulse aria-hidden="true" className="size-7" />
              </span>
              <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-700">
                MediRadar
              </span>
            </div>
            <h2 className="mt-8 text-2xl font-bold text-slate-950">
              Un compte, votre espace
            </h2>
            <p className="mt-3 text-sm leading-6 text-slate-600">
              À la connexion, votre profil est reconnu automatiquement. Aucun choix de rôle inutile.
            </p>
            <div className="mt-7 flex items-center gap-3 rounded-2xl bg-slate-50 p-4">
              <UsersRound aria-hidden="true" className="size-6 text-teal-700" />
              <p className="text-sm font-semibold text-slate-700">
                Patient, médecin ou pharmacie
              </p>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
