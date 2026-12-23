"use client";

import { Fragment, useState } from "react";
import type { Comparison, Product } from "@/lib/api";
import { day, moment, money, specLabel, specName, type Strings } from "@/lib/strings";
import { Section, Status } from "./ui";

const NO_FILTERS = { source: "", inStock: false, fresh: false, maxPrice: "" };

export function ComparisonPanel({ comparison, winnerRank, openRank, setOpenRank, t, actions }: {
  comparison: Comparison;
  winnerRank: number | undefined;
  openRank: number | null; // the row whose details are open
  setOpenRank: (rank: number | null) => void;
  t: Strings;
  actions: React.ReactNode;
}) {
  const [filters, setFilters] = useState(NO_FILTERS);
  const { products, excluded, currency } = comparison;
  const sources = [...new Set(products.map((p) => p.source))];

  // An open product always stays visible, so clicking a citation works with any filter.
  const shown = products.filter((p) => p.rank === openRank || passes(p, filters));

  return (
    <Section title={t.comparison} side={actions}>
      {products.length > 0 && <div className="mb-4 flex flex-wrap items-center gap-x-6 gap-y-3">
        <select
          aria-label={t.source}
          value={filters.source}
          onChange={(e) => setFilters({ ...filters, source: e.target.value })}
          className="field"
        >
          <option value="">{t.allSources}</option>
          {sources.map((s) => <option key={s} value={s}>{sourceName(s, t)}</option>)}
        </select>
        <label className="flex items-center gap-2">
          <input type="checkbox" checked={filters.inStock} className="size-5 accent-accent"
            onChange={(e) => setFilters({ ...filters, inStock: e.target.checked })} />
          {t.inStockOnly}
        </label>
        <label className="flex items-center gap-2">
          <input type="checkbox" checked={filters.fresh} className="size-5 accent-accent"
            onChange={(e) => setFilters({ ...filters, fresh: e.target.checked })} />
          {t.freshOnly}
        </label>
        <label className="flex items-center gap-2">
          {t.maxPrice}
          <input type="number" min={0} value={filters.maxPrice}
            onChange={(e) => setFilters({ ...filters, maxPrice: e.target.value })}
            className="field w-32" />
          {currency}
        </label>
        <span className="text-muted">{t.shown(shown.length, products.length)}</span>
      </div>}

      {products.length === 0 ? (
        <p className="text-lg text-muted">{t.noResults}</p>
      ) : shown.length === 0 ? (
        <div className="flex items-center gap-3 py-4 text-muted">
          {t.noneShown}
          <button type="button" className="button" onClick={() => setFilters(NO_FILTERS)}>{t.clear}</button>
        </div>
      ) : (
        <div className="relative overflow-x-auto">
          <table className="w-full min-w-[50rem] text-start">
            <thead className="text-muted">
              <tr className="border-y-2 border-ink [&>th]:px-3 [&>th]:pt-3 [&>th]:pb-2 [&>th]:text-start [&>th]:font-medium">
                <th>#</th>
                <th>{t.product}</th>
                <th>{t.price}</th>
                <th>{t.stock}</th>
                <th>{t.source}</th>
                <th>{t.score}</th>
                <th><span className="sr-only">{t.details}</span></th>
              </tr>
            </thead>
            <tbody>
              {shown.map((p) => (
                <Fragment key={p.rank}>
                  <tr
                    id={`product-${p.rank}`}
                    className={`border-b border-line align-top [&>td]:px-3 [&>td]:pt-4 [&>td]:pb-3 ${p.rank === winnerRank ? "bg-pick" : ""}`}
                  >
                    <td className="tabular-nums">{p.rank}</td>
                    <td>
                      <bdi className="text-lg font-semibold">{p.name}</bdi>
                      <div className="flex flex-wrap gap-x-4">
                        {p.is_stale && <Status tone="warn">{t.stale}</Status>}
                        {p.has_price_conflict && <Status tone="warn">{t.conflict}</Status>}
                        {p.missing_fields.length > 0 && <Status>{t.missing}</Status>}
                      </div>
                    </td>
                    <td className="tabular-nums whitespace-nowrap">
                      <bdi className="text-lg font-semibold">{money(p.price_converted, currency, t.unknown)}</bdi>
                    </td>
                    <td><Stock value={p.availability} t={t} /></td>
                    <td>
                      <a href={p.url} target="_blank" rel="noreferrer" className="link">
                        {sourceName(p.source, t)}
                      </a>
                    </td>
                    <td className="tabular-nums">{p.score.toFixed(2)}</td>
                    <td>
                      <button
                        type="button"
                        className="link"
                        aria-expanded={openRank === p.rank}
                        onClick={() => setOpenRank(openRank === p.rank ? null : p.rank)}
                      >
                        {openRank === p.rank ? t.close : t.details}
                      </button>
                    </td>
                  </tr>
                  {openRank === p.rank && (
                    <tr className="border-b border-line bg-page">
                      <td colSpan={7} className="px-3 py-6">
                        <Details product={p} comparison={comparison} t={t} />
                      </td>
                    </tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {excluded.length > 0 && (
        <details className="mt-5">
          <summary className="cursor-pointer font-medium">{t.excluded} ({excluded.length})</summary>
          <ul className="mt-2 space-y-1">
            {excluded.map(({ product: p }) => (
              <li key={p.source + p.source_id}>
                <bdi>{p.name}</bdi>: <bdi>{money(p.price_converted, currency, t.unknown)}</bdi>
              </li>
            ))}
          </ul>
        </details>
      )}
      <p className="mt-4 text-muted">{t.rates(comparison.rates_date)}</p>
    </Section>
  );
}

function passes(p: Product, filters: typeof NO_FILTERS) {
  if (filters.source && p.source !== filters.source) return false;
  if (filters.inStock && p.availability !== "in_stock") return false;
  if (filters.fresh && (p.is_stale || !p.price_updated_at)) return false;
  // An unknown price cannot be shown to fit, so a price limit hides it.
  if (filters.maxPrice && (p.price_converted === null || p.price_converted > Number(filters.maxPrice))) return false;
  return true;
}

function sourceName(source: string, t: Strings) {
  if (source === "seed") return t.seed;
  if (source === "dummyjson") return t.dummyjson;
  return source;
}

function Stock({ value, t }: { value: string | null; t: Strings }) {
  if (value === "in_stock") return <Status tone="good">{t.in_stock}</Status>;
  if (value === "out_of_stock") return <Status tone="bad">{t.out_of_stock}</Status>;
  return <Status>{t.unknown}</Status>;
}

function Details({ product: p, comparison, t }: { product: Product; comparison: Comparison; t: Strings }) {
  const specs = Object.entries(p.specs);
  return (
    <div className="grid gap-x-12 gap-y-6 md:grid-cols-3">
      <div>
        <h3 className="text-lg font-semibold">{t.whyRank}</h3>
        <ul className="mt-2 space-y-2">
          {Object.entries(p.score_parts).map(([name, value]) => (
            <li key={name}>
              <div className="flex justify-between gap-2">
                <span>{t.parts[name as keyof Strings["parts"]] ?? name}</span>
                <bdi className="tabular-nums text-muted">
                  {value.toFixed(2)} × {comparison.weights[name]}
                </bdi>
              </div>
              <div className="mt-1 h-3 bg-line">
                <div className="h-full bg-accent" style={{ width: `${value * 100}%` }} />
              </div>
            </li>
          ))}
        </ul>
      </div>

      <div>
        <h3 className="text-lg font-semibold">{t.specs}</h3>
        <ul className="mt-2 space-y-1">
          {specs.length === 0 && <li className="text-muted">{t.unknown}</li>}
          {specs.map(([name, value]) => <li key={name}><bdi>{specLabel(name, value)}</bdi></li>)}
        </ul>
        {p.missing_fields.length > 0 && (
          <p className="mt-3 text-warn">
            {t.notGiven}: <bdi>{p.missing_fields.map((f) => specName(f.replace("specs.", ""))).join(", ")}</bdi>
          </p>
        )}
      </div>

      <div>
        <h3 className="text-lg font-semibold">{t.source}</h3>
        <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 gap-y-1">
          <dt className="text-muted">{t.original}</dt>
          <dd><bdi>{money(p.price, p.currency, t.unknown)}</bdi></dd>
          <dt className="text-muted">{t.priceUpdated}</dt>
          <dd><bdi>{day(p.price_updated_at, t.unknown)}</bdi></dd>
          <dt className="text-muted">{t.retrieved}</dt>
          <dd><bdi>{moment(p.retrieved_at)}</bdi></dd>
        </dl>
        <a href={p.url} target="_blank" rel="noreferrer" className="mt-2 inline-block link">
          {t.openSource}
        </a>
        {p.other_offers.length > 0 && (
          <>
            <h3 className="mt-5 text-lg font-semibold">{t.otherOffers}</h3>
            <ul className="mt-1 space-y-1">
              {p.other_offers.map((o) => (
                <li key={o.source + o.source_id}>
                  <a href={o.url} target="_blank" rel="noreferrer" className="link">
                    <bdi>{money(o.price, o.currency, t.unknown)}</bdi>
                  </a>{" "}
                  <span className="text-muted">({day(o.price_updated_at, t.unknown)})</span>
                </li>
              ))}
            </ul>
          </>
        )}
      </div>
    </div>
  );
}
