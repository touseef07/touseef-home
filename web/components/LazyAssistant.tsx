'use client';

import dynamic from 'next/dynamic';
import { usePathname } from 'next/navigation';

// The chat runs only in the browser, so it loads after the page and never slows the page down.
const ShopAssistant = dynamic(() => import('./ShopAssistant'), { ssr: false });

export function LazyAssistant() {
  // The sign-in window returns to this page, which should do nothing else.
  return usePathname() === '/aiconnect/callback' ? null : <ShopAssistant />;
}
