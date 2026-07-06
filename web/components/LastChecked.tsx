import type { CrawlRun } from "@/lib/db";

export default function LastChecked({ run }: { run: CrawlRun | null }) {
  if (!run || !run.finished_at) {
    return <p className="text-sm text-neutral-500 dark:text-neutral-400">No successful crawl runs yet.</p>;
  }

  const finished = new Date(run.finished_at).toLocaleString("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  });

  return (
    <p className="text-sm text-neutral-500 dark:text-neutral-400">
      Last checked {finished} &middot; {run.products_seen} products tracked
    </p>
  );
}
