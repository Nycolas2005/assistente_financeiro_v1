type SectionHeadingProps = { title: string; detail?: string };

export function SectionHeading({ title, detail }: SectionHeadingProps) {
  return (
    <div className="mb-4 flex flex-wrap items-baseline justify-between gap-2">
      <h2 className="text-lg font-semibold">{title}</h2>
      {detail && <p className="text-sm text-muted">{detail}</p>}
    </div>
  );
}
