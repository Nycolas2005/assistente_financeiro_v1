import { apiClient } from "./api";
import type {
  Account,
  AccountBalance,
  ApiHealth,
  CreditCard,
  DashboardSummary,
  Item,
  Page,
  PluggyStatus,
  Transaction,
} from "../contracts/api";

export const bankingApi = {
  async getHealth(): Promise<ApiHealth> {
    const response = await apiClient.get<ApiHealth>("/health");
    return response.data;
  },

  async getPluggyStatus(): Promise<PluggyStatus> {
    const response = await apiClient.get<PluggyStatus>("/integrations/pluggy/status");
    return response.data;
  },

  async getItems(): Promise<Item[]> {
    const response = await apiClient.get<Item[]>("/integrations/pluggy/items");
    return response.data;
  },

  async getAccounts(): Promise<Account[]> {
    const response = await apiClient.get<Account[]>("/accounts");
    return response.data;
  },

  async getCreditCards(): Promise<CreditCard[]> {
    const response = await apiClient.get<CreditCard[]>("/accounts/credit-cards");
    return response.data;
  },

  async getAccountBalance(accountId: string): Promise<AccountBalance> {
    const response = await apiClient.get<AccountBalance>(`/accounts/${accountId}/balance`);
    return response.data;
  },

  async getTransactions(params: {
    accountId: string;
    page: number;
    pageSize: number;
    from?: string;
    to?: string;
  }): Promise<Page<Transaction>> {
    const response = await apiClient.get<Page<Transaction>>("/transactions", {
      params: {
        account_id: params.accountId,
        page: params.page,
        page_size: params.pageSize,
        from: params.from || undefined,
        to: params.to || undefined,
      },
    });
    return response.data;
  },

  async getDashboardSummary(): Promise<DashboardSummary> {
    const response = await apiClient.get<DashboardSummary>("/dashboard/summary");
    return response.data;
  },
};
