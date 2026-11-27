type MetricCardProps = { label: string; value: string; detail?: string };

export function MetricCard({ label, value, detail }: MetricCardProps) {
  return (
    <article className="rounded-xl border border-border bg-elevated p-5">
      <p className="text-sm text-muted">{label}</p>
      <p className="mt-2 text-2xl font-semibold tracking-tight">{value}</p>
      {detail && <p className="mt-2 text-xs text-muted">{detail}</p>}
    </article>
  );
}
