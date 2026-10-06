import assert from "node:assert/strict";
import { test } from "node:test";
import { isPredictionRequest, isPredictionResponse, errorMessage } from "../lib/prediction";
import { POST } from "../app/api/predict/route";

const payload = {
  commune_code: "78646", property_type: "apartment", built_area_m2: 72, main_rooms: 3,
  area_basis: "dvf_built", transaction_scope: "single_dwelling_full_ownership",
};
const prediction = {
  status: "experimental", currency: "EUR", model_version: "test", data_version: "test",
  scenarios: [
    { dependency_recorded: false, label: "Sans dépendance enregistrée dans DVF", estimated_transaction_price_eur: 200000 },
    { dependency_recorded: true, label: "Avec dépendance enregistrée dans DVF", estimated_transaction_price_eur: 180000 },
  ], notices: ["Experimental", "Not a confidence interval"],
};
const request = (value: unknown = payload) => new Request("http://127.0.0.1:3001/api/predict", {
  method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(value),
});

test("strict request: required acknowledgements, finite numbers, exact fields and types", () => {
  assert.ok(isPredictionRequest(payload));
  for (const change of [
    { built_area_m2: 0 }, { built_area_m2: Infinity }, { built_area_m2: "72" },
    { main_rooms: 2.5 }, { main_rooms: true }, { main_rooms: Number.MAX_SAFE_INTEGER + 1 },
    { commune_code: "78000\n" }, { commune_code: "75001" },
    { property_type: ["apartment"] }, { area_basis: "habitable" },
    { transaction_scope: "partial" }, { listed_price: 200000 },
  ]) assert.equal(isPredictionRequest({ ...payload, ...change }), false);
  for (const key of Object.keys(payload)) {
    const copy: Record<string, unknown> = { ...payload };
    delete copy[key];
    assert.equal(isPredictionRequest(copy), false);
  }
});

test("responses must contain two ordered scenarios, finite prices and notices", () => {
  assert.ok(isPredictionResponse(prediction));
  assert.equal(isPredictionResponse({ ...prediction, scenarios: [...prediction.scenarios].reverse() }), false);
  assert.equal(isPredictionResponse({ ...prediction, scenarios: prediction.scenarios.slice(0, 1) }), false);
  assert.equal(isPredictionResponse({ ...prediction, notices: [] }), false);
  assert.equal(isPredictionResponse({ ...prediction, currency: "USD" }), false);
  assert.equal(isPredictionResponse({ ...prediction, scenarios: prediction.scenarios.map(s => ({ ...s, estimated_transaction_price_eur: NaN })) }), false);
});

test("known refusals are actionable and unknown failures do not echo internal errors", () => {
  assert.equal(errorMessage("area_outside_training_support").title, "Bien non couvert");
  assert.equal(errorMessage("model_unavailable").retry, true);
  assert.equal(errorMessage("__proto__").retry, true);
  assert.ok(!errorMessage("/private/model/path").body.includes("/private"));
});

test("proxy passes the exact payload and preserves descending scenario prices", async (t) => {
  t.mock.method(globalThis, "fetch", async (url: URL, options: RequestInit) => {
    assert.equal(url.pathname, "/predict");
    assert.deepEqual(JSON.parse(String(options.body)), payload);
    assert.equal(options.cache, "no-store");
    assert.ok(options.signal);
    return Response.json(prediction);
  });
  const response = await POST(new Request("http://localhost:3001/api/predict", {
    method: "POST", headers: { "Content-Type": "application/json", Origin: "http://127.0.0.1:3001" },
    body: JSON.stringify(payload),
  }));
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("cache-control"), "no-store");
  assert.deepEqual(await response.json(), prediction);
});

test("proxy refuses invalid input before making a backend request", async (t) => {
  const fetch = t.mock.method(globalThis, "fetch", async () => { throw Error("Must not be called"); });
  assert.equal((await POST(request({ ...payload, listed_price: 200000 }))).status, 422);
  assert.equal((await POST(new Request("http://127.0.0.1:3001/api/predict", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: "{broken",
  }))).status, 400);
  assert.equal((await POST(new Request("http://127.0.0.1:3001/api/predict", {
    method: "POST", headers: { "Content-Type": "application/json", Origin: "https://elsewhere.example" }, body: JSON.stringify(payload),
  }))).status, 403);
  assert.equal(fetch.mock.callCount(), 0);
});

test("proxy returns known 422 reasons without exposing other backend fields", async (t) => {
  t.mock.method(globalThis, "fetch", async () => Response.json({
    detail: { code: "rooms_outside_training_support", path: "/private/path" },
  }, { status: 422 }));
  const response = await POST(request());
  assert.equal(response.status, 422);
  assert.deepEqual(await response.json(), { detail: { code: "rooms_outside_training_support" } });
});

test("backend outage, timeout, invalid JSON or invalid prices become a safe 503", async (t) => {
  const failures = [
    async () => { throw new DOMException("private network detail", "TimeoutError"); },
    async () => new Response("private traceback", { status: 500 }),
    async () => Response.json({ detail: { code: "private_error" } }, { status: 422 }),
    async () => Response.json({ ...prediction, scenarios: [] }),
  ];
  for (const failure of failures) {
    t.mock.method(globalThis, "fetch", failure);
    const response = await POST(request());
    assert.equal(response.status, 503);
    assert.deepEqual(await response.json(), { detail: { code: "service_unavailable" } });
    t.mock.restoreAll();
  }
});
