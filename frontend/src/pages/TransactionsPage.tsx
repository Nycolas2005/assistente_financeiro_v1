import { useState } from "react";

import { PageHeader } from "../components/PageHeader";
import { StateMessage } from "../components/StateMessage";
import { TransactionList } from "../components/TransactionList";
import { useAccountsQuery, useTransactionsQuery } from "../hooks/useBankingQueries";
import { getQueryErrorMessage } from "../utils/queryError";

const PAGE_SIZE = 20;

export function TransactionsPage() {
  const accountsQuery = useAccountsQuery();
  const [selectedAccountId, setSelectedAccountId] = useState("");
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [page, setPage] = useState(1);
  const accountId = selectedAccountId || accountsQuery.data?.[0]?.id;
  const transactionsQuery = useTransactionsQuery({
    accountId,
    page,
    pageSize: PAGE_SIZE,
    from,
    to,
  });

  if (accountsQuery.isPending)
    return <StateMessage kind="loading" message="Carregando contas..." />;
  if (accountsQuery.isError)
    return (
      <StateMessage
        kind="error"
        message={getQueryErrorMessage(accountsQuery.error)}
        onRetry={() => void accountsQuery.refetch()}
      />
    );
  const accounts = accountsQuery.data;

  return (
    <>
      <PageHeader title="Transações" description="Consulte movimentações por conta e período." />
      {accounts.length === 0 ? (
        <StateMessage kind="empty" message="Nenhuma conta disponível para consultar transações." />
      ) : (
        <>
          <div className="mb-6 grid gap-4 rounded-xl border border-border bg-elevated p-5 sm:grid-cols-3">
            <label className="text-sm text-muted">
              Conta
              <select
                value={accountId ?? ""}
                onChange={(event) => {
                  setSelectedAccountId(event.target.value);
                  setPage(1);
                }}
                className="mt-2 w-full rounded-lg border border-border bg-surface px-3 py-2 text-ink"
              >
                {accounts.map((account) => (
                  <option key={account.id} value={account.id}>
                    {account.name || "Conta bancária"}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-sm text-muted">
              De
              <input
                type="date"
                value={from}
                onChange={(event) => {
                  setFrom(event.target.value);
                  setPage(1);
                }}
                className="mt-2 w-full rounded-lg border border-border bg-surface px-3 py-2 text-ink"
              />
            </label>
            <label className="text-sm text-muted">
              Até
              <input
                type="date"
                value={to}
                onChange={(event) => {
                  setTo(event.target.value);
                  setPage(1);
                }}
                className="mt-2 w-full rounded-lg border border-border bg-surface px-3 py-2 text-ink"
              />
            </label>
          </div>
          {transactionsQuery.isPending ? (
            <StateMessage kind="loading" message="Carregando transações..." />
          ) : transactionsQuery.isError ? (
            <StateMessage
              kind="error"
              message={getQueryErrorMessage(transactionsQuery.error)}
              onRetry={() => void transactionsQuery.refetch()}
            />
          ) : (
            <>
              {transactionsQuery.data.results.length === 0 ? (
                <StateMessage
                  kind="empty"
                  message="Nenhuma transação encontrada para os filtros informados."
                />
              ) : (
                <TransactionList transactions={transactionsQuery.data.results} />
              )}
              <div className="mt-5 flex items-center justify-between gap-4 text-sm text-muted">
                <span>
                  Página {transactionsQuery.data.page}
                  {transactionsQuery.data.total_pages
                    ? ` de ${transactionsQuery.data.total_pages}`
                    : ""}
                </span>
                <div className="flex gap-2">
                  <button
                    type="button"
                    disabled={page <= 1}
                    onClick={() => setPage((current) => current - 1)}
                    className="rounded-lg border border-border px-3 py-2 disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    Anterior
                  </button>
                  <button
                    type="button"
                    disabled={
                      !transactionsQuery.data.total_pages ||
                      page >= transactionsQuery.data.total_pages
                    }
                    onClick={() => setPage((current) => current + 1)}
                    className="rounded-lg border border-border px-3 py-2 disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    Próxima
                  </button>
                </div>
              </div>
            </>
          )}
        </>
      )}
    </>
  );
}
