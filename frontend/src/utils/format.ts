import type { MoneyValue } from "../contracts/api";

const brlFormatter = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
});

export function formatMoney(value: MoneyValue | null, currency = "BRL"): string {
  if (value === null) return "Não informado";
  return new Intl.NumberFormat("pt-BR", { style: "currency", currency }).format(Number(value));
}

export function formatDate(value: string | null): string {
  if (!value) return "Atualização não informada";
  return new Intl.DateTimeFormat("pt-BR", { dateStyle: "medium", timeStyle: "short" }).format(
    new Date(value),
  );
}

export function formatBrl(value: MoneyValue | null): string {
  if (value === null) return "Não informado";
  return brlFormatter.format(Number(value));
}

export function formatInstitution(name: string | null): string {
  return name || "Instituição não informada";
}
