'use client';

import { useEffect, useMemo, useState } from 'react';
import { AppMasthead, EvidenceTrail, FilterField, MetricBand, RecordInspector } from '../_components/domain-ui';

type Evidence = {
  anchorId: string;
  locator: string;
  paraphrase: string | null;
  publisher: string;
  reviewStatus: string;
  sourceUrl: string;
};
type Concentration = {
  noticeCountHhi: string;
  participants: number;
  reportedValueHhi: string;
  top10NoticeSharePercent: string;
  top10ReportedValueSharePercent: string;
  top5NoticeSharePercent: string;
  top5ReportedValueSharePercent: string;
};
type Entity = {
  entityId: string;
  name: string;
  roles: string[];
  aliases: string[];
  externalIdentifiers: { system: string; value: string }[];
  noticeCount: number;
  uniqueCounterparties: number;
  totalReportedValueAud: string;
  reportedValueSharePercent: string;
  agencySupplierConcentration: Concentration | null;
  supplierAgencyConcentration: Concentration | null;
  evidence: Evidence[];
};
type Contract = {
  agencyId: string;
  agencyName: string;
  agencyReferenceId: string | null;
  amendmentState: string | null;
  category: string;
  confidence: string;
  consultancyIndicator: string | null;
  contractNoticeId: string;
  contractProcurementMethod: string | null;
  description: string;
  endDate: string;
  eventId: string;
  evidence: Evidence[];
  panelArrangement: string | null;
  panelId: string | null;
  publishDate: string | null;
  relationshipId: string;
  reportedValueAud: string;
  reviewStatus: string;
  sourceRow: number;
  standingOfferId: string;
  standingOfferProcurementMethod: string | null;
  standingOfferTitle: string;
  startDate: string;
  supplierId: string;
  supplierName: string;
};
type Relationship = {
  agencyId: string;
  agencyName: string;
  basisEventIds: string[];
  confidence: string;
  contractNoticeIds: string[];
  evidence: Evidence[];
  noticeCount: number;
  predicate: string;
  relationshipId: string;
  reviewStatus: string;
  supplierId: string;
  supplierName: string;
  totalReportedValueAud: string;
  validFrom: string;
  validTo: string;
};
type Category = {
  category: string;
  noticeCount: number;
  supplierCount: number;
  agencyCount: number;
  totalReportedValueAud: string;
  reportedValueSharePercent: string;
};
type ProcurementData = {
  schemaVersion: string;
  generatedAt: string;
  snapshotDate: string;
  snapshotSha256: string;
  frozenPayloadSha256: string;
  dataSource: { datasetId: string; standingOfferId: string };
  collection: { title: string };
  reconciliation: {
    canonicalContractEvents: number;
    canonicalRelationships: number;
    checkCount: number;
    excludedContractNotices: number;
    excludedReportedValueAud: string;
    failures: string[];
    includedReportedValueAud: string;
    originalReportedValueAud: string;
    relationshipConsolidations: number;
    resolvedRelationshipProposals: number;
    sourceNotices: number;
    status: string;
  };
  stats: {
    agencies: number;
    categories: number;
    contractNotices: number;
    evidenceLinks: number;
    relationships: number;
    suppliers: number;
    totalReportedValueAud: string;
    unresolvedSourceRecords: number;
  };
  concentration: Concentration;
  filterValues: {
    agencies: { entityId: string; name: string }[];
    suppliers: { entityId: string; name: string }[];
    categories: string[];
    startDateMin: string;
    startDateMax: string;
    endDateMin: string;
    endDateMax: string;
    reportedValueAudMin: string;
    reportedValueAudMax: string;
  };
  entities: Entity[];
  contracts: Contract[];
  relationships: Relationship[];
  categories: Category[];
  unresolved: {
    contractNoticeId: string | null;
    label: string;
    proposedAction: string;
    proposedRecordType: string;
    queueItemId: string;
    reasonCode: string;
    resolutionStatus: string;
    reviewStatus: string;
    sourceExternalKey: string;
    sourceRecordId: string;
  }[];
  controls: Record<string, string>;
};
type View = 'overview' | 'network' | 'contracts' | 'method';
type RankedItem = { id: string; name: string; count: number; value: number };

const dataUrl = '/data/procurement-landscape.v0.1.0.json';
const money = new Intl.NumberFormat('en-AU', { style: 'currency', currency: 'AUD', maximumFractionDigits: 0 });
const number = new Intl.NumberFormat('en-AU');
const decimal = new Intl.NumberFormat('en-AU', { maximumFractionDigits: 1 });

function sentenceCase(value: string) {
  return value.replaceAll('_', ' ').replace(/^\w/, (letter) => letter.toUpperCase());
}

function aggregate(
  contracts: Contract[],
  id: (contract: Contract) => string,
  name: (contract: Contract) => string,
) {
  const values = new Map<string, RankedItem>();
  for (const contract of contracts) {
    const key = id(contract);
    const current = values.get(key) ?? { id: key, name: name(contract), count: 0, value: 0 };
    current.count += 1;
    current.value += Number(contract.reportedValueAud);
    values.set(key, current);
  }
  return [...values.values()].sort((left, right) =>
    right.value - left.value || right.count - left.count || left.name.localeCompare(right.name),
  );
}

function RankedList({ items, onSelect, label }: { items: RankedItem[]; onSelect?: (id: string) => void; label: string }) {
  const maximum = items[0]?.value || 1;
  return (
    <div className="proc-ranked-list" aria-label={label}>
      {items.slice(0, 10).map((item, index) => (
        <button type="button" className="proc-ranked-row" key={item.id} onClick={() => onSelect?.(item.id)}>
          <span className="proc-rank">{String(index + 1).padStart(2, '0')}</span>
          <span className="proc-ranked-main">
            <span className="proc-bar-label"><strong>{item.name}</strong><span>{money.format(item.value)}</span></span>
            <span className="proc-bar-track" aria-hidden="true"><i style={{ width: `${(item.value / maximum) * 100}%` }} /></span>
            <small>{number.format(item.count)} notices</small>
          </span>
        </button>
      ))}
      {!items.length && <p className="proc-empty">No records match the current filters.</p>}
    </div>
  );
}

export default function ProcurementPage() {
  const [data, setData] = useState<ProcurementData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    fetch(dataUrl, { cache: 'force-cache', signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`Data request failed with status ${response.status}`);
        return response.json() as Promise<ProcurementData>;
      })
      .then((payload) => {
        if (payload.schemaVersion !== '0.1.0' || payload.reconciliation.status !== 'pass') {
          throw new Error('The procurement projection failed its release guard.');
        }
        setData(payload);
      })
      .catch((reason: unknown) => {
        if (reason instanceof DOMException && reason.name === 'AbortError') return;
        setError(reason instanceof Error ? reason.message : 'The procurement projection could not be loaded.');
      });
    return () => controller.abort();
  }, []);

  if (error) {
    return (
      <main className="proc-load-state">
        <p className="eyebrow">Commonwealth procurement</p>
        <h1>Data unavailable</h1>
        <p>{error}</p>
        <button type="button" onClick={() => window.location.reload()}>Try again</button>
      </main>
    );
  }
  if (!data) {
    return (
      <main className="proc-load-state" aria-busy="true">
        <p className="eyebrow">Commonwealth procurement</p>
        <h1>Loading the verified landscape…</h1>
        <p>The explorer is retrieving the frozen application projection.</p>
      </main>
    );
  }
  return <ProcurementExplorer data={data} />;
}

function ProcurementExplorer({ data }: { data: ProcurementData }) {
  const [view, setView] = useState<View>('overview');
  const [query, setQuery] = useState('');
  const [agencyId, setAgencyId] = useState('all');
  const [supplierId, setSupplierId] = useState('all');
  const [category, setCategory] = useState('all');
  const [startFrom, setStartFrom] = useState('');
  const [startTo, setStartTo] = useState('');
  const [activeOn, setActiveOn] = useState('');
  const [minimumValue, setMinimumValue] = useState('');
  const [maximumValue, setMaximumValue] = useState('');
  const [ranking, setRanking] = useState<'suppliers' | 'agencies'>('suppliers');
  const [selectedEntityId, setSelectedEntityId] = useState(
    data.entities.filter((entity) => entity.roles.includes('supplier')).sort((left, right) => Number(right.totalReportedValueAud) - Number(left.totalReportedValueAud))[0]?.entityId ?? '',
  );
  const [selectedContractId, setSelectedContractId] = useState(
    [...data.contracts].sort((left, right) => Number(right.reportedValueAud) - Number(left.reportedValueAud))[0]?.contractNoticeId ?? '',
  );
  const [selectedRelationshipId, setSelectedRelationshipId] = useState(
    [...data.relationships].sort((left, right) => Number(right.totalReportedValueAud) - Number(left.totalReportedValueAud))[0]?.relationshipId ?? '',
  );

  const filteredContracts = useMemo(() => {
    const normalizedQuery = query.trim().toLocaleLowerCase();
    const minimum = minimumValue === '' ? null : Number(minimumValue);
    const maximum = maximumValue === '' ? null : Number(maximumValue);
    return data.contracts.filter((contract) => {
      const searchable = [contract.contractNoticeId, contract.agencyReferenceId, contract.description, contract.agencyName, contract.supplierName, contract.category].join(' ').toLocaleLowerCase();
      const value = Number(contract.reportedValueAud);
      return (
        (!normalizedQuery || searchable.includes(normalizedQuery)) &&
        (agencyId === 'all' || contract.agencyId === agencyId) &&
        (supplierId === 'all' || contract.supplierId === supplierId) &&
        (category === 'all' || contract.category === category) &&
        (!startFrom || contract.startDate >= startFrom) &&
        (!startTo || contract.startDate <= startTo) &&
        (!activeOn || (contract.startDate <= activeOn && contract.endDate >= activeOn)) &&
        (minimum === null || value >= minimum) &&
        (maximum === null || value <= maximum)
      );
    });
  }, [activeOn, agencyId, category, data.contracts, maximumValue, minimumValue, query, startFrom, startTo, supplierId]);

  const agencies = useMemo(() => aggregate(filteredContracts, (contract) => contract.agencyId, (contract) => contract.agencyName), [filteredContracts]);
  const suppliers = useMemo(() => aggregate(filteredContracts, (contract) => contract.supplierId, (contract) => contract.supplierName), [filteredContracts]);
  const categories = useMemo(() => aggregate(filteredContracts, (contract) => contract.category, (contract) => contract.category), [filteredContracts]);
  const relationships = useMemo(() => aggregate(filteredContracts, (contract) => contract.relationshipId, (contract) => `${contract.agencyName} → ${contract.supplierName}`), [filteredContracts]);
  const filteredValue = filteredContracts.reduce((total, contract) => total + Number(contract.reportedValueAud), 0);
  const sortedContracts = useMemo(() => [...filteredContracts].sort((left, right) => Number(right.reportedValueAud) - Number(left.reportedValueAud)), [filteredContracts]);
  const selectedEntity = data.entities.find((entity) => entity.entityId === selectedEntityId) ?? data.entities[0];
  const selectedContract = filteredContracts.find((contract) => contract.contractNoticeId === selectedContractId) ?? data.contracts.find((contract) => contract.contractNoticeId === selectedContractId) ?? data.contracts[0];
  const selectedRelationship = data.relationships.find((relationship) => relationship.relationshipId === selectedRelationshipId) ?? data.relationships[0];
  const selectedRelationshipEvidence = data.contracts
    .filter((contract) => contract.relationshipId === selectedRelationship?.relationshipId)
    .flatMap((contract) => contract.evidence)
    .slice(0, 4);
  const profileConcentration = selectedEntity?.agencySupplierConcentration ?? selectedEntity?.supplierAgencyConcentration;

  const resetFilters = () => {
    setQuery(''); setAgencyId('all'); setSupplierId('all'); setCategory('all');
    setStartFrom(''); setStartTo(''); setActiveOn(''); setMinimumValue(''); setMaximumValue('');
  };

  return (
    <main className="proc-shell">
      <AppMasthead active="procurement" snapshotDate={data.snapshotDate} />

      <section className="proc-hero">
        <div><p className="eyebrow">Commonwealth procurement · source-defined pilot</p><h1>Who contracts with whom—under one national advisory panel?</h1><p className="lede">Explore FY2025–26 AusTender notices under the Management Advisory Services Panel. Every included notice resolves to a canonical agency, supplier, relationship, and source anchor.</p></div>
        <aside className="proc-boundary"><strong>Read the value correctly</strong><p>{data.controls.reported_value}</p></aside>
      </section>

      <MetricBand
        className="proc-stats"
        label="Procurement dataset summary"
        items={[
          { value: number.format(data.stats.contractNotices), label: 'included notices' },
          { value: data.stats.agencies, label: 'agencies' },
          { value: data.stats.suppliers, label: 'suppliers' },
          { value: money.format(Number(data.stats.totalReportedValueAud)), label: 'reported notice value' },
        ]}
      />

      <section className="proc-filter-panel" aria-label="Procurement filters">
        <div className="proc-filter-heading"><div><span>Filter the frozen population</span><strong>{number.format(filteredContracts.length)} notices · {money.format(filteredValue)}</strong></div><button type="button" onClick={resetFilters}>Reset all</button></div>
        <FilterField className="proc-search" label="Search"><input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="CN ID, description, agency or supplier" /></FilterField>
        <FilterField label="Agency"><select value={agencyId} onChange={(event) => setAgencyId(event.target.value)}><option value="all">All agencies</option>{data.filterValues.agencies.map((agency) => <option key={agency.entityId} value={agency.entityId}>{agency.name}</option>)}</select></FilterField>
        <FilterField label="Supplier"><select value={supplierId} onChange={(event) => setSupplierId(event.target.value)}><option value="all">All suppliers</option>{data.filterValues.suppliers.map((supplier) => <option key={supplier.entityId} value={supplier.entityId}>{supplier.name}</option>)}</select></FilterField>
        <FilterField label="Category"><select value={category} onChange={(event) => setCategory(event.target.value)}><option value="all">All categories</option>{data.filterValues.categories.map((item) => <option key={item} value={item}>{item}</option>)}</select></FilterField>
        <FilterField label="Start from"><input type="date" value={startFrom} min={data.filterValues.startDateMin} max={data.filterValues.startDateMax} onChange={(event) => setStartFrom(event.target.value)} /></FilterField>
        <FilterField label="Start to"><input type="date" value={startTo} min={data.filterValues.startDateMin} max={data.filterValues.startDateMax} onChange={(event) => setStartTo(event.target.value)} /></FilterField>
        <FilterField label="Active on"><input type="date" value={activeOn} min={data.filterValues.startDateMin} max={data.filterValues.endDateMax} onChange={(event) => setActiveOn(event.target.value)} /></FilterField>
        <FilterField label="Minimum value"><input type="number" min="0" step="10000" value={minimumValue} onChange={(event) => setMinimumValue(event.target.value)} placeholder="AUD" /></FilterField>
        <FilterField label="Maximum value"><input type="number" min="0" step="10000" value={maximumValue} onChange={(event) => setMaximumValue(event.target.value)} placeholder="AUD" /></FilterField>
      </section>

      <nav className="proc-view-tabs" aria-label="Procurement views">
        {([['overview', 'Landscape'], ['network', 'Agency–supplier network'], ['contracts', 'Contract notices'], ['method', 'Method & cautions']] as [View, string][]).map(([key, label]) => <button key={key} type="button" aria-pressed={view === key} onClick={() => setView(key)}>{label}</button>)}
      </nav>

      <div className="proc-workspace">
        <section className="proc-main-view">
          {view === 'overview' && <>
            <section className="proc-overview-grid">
              <article className="proc-panel"><div className="proc-section-title"><div><p className="eyebrow">Rankings</p><h2>Reported notice value</h2></div><div className="proc-toggle" aria-label="Ranking type"><button type="button" aria-pressed={ranking === 'suppliers'} onClick={() => setRanking('suppliers')}>Suppliers</button><button type="button" aria-pressed={ranking === 'agencies'} onClick={() => setRanking('agencies')}>Agencies</button></div></div><RankedList items={ranking === 'suppliers' ? suppliers : agencies} label={`${ranking} ranked by reported notice value`} onSelect={setSelectedEntityId} /></article>
              <article className="proc-panel"><div className="proc-section-title"><div><p className="eyebrow">Categories</p><h2>What was reported</h2></div><span>{categories.length} matching</span></div><RankedList items={categories} label="Categories ranked by reported notice value" /></article>
            </section>
            <section className="proc-concentration" aria-labelledby="concentration-title"><div><p className="eyebrow">Descriptive concentration</p><h2 id="concentration-title">A bounded-population signal, not a competition finding</h2><p>{data.controls.concentration}</p></div><dl><div><dt>{decimal.format(Number(data.concentration.reportedValueHhi))}</dt><dd>value HHI</dd></div><div><dt>{decimal.format(Number(data.concentration.noticeCountHhi))}</dt><dd>notice HHI</dd></div><div><dt>{decimal.format(Number(data.concentration.top5ReportedValueSharePercent))}%</dt><dd>top 5 value share</dd></div><div><dt>{decimal.format(Number(data.concentration.top10ReportedValueSharePercent))}%</dt><dd>top 10 value share</dd></div></dl></section>
          </>}

          {view === 'network' && <section className="proc-panel proc-network-panel"><div className="proc-section-title"><div><p className="eyebrow">Bipartite relationship view</p><h2>Agency → supplier network</h2></div><span>{number.format(relationships.length)} matching edges</span></div><p className="proc-intro">Each edge joins one canonical agency to one canonical supplier. Width reflects total reported notice value in the current filter, not relationship strength or influence.</p><div className="proc-network">{relationships.slice(0, 50).map((relationship) => { const canonical = data.relationships.find((item) => item.relationshipId === relationship.id); if (!canonical) return null; const maximum = relationships[0]?.value || 1; return <button type="button" key={relationship.id} onClick={() => setSelectedRelationshipId(relationship.id)} aria-pressed={selectedRelationshipId === relationship.id}><span className="proc-node proc-agency-node">{canonical.agencyName}</span><span className="proc-edge"><i style={{ width: `${Math.max(6, (relationship.value / maximum) * 100)}%` }} /><small>{relationship.count} · {money.format(relationship.value)}</small></span><span className="proc-node proc-supplier-node">{canonical.supplierName}</span></button>; })}{!relationships.length && <p className="proc-empty">No relationships match the current filters.</p>}</div></section>}

          {view === 'contracts' && <section className="proc-panel proc-contract-panel"><div className="proc-section-title"><div><p className="eyebrow">Contract notice ledger</p><h2>Source-traceable records</h2></div><span>Showing {Math.min(100, sortedContracts.length)} of {number.format(sortedContracts.length)}</span></div><div className="proc-contract-table">{sortedContracts.slice(0, 100).map((contract) => <button key={contract.contractNoticeId} type="button" aria-pressed={selectedContract?.contractNoticeId === contract.contractNoticeId} onClick={() => setSelectedContractId(contract.contractNoticeId)}><span><strong>{contract.contractNoticeId}</strong><small>{contract.startDate} → {contract.endDate}</small></span><span><strong>{contract.agencyName}</strong><small>{contract.supplierName}</small></span><span><strong>{contract.description}</strong><small>{contract.category}</small></span><span>{money.format(Number(contract.reportedValueAud))}</span></button>)}{!sortedContracts.length && <p className="proc-empty">No notices match the current filters.</p>}</div></section>}

          {view === 'method' && <>
            <section className="proc-panel proc-reconciliation"><p className="eyebrow">Population lock</p><h2>Every source notice is accounted for</h2><div className="proc-equation"><strong>{number.format(data.reconciliation.sourceNotices)}</strong><span>=</span><strong>{number.format(data.reconciliation.canonicalContractEvents)}</strong><span>+</span><strong>{data.reconciliation.excludedContractNotices}</strong></div><div className="proc-equation-labels"><span>source notices</span><span>included events</span><span>held out</span></div><p>{data.reconciliation.checkCount} reconciliation checks pass. {data.reconciliation.resolvedRelationshipProposals} event-to-relationship proposals resolve to {data.reconciliation.canonicalRelationships} canonical relationships after {data.reconciliation.relationshipConsolidations} consolidations.</p><dl className="proc-value-reconciliation"><div><dt>Original</dt><dd>{money.format(Number(data.reconciliation.originalReportedValueAud))}</dd></div><div><dt>Included</dt><dd>{money.format(Number(data.reconciliation.includedReportedValueAud))}</dd></div><div><dt>Excluded</dt><dd>{money.format(Number(data.reconciliation.excludedReportedValueAud))}</dd></div></dl></section>
            <section className="proc-method-grid">{Object.entries(data.controls).map(([key, value]) => <article className="proc-panel" key={key}><p className="eyebrow">{sentenceCase(key)}</p><p>{value}</p></article>)}</section>
            <section className="proc-panel proc-review-queue"><div className="proc-section-title"><div><p className="eyebrow">Visible uncertainty</p><h2>Open source-record review queue</h2></div><span>{data.unresolved.length} records</span></div>{data.unresolved.map((item) => <div key={item.queueItemId}><strong>{item.label}</strong><span>{sentenceCase(item.reasonCode)} · {item.sourceExternalKey}</span></div>)}</section>
          </>}
        </section>

        <RecordInspector className="proc-inspector" label="Selected record details">
          {view === 'overview' && selectedEntity && <><p className="eyebrow">Entity profile</p><h2>{selectedEntity.name}</h2><p className="proc-id">{selectedEntity.entityId}</p><dl className="proc-profile-stats"><div><dt>{selectedEntity.noticeCount}</dt><dd>notices</dd></div><div><dt>{selectedEntity.uniqueCounterparties}</dt><dd>counterparties</dd></div><div><dt>{money.format(Number(selectedEntity.totalReportedValueAud))}</dt><dd>reported value</dd></div><div><dt>{decimal.format(Number(selectedEntity.reportedValueSharePercent))}%</dt><dd>population share</dd></div></dl><div className="proc-meta-list"><span>Role</span><strong>{selectedEntity.roles.map(sentenceCase).join(', ')}</strong>{selectedEntity.externalIdentifiers.map((identifier) => <span className="proc-meta-pair" key={`${identifier.system}:${identifier.value}`}><em>{identifier.system.toUpperCase()}</em><strong>{identifier.value}</strong></span>)}</div>{profileConcentration && <div className="proc-inspector-section"><h3>Counterparty concentration</h3><p>{decimal.format(Number(profileConcentration.reportedValueHhi))} value HHI across {profileConcentration.participants} counterparties.</p></div>}<div className="proc-inspector-section"><h3>Evidence anchors</h3><EvidenceTrail variant="record" items={selectedEntity.evidence.slice(0, 4).map((evidence) => ({ id: evidence.anchorId, locator: evidence.locator, summary: evidence.paraphrase ?? 'Source anchor recorded without an interpretive paraphrase.', sourceUrl: evidence.sourceUrl, publisher: evidence.publisher, status: sentenceCase(evidence.reviewStatus) }))} /></div></>}
          {view === 'network' && selectedRelationship && <><p className="eyebrow">Relationship profile</p><h2>{selectedRelationship.agencyName} <span className="proc-arrow">→</span> {selectedRelationship.supplierName}</h2><p className="proc-id">{selectedRelationship.relationshipId}</p><dl className="proc-profile-stats"><div><dt>{selectedRelationship.noticeCount}</dt><dd>notices</dd></div><div><dt>{money.format(Number(selectedRelationship.totalReportedValueAud))}</dt><dd>reported value</dd></div></dl><div className="proc-meta-list"><span>Predicate</span><strong>{selectedRelationship.predicate}</strong><span>Validity envelope</span><strong>{selectedRelationship.validFrom} → {selectedRelationship.validTo}</strong><span>Review</span><strong>{sentenceCase(selectedRelationship.reviewStatus)} · {selectedRelationship.confidence} confidence</strong></div><div className="proc-inspector-section"><h3>Contract notices on edge</h3><p>{selectedRelationship.contractNoticeIds.join(', ')}</p></div><div className="proc-inspector-section"><h3>Evidence anchors</h3><EvidenceTrail variant="record" items={selectedRelationshipEvidence.map((evidence) => ({ id: evidence.anchorId, locator: evidence.locator, summary: evidence.paraphrase ?? 'Source anchor recorded without an interpretive paraphrase.', sourceUrl: evidence.sourceUrl, publisher: evidence.publisher, status: sentenceCase(evidence.reviewStatus) }))} /></div></>}
          {view === 'contracts' && selectedContract && <><p className="eyebrow">Contract notice</p><h2>{selectedContract.contractNoticeId}</h2><p className="proc-contract-description">{selectedContract.description}</p><strong className="proc-contract-value">{money.format(Number(selectedContract.reportedValueAud))}</strong><div className="proc-meta-list"><span>Agency</span><strong>{selectedContract.agencyName}</strong><span>Supplier</span><strong>{selectedContract.supplierName}</strong><span>Category</span><strong>{selectedContract.category}</strong><span>Dates</span><strong>{selectedContract.startDate} → {selectedContract.endDate}</strong><span>Agency reference</span><strong>{selectedContract.agencyReferenceId ?? 'Not reported'}</strong><span>Procurement method</span><strong>{selectedContract.contractProcurementMethod ?? 'Not reported'}</strong></div><div className="proc-inspector-section"><h3>Review state</h3><p>{sentenceCase(selectedContract.reviewStatus)} · {selectedContract.confidence} confidence · source row {selectedContract.sourceRow}</p></div><div className="proc-inspector-section"><h3>Evidence anchors</h3><EvidenceTrail variant="record" items={selectedContract.evidence.map((evidence) => ({ id: evidence.anchorId, locator: evidence.locator, summary: evidence.paraphrase ?? 'Source anchor recorded without an interpretive paraphrase.', sourceUrl: evidence.sourceUrl, publisher: evidence.publisher, status: sentenceCase(evidence.reviewStatus) }))} /></div><div className="proc-hash"><span>Event</span><code>{selectedContract.eventId}</code><span>Relationship</span><code>{selectedContract.relationshipId}</code></div></>}
          {view === 'method' && <><p className="eyebrow">Read-model contract</p><h2>Version {data.schemaVersion}</h2><p className="proc-contract-description">Frozen, deterministic payload generated from the verified canonical snapshot.</p><div className="proc-meta-list"><span>Snapshot</span><strong>{data.snapshotDate}</strong><span>Collection</span><strong>{data.collection.title}</strong><span>Source</span><strong>{data.dataSource.datasetId} · {data.dataSource.standingOfferId}</strong></div><div className="proc-hash"><span>Frozen payload SHA-256</span><code>{data.frozenPayloadSha256}</code><span>Canonical snapshot SHA-256</span><code>{data.snapshotSha256}</code></div></>}
        </RecordInspector>
      </div>

      <footer className="proc-footer"><div><strong>Evidence before inference.</strong><p>A reported contract does not establish lobbying, influence, performance, endorsement, or capture.</p></div><code>{data.frozenPayloadSha256}</code></footer>
    </main>
  );
}
