# Canonical glossary

**Ontology version:** 0.3.0
**Release status:** Frozen implementation baseline  
**Frozen:** 17 September 2026  
**Approval record:** `04-validation/human-review-and-ontology-freeze.2026-09-17.md`

## Core objects

### Entity

A persistent thing that can participate in relationships or events and has a canonical identity. Entity types are mutually exclusive at the top level.

### Organisation

A legally or operationally identifiable body composed of people, including a department, regulator, company, union, association, charity, fund trustee or informal organisation with stable identity.

Government status, company status and representative function are subtypes, not separate top-level entity types.

### Office

A persistent constitutional, statutory, corporate or organisational position that may have different occupants over time. Example: Treasurer or Chair of APRA.

### Person

A natural person. A person is connected to an office or organisation through dated relationships and must not inherit the office's permanent powers as personal attributes.

### Arrangement

A durable coordination structure without a single ordinary legal personality, such as an intergovernmental council, treaty-based partnership or recurring network.

### Scheme

A formal program, regulatory system, funding mechanism, compulsory market or administered process. A scheme may persist while its administrator changes.

### Product

A formally identifiable offering made available by an organisation, with an identity that can persist across name changes. A product is distinct from the organisation that offers it and from the regulatory scheme governing it. In the superannuation pilot, each MySuper product is anchored to its APRA Product Unique Identifier.

### Asset

An infrastructure, concession or controlled resource whose owner and operator may differ. Examples include an airport, registry concession or electricity network.

### Place

A geographic or jurisdictional unit used to scope authority and delivery, such as Australia, a state, an LGA or a service region.

### Reform

A bounded proposed or enacted change to law, regulation, policy, funding, administration or institutional design. A broad political objective is not a reform until it has an identifiable scope.

### Event

A dated occurrence involving entities: appointment, contract, consultation, submission, decision, vote, test result, merger or other change. Events preserve chronology and may support one or more relationships.

### Reform component

A stable, source-defined part of a reform proposal that can be evaluated separately. Components prevent a multi-part reform from being reduced to one binary position.

### Claim

An attributed, time-bounded statement by a canonical actor about a canonical reform component. A claim records its stance, statement, reasons, submission context, review state and evidence. Silence produces no claim.

### Source document

An immutable or retrievable item that can support an assertion. It is stored as an evidence record rather than treated as an ordinary institutional entity.

## Graph concepts

### Relationship

A directed, typed assertion connecting a subject entity to an object entity. Generic `CONNECTED_TO` relationships are prohibited.

### Predicate

The controlled verb defining a relationship's meaning, such as `REGULATES`, `APPOINTS`, `OFFERS` or `SUPPORTS_REFORM`.

### Mechanism

The concrete process through which an actor can affect another entity or reform. Mechanisms include legal authority, appointment, funding, licensing, contracting, delivery refusal or information production.

### Resistance channel

One of the fourteen domains in which reform may be altered or obstructed: legislative, executive, judicial review, federalism, regulatory, fiscal, capital, professional, delivery, information, consultative, industrial, electoral or reputational.

A channel classifies a mechanism; it does not prove that resistance occurred.

### Decision stage

A phase in a reform pathway: agenda formation, policy design, consultation, authorization, rulemaking, funding, implementation, enforcement, review or evaluation.

### Chokepoint

A stage or dependency at which a documented actor or mechanism can materially condition progression. A graph bottleneck is not automatically a real-world chokepoint.

### Pathway

A constrained sequence of typed relationships and events connecting a reform proposal to an outcome.

## Evidence concepts

### Assertion

A claim encoded in the system. Assertions are classified as observed, declared, derived or hypothetical.

### Evidence record

Metadata and a precise anchor connecting a source document to an assertion.

### Evidence anchor

The page, paragraph, table row, register entry, section or URL fragment that supports a claim.

### Source snapshot

A captured version of a source at a retrieval time, identified by a content hash where archiving is permitted.

### Valid time

The period during which the claim was true in the world.

### Recorded time

The period during which the system held a particular version of the claim. This permits reconstruction without hindsight leakage.

### Review state

The workflow status of an assertion: proposed, verified, disputed, rejected or superseded.

### Confidence

The remaining uncertainty in identity, dates or evidentiary interpretation after considering the available sources.

## Identity concepts

### Canonical ID

An immutable internal identifier. It never changes when an entity is renamed.

### External ID

An identifier assigned by an authoritative external system, such as ABN, ACN, register ID or contract notice ID.

### Alias

A current, former, trading or abbreviated name attached to a canonical entity with provenance and, where relevant, dates.

### Succession

A documented transition in which one organisation, office, scheme or asset replaces or inherits functions from another. Succession does not imply identity.

### Identity resolution

The process of deciding whether source records refer to an existing canonical entity or require a new entity.

## Analytical distinctions

### Formal authority

Power conferred by law, delegation, office or binding organisational rules.

### Resource dependence

Reliance on funding, contracts, licences, compulsory flows, infrastructure or another controlled resource.

### Routine access

Repeated, documented entry to a consultation, advisory, bargaining or decision process.

### Personnel circulation

Movement of people between institutions through employment, appointment, secondment or board service.

### Observed action

A documented act concerning a reform, distinct from an assumed capacity or general institutional position.

### Coverage universe

The complete set of records claimed by a named authoritative registry for a specified date and scope.

### Completeness

The proportion and disposition of a declared coverage universe: matched, unmatched, excluded with reason or awaiting review. It is never an assertion of absolute national exhaustiveness.

### Source adapter

A reproducible process that snapshots or references a source and emits candidate structured records without silently resolving uncertain identities.
