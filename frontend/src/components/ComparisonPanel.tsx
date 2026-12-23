"use client";

import { Fragment, useState } from "react";
import type { Comparison, Product } from "@/lib/api";
import { day, moment, money, specLabel, type Strings } from "@/lib/strings";
import { Panel, SmallButton, Tag } from "./ui";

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
    <Panel title={t.comparison} side={actions}>
      <div className="mb-3 flex flex-wrap items-center gap-x-4 gap-y-2 text-sm">
        <select
          aria-label={t.source}
          value={filters.source}
          onChange={(e) => setFilters({ ...filters, source: e.target.value })}
          className="rounded border border-line bg-surface px-2 py-1.5"
        >
          <option value="">{t.allSources}</option>
          {sources.map((s) => <option key={s} value={s}>{sourceName(s, t)}</option>)}
        </select>
        <label className="flex items-center gap-1.5">
          <input type="checkbox" checked={filters.inStock} className="accent-accent"
            onChange={(e) => setFilters({ ...filters, inStock: e.target.checked })} />
          {t.inStockOnly}
        </label>
        <label className="flex items-center gap-1.5">
          <input type="checkbox" checked={filters.fresh} className="accent-accent"
            onChange={(e) => setFilters({ ...filters, fresh: e.target.checked })} />
          {t.freshOnly}
        </label>
        <label className="flex items-center gap-1.5">
          {t.maxPrice}
          <input type="number" min={0} value={filters.maxPrice}
            onChange={(e) => setFilters({ ...filters, maxPrice: e.target.value })}
            className="w-24 rounded border border-line bg-surface px-2 py-1" />
          {currency}
        </label>
        <span className="text-muted">{t.shown(shown.length, products.length)}</span>
      </div>

      {shown.length === 0 ? (
        <div className="flex items-center gap-3 py-4 text-muted">
          {t.noneShown}
          <SmallButton onClick={() => setFilters(NO_FILTERS)}>{t.clear}</SmallButton>
        </div>
      ) : (
        <div className="relative overflow-x-auto">
          <table className="w-full min-w-[44rem] text-start">
            <thead className="text-sm text-muted">
              <tr className="border-b border-line [&>th]:px-2 [&>th]:py-2 [&>th]:text-start [&>th]:font-medium">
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
                    className={`border-b border-line align-top [&>td]:px-2 [&>td]:py-3 ${p.rank === winnerRank ? "bg-accent-soft" : ""}`}
                  >
                    <td className="tabular-nums">{p.rank}</td>
                    <td>
                      <bdi className="font-medium">{p.name}</bdi>
                      <div className="mt-1 flex flex-wrap gap-1">
                        {p.is_stale && <Tag tone="warn">{t.stale}</Tag>}
                        {p.has_price_conflict && <Tag tone="warn">{t.conflict}</Tag>}
                        {p.missing_fields.length > 0 && <Tag>{t.missing}</Tag>}
                      </div>
                    </td>
                    <td className="tabular-nums whitespace-nowrap">
                      <bdi>{money(p.price_converted, currency, t.unknown)}</bdi>
                    </td>
                    <td><Stock value={p.availability} t={t} /></td>
                    <td>
                      <a href={p.url} target="_blank" rel="noreferrer" className="text-accent underline underline-offset-2">
                        {sourceName(p.source, t)}
                      </a>
                    </td>
                    <td className="tabular-nums">{p.score.toFixed(2)}</td>
                    <td>
                      <SmallButton
                        aria-expanded={openRank === p.rank}
                        onClick={() => setOpenRank(openRank === p.rank ? null : p.rank)}
                      >
                        {openRank === p.rank ? t.close : t.details}
                      </SmallButton>
                    </td>
                  </tr>
                  {openRank === p.rank && (
                    <tr className="border-b border-line bg-page">
                      <td colSpan={7} className="p-4">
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
        <details className="mt-4 text-sm">
          <summary className="cursor-pointer text-muted">{t.excluded} ({excluded.length})</summary>
          <ul className="mt-2 space-y-1">
            {excluded.map(({ product: p }) => (
              <li key={p.source + p.source_id}>
                <bdi>{p.name}</bdi>: <bdi>{money(p.price_converted, currency, t.unknown)}</bdi>
              </li>
            ))}
          </ul>
        </details>
      )}
      <p className="mt-3 text-sm text-muted">{t.rates(comparison.rates_date)}</p>
    </Panel>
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
  if (value === "in_stock") return <Tag tone="good">{t.in_stock}</Tag>;
  if (value === "out_of_stock") return <Tag tone="bad">{t.out_of_stock}</Tag>;
  return <Tag>{t.unknown}</Tag>;
}

function Details({ product: p, comparison, t }: { product: Product; comparison: Comparison; t: Strings }) {
  const specs = Object.entries(p.specs);
  return (
    <div className="grid gap-5 text-sm md:grid-cols-3">
      <div>
        <h3 className="font-semibold">{t.whyRank}</h3>
        <ul className="mt-2 space-y-2">
          {Object.entries(p.score_parts).map(([name, value]) => (
            <li key={name}>
              <div className="flex justify-between gap-2">
                <span>{t.parts[name as keyof Strings["parts"]] ?? name}</span>
                <bdi className="tabular-nums text-muted">
                  {value.toFixed(2)} × {comparison.weights[name]}
                </bdi>
              </div>
              <div className="mt-1 h-1.5 rounded bg-line">
                <div className="h-full rounded bg-accent" style={{ width: `${value * 100}%` }} />
              </div>
            </li>
          ))}
        </ul>
      </div>

      <div>
        <h3 className="font-semibold">{t.specs}</h3>
        <ul className="mt-2 space-y-1">
          {specs.length === 0 && <li className="text-muted">{t.unknown}</li>}
          {specs.map(([name, value]) => <li key={name}><bdi>{specLabel(name, value)}</bdi></li>)}
        </ul>
        {p.missing_fields.length > 0 && (
          <p className="mt-3 text-warn">
            {t.notGiven}: <bdi>{p.missing_fields.map((f) => f.replace("specs.", "").replaceAll("_", " ")).join(", ")}</bdi>
          </p>
        )}
      </div>

      <div>
        <h3 className="font-semibold">{t.source}</h3>
        <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 gap-y-1">
          <dt className="text-muted">{t.original}</dt>
          <dd><bdi>{money(p.price, p.currency, t.unknown)}</bdi></dd>
          <dt className="text-muted">{t.priceUpdated}</dt>
          <dd><bdi>{day(p.price_updated_at, t.unknown)}</bdi></dd>
          <dt className="text-muted">{t.retrieved}</dt>
          <dd><bdi>{moment(p.retrieved_at)}</bdi></dd>
        </dl>
        <a href={p.url} target="_blank" rel="noreferrer" className="mt-2 inline-block text-accent underline underline-offset-2">
          {t.openSource}
        </a>
        {p.other_offers.length > 0 && (
          <>
            <h3 className="mt-4 font-semibold">{t.otherOffers}</h3>
            <ul className="mt-1 space-y-1">
              {p.other_offers.map((o) => (
                <li key={o.source + o.source_id}>
                  <a href={o.url} target="_blank" rel="noreferrer" className="text-accent underline underline-offset-2">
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
