import { LOCAL_CONNECT_SOURCES } from '@tensorpass/aiconnect/local-connection';
import type { NextConfig } from 'next';

// The only addresses the page may send data to: this site, and the two sign-in services of AI Connect.
const connectSources = [
  "'self'", 'https://openrouter.ai', 'https://plan.tensorpass.app', ...LOCAL_CONNECT_SOURCES,
];

const securityHeaders = [
  {
    key: 'Content-Security-Policy',
    value: `connect-src ${connectSources.join(' ')}; object-src 'none'; base-uri 'self'; `
      + "form-action 'self'; frame-ancestors 'none'",
  },
  { key: 'X-Content-Type-Options', value: 'nosniff' },
  { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
];

const config: NextConfig = {
  poweredByHeader: false,
  headers: async () => [{ source: '/(.*)', headers: securityHeaders }],
};

export default config;
