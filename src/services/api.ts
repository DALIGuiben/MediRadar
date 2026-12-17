import { ApiError } from "./api-error";
export { ApiError } from "./api-error";

let refreshPromise: Promise<Response> | null = null;
export async function apiRequest<T>(
  path: string,
  method = "GET",
  body?: unknown,
  signal?: AbortSignal,
): Promise<T> {
  const isMultipart = typeof FormData !== "undefined" && body instanceof FormData;
  const options: RequestInit = {
    method,
    cache: "no-store",
    credentials: "same-origin",
    signal: signal ?? AbortSignal.timeout(180_000),
    headers: isMultipart
      ? { Accept: "application/json" }
      : { Accept: "application/json", "Content-Type": "application/json" },
    body: body === undefined ? undefined : isMultipart ? body : JSON.stringify(body),
  };
  let response: Response;
  try {
    response = await fetch(`/api/backend${path}`, options);
    if (response.status === 401 && !path.startsWith("/auth/")) {
      refreshPromise ??= fetch("/api/backend/auth/refresh", {
        method: "POST",
      }).finally(() => {
        refreshPromise = null;
      });
      const refreshed = await refreshPromise;
      if (refreshed.ok)
        response = await fetch(`/api/backend${path}`, {
          ...options,
          signal: signal ?? AbortSignal.timeout(180_000),
        });
      else {
        throw new ApiError(401, "Session expirée. Reconnectez-vous.");
      }
    }
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError(
      0,
      "Service indisponible. Réessayez dans quelques instants.",
    );
  }
  if (!response.ok) {
    let message =
      "L’action a échoué. Vérifiez les informations puis réessayez.";
    try {
      const error = await response.json();
      if (typeof error.detail === "string") message = error.detail;
    } catch {
      /* generic error */
    }
    throw new ApiError(response.status, message);
  }
  return response.status === 204
    ? (undefined as T)
    : (response.json() as Promise<T>);
}
export const apiGet = <T>(path: string) => apiRequest<T>(path);
