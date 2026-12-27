'use client';

export default function ErrorPage({ reset }: { reset: () => void }) {
  return (
    <div className="reading">
      <h1>The shop is not available right now</h1>
      <p>We could not load the products. Please try again in a moment.</p>
      <button className="button" type="button" onClick={reset}>Try again</button>
    </div>
  );
}
