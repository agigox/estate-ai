import { isDocumentRequest, isDocumentAnswer } from "../../../../lib/documents";
import { errorCode } from "../../../../lib/prediction";

export const runtime = "nodejs";
const failure = (code: string, status: number) => Response.json(
  { detail: { code } }, { status, headers: { "Cache-Control": "no-store" } },
);

export async function POST(request: Request) {
  if (!request.headers.get("content-type")?.includes("application/json")) return failure("invalid_input", 415);
  const origin = request.headers.get("origin");
  if (origin && origin !== (process.env.APP_ORIGIN || "http://127.0.0.1:3001")) return failure("invalid_input", 403);
  let payload: unknown;
  try {
    const text = await request.text();
    if (text.length > 16000) return failure("invalid_input", 413);
    payload = JSON.parse(text);
  } catch { return failure("invalid_input", 400); }
  if (!isDocumentRequest(payload)) return failure("invalid_input", 422);

  try {
    const upstream = await fetch(new URL("/documents/ask", process.env.API_BASE_URL || "http://127.0.0.1:8000"), {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload), cache: "no-store", redirect: "error",
      // Allow the local generation client's 120-second timeout to finish first.
      signal: AbortSignal.timeout(130_000),
    });
    const body: unknown = await upstream.json();
    const code = errorCode(body);
    if (upstream.status === 422 && ["invalid_input", "unknown_document"].includes(code)) return failure(code, 422);
    if (upstream.status === 503 && code === "document_unavailable") return failure(code, 503);
    if (!upstream.ok || !isDocumentAnswer(body, payload.filename)) return failure("document_assistant_unavailable", 503);
    return Response.json(body, { headers: { "Cache-Control": "no-store" } });
  } catch { return failure("document_assistant_unavailable", 503); }
}
