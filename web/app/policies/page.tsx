import type { Metadata } from 'next';
import { getPolicies } from '@/lib/shop';

export const metadata: Metadata = { title: 'Delivery and returns' };
export const dynamic = 'force-dynamic';

export default async function PoliciesPage() {
  const policies = await getPolicies();
  return (
    <div className="reading">
      <h1>Delivery, returns and other policies</h1>
      <p className="muted">The assistant answers from this same text, so both always say the same thing.</p>
      {policies.map((policy) => (
        <section key={policy.id} id={policy.id}>
          <h2>{policy.title}</h2>
          <p>{policy.text}</p>
        </section>
      ))}
    </div>
  );
}
