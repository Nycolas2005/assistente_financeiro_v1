import axios, { AxiosError } from "axios";

import { environment } from "../config/env";
import type { ProblemDetails } from "../contracts/api";

export const apiClient = axios.create({
  baseURL: environment.VITE_API_BASE_URL,
  timeout: 10_000,
  headers: { "Content-Type": "application/json" },
});

export function getApiError(error: unknown): ProblemDetails {
  if (error instanceof AxiosError && error.response?.data) {
    const data = error.response.data as Partial<ProblemDetails>;
    return {
      type: data.type ?? "about:blank",
      title: data.title ?? "Request failed",
      status: data.status ?? error.response.status,
      detail: data.detail ?? "The request could not be completed.",
      instance: data.instance,
    };
  }

  if (error instanceof AxiosError && error.code === "ECONNABORTED") {
    return {
      type: "about:blank",
      title: "Request timed out",
      status: 408,
      detail: "The backend took too long to respond.",
    };
  }

  return {
    type: "about:blank",
    title: "Backend unavailable",
    status: 503,
    detail: "The backend could not be reached.",
  };
}
