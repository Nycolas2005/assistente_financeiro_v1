type PageHeaderProps = { eyebrow?: string; title: string; description: string };

export function PageHeader({
  eyebrow = "Personal Finance Assistant",
  title,
  description,
}: PageHeaderProps) {
  return (
    <header className="mb-8">
      <p className="mb-3 text-xs font-semibold uppercase tracking-[0.18em] text-accent">
        {eyebrow}
      </p>
      <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">{title}</h1>
      <p className="mt-3 max-w-2xl text-muted">{description}</p>
    </header>
  );
}
