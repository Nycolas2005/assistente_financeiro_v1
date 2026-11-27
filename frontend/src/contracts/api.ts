export type ProblemDetails = {
  type: string;
  title: string;
  status: number;
  detail: string;
  instance?: string;
};

export type ApiHealth = {
  status: string;
  service: string;
  version: string;
};

export type PluggyStatus = {
  status: string;
  configured: boolean;
  provider: string;
  detail: string;
};

export type Item = {
  id: string;
  status: string | null;
  connector_name: string | null;
  institution_name: string | null;
  consent_expires_at: string | null;
  last_updated_at: string | null;
};

export type MoneyValue = string | number;

export type Account = {
  id: string;
  item_id: string;
  name: string | null;
  type: string | null;
  subtype: string | null;
  balance: MoneyValue | null;
  currency_code: string | null;
  institution_name: string | null;
  updated_at: string | null;
};

export type AccountBalance = {
  account_id: string;
  balance: MoneyValue | null;
  currency_code: string | null;
  updated_at: string | null;
};

export type CreditCard = {
  id: string;
  item_id: string;
  name: string | null;
  brand: string | null;
  currency_code: string | null;
  available_limit: MoneyValue | null;
  total_limit: MoneyValue | null;
  institution_name: string | null;
  updated_at: string | null;
};

export type Transaction = {
  id: string;
  account_id: string;
  description: string | null;
  amount: MoneyValue;
  date: string;
  currency_code: string | null;
  category: string | null;
  type: string | null;
  status: string | null;
  merchant_name: string | null;
};

export type Page<T> = {
  results: T[];
  total: number | null;
  page: number;
  page_size: number;
  total_pages: number | null;
};

export type DashboardSummary = {
  accounts: Account[];
  credit_cards: CreditCard[];
  updated_at: string | null;
};
