"use client";

import { ArrowLeft, ShieldCheck } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import type { RegistrationRole } from "@/types/auth";
import { BrandLogo } from "../BrandLogo";
import { MedecinRegistrationForm } from "./MedecinRegistrationForm";
import { PatientRegistrationForm } from "./PatientRegistrationForm";
import { PharmacieRegistrationForm } from "./PharmacieRegistrationForm";
import { RegistrationRoleSwitcher } from "./RegistrationRoleSwitcher";

const roleDescriptions: Record<RegistrationRole, string> = {
  patient: "Créez votre espace personnel pour suivre la disponibilité de vos traitements.",
  pharmacie: "Renseignez votre établissement pour rejoindre le réseau MediRadar.",
  medecin: "Créez votre espace professionnel pour accéder aux outils médicaux.",
};

export function RegistrationPage() {
  const [selectedRole, setSelectedRole] = useState<RegistrationRole>("patient");

  return (
    <main className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-5 sm:px-8">
          <BrandLogo compact />
          <Link
            href="/login"
            className="inline-flex min-h-10 items-center justify-center rounded-xl border border-slate-200 px-4 text-sm font-bold text-slate-700 transition hover:border-blue-700 hover:text-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2"
          >
            Se connecter
          </Link>
        </div>
      </header>

      <section className="mx-auto max-w-3xl px-5 py-10 sm:px-8 sm:py-14" aria-labelledby="registration-title">
        <Link
          href="/"
          className="inline-flex items-center gap-2 rounded-lg text-sm font-semibold text-slate-600 hover:text-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2"
        >
          <ArrowLeft aria-hidden="true" className="size-4" />
          Retour à l’accueil
        </Link>

        <div className="mt-6 rounded-3xl border border-slate-200 bg-white p-6 shadow-[0_18px_60px_-34px_rgba(15,23,42,0.35)] sm:p-10">
          <div className="flex size-12 items-center justify-center rounded-2xl bg-blue-50 text-blue-700 ring-1 ring-blue-100">
            <ShieldCheck aria-hidden="true" className="size-6" />
          </div>
          <h1 id="registration-title" className="mt-5 text-3xl font-bold tracking-tight text-slate-950">
            Créer un compte
          </h1>
          <p className="mt-2 text-sm leading-6 text-slate-600">
            {roleDescriptions[selectedRole]}
          </p>

          <div className="mt-8">
            <RegistrationRoleSwitcher
              selectedRole={selectedRole}
              onRoleChange={setSelectedRole}
            />
          </div>

          <div className="mt-8 border-t border-slate-200 pt-8">
            {selectedRole === "patient" && <PatientRegistrationForm />}
            {selectedRole === "pharmacie" && <PharmacieRegistrationForm />}
            {selectedRole === "medecin" && <MedecinRegistrationForm />}
          </div>

          <p className="mt-7 text-center text-sm text-slate-600">
            Vous avez déjà un compte ?{" "}
            <Link href="/login" className="font-bold text-blue-700 hover:text-blue-800">
              Se connecter
            </Link>
          </p>
        </div>
      </section>
    </main>
  );
}
