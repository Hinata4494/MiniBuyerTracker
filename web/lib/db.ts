import fs from "node:fs";
import path from "node:path";
import Database from "better-sqlite3";

const DB_PATH = path.resolve(process.cwd(), "..", "data", "minibuyertracker.db");

let db: Database.Database | null = null;

export function isDbAvailable(): boolean {
  return fs.existsSync(DB_PATH);
}

function getDb(): Database.Database {
  if (!db) {
    db = new Database(DB_PATH, { readonly: true, fileMustExist: true });
  }
  return db;
}

export type Product = {
  tcin: string;
  title: string;
  url: string;
  price: number | null;
  image_url: string | null;
  first_seen_at: string;
  last_seen_at: string;
  new_in_run_id: number | null;
};

export type CrawlRun = {
  id: number;
  started_at: string;
  finished_at: string | null;
  products_seen: number | null;
  new_products_count: number | null;
  status: string;
};

export function getLatestRun(): CrawlRun | null {
  const row = getDb()
    .prepare(
      "SELECT * FROM crawl_runs WHERE status = 'success' ORDER BY id DESC LIMIT 1"
    )
    .get() as CrawlRun | undefined;
  return row ?? null;
}

export function getNewProducts(runId: number): Product[] {
  return getDb()
    .prepare(
      "SELECT * FROM products WHERE new_in_run_id = ? ORDER BY first_seen_at DESC"
    )
    .all(runId) as Product[];
}

export function getAllProducts(): Product[] {
  return getDb()
    .prepare("SELECT * FROM products ORDER BY first_seen_at DESC")
    .all() as Product[];
}
