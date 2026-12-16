import type { ReactNode } from 'react';
import type { DomainKey } from '../_lib/domain-registry';

const navigation: { key: DomainKey; label: string; href: string }[] = [
  { key: 'domains', label: 'Domains', href: '/domains' },
  { key: 'reform', label: 'Reform positions', href: '/' },
  { key: 'procurement', label: 'Procurement', href: '/procurement' },
];

export function AppMasthead({ active, snapshotDate }: { active: DomainKey; snapshotDate?: string }) {
  return (
    <header className="app-masthead">
      <a className="wordmark" href="/domains" aria-label="MAW-AUS domain hub"><span>MAW</span><i />AUS</a>
      <nav className="domain-nav" aria-label="MAW-AUS applications">
        {navigation.map((item) => <a key={item.key} href={item.href} aria-current={active === item.key ? 'page' : undefined}>{item.label}</a>)}
      </nav>
      {snapshotDate ? <span className="snapshot-chip">Snapshot {snapshotDate}</span> : <span className="app-system-label">Institutional power map</span>}
    </header>
  );
}

export function MetricBand({
  items,
  className,
  label,
}: {
  items: { value: ReactNode; label: ReactNode }[];
  className: string;
  label: string;
}) {
  return <dl className={className} aria-label={label}>{items.map((item, index) => <div key={index}><dt>{item.value}</dt><dd>{item.label}</dd></div>)}</dl>;
}

export function FilterField({
  label,
  className,
  children,
}: {
  label: string;
  className?: string;
  children: ReactNode;
}) {
  return <label className={className}><span>{label}</span>{children}</label>;
}

export function RecordInspector({
  className,
  label,
  children,
  live = false,
}: {
  className: string;
  label: string;
  children: ReactNode;
  live?: boolean;
}) {
  return <aside className={className} aria-label={label} aria-live={live ? 'polite' : undefined}>{children}</aside>;
}

export type EvidenceView = {
  id: string;
  locator: string;
  summary?: string | null;
  excerpt?: string | null;
  sourceUrl: string;
  publisher: string;
  status?: string | null;
};

export function EvidenceTrail({
  items,
  variant,
}: {
  items: EvidenceView[];
  variant: 'claim' | 'record';
}) {
  return (
    <div className={`shared-evidence ${variant}`}>
      {items.map((item, index) => (
        <article className={variant === 'claim' ? 'evidence-card' : 'proc-evidence-card'} key={item.id}>
          <span className={variant === 'claim' ? 'evidence-index' : undefined}>{String(index + 1).padStart(2, '0')}</span>
          <div>
            <strong className={variant === 'claim' ? 'evidence-locator' : undefined}>{item.locator}</strong>
            {item.summary && <p>{item.summary}</p>}
            {item.excerpt && <details><summary>Inspect extracted text</summary><p className="excerpt">{item.excerpt}…</p></details>}
            <a href={item.sourceUrl} target="_blank" rel="noreferrer">{variant === 'claim' ? 'Open source page' : 'Open official source'} <span aria-hidden="true">↗</span></a>
            <small className={variant === 'claim' ? 'publisher' : undefined}>{item.publisher}{item.status ? ` · ${item.status}` : ''}</small>
          </div>
        </article>
      ))}
    </div>
  );
}
