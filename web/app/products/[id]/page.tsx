import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import { CategoryArt } from '@/components/CategoryArt';
import { rupees, titleCase } from '@/lib/format';
import { getProduct } from '@/lib/shop';

export async function generateMetadata({ params }: PageProps<'/products/[id]'>): Promise<Metadata> {
  const product = await getProduct((await params).id);
  return product ? { title: product.name, description: product.summary } : {};
}

export default async function ProductPage({ params }: PageProps<'/products/[id]'>) {
  const product = await getProduct((await params).id);
  if (!product) {
    notFound();
  }
  const details = [
    ['Size', product.size],
    ['Material', product.material],
    ['Colour', product.colour],
    ...(product.serves ? [['Serves', `${product.serves} people`]] : []),
    ['Stock', product.stock ? `${product.stock} available` : 'Sold out'],
  ];
  return (
    <>
      <nav className="breadcrumb" aria-label="Breadcrumb">
        <Link href="/products">Products</Link>
        <span aria-hidden="true">/</span>
        <Link href={`/products?category=${product.category}`}>{titleCase(product.category)}</Link>
      </nav>
      <article className="product">
        <CategoryArt category={product.category} />
        <div>
          <h1>{product.name}</h1>
          <p className="price">{rupees(product.price_pkr)}</p>
          <p>{product.summary}</p>
          <dl>
            {details.map(([label, value]) => (
              <div key={label}><dt>{label}</dt><dd>{value}</dd></div>
            ))}
          </dl>
          <p><Link href="/policies">Delivery, returns and warranty</Link></p>
        </div>
      </article>
    </>
  );
}
