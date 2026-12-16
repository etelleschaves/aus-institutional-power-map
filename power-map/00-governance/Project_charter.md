# Project charter

**Project:** Australian institutional power map  
**Charter version:** 0.1  
**Status:** Adopted for Phase 0 prototyping  
**Date:** 10 September 2026

## Mission

Create an evidence-backed, time-versioned research system that explains how a specified Australian reform can be authorised, funded, modified, implemented, delayed or defeated.

The project maps institutional mechanisms. It does not infer ideological unity, corruption or coordination from inclusion, proximity or co-membership.

## Primary questions

For a reform, institution, place and date, the system should answer:

1. Which offices possess formal decision authority?
2. Which organisations control relevant money, appointments, standards, information, infrastructure or delivery capacity?
3. Which actors possess documented access to the process?
4. Which actors have taken a documented position or action?
5. Through which mechanism could or did each actor affect the outcome?
6. What evidence supports each answer, when was it true and when was it verified?

## Initial users

- a researcher constructing and testing reform histories;
- a reviewer checking claims and entity resolution;
- an analyst querying the graph through an application or MCP;
- an ontology or source steward maintaining definitions and adapters.

One person may hold several roles during the private prototype, but the system must preserve the distinction between proposing and verifying a consequential assertion.

## Phase 0 scope decisions

- Build for private, local research first. Public publication is a later decision.
- Treat the database as canonical once implemented. Obsidian will hold research notes, generated views and reviewed change proposals.
- Include organisation, office, reform, event and evidence records in the first pilot.
- Add people only where an officeholder or documented appointment is necessary to represent the pilot.
- Use the superannuation annual performance test as the first reform domain.
- Defer predictive simulation, comprehensive national ingestion and public person dossiers.

## Non-goals

- proving the existence of a single ruling network;
- ranking all people or organisations on one universal power scale;
- inferring private intent;
- treating meetings, shared boards or funding as proof of control;
- collecting private personal information;
- producing an exhaustive national graph in the MVP;
- allowing an agent to publish unreviewed claims.

## Record authority

The future canonical store will contain reviewed structured records. Source snapshots are immutable evidence. Obsidian notes may explain, annotate or propose changes but are not independently authoritative.

When sources conflict, the system preserves both claims and their provenance. A later record may supersede a prior assertion without deleting the historical record.

## Governance roles

### Researcher

- identifies sources;
- proposes entities, events and relationships;
- records evidence anchors and uncertainty;
- does not mark their own sensitive inference as verified when an independent reviewer is available.

### Reviewer

- verifies that evidence supports the precise predicate;
- checks identity, time bounds and neutral wording;
- may verify, dispute, reject or supersede a proposal.

### Ontology steward

- owns definitions and predicate semantics;
- prevents duplicate or overlapping relationship types;
- approves schema and controlled-vocabulary releases.

### Source steward

- owns a source adapter or manual source family;
- documents access, licensing, cadence and parser limitations;
- investigates source-schema changes.

### System administrator

- controls access, backups and MCP permissions;
- cannot convert technical access into evidentiary approval.

## Change control

1. Propose a change with a concrete use case and sample record.
2. Check whether an existing term already represents the concept.
3. Encode the same evidence before and after the proposed change.
4. Record compatibility and migration effects.
5. Obtain ontology-steward approval.
6. Release using semantic schema versions.

Patch releases clarify wording or constraints without changing meaning. Minor releases add backward-compatible terms. Major releases change record meaning or compatibility.

## Publication and reputational safeguards

- Use public-interest, publicly available sources.
- Separate allegation, charge, finding, conviction, acquittal and overturned finding.
- Attribute contested claims to their source.
- Do not infer affiliation, faction, influence or opposition from social proximity alone.
- Require human review before exporting consequential profiles about living people.
- Provide evidence, dates and correction mechanisms with any published assertion.

## Phase 0 exit gate

Phase 0 exits when:

- the glossary and assertion rules are internally consistent;
- all schemas validate;
- the pilot fixture passes structural and referential checks;
- two researchers independently encode the designated sample sources;
- disagreements are adjudicated and incorporated into the current ontology version (`0.3.0`) or explicitly accepted.
