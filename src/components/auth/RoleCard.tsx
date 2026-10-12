import { ArrowRight } from "lucide-react";
import Link from "next/link";
import type { RoleConfiguration } from "@/config/roles";

interface RoleCardProps {
  config: RoleConfiguration;
}

export function RoleCard({ config }: RoleCardProps) {
  const Icon = config.icon;

  return (
    <article className="group flex h-full flex-col rounded-3xl border border-slate-200 bg-white p-6 shadow-[0_12px_40px_-24px_rgba(15,23,42,0.35)] transition duration-300 hover:-translate-y-1 hover:border-blue-200 hover:shadow-[0_20px_50px_-24px_rgba(37,99,235,0.3)] sm:p-7">
      <div
        className={`flex size-14 items-center justify-center rounded-2xl ring-1 ${config.iconBackgroundClass} ${config.accentClass}`}
      >
        <Icon aria-hidden="true" className="size-7" strokeWidth={1.8} />
      </div>

      <h2 className="mt-6 text-xl font-bold text-slate-950">{config.name}</h2>
      <p className="mt-2 flex-1 text-sm leading-6 text-slate-600">
        {config.selectionDescription}
      </p>

      <Link
        href={config.loginPath}
        className="mt-7 inline-flex min-h-11 items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 text-sm font-semibold text-slate-800 transition hover:border-blue-700 hover:bg-blue-700 hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2"
        aria-label={`Se connecter en tant que ${config.name}`}
      >
        Se connecter
        <ArrowRight aria-hidden="true" className="size-4 transition-transform group-hover:translate-x-0.5" />
      </Link>
    </article>
  );
}
