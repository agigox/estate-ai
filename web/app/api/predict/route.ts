import { errorCode, isPredictionRequest, isPredictionResponse, refusalCodes } from "../../../lib/prediction";

export const runtime = "nodejs";

function failure(code: string, status: number) {
  return Response.json({ detail: { code } }, { status, headers: { "Cache-Control": "no-store" } });
}

export async function POST(request: Request) {
  // The backend address comes from server configuration, never from the client.
  if (!request.headers.get("content-type")?.includes("application/json")) {
    return failure("invalid_input", 415);
  }
  const origin = request.headers.get("origin");
  // Next may normalize request.url to localhost internally. Compare against the
  // configured browser origin, not that internal URL or client-forwarded headers.
  const appOrigin = process.env.APP_ORIGIN || "http://127.0.0.1:3001";
  if (origin && origin !== appOrigin) return failure("invalid_input", 403);

  let payload: unknown;
  try {
    const text = await request.text();
    if (text.length > 2048) return failure("invalid_input", 413);
    payload = JSON.parse(text);
  } catch {
    return failure("invalid_input", 400);
  }
  if (!isPredictionRequest(payload)) return failure("invalid_input", 422);

  try {
    const response = await fetch(new URL("/predict", process.env.API_BASE_URL || "http://127.0.0.1:8000"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      cache: "no-store",
      signal: AbortSignal.timeout(10_000),
      redirect: "error",
    });
    const body: unknown = await response.json();
    if (response.status === 422 && refusalCodes.some((code) => code === errorCode(body))) {
      return failure(errorCode(body), 422);
    }
    if (!response.ok || !isPredictionResponse(body)) return failure("service_unavailable", 503);
    return Response.json(body, { headers: { "Cache-Control": "no-store" } });
  } catch {
    // Network errors, timeouts and invalid backend responses never become prices.
    return failure("service_unavailable", 503);
  }
}
