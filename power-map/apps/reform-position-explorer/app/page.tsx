'use client';

import { useMemo, useState } from 'react';
import explorerData from './explorer-data.json';
import { AppMasthead, EvidenceTrail, FilterField, MetricBand, RecordInspector } from './_components/domain-ui';

type Stance = 'supports' | 'conditional' | 'opposes';
type Evidence = {
  anchorId: string;
  locator: string;
  paraphrase: string | null;
  excerpt: string | null;
  sourceTitle: string;
  publisher: string;
  sourceUrl: string;
  contentHash: string;
};
type Claim = {
  claimId: string;
  actorId: string;
  actorName: string;
  actorAliases: string[];
  actorType: string;
  componentId: string;
  componentKey: string;
  componentName: string;
  submissionEventName: string | null;
  stance: Stance;
  statement: string;
  reasons: string[];
  claimKind: string;
  assertionType: string;
  confidence: string;
  reviewStatus: string;
  validFrom: string | null;
  evidence: Evidence[];
};

const data = explorerData as Omit<typeof explorerData, 'claims'> & { claims: Claim[] };
const stanceLabels: Record<Stance, string> = {
  supports: 'Supports',
  conditional: 'Conditional',
  opposes: 'Opposes',
};

function titleCase(value: string) {
  return value
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

export default function Home() {
  const [query, setQuery] = useState('');
  const [actorType, setActorType] = useState('all');
  const [stance, setStance] = useState('all');
  const [claimKind, setClaimKind] = useState('all');
  const [confidence, setConfidence] = useState('all');
  const [selectedClaimId, setSelectedClaimId] = useState(
    data.claims.find(
      (claim) =>
        claim.actorName === 'Actuaries Institute' &&
        claim.componentKey === 'risk_adjusted_returns',
    )?.claimId ?? data.claims[0].claimId,
  );

  const actorTypes = [...new Set(data.actors.map((actor) => actor.type))].sort();
  const claimKinds = [...new Set(data.claims.map((claim) => claim.claimKind))].sort();
  const confidenceLevels = [
    ...new Set(data.claims.map((claim) => claim.confidence)),
  ].sort();

  const matchingClaims = useMemo(() => {
    const normalizedQuery = query.trim().toLocaleLowerCase();
    return data.claims.filter((claim) => {
      const matchesName = [claim.actorName, ...claim.actorAliases]
        .join(' ')
        .toLocaleLowerCase()
        .includes(normalizedQuery);
      return (
        matchesName &&
        (actorType === 'all' || claim.actorType === actorType) &&
        (stance === 'all' || claim.stance === stance) &&
        (claimKind === 'all' || claim.claimKind === claimKind) &&
        (confidence === 'all' || claim.confidence === confidence)
      );
    });
  }, [actorType, claimKind, confidence, query, stance]);

  const matchingClaimIds = new Set(matchingClaims.map((claim) => claim.claimId));
  const visibleActorIds = new Set(matchingClaims.map((claim) => claim.actorId));
  const visibleActors = data.actors.filter((actor) => visibleActorIds.has(actor.actorId));
  const selectedClaim =
    matchingClaims.find((claim) => claim.claimId === selectedClaimId) ??
    matchingClaims[0] ??
    data.claims.find((claim) => claim.claimId === selectedClaimId) ??
    data.claims[0];

  const resetFilters = () => {
    setQuery('');
    setActorType('all');
    setStance('all');
    setClaimKind('all');
    setConfidence('all');
  };

  return (
    <main className="site-shell">
      <AppMasthead active="reform" snapshotDate={data.snapshotDate} />

      <section className="hero" id="top">
        <div className="hero-copy">
          <p className="eyebrow">2026 reform node · public submissions</p>
          <h1>Who wants the performance test changed—and how?</h1>
          <p className="lede">
            A source-traceable map of institutional positions across four design choices.
            Select any cell to inspect the reviewed claim and the exact evidence behind it.
          </p>
        </div>
        <MetricBand
          className="headline-stats"
          label="Dataset summary"
          items={[
            { value: data.stats.actors, label: 'actors' },
            { value: data.stats.claims, label: 'claims' },
            { value: data.stats.evidenceAnchors, label: 'evidence anchors' },
          ]}
        />
      </section>

      <section className="filter-panel" aria-label="Position filters">
        <FilterField className="search-field" label="Find an actor">
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search institutions"
          />
        </FilterField>
        <FilterField label="Actor type">
          <select value={actorType} onChange={(event) => setActorType(event.target.value)}>
            <option value="all">All types</option>
            {actorTypes.map((type) => <option key={type} value={type}>{type}</option>)}
          </select>
        </FilterField>
        <FilterField label="Stance">
          <select value={stance} onChange={(event) => setStance(event.target.value)}>
            <option value="all">All stances</option>
            <option value="supports">Supports</option>
            <option value="conditional">Conditional</option>
            <option value="opposes">Opposes</option>
          </select>
        </FilterField>
        <FilterField label="Claim kind">
          <select value={claimKind} onChange={(event) => setClaimKind(event.target.value)}>
            <option value="all">All kinds</option>
            {claimKinds.map((kind) => <option key={kind} value={kind}>{titleCase(kind)}</option>)}
          </select>
        </FilterField>
        <FilterField label="Confidence">
          <select value={confidence} onChange={(event) => setConfidence(event.target.value)}>
            <option value="all">All levels</option>
            {confidenceLevels.map((level) => <option key={level} value={level}>{titleCase(level)}</option>)}
          </select>
        </FilterField>
      </section>

      <div className="workspace">
        <section className="matrix-section" aria-labelledby="matrix-title">
          <div className="section-heading">
            <div>
              <p className="eyebrow">Position matrix</p>
              <h2 id="matrix-title">Actor × reform component</h2>
            </div>
            <p>{matchingClaims.length} of {data.stats.claims} claims shown</p>
          </div>

          <div className="legend" aria-label="Stance legend">
            <span><i className="legend-mark supports" />Supports</span>
            <span><i className="legend-mark conditional" />Conditional</span>
            <span><i className="legend-mark opposes" />Opposes</span>
            <span><i className="legend-mark missing" />No encoded claim</span>
          </div>

          {visibleActors.length ? (
            <div className="matrix-scroll">
              <div className="matrix" role="grid" aria-rowcount={visibleActors.length + 1}>
                <div className="matrix-corner" role="columnheader">Institution</div>
                {data.components.map((component, index) => (
                  <div className="component-header" role="columnheader" key={component.componentId}>
                    <span>0{index + 1}</span>
                    <strong>{component.name}</strong>
                  </div>
                ))}

                {visibleActors.map((actor) => (
                  <div className="matrix-row" role="row" key={actor.actorId}>
                    <div className="actor-cell" role="rowheader">
                      <strong>{actor.name}</strong>
                      <span>{actor.type}</span>
                    </div>
                    {data.components.map((component) => {
                      const claim = data.claims.find(
                        (candidate) =>
                          candidate.actorId === actor.actorId &&
                          candidate.componentId === component.componentId,
                      );
                      const isVisible = claim && matchingClaimIds.has(claim.claimId);
                      if (!claim || !isVisible) {
                        return (
                          <div
                            className="position-cell unavailable"
                            role="gridcell"
                            aria-label={`${actor.name}, ${component.name}: no claim shown`}
                            key={component.componentId}
                          >
                            <span>—</span>
                          </div>
                        );
                      }
                      return (
                        <button
                          className={`position-cell ${claim.stance}`}
                          aria-label={`${actor.name}, ${component.name}: ${stanceLabels[claim.stance]}`}
                          aria-pressed={selectedClaim.claimId === claim.claimId}
                          key={component.componentId}
                          onClick={() => setSelectedClaimId(claim.claimId)}
                        >
                          <span>{stanceLabels[claim.stance]}</span>
                          <small>{claim.evidence.length} source {claim.evidence.length === 1 ? 'page' : 'pages'}</small>
                        </button>
                      );
                    })}
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="empty-state">
              <strong>No positions match these filters.</strong>
              <button onClick={resetFilters}>Reset filters</button>
            </div>
          )}

          <p className="matrix-note">
            Counts describe reviewed public evidence; they are not votes, measures of influence,
            or proof of coordination. A blank cell means no component-level claim is encoded from
            the source—not that the actor has no view.
          </p>
        </section>

        <RecordInspector className={`detail-panel ${selectedClaim.stance}`} label="Selected claim details" live>
          <div className="detail-topline">
            <span className={`stance-badge ${selectedClaim.stance}`}>
              {stanceLabels[selectedClaim.stance]}
            </span>
            <span>{titleCase(selectedClaim.assertionType)} · {titleCase(selectedClaim.confidence)} confidence</span>
          </div>
          <p className="detail-component">{selectedClaim.componentName}</p>
          <h2>{selectedClaim.actorName}</h2>
          {selectedClaim.actorAliases.length > 0 && (
            <p className="aliases">Also recorded as {selectedClaim.actorAliases.join(', ')}</p>
          )}
          <blockquote>{selectedClaim.statement}</blockquote>

          <section className="reason-block">
            <h3>Declared reasons</h3>
            <ul>
              {selectedClaim.reasons.map((reason) => <li key={reason}>{reason}</li>)}
            </ul>
          </section>

          <section className="evidence-block">
            <div className="evidence-heading">
              <h3>Evidence trail</h3>
              <span>{selectedClaim.evidence.length} {selectedClaim.evidence.length === 1 ? 'anchor' : 'anchors'}</span>
            </div>
            <EvidenceTrail
              variant="claim"
              items={selectedClaim.evidence.map((evidence) => ({
                id: evidence.anchorId,
                locator: evidence.locator,
                summary: evidence.paraphrase,
                excerpt: evidence.excerpt,
                sourceUrl: evidence.sourceUrl,
                publisher: evidence.publisher,
              }))}
            />
          </section>

          <div className="record-strip">
            <span>Canonical claim</span>
            <code>{selectedClaim.claimId}</code>
          </div>
        </RecordInspector>
      </div>

      <footer>
        <div>
          <strong>Evidence before inference.</strong>
          <p>Only verified, declared positions from the canonical MAW-AUS snapshot are shown.</p>
        </div>
        <div className="footer-meta">
          <span>Snapshot SHA-256</span>
          <code>{data.snapshotSha256}</code>
        </div>
      </footer>
    </main>
  );
}
