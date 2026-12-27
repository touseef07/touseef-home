import Link from 'next/link';
import { CategoryArt } from '@/components/CategoryArt';
import { ProductCard } from '@/components/ProductCard';
import { titleCase } from '@/lib/format';
import { getCategories, getProducts } from '@/lib/shop';

export const dynamic = 'force-dynamic';

const FEATURED = ['ravi-dinner-set-6', 'table-lamp-brass', 'blue-vase-30', 'khes-throw'];

export default async function HomePage() {
  const [categories, products] = await Promise.all([getCategories(), getProducts()]);
  const featured = FEATURED.flatMap((id) => products.find((product) => product.id === id) ?? []);
  return (
    <>
      <section className="hero">
        <h1>Homeware for a Lahore home</h1>
        <p>
          Tell the shop assistant what you need in your own words, in English, Urdu or Roman Urdu. It searches
          the shop and checks the policies for you.
        </p>
        <Link className="button" href="/products">See all products</Link>
      </section>
      <section aria-labelledby="categories">
        <h2 id="categories">Shop by category</h2>
        <ul className="category-grid">
          {categories.map(({ category, contains }) => (
            <li key={category}>
              <Link href={`/products?category=${category}`}>
                <CategoryArt category={category} />
                <strong>{titleCase(category)}</strong>
                <span className="muted">{contains}</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>
      <section aria-labelledby="featured">
        <h2 id="featured">A few favourites</h2>
        <ul className="grid">{featured.map((product) => <ProductCard key={product.id} product={product} />)}</ul>
      </section>
    </>
  );
}
