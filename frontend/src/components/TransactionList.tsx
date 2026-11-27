import type { Transaction } from "../contracts/api";
import { formatDate, formatMoney } from "../utils/format";

type TransactionListProps = { transactions: Transaction[] };

export function TransactionList({ transactions }: TransactionListProps) {
  return (
    <div className="overflow-hidden rounded-xl border border-border bg-elevated">
      <div className="hidden grid-cols-[1fr_auto_auto] gap-4 border-b border-border px-5 py-3 text-xs font-semibold uppercase tracking-wide text-muted sm:grid">
        <span>Descrição</span>
        <span>Data</span>
        <span>Valor</span>
      </div>
      <ul className="divide-y divide-border">
        {transactions.map((transaction) => (
          <li
            key={transaction.id}
            className="grid gap-2 px-5 py-4 sm:grid-cols-[1fr_auto_auto] sm:items-center sm:gap-4"
          >
            <div>
              <p className="font-medium">{transaction.description || "Transação sem descrição"}</p>
              <p className="mt-1 text-xs text-muted">
                {transaction.category || "Categoria não informada"}
              </p>
            </div>
            <time className="text-sm text-muted" dateTime={transaction.date}>
              {formatDate(transaction.date)}
            </time>
            <span
              className={`font-medium ${String(transaction.amount).startsWith("-") ? "text-red-600 dark:text-red-400" : "text-accent"}`}
            >
              {formatMoney(transaction.amount, transaction.currency_code ?? "BRL")}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
