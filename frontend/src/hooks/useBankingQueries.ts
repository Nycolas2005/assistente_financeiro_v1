import { useQuery } from "@tanstack/react-query";

import { bankingApi } from "../services/bankingApi";

const queryOptions = {
  staleTime: 60_000,
  retry: false,
};

export function useHealthQuery() {
  return useQuery({ queryKey: ["health"], queryFn: bankingApi.getHealth, ...queryOptions });
}

export function usePluggyStatusQuery() {
  return useQuery({
    queryKey: ["pluggy-status"],
    queryFn: bankingApi.getPluggyStatus,
    ...queryOptions,
  });
}

export function useItemsQuery() {
  return useQuery({ queryKey: ["pluggy-items"], queryFn: bankingApi.getItems, ...queryOptions });
}

export function useAccountsQuery() {
  return useQuery({ queryKey: ["accounts"], queryFn: bankingApi.getAccounts, ...queryOptions });
}

export function useCreditCardsQuery() {
  return useQuery({
    queryKey: ["credit-cards"],
    queryFn: bankingApi.getCreditCards,
    ...queryOptions,
  });
}

export function useDashboardSummaryQuery() {
  return useQuery({
    queryKey: ["dashboard-summary"],
    queryFn: bankingApi.getDashboardSummary,
    ...queryOptions,
  });
}

export function useTransactionsQuery(params: {
  accountId: string | undefined;
  page: number;
  pageSize: number;
  from?: string;
  to?: string;
}) {
  return useQuery({
    queryKey: ["transactions", params],
    queryFn: () => bankingApi.getTransactions({ ...params, accountId: params.accountId! }),
    enabled: Boolean(params.accountId),
    ...queryOptions,
  });
}
