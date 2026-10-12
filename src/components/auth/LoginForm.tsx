"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { AlertCircle, ArrowLeft, LoaderCircle, LockKeyhole, Mail } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { roleConfig } from "@/config/roles";
import { loginSchema } from "@/schemas/auth.schema";
import type { LoginFormValues } from "@/schemas/auth.schema";
import { authService } from "@/services/auth.service";
import type { UserRole } from "@/types/auth";
import { BrandLogo } from "./BrandLogo";
import { PasswordInput } from "./PasswordInput";

interface LoginFormProps {
  role: UserRole;
  title: string;
  description: string;
}

export function LoginForm({ role, title, description }: LoginFormProps) {
  const router = useRouter();
  const config = roleConfig[role];
  const RoleIcon = config.icon;
  const [loginError, setLoginError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "", rememberMe: false },
  });

  const onSubmit = async (values: LoginFormValues) => {
    setLoginError(null);

    try {
      await authService.login({
        email: values.email,
        password: values.password,
        role,
      });
      router.push(config.destinationPath);
    } catch {
      setLoginError(
        "La connexion a échoué. Vérifiez vos informations puis réessayez.",
      );
    }
  };

  return (
    <main className="grid min-h-screen bg-white lg:grid-cols-[minmax(0,0.9fr)_minmax(540px,1.1fr)]">
      <aside className="relative hidden overflow-hidden bg-slate-950 p-12 text-white lg:flex lg:flex-col" aria-label="Présentation de MediRadar">
        <div aria-hidden="true" className="absolute -left-40 bottom-[-10rem] size-[34rem] rounded-full border-[72px] border-teal-500/10" />
        <div aria-hidden="true" className="absolute -right-48 top-[-9rem] size-[32rem] rounded-full border-[64px] border-blue-500/15" />

        <div className="relative">
          <BrandLogo inverted />
        </div>

        <div className="relative my-auto max-w-lg py-16">
          <div className="relative mb-10 flex size-36 items-center justify-center">
            <span className="absolute inset-0 rounded-full border border-blue-300/20" />
            <span className="absolute inset-5 rounded-full border border-teal-300/25" />
            <span className="absolute inset-10 rounded-full border border-blue-300/30" />
            <span className="flex size-16 items-center justify-center rounded-2xl bg-blue-600 shadow-xl shadow-blue-950/40">
              <RoleIcon aria-hidden="true" className="size-8" strokeWidth={1.8} />
            </span>
          </div>
          <p className="text-sm font-semibold uppercase tracking-[0.22em] text-teal-300">
            Veille sanitaire intelligente
          </p>
          <h2 className="mt-4 text-4xl font-bold leading-tight tracking-tight">
            Agir avant que la pénurie ne devienne critique.
          </h2>
          <p className="mt-5 max-w-md text-base leading-7 text-slate-300">
            MediRadar rapproche les professionnels de santé et les patients autour d’une information fiable et anticipée.
          </p>
        </div>

        <p className="relative text-xs text-slate-400">
          Anticiper. Informer. Protéger.
        </p>
      </aside>

      <section className="flex min-h-screen flex-col px-5 py-6 sm:px-10 lg:px-16 xl:px-24" aria-labelledby="login-title">
        <div className="flex items-center justify-between lg:justify-end">
          <div className="lg:hidden">
            <BrandLogo compact />
          </div>
          <Link
            href="/login"
            className="inline-flex min-h-10 items-center gap-2 rounded-lg px-2 text-sm font-semibold text-slate-600 transition hover:text-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2"
          >
            <ArrowLeft aria-hidden="true" className="size-4" />
            <span className="hidden sm:inline">Retour au choix du profil</span>
            <span className="sm:hidden">Retour</span>
          </Link>
        </div>

        <div className="my-auto w-full max-w-md self-center py-10">
          <div className={`flex size-14 items-center justify-center rounded-2xl ring-1 ${config.iconBackgroundClass} ${config.accentClass}`}>
            <RoleIcon aria-hidden="true" className="size-7" strokeWidth={1.8} />
          </div>
          <h1 id="login-title" className="mt-6 text-3xl font-bold tracking-tight text-slate-950 sm:text-4xl">
            {title}
          </h1>
          <p className="mt-3 text-sm leading-6 text-slate-600 sm:text-base">
            {description}
          </p>

          <form className="mt-9 space-y-5" onSubmit={handleSubmit(onSubmit)} noValidate>
            {loginError && (
              <div role="alert" className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm leading-5 text-red-800">
                <AlertCircle aria-hidden="true" className="mt-0.5 size-4 shrink-0" />
                <span>{loginError}</span>
              </div>
            )}

            <div>
              <label htmlFor={`${role}-email`} className="auth-label">
                Adresse e-mail
              </label>
              <div className="relative mt-2">
                <Mail aria-hidden="true" className="pointer-events-none absolute left-4 top-1/2 size-5 -translate-y-1/2 text-slate-400" />
                <input
                  id={`${role}-email`}
                  type="email"
                  autoComplete="email"
                  placeholder="nom@exemple.fr"
                  aria-invalid={Boolean(errors.email)}
                  aria-describedby={errors.email ? `${role}-email-error` : undefined}
                  className="auth-input pl-12"
                  {...register("email")}
                />
              </div>
              {errors.email && (
                <p id={`${role}-email-error`} className="auth-error" role="alert">
                  {errors.email.message}
                </p>
              )}
            </div>

            <div>
              <label htmlFor={`${role}-password`} className="auth-label">
                Mot de passe
              </label>
              <div className="relative mt-2">
                <LockKeyhole aria-hidden="true" className="pointer-events-none absolute left-4 top-1/2 z-10 size-5 -translate-y-1/2 text-slate-400" />
                <PasswordInput
                  id={`${role}-password`}
                  autoComplete="current-password"
                  placeholder="Saisissez votre mot de passe"
                  aria-describedby={errors.password ? `${role}-password-error` : undefined}
                  hasError={Boolean(errors.password)}
                  className="pl-12"
                  {...register("password")}
                />
              </div>
              {errors.password && (
                <p id={`${role}-password-error`} className="auth-error" role="alert">
                  {errors.password.message}
                </p>
              )}
            </div>

            <div className="flex items-center justify-between gap-4">
              <label className="flex cursor-pointer items-center gap-2.5 text-sm text-slate-600">
                <input
                  type="checkbox"
                  className="size-4 rounded border-slate-300 text-blue-700 focus:ring-blue-600"
                  {...register("rememberMe")}
                />
                Se souvenir de moi
              </label>
              <button
                type="button"
                onClick={() => setLoginError("La récupération du mot de passe sera disponible prochainement.")}
                className="rounded-md text-sm font-semibold text-blue-700 hover:text-blue-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2"
              >
                Mot de passe oublié ?
              </button>
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="inline-flex min-h-12 w-full items-center justify-center gap-2 rounded-xl bg-blue-700 px-5 text-sm font-bold text-white shadow-sm transition hover:bg-blue-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:bg-blue-400"
            >
              {isSubmitting ? (
                <>
                  <LoaderCircle aria-hidden="true" className="size-5 animate-spin" />
                  Connexion...
                </>
              ) : (
                "Se connecter"
              )}
            </button>
          </form>

          <p className="mt-8 text-center text-xs leading-5 text-slate-500">
            En vous connectant, vous accédez à un environnement conçu pour les acteurs du parcours de soin.
          </p>
        </div>
      </section>
    </main>
  );
}
