import assert from "node:assert/strict";
import { test } from "node:test";
import { documents, isDocumentRequest, isDocumentAnswer, missingInformation } from "../lib/documents";
import { POST } from "../app/api/documents/ask/route";

const filename = documents[0].filename;
const payload = { filename, question: "Combien de chambres ?" };
const answer = { answer: "2 chambres", retrieved_passages: [{ filename, page: 1, text: "Il comprend 2 chambres." }] };
const request = (value: unknown = payload) => new Request("http://localhost/api/documents/ask", {
  method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(value),
});

test("document request rejects whitespace, unknown files, extra fields and long questions", () => {
  assert.ok(isDocumentRequest(payload));
  for (const change of [{ question: " " }, { question: 3 }, { question: "a".repeat(1001) },
    { filename: "../secret.pdf" }, { filename: null }, { other: true }]) {
    assert.equal(isDocumentRequest({ ...payload, ...change }), false);
  }
});

test("answers require selected-file evidence or an explicit abstention", () => {
  assert.ok(isDocumentAnswer(answer, filename));
  assert.ok(isDocumentAnswer({ answer: missingInformation, retrieved_passages: [] }, filename));
  assert.equal(isDocumentAnswer({ ...answer, retrieved_passages: [] }, filename), false);
  assert.equal(isDocumentAnswer(answer, documents[1].filename), false);
  for (const page of [0, 1.5, "1", NaN]) {
    assert.equal(isDocumentAnswer({ ...answer, retrieved_passages: [{ ...answer.retrieved_passages[0], page }] }, filename), false);
  }
});

test("proxy forwards exact question and filename and returns evidence without caching", async t => {
  t.mock.method(globalThis, "fetch", async (url: URL, options: RequestInit) => {
    assert.equal(url.pathname, "/documents/ask");
    assert.deepEqual(JSON.parse(String(options.body)), payload);
    assert.equal(options.cache, "no-store");
    assert.ok(options.signal);
    return Response.json(answer);
  });
  const response = await POST(request());
  assert.equal(response.status, 200);
  assert.equal(response.headers.get("cache-control"), "no-store");
  assert.deepEqual(await response.json(), answer);
});

test("proxy refuses invalid and cross-origin requests before backend access", async t => {
  const fetch = t.mock.method(globalThis, "fetch", async () => { throw Error("unexpected"); });
  assert.equal((await POST(request({ ...payload, question: " " }))).status, 422);
  const external = request();
  external.headers.set("origin", "https://other.example");
  assert.equal((await POST(external)).status, 403);
  assert.equal(fetch.mock.callCount(), 0);
});

test("proxy sanitizes outages and rejects evidence from another property", async t => {
  for (const implementation of [
    async () => { throw Error("private server path"); },
    async () => new Response("traceback", { status: 500 }),
    async () => Response.json({ ...answer, retrieved_passages: [{ ...answer.retrieved_passages[0], filename: documents[1].filename }] }),
    async () => Response.json({ answer: null }),
  ]) {
    t.mock.method(globalThis, "fetch", implementation);
    const response = await POST(request());
    assert.equal(response.status, 503);
    assert.deepEqual(await response.json(), { detail: { code: "document_assistant_unavailable" } });
    t.mock.restoreAll();
  }
});

test("proxy preserves documented errors without backend diagnostics", async t => {
  for (const [status, code] of [[422, "unknown_document"], [503, "document_unavailable"]] as const) {
    t.mock.method(globalThis, "fetch", async () => Response.json({ detail: { code, private: "secret" } }, { status }));
    const response = await POST(request());
    assert.equal(response.status, status);
    assert.deepEqual(await response.json(), { detail: { code } });
    t.mock.restoreAll();
  }
});
