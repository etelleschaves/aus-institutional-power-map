import registry from '../../public/data/domain-registry.v0.1.0.json';

export type DomainKey = 'domains' | 'reform' | 'procurement';

export type DomainDescriptor = {
  id: Exclude<DomainKey, 'domains'>;
  name: string;
  shortName: string;
  route: string;
  status: 'approved';
  mechanism: string;
  question: string;
  population: string;
  snapshotDate: string;
  entityRoles: string[];
  recordTypes: string[];
  filters: string[];
  metrics: { value: string; label: string }[];
  interpretationBoundary: string;
};

export const domainRegistry = registry.domains as DomainDescriptor[];
export const architectureLayers = registry.architectureLayers;
export const extensionRequirements = registry.extensionRequirements;
