# MAW-AUS

MAW-AUS consists of a set of research outputs and a knowledge graph of areas and levels of institutional authority, procurement, appointments, interlocks, and positions taken on areas of reform, for the Commonwealth and each State.

These outputs include various versions of an ontology, sets of research on particular topics and sources, code to test various properties and assertions, databases and an MCP instance running locally, and web-based applications to explore parts of the data. All are located under `power-map/`.

## Contents

- Various documents on overall approach, design, and plans.
- Under `power-map/00-governance/` to `04-validation/` are documents on data governance, definitions and terminology, lists of terms and values, schemas (for most types of entity, claim, relationship, event, supporting evidence, procurement, appointment), lists of sources, and tests to perform double-coding.
- Under `power-map/05-phase2/` to `14-article-lens/` are sets of documents and other files relating to particular areas of research, namely: superannuation; procurement and use of consultants (via AusTender); appointments and interlocks; housing and land use; explanations; positions held; and institutions as viewed "through the lens" of particular articles.
- Under `power-map/system/` are files and code to ingest data into local databases and set up and run an MCP instance (see [power-map/system/README.md](power-map/system/README.md)).
- Under `power-map/apps/` are various applications and prototype applications to explore positions, procurement, appointments, institutions, and cases.

## Getting started

You may wish to read many of the `.md` files on GitHub, or treat the top level of the repository as an Obsidian vault. To set up the local databases and MCP instance, copy `.env.example` to `.env` under `power-map/system/` and proceed as per [power-map/system/README.md](power-map/system/README.md). To run the Reform Position Explorer application, change to directory `power-map/apps/reform-position-explorer/`, install npm packages, and run the development server.

## Data and sources

All sources of information used to support claims are available publicly, mainly from various Commonwealth and State legislation websites, AusTender, APRA, ACCC, Annual Reports, and other publications and lists of officers. No login details, password-protected databases, or restricted scrapes are included, being excluded by entries in `.gitignore`.
