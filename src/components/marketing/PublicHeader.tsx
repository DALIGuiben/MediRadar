import Link from "next/link";
import { BrandLogo } from "@/components/auth/BrandLogo";

export function PublicHeader() {
  return (
    <header className="relative z-10 border-b border-slate-200/80 bg-white/90">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-5 sm:px-8">
        <BrandLogo compact />
        <nav className="flex items-center gap-2" aria-label="Navigation d’authentification">
          <Link
            href="/inscription"
            className="hidden min-h-10 items-center justify-center rounded-xl px-4 text-sm font-bold text-slate-600 transition hover:text-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2 sm:inline-flex"
          >
            Créer un compte
          </Link>
          <Link
            href="/login"
            className="inline-flex min-h-10 items-center justify-center rounded-xl bg-blue-700 px-5 text-sm font-bold text-white shadow-sm transition hover:bg-blue-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2"
          >
            Se connecter
          </Link>
        </nav>
      </div>
    </header>
  );
}
