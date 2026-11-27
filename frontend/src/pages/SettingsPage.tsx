import { PageHeader } from "../components/PageHeader";
import { StateMessage } from "../components/StateMessage";
import { useHealthQuery, usePluggyStatusQuery } from "../hooks/useBankingQueries";
import { formatDate } from "../utils/format";
import { getQueryErrorMessage } from "../utils/queryError";

export function SettingsPage() {
  const healthQuery = useHealthQuery();
  const statusQuery = usePluggyStatusQuery();

  return (
    <>
      <PageHeader
        title="Configurações"
        description="Acompanhe a disponibilidade do backend e da integração."
      />
      <div className="grid gap-4 sm:grid-cols-2">
        <StatusCard
          title="Backend"
          isPending={healthQuery.isPending}
          isError={healthQuery.isError}
          error={healthQuery.error}
          onRetry={() => void healthQuery.refetch()}
        >
          {healthQuery.data && (
            <>
              <p className="font-medium">{healthQuery.data.status}</p>
              <p className="mt-2 text-sm text-muted">
                {healthQuery.data.service} · v{healthQuery.data.version}
              </p>
            </>
          )}
        </StatusCard>
        <StatusCard
          title="Pluggy"
          isPending={statusQuery.isPending}
          isError={statusQuery.isError}
          error={statusQuery.error}
          onRetry={() => void statusQuery.refetch()}
        >
          {statusQuery.data && (
            <>
              <p className="font-medium">{statusQuery.data.status}</p>
              <p className="mt-2 text-sm text-muted">{statusQuery.data.detail}</p>
            </>
          )}
        </StatusCard>
      </div>
      <p className="mt-6 text-sm text-muted">
        As credenciais e configurações privadas permanecem no backend.
      </p>
      <p className="mt-2 text-sm text-muted">
        Última consulta: {formatDate(new Date().toISOString())}
      </p>
    </>
  );
}

type StatusCardProps = {
  title: string;
  isPending: boolean;
  isError: boolean;
  error: unknown;
  onRetry: () => void;
  children: React.ReactNode;
};

function StatusCard({ title, isPending, isError, error, onRetry, children }: StatusCardProps) {
  return (
    <section className="rounded-xl border border-border bg-elevated p-5">
      <h2 className="font-semibold">{title}</h2>
      {isPending ? (
        <div className="mt-4">
          <StateMessage kind="loading" />
        </div>
      ) : isError ? (
        <div className="mt-4">
          <StateMessage kind="error" message={getQueryErrorMessage(error)} onRetry={onRetry} />
        </div>
      ) : (
        <div className="mt-4">{children}</div>
      )}
    </section>
  );
}
