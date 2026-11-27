import { AlertCircle, LoaderCircle, RefreshCw } from "lucide-react";

type StateMessageProps = {
  kind: "loading" | "error" | "empty";
  message?: string;
  onRetry?: () => void;
};

export function StateMessage({ kind, message, onRetry }: StateMessageProps) {
  if (kind === "loading") {
    return (
      <div
        className="flex items-center gap-3 rounded-xl border border-border bg-elevated p-5 text-muted"
        role="status"
      >
        <LoaderCircle className="animate-spin" size={20} aria-hidden="true" />
        {message ?? "Carregando..."}
      </div>
    );
  }

  if (kind === "error") {
    return (
      <div
        className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-red-500/30 bg-red-500/10 p-5 text-red-700 dark:text-red-300"
        role="alert"
      >
        <span className="flex items-center gap-3">
          <AlertCircle size={20} aria-hidden="true" />
          {message ?? "Não foi possível carregar os dados."}
        </span>
        {onRetry && (
          <button
            type="button"
            onClick={onRetry}
            className="inline-flex items-center gap-2 rounded-lg border border-current px-3 py-2 text-sm font-medium"
          >
            <RefreshCw size={16} aria-hidden="true" />
            Tentar novamente
          </button>
        )}
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-dashed border-border bg-elevated p-8 text-center text-muted">
      {message ?? "Ainda não há dados para exibir."}
    </div>
  );
}
