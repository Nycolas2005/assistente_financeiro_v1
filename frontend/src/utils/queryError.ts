import { getApiError } from "../services/api";

export function getQueryErrorMessage(error: unknown): string {
  return getApiError(error).detail;
}
