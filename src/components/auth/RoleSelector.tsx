import { Activity, ShieldCheck } from "lucide-react";
import { roles } from "@/config/roles";
import { BrandLogo } from "./BrandLogo";
import { RoleCard } from "./RoleCard";

export function RoleSelector() {
  return (
    <main className="relative min-h-screen overflow-hidden bg-slate-50 px-5 py-7 sm:px-8 sm:py-10">
      <div aria-hidden="true" className="absolute left-0 top-0 h-1 w-full bg-blue-700" />
      <div aria-hidden="true" className="absolute -right-32 -top-32 size-80 rounded-full border-[48px] border-blue-100/60" />
      <div aria-hidden="true" className="absolute -bottom-40 -left-32 size-96 rounded-full border-[56px] border-teal-100/70" />

      <div className="relative mx-auto flex min-h-[calc(100vh-4rem)] max-w-6xl flex-col">
        <header>
          <BrandLogo />
        </header>

        <section className="my-auto py-14 sm:py-20" aria-labelledby="role-selection-title">
          <div className="mx-auto max-w-3xl text-center">
            <div className="mx-auto mb-5 flex w-fit items-center gap-2 rounded-full border border-blue-100 bg-blue-50 px-3 py-1.5 text-xs font-semibold text-blue-800">
              <ShieldCheck aria-hidden="true" className="size-4" />
              Accès sécurisé à votre espace
            </div>
            <h1 id="role-selection-title" className="text-balance text-3xl font-bold tracking-tight text-slate-950 sm:text-4xl lg:text-5xl">
              Bienvenue sur MediRadar
            </h1>
            <p className="mx-auto mt-4 max-w-2xl text-pretty text-base leading-7 text-slate-600 sm:text-lg">
              Système intelligent de détection précoce des pénuries de médicaments
            </p>
            <p className="mt-7 text-sm font-semibold text-slate-800">
              Choisissez votre profil pour continuer
            </p>
          </div>

          <div className="mx-auto mt-8 grid max-w-5xl gap-5 md:grid-cols-3">
            {roles.map((role) => (
              <RoleCard key={role.role} config={role} />
            ))}
          </div>
        </section>

        <footer className="flex flex-col items-center justify-between gap-3 border-t border-slate-200 py-5 text-center text-xs text-slate-500 sm:flex-row sm:text-left">
          <span>© {new Date().getFullYear()} MediRadar</span>
          <span className="inline-flex items-center gap-1.5">
            <Activity aria-hidden="true" className="size-3.5 text-teal-600" />
            La disponibilité du médicament, mieux anticipée.
          </span>
        </footer>
      </div>
    </main>
  );
}
