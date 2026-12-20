// Never embed AWS credentials in Vite.
import { hostedMode, hostedApiUrl, getAccessToken } from "./hostedAuth.js";
export const cloudMode = hostedMode || (import.meta.env?.DEV === true &&
  import.meta.env?.VITE_CLOUD_MODE === "private");

export function createApiClient(base = "http://127.0.0.1:8787", request = fetch, tokenProvider = null) {
  return async function api(path, method = "GET", data) {
    const token = tokenProvider?.();
    if (tokenProvider && !token) throw new Error("Session expired. Please sign in again.");
    const response = await request(base + path, {
      method,
      headers: { ...(token ? { Authorization: "Bearer " + token } : {}), ...(data === undefined ? {} : { "Content-Type": "application/json" }) },
      ...(data === undefined ? {} : {
        body: JSON.stringify(data),
      }),
      credentials: "omit",
      signal: AbortSignal.timeout(20000),
    });
    let payload;
    try { payload = await response.json(); }
    catch { throw new Error("Invalid backend response"); }
    if (!response.ok || payload.success !== true) {
      throw new Error(payload.message || "Cloud request failed");
    }
    return payload.data;
  };
}
export const api = hostedMode ? createApiClient(hostedApiUrl, fetch, getAccessToken) : createApiClient();
