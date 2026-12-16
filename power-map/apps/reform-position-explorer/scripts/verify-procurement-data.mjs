import { createHash } from 'node:crypto';
import { readFileSync, statSync } from 'node:fs';
import { resolve } from 'node:path';

const sourcePath = resolve(
  process.cwd(),
  '../../06-phase3/contracts/examples/procurement-landscape.2026-09-26.json',
);
const projectionPath = resolve(
  process.cwd(),
  'public/data/procurement-landscape.v0.1.0.json',
);
const sourceBytes = readFileSync(sourcePath);
const source = JSON.parse(sourceBytes.toString('utf8'));
const projection = JSON.parse(readFileSync(projectionPath, 'utf8'));
const checks = [];

function check(name, actual, expected) {
  const pass = JSON.stringify(actual) === JSON.stringify(expected);
  checks.push({ name, pass, actual, expected });
  if (!pass) throw new Error(`${name}: expected ${JSON.stringify(expected)}, received ${JSON.stringify(actual)}`);
}

function cents(value) {
  const [whole, fraction = ''] = String(value).split('.');
  return BigInt(whole) * 100n + BigInt(fraction.padEnd(2, '0').slice(0, 2));
}

function summary(contracts) {
  const total = contracts.reduce((sum, contract) => sum + cents(contract.reportedValueAud), 0n);
  return { count: contracts.length, value: `${total / 100n}.${String(total % 100n).padStart(2, '0')}` };
}

function ranking(idField, nameField) {
  const groups = new Map();
  for (const contract of projection.contracts) {
    const current = groups.get(contract[idField]) ?? { id: contract[idField], name: contract[nameField], contracts: [] };
    current.contracts.push(contract);
    groups.set(contract[idField], current);
  }
  return [...groups.values()]
    .map((item) => ({ id: item.id, name: item.name, ...summary(item.contracts) }))
    .sort((left, right) => cents(right.value) > cents(left.value) ? 1 : cents(right.value) < cents(left.value) ? -1 : left.name.localeCompare(right.name));
}

check('schema_version', projection.schemaVersion, '0.1.0');
check('reconciliation_status', projection.reconciliation.status, 'pass');
check(
  'frozen_payload_hash',
  projection.frozenPayloadSha256,
  createHash('sha256').update(sourceBytes).digest('hex'),
);
check('headline_counts', projection.stats, source.stats);
check('included_population', summary(projection.contracts), { count: 1023, value: '359034090.22' });
check('relationship_count', projection.relationships.length, 1019);
check('highest_value_notice', [...projection.contracts].sort((a, b) => Number(b.reportedValueAud) - Number(a.reportedValueAud))[0].contractNoticeId, 'CN4165863');
check('lowest_value_notice', [...projection.contracts].sort((a, b) => Number(a.reportedValueAud) - Number(b.reportedValueAud) || a.contractNoticeId.localeCompare(b.contractNoticeId))[0].contractNoticeId, 'CN4179004');
check('top_agency', ranking('agencyId', 'agencyName')[0], {
  id: 'ent-47ec61eb8f7f5aa8b70874b9c30bea69',
  name: 'Department of Health, Disability and Ageing',
  count: 167,
  value: '76522394.53',
});
check('top_supplier', ranking('supplierId', 'supplierName')[0], {
  id: 'ent-7cf2de0c04695fc2bc850c4f6c9a0234',
  name: 'KPMG',
  count: 84,
  value: '34196690.14',
});
check(
  'active_on_2026_06_30',
  summary(projection.contracts.filter((contract) => contract.startDate <= '2026-06-30' && contract.endDate >= '2026-06-30')),
  { count: 707, value: '284097610.67' },
);
check(
  'minimum_value_1m',
  summary(projection.contracts.filter((contract) => cents(contract.reportedValueAud) >= 100000000n)),
  { count: 62, value: '153039621.56' },
);
check(
  'fy_start_date_window',
  summary(projection.contracts.filter((contract) => contract.startDate >= '2025-07-01' && contract.startDate <= '2026-06-30')),
  { count: 946, value: '318982839.46' },
);

const consolidated = projection.relationships
  .filter((relationship) => relationship.contractNoticeIds.length > 1)
  .map((relationship) => ({
    relationshipId: relationship.relationshipId,
    contractNoticeIds: [...relationship.contractNoticeIds].sort(),
  }))
  .sort((left, right) => left.relationshipId.localeCompare(right.relationshipId));
check('consolidated_relationships', consolidated, [
  { relationshipId: 'rel-1dbfe3723e8c5845bf2e21c6b8551e9b', contractNoticeIds: ['CN4230040', 'CN4232341'] },
  { relationshipId: 'rel-25523324421d55a3b1bfae15217a82fc', contractNoticeIds: ['CN4226872', 'CN4226878'] },
  { relationshipId: 'rel-508da9ebc636515284c43ddf41e0d10e', contractNoticeIds: ['CN4211915', 'CN4211917'] },
  { relationshipId: 'rel-6ff0b68f37a15587a0b7fb597b07641c', contractNoticeIds: ['CN4251526', 'CN4251527'] },
]);

const excludedNoticeIds = projection.unresolved
  .filter((item) => item.proposedRecordType === 'event')
  .map((item) => item.contractNoticeId)
  .sort();
check('excluded_notice_ids', excludedNoticeIds, ['CN4167571', 'CN4219629', 'CN4227710', 'CN4245807', 'CN4248599']);
check(
  'excluded_not_in_canonical_contracts',
  projection.contracts.filter((contract) => excludedNoticeIds.includes(contract.contractNoticeId)).length,
  0,
);
check(
  'contract_evidence_coverage',
  projection.contracts.filter((contract) => contract.evidence.length === 1).length,
  1023,
);
check('projection_under_3mb', statSync(projectionPath).size < 3_000_000, true);

console.log(JSON.stringify({ status: 'pass', checkCount: checks.length, checks }, null, 2));
