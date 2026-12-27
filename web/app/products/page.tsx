import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { ProductCard } from '@/components/ProductCard';
import { titleCase } from '@/lib/format';
import { getCategories, getProducts } from '@/lib/shop';

export const metadata: Metadata = { title: 'Products' };

export default async function ProductsPage({ searchParams }: PageProps<'/products'>) {
  const { category } = await searchParams;
  const categories = await getCategories();
  const chosen = categories.find((entry) => entry.category === category);
  if (category !== undefined && !chosen) {
    notFound();
  }
  const products = await getProducts(chosen?.category);
  return (
    <>
      <h1>{chosen ? titleCase(chosen.category) : 'All products'}</h1>
      <nav className="filters" aria-label="Categories">
        <Link href="/products" aria-current={chosen ? undefined : 'page'}>All</Link>
        {categories.map((entry) => (
          <Link key={entry.category} href={`/products?category=${entry.category}`}
            aria-current={entry === chosen ? 'page' : undefined}>
            {titleCase(entry.category)}
          </Link>
        ))}
      </nav>
      <p className="muted">{products.length} products</p>
      <ul className="grid">{products.map((product) => <ProductCard key={product.id} product={product} />)}</ul>
    </>
  );
}
