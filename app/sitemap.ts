import type { MetadataRoute } from "next";
import { getSiteUrl } from "@/lib/seo";
import { listTextes } from "@/lib/textes-service";

const LOCALES = ["fr", "en"] as const;

const STATIC_PATHS = [
  { path: "", priority: 1.0 },
  { path: "/a-propos", priority: 0.8 },
  { path: "/chatbot", priority: 0.7 },
  { path: "/recherche", priority: 0.7 },
  { path: "/veille", priority: 0.6 },
  { path: "/textes", priority: 0.6 },
  { path: "/mentions-legales", priority: 0.3 },
  { path: "/cgu", priority: 0.3 },
] as const;

export const revalidate = 3600; // 1h

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const base = getSiteUrl();
  const now = new Date();
  const entries: MetadataRoute.Sitemap = [];

  // Pages statiques × locales
  for (const locale of LOCALES) {
    for (const { path, priority } of STATIC_PATHS) {
      entries.push({
        url: `${base}/${locale}${path}`,
        lastModified: now,
        changeFrequency: path === "" ? "weekly" : "monthly",
        priority,
      });
    }
  }

  // Textes consultables en base
  for (const texte of (await listTextes()) ?? []) {
    for (const locale of LOCALES) {
      entries.push({
        url: `${base}/${locale}/textes/${texte.source}/${encodeURIComponent(texte.slug)}`,
        lastModified: texte.updatedAt ?? now,
        changeFrequency: "monthly",
        priority: 0.8,
      });
    }
  }

  return entries;
}
