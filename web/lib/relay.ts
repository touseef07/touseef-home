// Passes the visitor's MCP requests to the private Python server, and streams its answers back.

export interface RelaySettings {
  backendUrl: string;
  secret: string;
  // True on Vercel, which sets the visitor's address itself and overwrites any value a visitor sends.
  onVercel: boolean;
}

const MAX_BODY_BYTES = 16_384;

// The headers an MCP client needs answered. Cookies and everything else stay behind.
const REQUEST_HEADERS = [
  'accept', 'content-type', 'mcp-protocol-version', 'mcp-session-id', 'mcp-method', 'mcp-name',
];
const RESPONSE_HEADERS = ['content-type', 'mcp-session-id', 'retry-after', 'allow'];

const refuse = (status: number, error: string, headers: Record<string, string> = {}) =>
  Response.json({ error }, { status, headers });

function pick(from: Headers, names: string[]): Headers {
  const picked = new Headers();
  for (const name of names) {
    const value = from.get(name);
    if (value !== null) {
      picked.set(name, value);
    }
  }
  return picked;
}

// Reads the body and stops as soon as it is too large. Returns null then.
async function readBody(request: Request): Promise<Uint8Array<ArrayBuffer> | null> {
  if (!request.body) {
    return new Uint8Array();
  }
  const chunks: Uint8Array[] = [];
  const reader = request.body.getReader();
  let size = 0;
  for (let part = await reader.read(); !part.done; part = await reader.read()) {
    size += part.value.byteLength;
    if (size > MAX_BODY_BYTES) {
      await reader.cancel();
      return null;
    }
    chunks.push(part.value);
  }
  const body = new Uint8Array(size);
  let offset = 0;
  for (const chunk of chunks) {
    body.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return body;
}

export async function relayMcp(request: Request, settings: RelaySettings): Promise<Response> {
  if (request.method !== 'POST') {
    return refuse(405, 'Use POST.', { allow: 'POST' });
  }
  const body = await readBody(request);
  if (!body) {
    return refuse(413, 'The request is too large.');
  }

  const headers = pick(request.headers, REQUEST_HEADERS);
  headers.set('x-relay-secret', settings.secret);
  const address = settings.onVercel ? request.headers.get('x-vercel-forwarded-for') : null;
  headers.set('x-visitor-address', address ?? 'unknown');

  try {
    const answer = await fetch(`${settings.backendUrl}/mcp`, {
      method: 'POST', headers, body, signal: request.signal, cache: 'no-store', redirect: 'manual',
    });
    // The body is passed on as a stream, so nothing waits for the whole answer.
    const answerHeaders = pick(answer.headers, RESPONSE_HEADERS);
    answerHeaders.set('cache-control', 'no-store');
    answerHeaders.set('x-accel-buffering', 'no');
    return new Response(answer.body, { status: answer.status, headers: answerHeaders });
  } catch {
    return refuse(502, 'The shop data is not available right now.');
  }
}
