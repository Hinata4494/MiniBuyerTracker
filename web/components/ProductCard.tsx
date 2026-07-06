import type { Product } from "@/lib/db";

function formatPrice(price: number | null): string {
  if (price === null) return "Price unavailable";
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(price);
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export default function ProductCard({ product, isNew }: { product: Product; isNew: boolean }) {
  return (
    <div className="flex flex-col rounded-lg border border-neutral-200 bg-white p-4 shadow-sm dark:border-neutral-800 dark:bg-neutral-900">
      <div className="relative mb-3 aspect-square w-full overflow-hidden rounded-md bg-neutral-100 dark:bg-neutral-800">
        {product.image_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={product.image_url}
            alt={product.title}
            className="h-full w-full object-contain"
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-sm text-neutral-400">
            No image
          </div>
        )}
        {isNew && (
          <span className="absolute left-2 top-2 rounded-full bg-emerald-600 px-2 py-0.5 text-xs font-semibold text-white">
            NEW
          </span>
        )}
      </div>
      <h3 className="line-clamp-2 text-sm font-medium text-neutral-900 dark:text-neutral-100">
        {product.title}
      </h3>
      <p className="mt-1 text-sm font-semibold text-neutral-700 dark:text-neutral-300">
        {formatPrice(product.price)}
      </p>
      <p className="mt-1 text-xs text-neutral-500 dark:text-neutral-400">
        First seen {formatDate(product.first_seen_at)}
      </p>
      <a
        href={product.url}
        target="_blank"
        rel="noopener noreferrer"
        className="mt-3 inline-block text-sm font-medium text-red-600 hover:underline dark:text-red-400"
      >
        View on Target &#8599;
      </a>
    </div>
  );
}
