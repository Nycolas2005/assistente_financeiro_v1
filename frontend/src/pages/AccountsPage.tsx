import { AccountList } from "../components/AccountList";
import { CreditCardList } from "../components/CreditCardList";
import { PageHeader } from "../components/PageHeader";
import { SectionHeading } from "../components/SectionHeading";
import { StateMessage } from "../components/StateMessage";
import { useAccountsQuery, useCreditCardsQuery, useItemsQuery } from "../hooks/useBankingQueries";
import { getQueryErrorMessage } from "../utils/queryError";

export function AccountsPage() {
  const accountsQuery = useAccountsQuery();
  const cardsQuery = useCreditCardsQuery();
  const itemsQuery = useItemsQuery();

  if (accountsQuery.isPending && cardsQuery.isPending && itemsQuery.isPending) {
    return <StateMessage kind="loading" message="Carregando contas e cartões..." />;
  }

  const accounts = accountsQuery.data ?? [];
  const cards = cardsQuery.data ?? [];
  const items = itemsQuery.data ?? [];

  return (
    <>
      <PageHeader
        title="Contas"
        description="Acompanhe as conexões autorizadas e os saldos fornecidos pelo backend."
      />
      <section className="mb-8">
        <SectionHeading title="Conexões" detail={`${items.length} conexão(ões) autorizada(s)`} />
        {itemsQuery.isPending ? (
          <StateMessage kind="loading" message="Carregando conexões..." />
        ) : itemsQuery.isError ? (
          <StateMessage
            kind="error"
            message={getQueryErrorMessage(itemsQuery.error)}
            onRetry={() => void itemsQuery.refetch()}
          />
        ) : items.length === 0 ? (
          <StateMessage kind="empty" message="Nenhuma conexão autorizada foi configurada." />
        ) : (
          <div className="grid gap-3 sm:grid-cols-2">
            {items.map((item) => (
              <article key={item.id} className="rounded-xl border border-border bg-elevated p-5">
                <div className="flex items-center justify-between gap-4">
                  <div>
                    <h3 className="font-medium">
                      {item.institution_name || "Instituição não informada"}
                    </h3>
                    <p className="mt-1 text-sm text-muted">
                      {item.connector_name || "Conector não informado"}
                    </p>
                  </div>
                  <span className="rounded-full bg-accent/10 px-2 py-1 text-xs text-accent">
                    {item.status || "Status não informado"}
                  </span>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
      <section className="mb-8">
        <SectionHeading title="Contas bancárias" detail={`${accounts.length} conta(s)`} />
        {accountsQuery.isPending ? (
          <StateMessage kind="loading" message="Carregando contas bancárias..." />
        ) : accountsQuery.isError ? (
          <StateMessage
            kind="error"
            message={getQueryErrorMessage(accountsQuery.error)}
            onRetry={() => void accountsQuery.refetch()}
          />
        ) : accounts.length === 0 ? (
          <StateMessage kind="empty" message="Nenhuma conta bancária foi retornada." />
        ) : (
          <AccountList accounts={accounts} />
        )}
      </section>
      <section>
        <SectionHeading title="Cartões de crédito" detail={`${cards.length} cartão(ões)`} />
        {cardsQuery.isPending ? (
          <StateMessage kind="loading" message="Carregando cartões de crédito..." />
        ) : cardsQuery.isError ? (
          <StateMessage
            kind="error"
            message={getQueryErrorMessage(cardsQuery.error)}
            onRetry={() => void cardsQuery.refetch()}
          />
        ) : cards.length === 0 ? (
          <StateMessage kind="empty" message="Nenhum cartão de crédito foi retornado." />
        ) : (
          <CreditCardList cards={cards} />
        )}
      </section>
    </>
  );
}
