import 'server-only';
import type { RelaySettings } from './relay.ts';

export function serverSettings(): RelaySettings {
  return {
    backendUrl: (process.env.BACKEND_URL ?? 'http://127.0.0.1:8000').replace(/\/$/, ''),
    secret: process.env.RELAY_SECRET ?? '',
    onVercel: process.env.VERCEL === '1',
  };
}
