import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { AccountsPage } from "./AccountsPage";
import { apiClient } from "../services/api";

const mockedApiResponse = (data: unknown) => Promise.resolve({ data });

function renderPage() {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <AccountsPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

afterEach(() => vi.restoreAllMocks());

describe("AccountsPage", () => {
  it("requests and renders accounts, cards, and authorized items", async () => {
    const getSpy = vi.spyOn(apiClient, "get").mockImplementation((path) => {
      if (path === "/accounts") {
        return mockedApiResponse([
          {
            id: "00000000-0000-0000-0000-000000000002",
            item_id: "00000000-0000-0000-0000-000000000001",
            name: "Checking account",
            type: "BANK",
            subtype: null,
            balance: "123.45",
            currency_code: "BRL",
            institution_name: "Test institution",
            updated_at: null,
          },
        ]) as never;
      }
      if (path === "/accounts/credit-cards") return mockedApiResponse([]) as never;
      return mockedApiResponse([
        {
          id: "00000000-0000-0000-0000-000000000001",
          status: "UPDATED",
          connector_name: "Test connector",
          institution_name: "Test institution",
          consent_expires_at: null,
          last_updated_at: null,
        },
      ]) as never;
    });

    renderPage();

    expect(await screen.findByText("Checking account")).toBeInTheDocument();
    expect(screen.getAllByText("Test institution").length).toBeGreaterThan(0);
    await waitFor(() => expect(getSpy).toHaveBeenCalledWith("/accounts"));
    expect(getSpy).toHaveBeenCalledWith("/accounts/credit-cards");
    expect(getSpy).toHaveBeenCalledWith("/integrations/pluggy/items");
  });
});
