/**
 * Only NEXT_PUBLIC_-prefixed vars are ever read here -- these are bundled
 * into client JS by Next.js, so nothing secret may live behind this file.
 * See ../.env.example.
 */
export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
