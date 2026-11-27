import { ArrowRight, Plug } from "lucide-react";

export function HomePage() {
  return (
    <section className="max-w-3xl">
      <p className="mb-4 text-sm font-medium uppercase tracking-[0.2em] text-emerald-400">
        Project foundation
      </p>
      <h1 className="text-4xl font-bold tracking-tight sm:text-6xl">
        A clear foundation for your financial assistant.
      </h1>
      <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-400">
        The frontend and versioned API are ready for the next step. Pluggy integration can be added
        behind backend adapters without coupling provider details to the domain.
      </p>
      <div className="mt-10 grid gap-4 sm:grid-cols-2">
        <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <Plug className="mb-4 text-emerald-400" aria-hidden="true" />
          <h2 className="font-semibold">Integration-ready</h2>
          <p className="mt-2 text-sm text-slate-400">
            External providers will remain behind infrastructure boundaries.
          </p>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <ArrowRight className="mb-4 text-emerald-400" aria-hidden="true" />
          <h2 className="font-semibold">API-first</h2>
          <p className="mt-2 text-sm text-slate-400">
            Frontend communication uses a versioned REST API client.
          </p>
        </div>
      </div>
    </section>
  );
}
