import Link from 'next/link';

export default function NotFound() {
  return (
    <div className="reading">
      <h1>We could not find that page</h1>
      <p>The product may have been removed. <Link href="/products">See all products</Link>.</p>
    </div>
  );
}
