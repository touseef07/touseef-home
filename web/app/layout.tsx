import type { Metadata, Viewport } from 'next';
import Link from 'next/link';
import type { ReactNode } from 'react';
import { LazyAssistant } from '@/components/LazyAssistant';
import './globals.css';

export const metadata: Metadata = {
  title: { default: 'Touseef Home (demo shop)', template: '%s | Touseef Home (demo shop)' },
  description: 'A fictional Lahore homeware shop with an AI shopping assistant. Nothing here is for sale.',
  robots: { index: false },
};

export const viewport: Viewport = { themeColor: '#14304f' };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <a className="skip" href="#content">Skip to content</a>
        <p className="demo-banner">Demo shop, not a real business. Products and prices are fictional, and nothing is for sale.</p>
        <header className="site-header">
          <Link className="logo" href="/">Touseef Home</Link>
          <nav aria-label="Main">
            <Link href="/products">Products</Link>
            <Link href="/policies">Delivery and returns</Link>
          </nav>
        </header>
        <main id="content">{children}</main>
        <footer className="site-footer">
          <p>Touseef Home is a demo by Touseef Ahmad, built with AI Connect. It is not a real shop.</p>
        </footer>
        <LazyAssistant />
      </body>
    </html>
  );
}
