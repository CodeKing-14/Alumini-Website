const DEFAULT_PROD_API_URL = "https://alumini-website-ajtz.onrender.com";
const envApiBase = (import.meta.env.VITE_API_BASE_URL || "").trim();

const rawApiBase = (
  import.meta.env.PROD
    ? envApiBase && envApiBase !== "/api"
      ? envApiBase
      : DEFAULT_PROD_API_URL
    : envApiBase || "/api"
).trim();

const normalized = rawApiBase.replace(/\/+$/, "");
const isRelativeApiOnly = normalized === "/api" || normalized === "";

/** Base URL for API routes (supports "/api", "https://host", or "https://host/api"). */
export const API_BASE_URL = isRelativeApiOnly
  ? "/api"
  : normalized.endsWith("/api")
    ? normalized
    : `${normalized}/api`;

/** Origin of the backend server for resolving relative "/static/..." assets in cross-origin deployments. */
export const BACKEND_ORIGIN = isRelativeApiOnly
  ? ""
  : normalized.endsWith("/api")
    ? normalized.slice(0, -4)
    : normalized;

/** Build an API URL from a route path (with or without leading slash, without "/api" prefix). */
export function apiUrl(path: string): string {
  const cleanPath = path.startsWith("/") ? path : `/${path}`;
  return `${API_BASE_URL}${cleanPath}`;
}

/** Resolve backend-served "/static/..." paths against BACKEND_ORIGIN while leaving absolute/data URLs unchanged. */
export function resolveAssetUrl(url?: string | null): string {
  if (!url) return "";
  if (url.startsWith("/static/") && BACKEND_ORIGIN) {
    return `${BACKEND_ORIGIN}${url}`;
  }
  return url;
}
