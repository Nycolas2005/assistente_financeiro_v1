import { AccountList } from "../components/AccountList";
import { CreditCardList } from "../components/CreditCardList";
import { MetricCard } from "../components/MetricCard";
import { PageHeader } from "../components/PageHeader";
import { SectionHeading } from "../components/SectionHeading";
import { StateMessage } from "../components/StateMessage";
import { TransactionList } from "../components/TransactionList";
import {
  useDashboardSummaryQuery,
  usePluggyStatusQuery,
  useTransactionsQuery,
} from "../hooks/useBankingQueries";
import { formatBrl, formatDate } from "../utils/format";
import { getQueryErrorMessage } from "../utils/queryError";
import { sumMoney } from "../utils/money";

export function DashboardPage() {
  const summaryQuery = useDashboardSummaryQuery();
  const statusQuery = usePluggyStatusQuery();
  const firstAccountId = summaryQuery.data?.accounts[0]?.id;
  const transactionsQuery = useTransactionsQuery({
    accountId: firstAccountId,
    page: 1,
    pageSize: 5,
  });

  if (summaryQuery.isPending || statusQuery.isPending) {
    return <StateMessage kind="loading" message="Carregando seu resumo financeiro..." />;
  }

  if (summaryQuery.isError) {
    return (
      <StateMessage
        kind="error"
        message={getQueryErrorMessage(summaryQuery.error)}
        onRetry={() => void summaryQuery.refetch()}
      />
    );
  }

  if (statusQuery.isError) {
    return (
      <StateMessage
        kind="error"
        message={getQueryErrorMessage(statusQuery.error)}
        onRetry={() => void statusQuery.refetch()}
      />
    );
  }

  const { accounts, credit_cards: cards, updated_at: updatedAt } = summaryQuery.data;
  const currencies = [...new Set(accounts.map((account) => account.currency_code).filter(Boolean))];

  return (
    <>
      <PageHeader
        title="Dashboard"
        description="Uma visão dos dados financeiros retornados pelo backend."
      />
      <section className="mb-8 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Status Pluggy"
          value={statusQuery.data.status}
          detail={statusQuery.data.detail}
        />
        {currencies.length === 0 ? (
          <MetricCard
            label="Saldo bancário"
            value="Não informado"
            detail="A API não retornou moeda."
          />
        ) : (
          currencies.map((currency) => (
            <MetricCard
              key={currency}
              label={`Saldo bancário (${currency})`}
              value={formatBrl(
                sumMoney(
                  accounts
                    .filter((account) => account.currency_code === currency)
                    .map((account) => account.balance),
                ),
              )}
              detail="Cartões não são somados ao saldo bancário"
            />
          ))
        )}
        <MetricCard label="Contas" value={String(accounts.length)} />
        <MetricCard label="Cartões" value={String(cards.length)} />
      </section>
      <section className="mb-8">
        <SectionHeading title="Contas" detail={`${accounts.length} conta(s)`} />
        {accounts.length === 0 ? (
          <StateMessage kind="empty" message="Nenhuma conta foi retornada." />
        ) : (
          <AccountList accounts={accounts} />
        )}
      </section>
      <section className="mb-8">
        <SectionHeading title="Cartões de crédito" detail={`${cards.length} cartão(ões)`} />
        {cards.length === 0 ? (
          <StateMessage kind="empty" message="Nenhum cartão foi retornado." />
        ) : (
          <CreditCardList cards={cards} />
        )}
      </section>
      <section>
        <SectionHeading
          title="Transações recentes"
          detail={updatedAt ? `Dados atualizados em ${formatDate(updatedAt)}` : undefined}
        />
        {transactionsQuery.isPending ? (
          <StateMessage kind="loading" message="Carregando transações recentes..." />
        ) : transactionsQuery.isError ? (
          <StateMessage
            kind="error"
            message={getQueryErrorMessage(transactionsQuery.error)}
            onRetry={() => void transactionsQuery.refetch()}
          />
        ) : transactionsQuery.data.results.length === 0 ? (
          <StateMessage kind="empty" message="Nenhuma transação foi retornada." />
        ) : (
          <TransactionList transactions={transactionsQuery.data.results} />
        )}
      </section>
    </>
  );
}
