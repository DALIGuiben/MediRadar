"use client";
export default function ErrorPage({ reset }: { reset: () => void }) {
  return <main className="mx-auto max-w-xl p-8"><h1 className="text-2xl font-bold">Service temporairement indisponible</h1><p className="my-4">Impossible de charger cette page. Réessayez dans quelques instants.</p><button className="rounded-lg bg-blue-700 px-5 py-3 text-white" onClick={reset}>Réessayer</button></main>;
}
