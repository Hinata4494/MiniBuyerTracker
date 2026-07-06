import { getAllProducts, getLatestRun, getNewProducts, isDbAvailable } from "@/lib/db";
import ProductCard from "@/components/ProductCard";
import LastChecked from "@/components/LastChecked";

export default function Home() {
  if (!isDbAvailable()) {
    return (
      <main className="mx-auto max-w-5xl px-6 py-16 text-center">
        <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
          MiniBuyerTracker
        </h1>
        <p className="mt-4 text-neutral-600 dark:text-neutral-400">
          No data yet. Run <code className="rounded bg-neutral-100 px-1.5 py-0.5 dark:bg-neutral-800">python -m crawler</code> from
          the repo root to fetch the current Miniverse catalog from Target.
        </p>
      </main>
    );
  }

  const latestRun = getLatestRun();
  const newProducts = latestRun ? getNewProducts(latestRun.id) : [];
  const allProducts = getAllProducts();
  const newTcins = new Set(newProducts.map((p) => p.tcin));

  return (
    <main className="mx-auto max-w-6xl px-6 py-10">
      <header className="mb-8">
        <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
          MiniBuyerTracker
        </h1>
        <p className="mt-1 text-neutral-600 dark:text-neutral-400">
          Tracking MGA&apos;s Miniverse products on Target.com
        </p>
        <div className="mt-2">
          <LastChecked run={latestRun} />
        </div>
      </header>

      <section className="mb-10">
        <h2 className="mb-4 text-lg font-semibold text-neutral-900 dark:text-neutral-100">
          New Since Last Check
        </h2>
        {newProducts.length === 0 ? (
          <p className="text-sm text-neutral-500 dark:text-neutral-400">
            No new Miniverse products detected yet.
          </p>
        ) : (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
            {newProducts.map((product) => (
              <ProductCard key={product.tcin} product={product} isNew />
            ))}
          </div>
        )}
      </section>

      <section>
        <h2 className="mb-4 text-lg font-semibold text-neutral-900 dark:text-neutral-100">
          All Tracked Products ({allProducts.length})
        </h2>
        {allProducts.length === 0 ? (
          <p className="text-sm text-neutral-500 dark:text-neutral-400">No products tracked yet.</p>
        ) : (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
            {allProducts.map((product) => (
              <ProductCard key={product.tcin} product={product} isNew={newTcins.has(product.tcin)} />
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
