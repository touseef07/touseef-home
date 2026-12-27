import Link from 'next/link';
import { rupees } from '@/lib/format';
import type { Product } from '@/lib/shop';
import { CategoryArt } from './CategoryArt';

export function ProductCard({ product }: { product: Product }) {
  return (
    <li className="card">
      <CategoryArt category={product.category} />
      <h3><Link href={`/products/${product.id}`}>{product.name}</Link></h3>
      <p className="muted">{product.size}</p>
      <p className="price">
        {rupees(product.price_pkr)}
        {product.stock === 0 ? <span className="sold-out">Sold out</span> : null}
      </p>
    </li>
  );
}
