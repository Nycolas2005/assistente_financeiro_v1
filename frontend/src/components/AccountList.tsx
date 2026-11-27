import type { Account } from "../contracts/api";
import { formatDate, formatInstitution, formatMoney } from "../utils/format";

type AccountListProps = { accounts: Account[] };

export function AccountList({ accounts }: AccountListProps) {
  const grouped = accounts.reduce<Record<string, Account[]>>((groups, account) => {
    const institution = formatInstitution(account.institution_name);
    groups[institution] = [...(groups[institution] ?? []), account];
    return groups;
  }, {});

  return (
    <div className="space-y-6">
      {Object.entries(grouped).map(([institution, institutionAccounts]) => (
        <section key={institution}>
          <h2 className="mb-3 text-sm font-semibold text-muted">{institution}</h2>
          <div className="grid gap-3 sm:grid-cols-2">
            {institutionAccounts.map((account) => (
              <article key={account.id} className="rounded-xl border border-border bg-elevated p-5">
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <h3 className="font-medium">{account.name || "Conta bancária"}</h3>
                    <p className="mt-1 text-sm text-muted">
                      {[account.type, account.subtype].filter(Boolean).join(" · ") || "Conta"}
                    </p>
                  </div>
                  <span className="rounded-full bg-accent/10 px-2 py-1 text-xs text-accent">
                    {account.currency_code ?? "Moeda não informada"}
                  </span>
                </div>
                <p className="mt-6 text-xl font-semibold">
                  {formatMoney(account.balance, account.currency_code ?? "BRL")}
                </p>
                <p className="mt-2 text-xs text-muted">
                  Atualizado: {formatDate(account.updated_at)}
                </p>
              </article>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
