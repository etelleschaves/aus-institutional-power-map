import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const sourcePath = resolve(
  process.cwd(),
  process.argv[2] ??
    '../../06-phase3/contracts/examples/institutional-domain-registry.2026-09-27.json',
);
const outputPath = resolve(process.cwd(), 'public/data/domain-registry.v0.1.0.json');
const source = JSON.parse(readFileSync(sourcePath, 'utf8'));

if (source.schemaVersion !== '0.1.0') {
  throw new Error(`Unsupported domain-registry version: ${source.schemaVersion}`);
}
if (source.registryStatus !== 'approved') {
  throw new Error('The domain hub only accepts an approved registry.');
}
if (source.controls?.nextDomain !== 'unassigned') {
  throw new Error('The next institutional domain must remain unassigned at this gate.');
}
if (source.controls?.mcpDeployment !== 'paused') {
  throw new Error('The MCP deployment pause must remain explicit in the registry.');
}

mkdirSync(dirname(outputPath), { recursive: true });
writeFileSync(outputPath, `${JSON.stringify(source)}\n`);
console.log(`Built domain registry with ${source.domains.length} approved applications.`);
