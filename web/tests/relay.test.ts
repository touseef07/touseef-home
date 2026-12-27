import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import type { IncomingHttpHeaders, Server } from 'node:http';
import type { AddressInfo } from 'node:net';
import { after, before, beforeEach, test } from 'node:test';
import { setTimeout as wait } from 'node:timers/promises';
import { relayMcp } from '../lib/relay.ts';

// A stand-in for the Python server: it records what it receives, and sends its answer in two parts.
let backend: Server;
let backendUrl = '';
let received: IncomingHttpHeaders[] = [];

before(async () => {
  backend = createServer(async (request, response) => {
    received.push(request.headers);
    response.writeHead(200, { 'content-type': 'text/event-stream', 'set-cookie': 'private=1' });
    response.write('data: first\n\n');
    await wait(300);
    response.end('data: second\n\n');
  });
  await new Promise<void>((ready) => { backend.listen(0, '127.0.0.1', ready); });
  backendUrl = `http://127.0.0.1:${(backend.address() as AddressInfo).port}`;
});
after(() => backend.close());
beforeEach(() => { received = []; });

const post = (headers: Record<string, string> = {}, body = '{}') =>
  new Request('http://shop.test/api/mcp', { method: 'POST', headers, body });
const settings = (onVercel = false) => ({ backendUrl, secret: 'test-secret', onVercel });

test('the answer streams: the first part arrives before the last is written', async () => {
  const started = performance.now();
  const answer = await relayMcp(post(), settings());
  const reader = answer.body!.getReader();
  const first = new TextDecoder().decode((await reader.read()).value);
  assert.equal(first, 'data: first\n\n');
  assert.ok(performance.now() - started < 250);
  await reader.cancel();
});

test('it passes the MCP headers and the secret, and no cookie either way', async () => {
  const answer = await relayMcp(
    post({ 'mcp-method': 'tools/call', 'mcp-name': 'get_product', cookie: 'a=b' }), settings(),
  );
  await answer.text();
  assert.equal(received[0]?.['mcp-method'], 'tools/call');
  assert.equal(received[0]?.['mcp-name'], 'get_product');
  assert.equal(received[0]?.['x-relay-secret'], 'test-secret');
  assert.equal(received[0]?.cookie, undefined);
  assert.equal(answer.headers.get('set-cookie'), null);
});

test('a visitor cannot choose the address or the secret', async () => {
  const forged = {
    'x-visitor-address': '6.6.6.6', 'x-forwarded-for': '6.6.6.6', 'x-relay-secret': 'guess',
    'x-vercel-forwarded-for': '1.2.3.4',
  };
  await (await relayMcp(post(forged), settings(true))).text();
  await (await relayMcp(post(forged), settings(false))).text();
  // On Vercel, x-vercel-forwarded-for is written by Vercel. Elsewhere no header is believed.
  assert.deepEqual(received.map((h) => h['x-visitor-address']), ['1.2.3.4', 'unknown']);
  assert.deepEqual(received.map((h) => h['x-relay-secret']), ['test-secret', 'test-secret']);
});

test('a large body and other methods never reach the server', async () => {
  assert.equal((await relayMcp(post({}, 'x'.repeat(20_000)), settings())).status, 413);
  assert.equal((await relayMcp(new Request('http://shop.test/api/mcp'), settings())).status, 405);
  assert.equal(received.length, 0);
});

test('a server that is down gives a plain 502', async () => {
  const answer = await relayMcp(post(), { ...settings(), backendUrl: 'http://127.0.0.1:1' });
  assert.equal(answer.status, 502);
  assert.doesNotMatch(await answer.text(), /127\.0\.0\.1|ECONN/);
});
