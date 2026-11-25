// Forwards Instagram webhook calls from /reels/webhook to a private intake server.
// The destination comes from the REELS_WEBHOOK_URL environment variable (set in
// the Vercel dashboard), so no private hostname appears in this public repo.
//
// The body is forwarded byte-for-byte: Meta signs the raw body, and the intake
// server rejects anything whose X-Hub-Signature-256 no longer matches.

const MAX_BODY_BYTES = 1024 * 1024;
const TIMEOUT_MS = 10_000;
const FORWARDED_HEADERS = ["content-type", "x-hub-signature-256"];

function reply(status, body = "") {
  return new Response(body, { status, headers: { "content-type": "text/plain" } });
}

async function forward(request) {
  const origin = process.env.REELS_WEBHOOK_URL;
  if (!origin) return reply(503);

  const headers = {};
  for (const name of FORWARDED_HEADERS) {
    const value = request.headers.get(name);
    if (value !== null) headers[name] = value;
  }

  let body;
  if (request.method === "POST") {
    body = await request.arrayBuffer();
    if (body.byteLength > MAX_BODY_BYTES) return reply(413);
  }

  try {
    const upstream = await fetch(origin + new URL(request.url).search, {
      method: request.method,
      headers,
      body,
      redirect: "manual",
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    return new Response(await upstream.arrayBuffer(), {
      status: upstream.status,
      headers: { "content-type": upstream.headers.get("content-type") ?? "text/plain" },
    });
  } catch {
    return reply(502);
  }
}

export const GET = forward;
export const POST = forward;
