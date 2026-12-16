import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const registryPath = resolve(process.cwd(), 'public/data/domain-registry.v0.1.0.json');
const registry = JSON.parse(readFileSync(registryPath, 'utf8'));
const reform = JSON.parse(readFileSync(resolve(process.cwd(), 'app/explorer-data.json'), 'utf8'));
const procurement = JSON.parse(readFileSync(resolve(process.cwd(), 'public/data/procurement-landscape.v0.1.0.json'), 'utf8'));
const checks = [];

function check(name, actual, expected) {
  const pass = JSON.stringify(actual) === JSON.stringify(expected);
  checks.push({ name, pass, actual, expected });
  if (!pass) {
    throw new Error(`${name}: expected ${JSON.stringify(expected)}, received ${JSON.stringify(actual)}`);
  }
}

const ids = registry.domains.map((domain) => domain.id);
const routes = registry.domains.map((domain) => domain.route);
const reformDomain = registry.domains.find((domain) => domain.id === 'reform');
const procurementDomain = registry.domains.find((domain) => domain.id === 'procurement');

check('schema_version', registry.schemaVersion, '0.1.0');
check('registry_status', registry.registryStatus, 'approved');
check('domain_ids', ids, ['reform', 'procurement']);
check('domain_routes', routes, ['/', '/procurement']);
check('unique_domain_ids', new Set(ids).size, ids.length);
check('unique_domain_routes', new Set(routes).size, routes.length);
check('approved_domains', registry.domains.every((domain) => domain.status === 'approved'), true);
check('reform_registry_metrics', reformDomain.metrics, [
  { value: String(reform.stats.actors), label: 'actors' },
  { value: String(reform.stats.claims), label: 'claims' },
  { value: String(reform.stats.components), label: 'reform components' },
  { value: String(reform.stats.evidenceAnchors), label: 'evidence anchors' },
]);
check('procurement_registry_metrics', procurementDomain.metrics, [
  { value: procurement.stats.contractNotices.toLocaleString('en-US'), label: 'notices' },
  { value: procurement.stats.relationships.toLocaleString('en-US'), label: 'relationships' },
  { value: String(procurement.stats.agencies), label: 'agencies' },
  { value: String(procurement.stats.suppliers), label: 'suppliers' },
]);
check('domain_contract_completeness', registry.domains.every((domain) => (
  domain.mechanism &&
  domain.question &&
  domain.population &&
  domain.interpretationBoundary &&
  domain.entityRoles.length > 0 &&
  domain.recordTypes.length > 0 &&
  domain.filters.length > 0 &&
  domain.metrics.length > 0
)), true);
check('architecture_layer_order', registry.architectureLayers.map((layer) => layer.name), [
  'Source',
  'Identity',
  'Activity',
  'Assertion',
  'Evidence',
  'Application',
]);
check('extension_requirement_count', registry.extensionRequirements.length, 6);
check('next_domain_unassigned', registry.controls.nextDomain, 'unassigned');
check('mcp_deployment_paused', registry.controls.mcpDeployment, 'paused');

console.log(JSON.stringify({ status: 'pass', checkCount: checks.length, checks }, null, 2));
