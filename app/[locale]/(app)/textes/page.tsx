import type { Metadata } from "next";
import { getTranslations, setRequestLocale } from "next-intl/server";
import { Link } from "@/i18n/navigation";
import { ALL_SOURCE_URL_SLUGS } from "@/lib/sources";
import { listTextes } from "@/lib/textes-service";

// Lecture en base à chaque visite : sans cela, la liste serait figée au build.
export const dynamic = "force-dynamic";

type RouteParams = { locale: string };

export async function generateMetadata({
  params,
}: {
  params: Promise<RouteParams>;
}): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "Textes" });
  return { title: t("indexTitle"), description: t("indexIntro") };
}

export default async function TextesIndexPage({ params }: { params: Promise<RouteParams> }) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("Textes");
  const tSearch = await getTranslations("Recherche");
  const textes = await listTextes();

  const groups = ALL_SOURCE_URL_SLUGS.map((source) => ({
    source,
    items: (textes ?? []).filter((x) => x.source === source),
  })).filter((g) => g.items.length > 0);

  return (
    <div className="mx-auto w-full max-w-5xl px-4 py-6 sm:px-6 md:px-9 md:py-10">
      <h1 className="font-app-serif text-xl font-semibold text-white">{t("indexTitle")}</h1>
      <p className="mt-2 max-w-2xl text-[13px] leading-relaxed text-white/60">{t("indexIntro")}</p>

      {groups.length === 0 ? (
        <p className="mt-6 rounded-lg border border-white/10 bg-white/[0.03] px-4 py-6 text-[13px] text-white/60">
          {textes === null ? t("indexUnavailable") : t("indexEmpty")}
        </p>
      ) : null}

      {groups.map(({ source, items }) => (
        <section key={source} className="mt-8" aria-labelledby={`source-${source}`}>
          <h2 id={`source-${source}`} className="text-[11px] uppercase tracking-wider text-lg-gold">
            {tSearch(`sourceOption.${source}`)}
          </h2>
          <ul className="mt-3 grid gap-3 sm:grid-cols-2">
            {items.map((x) => (
              <li key={x.slug}>
                <Link
                  href={`/textes/${source}/${encodeURIComponent(x.slug)}`}
                  className="flex h-full flex-col rounded-lg border border-white/10 bg-white/[0.03] p-4 transition hover:border-lg-gold/40"
                >
                  <span className="font-app-serif text-[15px] font-semibold leading-snug text-white">
                    {x.titre}
                  </span>
                  {x.reference ? (
                    <span className="mt-1 text-[12px] leading-relaxed text-white/60">{x.reference}</span>
                  ) : null}
                  <span className="mt-auto pt-3 text-[12px] text-lg-gold-light">
                    {t("indexArticles", { count: x.articlesCount })}
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
