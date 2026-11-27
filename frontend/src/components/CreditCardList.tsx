import type { CreditCard } from "../contracts/api";
import { formatDate, formatInstitution, formatMoney } from "../utils/format";

type CreditCardListProps = { cards: CreditCard[] };

export function CreditCardList({ cards }: CreditCardListProps) {
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {cards.map((card) => (
        <article key={card.id} className="rounded-xl border border-border bg-elevated p-5">
          <div className="flex items-start justify-between gap-4">
            <div>
              <h3 className="font-medium">{card.name || "Cartão de crédito"}</h3>
              <p className="mt-1 text-sm text-muted">{formatInstitution(card.institution_name)}</p>
            </div>
            <span className="text-sm text-muted">{card.brand || "Bandeira não informada"}</span>
          </div>
          <dl className="mt-5 grid grid-cols-2 gap-4 text-sm">
            <div>
              <dt className="text-muted">Limite total</dt>
              <dd className="mt-1 font-medium">
                {formatMoney(card.total_limit, card.currency_code ?? "BRL")}
              </dd>
            </div>
            <div>
              <dt className="text-muted">Limite disponível</dt>
              <dd className="mt-1 font-medium">
                {formatMoney(card.available_limit, card.currency_code ?? "BRL")}
              </dd>
            </div>
          </dl>
          <p className="mt-4 text-xs text-muted">Atualizado: {formatDate(card.updated_at)}</p>
        </article>
      ))}
    </div>
  );
}
