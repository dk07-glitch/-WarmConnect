// Public Cognito app configuration, never AWS credentials.
export const hostedMode = import.meta.env?.VITE_CLOUD_MODE === "hosted";
const domain = import.meta.env?.VITE_COGNITO_DOMAIN;
const client = import.meta.env?.VITE_COGNITO_CLIENT_ID;
export const hostedApiUrl = import.meta.env?.VITE_API_URL;
const key = "warmconnect.hosted.session";
const flowKey = "warmconnect.hosted.oauth";
const callback = () => window.location.origin + "/";
const encode = (bytes) => btoa(String.fromCharCode(...bytes)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const random = () => encode(crypto.getRandomValues(new Uint8Array(32)));
export function getAccessToken() {
  if (!hostedMode) return null;
  try {
    const saved = JSON.parse(sessionStorage.getItem(key) || "null");
    if (saved && typeof saved.token === "string" && saved.expires > Date.now() + 5000) return saved.token;
  } catch { /* invalid session */ }
  sessionStorage.removeItem(key);
  return null;
}
export async function signIn(next = "home", signup = false) {
  const state = random(), verifier = random();
  const challenge = encode(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(verifier))));
  sessionStorage.setItem(flowKey, JSON.stringify({ state, verifier, next }));
  const query = new URLSearchParams({ response_type: "code", client_id: client,
    redirect_uri: callback(), scope: "openid email", state, code_challenge_method: "S256", code_challenge: challenge });
  window.location.assign(domain + (signup ? "/signup?" : "/oauth2/authorize?") + query);
}
export function signOut() {
  sessionStorage.removeItem(key);
  sessionStorage.removeItem(flowKey);
  window.location.assign(domain + "/logout?" + new URLSearchParams({ client_id: client, logout_uri: callback() }));
}
let completion;
export function finishSignIn() {
  if (!hostedMode) return Promise.resolve(null);
  if (completion) return completion;
  completion = (async () => {
    const params = new URLSearchParams(window.location.search);
    if (!params.has("code") && !params.has("error")) return null;
    window.history.replaceState(null, "", callback());
    const saved = JSON.parse(sessionStorage.getItem(flowKey) || "null");
    sessionStorage.removeItem(flowKey);
    if (!saved || params.get("state") !== saved.state || !params.has("code")) throw new Error("Sign-in was not completed. Please try again.");
    const result = await fetch(domain + "/oauth2/token", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({ grant_type: "authorization_code", client_id: client,
        redirect_uri: callback(), code: params.get("code"), code_verifier: saved.verifier }), credentials: "omit",
      signal: AbortSignal.timeout(15000) });
    const data = await result.json();
    if (!result.ok || typeof data.access_token !== "string" || !Number.isFinite(data.expires_in)) throw new Error("Sign-in could not be completed. Please retry.");
    sessionStorage.setItem(key, JSON.stringify({ token: data.access_token, expires: Date.now() + data.expires_in * 1000 }));
    return ["home", "donate", "request", "dashboard", "matching"].includes(saved.next) ? saved.next : "home";
  })();
  return completion;
}
