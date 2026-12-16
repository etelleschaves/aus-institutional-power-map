import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const sourcePath = resolve(
  process.cwd(),
  process.argv[2] ??
    '../../06-phase3/contracts/examples/procurement-landscape.2026-09-26.json',
);
const outputPath = resolve(
  process.cwd(),
  'public/data/procurement-landscape.v0.1.0.json',
);
const sourceBytes = readFileSync(sourcePath);
const source = JSON.parse(sourceBytes.toString('utf8'));

const compactEvidence = (item) => ({
  anchorId: item.anchorId,
  locator: item.locator,
  paraphrase: item.paraphrase,
  publisher: item.publisher,
  reviewStatus: item.reviewStatus,
  sourceUrl: item.sourceUrl,
});

if (source.schemaVersion !== '0.1.0') {
  throw new Error(`Unsupported procurement read-model version: ${source.schemaVersion}`);
}
if (source.reconciliation?.status !== 'pass') {
  throw new Error('Procurement explorer requires a passing reconciliation.');
}

const output = {
  schemaVersion: source.schemaVersion,
  generatedAt: source.generatedAt,
  snapshotDate: source.snapshotDate,
  snapshotSha256: source.snapshotSha256,
  frozenPayloadSha256: createHash('sha256').update(sourceBytes).digest('hex'),
  dataSource: source.dataSource,
  collection: source.collection,
  metricDefinitions: source.metricDefinitions,
  reconciliation: source.reconciliation,
  stats: source.stats,
  concentration: source.concentration,
  filterValues: source.filterValues,
  entities: source.entities.map((entity) => ({
    entityId: entity.entityId,
    name: entity.name,
    roles: entity.roles,
    aliases: entity.aliases,
    externalIdentifiers: entity.externalIdentifiers,
    noticeCount: entity.noticeCount,
    uniqueCounterparties: entity.uniqueCounterparties,
    totalReportedValueAud: entity.totalReportedValueAud,
    reportedValueSharePercent: entity.reportedValueSharePercent,
    agencySupplierConcentration: entity.agencySupplierConcentration,
    supplierAgencyConcentration: entity.supplierAgencyConcentration,
    evidence: entity.evidence
      .filter((item) => item.sourceType === 'official_register')
      .slice(0, 1)
      .map(compactEvidence),
  })),
  categories: source.categories,
  relationships: source.relationships.map((relationship) => ({
    ...relationship,
    evidence: [],
  })),
  contracts: source.contracts.map((contract) => ({
    ...contract,
    evidence: contract.evidence.map(compactEvidence),
  })),
  unresolved: source.unresolved,
  controls: source.controls,
};

mkdirSync(dirname(outputPath), { recursive: true });
writeFileSync(outputPath, `${JSON.stringify(output)}\n`);
console.log(
  `Built procurement explorer data with ${output.stats.contractNotices} notices and ${output.stats.relationships} relationships.`,
);
