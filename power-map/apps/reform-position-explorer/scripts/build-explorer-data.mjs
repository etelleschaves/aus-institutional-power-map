import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const snapshotPath = resolve(
  process.cwd(),
  process.argv[2] ??
    '../../05-phase2/reform/canonical-export.2026-09-17/canonical-snapshot.json',
);
const outputPath = resolve(process.cwd(), 'app/explorer-data.json');
const snapshotBytes = readFileSync(snapshotPath);
const snapshot = JSON.parse(snapshotBytes.toString('utf8'));
const tables = snapshot.tables;

const byId = (records, key) => new Map(records.map((record) => [record[key], record]));
const entities = byId(tables.entities, 'entity_id');
const components = [...tables.reform_components].sort(
  (left, right) => left.sort_order - right.sort_order,
);
const componentIds = new Set(components.map((component) => component.component_id));
const evidenceSources = byId(tables.evidence_sources, 'evidence_source_id');
const anchors = byId(tables.evidence_anchors, 'anchor_id');
const events = byId(tables.events, 'event_id');

const aliasesByEntity = new Map();
for (const alias of tables.entity_aliases) {
  const aliases = aliasesByEntity.get(alias.entity_id) ?? [];
  aliases.push(alias.name);
  aliasesByEntity.set(alias.entity_id, aliases);
}

const evidenceByClaim = new Map();
for (const link of tables.claim_evidence) {
  const anchor = anchors.get(link.anchor_id);
  const source = evidenceSources.get(link.evidence_source_id);
  if (!anchor || !source) continue;
  const pageMatch = anchor.locator?.match(/PDF p\.?\s*(\d+)/i);
  const sourceUrl = pageMatch
    ? `${source.canonical_url}#page=${pageMatch[1]}`
    : source.canonical_url;
  const evidence = evidenceByClaim.get(link.claim_id) ?? [];
  evidence.push({
    anchorId: anchor.anchor_id,
    locator: anchor.locator,
    paraphrase: anchor.paraphrase,
    excerpt: anchor.extracted_text
      ? anchor.extracted_text.replace(/\s+/g, ' ').trim().slice(0, 560)
      : null,
    sourceTitle: source.title,
    publisher: source.publisher,
    sourceUrl,
    contentHash: source.content_hash,
  });
  evidenceByClaim.set(link.claim_id, evidence);
}

const categoryLabels = {
  advocacy_network: 'Advocacy network',
  consumer_advocacy_organisation: 'Consumer advocate',
  industry_peak_body: 'Industry peak',
  joint_policy_submission: 'Joint submission',
  professional_body: 'Professional body',
  research_institute: 'Research institute',
  superannuation_entity: 'Super fund',
};

const canonicalClaims = tables.claims
  .filter(
    (claim) =>
      componentIds.has(claim.component_id) && claim.review_status === 'verified',
  )
  .map((claim) => {
    const actor = entities.get(claim.claimant_id);
    const component = components.find(
      (candidate) => candidate.component_id === claim.component_id,
    );
    const subtype = actor.entity_subtypes?.[0] ?? actor.entity_type;
    return {
      claimId: claim.claim_id,
      actorId: actor.entity_id,
      actorName: actor.canonical_name,
      actorAliases: aliasesByEntity.get(actor.entity_id) ?? [],
      actorType: categoryLabels[subtype] ?? subtype.replaceAll('_', ' '),
      componentId: component.component_id,
      componentKey: component.component_key,
      componentName: component.name,
      submissionEventId: claim.submission_event_id,
      submissionEventName: events.get(claim.submission_event_id)?.name ?? null,
      stance: claim.stance,
      statement: claim.statement,
      reasons: claim.reasons,
      claimKind: claim.claim_kind,
      assertionType: claim.assertion_type,
      confidence: claim.confidence,
      reviewStatus: claim.review_status,
      validFrom: claim.valid_from,
      evidence: (evidenceByClaim.get(claim.claim_id) ?? []).sort((left, right) =>
        left.locator.localeCompare(right.locator),
      ),
    };
  })
  .sort(
    (left, right) =>
      left.actorName.localeCompare(right.actorName) ||
      components.findIndex((item) => item.component_id === left.componentId) -
        components.findIndex((item) => item.component_id === right.componentId),
  );

const actorIds = [...new Set(canonicalClaims.map((claim) => claim.actorId))];
const actors = actorIds
  .map((actorId) => {
    const firstClaim = canonicalClaims.find((claim) => claim.actorId === actorId);
    return {
      actorId,
      name: firstClaim.actorName,
      aliases: firstClaim.actorAliases,
      type: firstClaim.actorType,
    };
  })
  .sort((left, right) => left.name.localeCompare(right.name));

const output = {
  schemaVersion: '0.1.0',
  snapshotDate: snapshot.snapshot_date,
  snapshotSha256: createHash('sha256').update(snapshotBytes).digest('hex'),
  reform: {
    title: 'Strengthening the Superannuation Performance Test',
    subtitle: '2026 public-submission position map',
  },
  stats: {
    actors: actors.length,
    claims: canonicalClaims.length,
    components: components.length,
    evidenceAnchors: canonicalClaims.reduce(
      (total, claim) => total + claim.evidence.length,
      0,
    ),
  },
  components: components.map((component) => ({
    componentId: component.component_id,
    key: component.component_key,
    name: component.name,
    description: component.description,
    sortOrder: component.sort_order,
  })),
  actors,
  claims: canonicalClaims,
};

mkdirSync(dirname(outputPath), { recursive: true });
writeFileSync(outputPath, `${JSON.stringify(output, null, 2)}\n`);
console.log(
  `Built ${output.stats.claims} claims for ${output.stats.actors} actors from ${snapshot.snapshot_date}.`,
);
