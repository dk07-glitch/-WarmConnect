import { test } from "node:test";
import assert from "node:assert/strict";
import { createApiClient, cloudMode } from "./api.js";
import { addDonation, addRequest, getDashboardStats } from "./storage.js";

test("production/default mode never automatically uses AWS", () => {
  assert.equal(cloudMode, false);
});

test("private API client handles server responses and error codes", async () => {
  let called;
  const api = createApiClient("http://127.0.0.1:8787", async (url, options) => {
    called = { url, options };
    return new Response(JSON.stringify({ success: true, data: { id: "test-id" } }), { status: 201 });
  });
  assert.equal((await api("/donations", "POST", { quantity: 1 })).id, "test-id");
  assert.equal(called.url, "http://127.0.0.1:8787/donations");
  assert.equal(called.options.credentials, "omit");
  assert.equal(called.options.body, '{"quantity":1}');
  const failedApi = createApiClient("http://127.0.0.1:8787", async () =>
    new Response(JSON.stringify({ success: false, message: "Invalid" }), { status: 400 }));
  await assert.rejects(failedApi("/requests"), /Invalid/);
});

test("existing local mode still stores donations and requests", async () => {
  const values = new Map();
  Object.defineProperty(globalThis, "localStorage", {
    configurable: true,
    value: { getItem: key => values.get(key), setItem: (key, value) => values.set(key, value) },
  });
  await addDonation({ quantity: "6" });
  await addRequest({ requiredQuantity: "10", availableStock: "2", beneficiaries: "3",
    urgency: "Critical", organization: "Demo" });
  assert.equal(getDashboardStats().totalItems, 6);
  assert.equal(getDashboardStats().totalShortage, 8);
  assert.equal(getDashboardStats().criticalRequests, 1);
});

test("hosted client sends a bearer access token, and does not call API without a session", async () => {
  let seen = null;
  const request = async (_, options) => {
    seen = options;
    return new Response(JSON.stringify({ success: true, data: [] }), { status: 200 });
  };
  const authenticated = createApiClient("https://example.test", request, () => "test-access-token");
  await authenticated("/dashboard");
  assert.equal(seen.headers.Authorization, "Bearer test-access-token");
  assert.equal(seen.credentials, "omit");
  seen = null;
  await assert.rejects(createApiClient("https://example.test", request, () => null)("/dashboard"), /session unavailable/i);
  assert.equal(seen, null);
});
