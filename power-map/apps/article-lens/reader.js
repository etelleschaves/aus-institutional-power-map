/* Local, read-only view of validated Article Lens 0.2 packets. No network calls. */
"use strict";

(() => {
  const MODE_LABELS = Object.freeze({
    proposal: "Proposal", announcement: "Announcement", authority: "Institutional power",
    reported_action: "Reported action", documented_action: "Documented action",
    analysis: "Analysis", identity: "Identity", jurisdiction: "Jurisdiction",
    negative_finding: "Evidenced non-action", unknown: "Unknown"
  });
  const DISCOVERY_LABELS = Object.freeze({
    explicit: "Named in article", resolved_reference: "Unnamed reference resolved",
    external_documented: "Documented in another source",
    jurisdictional_lead: "Jurisdictional lead · participation unverified",
    context_only: "Background context"
  });
  const VIEWS = [
    ["reading", "Institutional Reading"],
    ["situation", "Situation"], ["claims", "Claims"], ["actors", "Actors & connections"],
    ["timeline", "Timeline"], ["recommendations", "Recommendations"],
    ["quantities", "Quantity checks"], ["gaps", "Open questions"], ["provenance", "Provenance"]
  ];
  const FILTERED_VIEWS = new Set(["claims", "actors", "timeline"]);
  const words = value => String(value ?? "").replaceAll("_", " ");
  const displayNumber = value => {
    const number = Number(value);
    return Number.isFinite(number) ? new Intl.NumberFormat("en-AU", {maximumFractionDigits: 4}).format(number) : String(value);
  };
  const dateLabel = value => !value || value.precision === "unknown" ? "Date not established" :
    `${value.value} (${value.precision})`;
  const safeSourceURL = value => {
    try {
      const url = new URL(value);
      if (url.protocol !== "https:" || url.username || url.password ||
          /[\u0000-\u0020\u007f\\]/.test(value)) return null;
      return url.href;
    } catch (_) { return null; }
  };
  const safeLocalURL = value => {
    if (typeof value !== "string" || !value || value.startsWith("/") ||
        value.includes("\\") || value.split("/").some(part => !part || part === "." || part === "..") ||
        /^[a-zA-Z]:/.test(value) || /[\u0000-\u001f\u007f]/.test(value)) return null;
    return "../../../" + value.split("/").map(encodeURIComponent).join("/");
  };
  const afterCutoff = (value, cutoff) => {
    if (!value || value.precision === "unknown" || !value.value) return false;
    return value.value > cutoff.slice(0, value.value.length);
  };
  const byID = rows => new Map((rows || []).map(row => [row.id, row]));
  const indexCase = packet => ({
    packet, case: packet.case, claims: byID(packet.case.claims),
    sources: byID(packet.case.sources), evidence: byID(packet.case.evidence),
    entities: byID(packet.case.entities),
    details: new Map(packet.claim_details.map(row => [row.claim_id, row])),
    sourceDetails: new Map(packet.source_details.map(row => [row.source_id, row])),
    edgeDetails: new Map(packet.connection_details.map(row => [row.connection_id, row]))
  });
  function claimTime(claim, ctx) {
    const anchors = claim.evidence_refs.map(id => ctx.evidence.get(id))
      .filter(anchor => anchor && anchor.role !== "metadata");
    let hasLate = false, hasUnknown = anchors.length === 0;
    for (const anchor of anchors) {
      const source = ctx.sources.get(anchor.source_id);
      if (!source || source.availability_at_cutoff === "unknown") hasUnknown = true;
      if (source?.availability_at_cutoff === "after") hasLate = true;
      const contentDate = ctx.sourceDetails.get(anchor.source_id)?.content_date;
      if (afterCutoff(contentDate, ctx.case.article.cutoff)) hasLate = true;
    }
    return {hasLate, hasUnknown, eligible: !hasLate && !hasUnknown};
  }
  function discoveryMatches(entity, selected) {
    if (selected === "all") return true;
    if (selected === "unnamed") return entity.discovery !== "explicit";
    return entity.discovery === selected;
  }
  function claimMatches(claim, ctx, filters) {
    const detail = ctx.details.get(claim.id);
    if (filters.mode !== "all" && detail?.mode !== filters.mode) return false;
    const actors = claim.entity_ids.map(id => ctx.entities.get(id)).filter(Boolean);
    if (filters.discovery !== "all" && !actors.some(actor => discoveryMatches(actor, filters.discovery))) return false;
    if (filters.time === "cutoff" && !claimTime(claim, ctx).eligible) return false;
    const query = filters.query.trim().toLocaleLowerCase();
    if (!query) return true;
    const haystack = [
      claim.id, claim.text, claim.kind, claim.status, claim.attribution || "",
      ...claim.limits, ...actors.flatMap(actor => [actor.id, actor.label]),
      ...(detail?.qualifiers || []), ...(detail?.conditions || []),
      ...(detail?.jurisdictions || []), detail?.mode || ""
    ].join(" ").toLocaleLowerCase();
    return haystack.includes(query);
  }

  // Pure helpers are available to the Node regression test without a browser.
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {safeSourceURL, safeLocalURL, afterCutoff, indexCase, claimTime, discoveryMatches, claimMatches};
  }
  if (typeof document === "undefined") return;

  const $ = id => document.getElementById(id);
  const el = (tag, text, className) => {
    const node = document.createElement(tag);
    if (text !== undefined && text !== null) node.textContent = text;
    if (className) node.className = className;
    return node;
  };
  const button = (label, action, className = "") => {
    const node = el("button", label, className);
    node.type = "button";
    node.addEventListener("click", action);
    return node;
  };
  const append = (parent, ...nodes) => { parent.append(...nodes.filter(Boolean)); return parent; };
  const paragraph = (text, className = "") => el("p", text, className);
  const chip = (text, kind = "") => el("span", text, "chip " + kind);
  const chips = (...items) => append(el("div", null, "chips"), ...items);
  const list = values => {
    const node = el("ul");
    for (const value of values) node.append(el("li", value));
    return node;
  };
  const field = (label, value) => append(el("div", null, "field"),
    el("span", label, "field-label"), el("div", value, "field-value"));
  const empty = text => el("div", text, "empty");
  const disclosure = (title, ...contents) => append(el("details"),
    el("summary", title), ...contents);
  const sectionHeading = (title, small) => append(el("div", null, "section-heading"),
    el("h2", title), small ? el("small", small) : null);
  const externalLink = (label, url) => {
    const safe = safeSourceURL(url);
    if (!safe) return el("span", label + " · link unavailable");
    const node = el("a", label);
    node.href = safe;
    node.target = "_blank";
    node.rel = "noopener noreferrer";
    return node;
  };
  const localLink = (label, path) => {
    const safe = safeLocalURL(path);
    if (!safe) return el("span", label + " · invalid local path");
    const node = el("a", label, "archive-link");
    node.href = safe;
    node.target = "_blank";
    node.rel = "noopener noreferrer";
    return node;
  };
  const data = window.ARTICLE_LENS_DATA;
  if (!data || data.version !== "0.2.0" || !Array.isArray(data.cases) || !data.cases.length) {
    $("view").append(empty("The validated Lens 0.2 data bundle is missing. Generate data.js with the local Lens build command; this reader never fetches or analyses articles itself."));
    $("filter-panel").hidden = true;
    return;
  }
  const state = {caseIndex: Math.max(0, data.cases.findIndex(row => row.packet_id.includes("grattan"))),
    view: "reading", query: "", mode: "all", discovery: "all", time: "all"};
  let ctx = indexCase(data.cases[state.caseIndex]);
  let lastDialogTrigger = null;
  const visibleClaims = () => ctx.case.claims.filter(claim => claimMatches(claim, ctx, state));
  const namedEntity = id => ctx.entities.get(id)?.label || id;
  const claimButton = (id, label) => button(label || id, event => openClaim(id, event.currentTarget), "claim-link");
  const claimButtons = ids => append(el("div", null, "claim-buttons"),
    ...ids.map(id => claimButton(id)));
  const availabilityChip = claim => {
    const time = claimTime(claim, ctx);
    if (time.hasLate) return chip("Uses later enrichment", "late");
    if (time.hasUnknown) return chip("Evidence date uncertain", "partial");
    return chip("Sources published by cutoff", "context");
  };
  function modeChip(claim) {
    const mode = ctx.details.get(claim.id)?.mode || claim.kind;
    return chip(MODE_LABELS[mode] || words(mode), mode);
  }
  function claimCard(claim) {
    const detail = ctx.details.get(claim.id);
    const node = el("article", null, "claim-card");
    append(node, chips(modeChip(claim), chip(claim.id, "mono"), availabilityChip(claim)),
      paragraph(claim.text));
    append(node, el("div",
      detail?.mode === "proposal" ? "A source recommendation; adoption is not established by its inclusion." :
      detail?.mode === "authority" ? "A conditional capability, not evidence that this power was exercised." :
      detail?.mode === "announcement" ? "An announcement is not proof of subsequent performance." :
      claim.status === "source_reported" ? "An attributed account; read the evidence and limits before drawing conclusions." :
      "Read the evidence, qualifications and remaining limits.", "card-boundary"));
    append(node, button("Evidence & qualifications ↗", event => openClaim(claim.id, event.currentTarget), "card-action"));
    return node;
  }
  function clearReadingFragment() {
    if (/^#reading-section-\d+(?:-heading-\d+)?$/.test(window.location?.hash || "")) {
      window.history.replaceState(window.history.state, "", window.location.href.split("#")[0]);
    }
  }
  function showView(name, focus = false) {
    if (name !== state.view) clearReadingFragment();
    state.view = name;
    render();
    if (focus) $("content").focus();
  }
  function sourceEvidence(anchor) {
    const source = ctx.sources.get(anchor.source_id);
    const detail = ctx.sourceDetails.get(anchor.source_id);
    const node = el("div", null, "evidence-entry");
    if (!source) return append(node, paragraph("Unresolved source reference: " + anchor.source_id));
    const flag = source.availability_at_cutoff === "after" ? "Published after cutoff" :
      source.availability_at_cutoff === "unknown" ? "Publication date uncertain" : "Published by cutoff";
    append(node, chips(chip(anchor.id, "mono"), chip(words(anchor.role), "context"),
      chip(words(source.access), source.access === "full_text" ? "" : "partial"),
      chip(flag, source.availability_at_cutoff === "before_or_on" ? "context" : "late")));
    const link = externalLink(source.title, source.url);
    link.classList.add("source-title");
    append(node, link, paragraph(anchor.paraphrase),
      field("Locator", anchor.locator),
      field("Publication / retrieval", dateLabel(source.publication_date) + " / " + source.retrieved_on),
      field("Original inspection boundary", source.inspection_note));
    if (detail) {
      append(node, field("Edition / content date", detail.edition + " · " + dateLabel(detail.content_date)),
        field("Lens 0.2 provenance note", detail.inspection_note));
      if (detail.artifact) append(node, localLink("Open archived local source", detail.artifact.path),
        el("div", detail.artifact.path + "\nSHA-256 " + detail.artifact.sha256, "hash"));
      else append(node, paragraph("No immutable local source archive is bound to this source.", "note"));
    }
    return node;
  }
  function openClaim(id, trigger) {
    const claim = ctx.claims.get(id);
    if (!claim) return;
    if (!$("claim-dialog").open) lastDialogTrigger = trigger || document.activeElement;
    const detail = ctx.details.get(id);
    const body = $("dialog-body");
    body.replaceChildren();
    append(body, chips(modeChip(claim), chip(words(claim.status), claim.status),
      availabilityChip(claim)));
    const title = el("h2", id + " — " + (MODE_LABELS[detail?.mode] || words(claim.kind)));
    title.id = "dialog-title";
    append(body, title, paragraph(claim.text, "claim-fulltext"),
      field("Attributed to", claim.attribution || "Not assigned"),
      field("Entities", claim.entity_ids.map(namedEntity).join(" · ") || "None"),
      field("Original event-date field", dateLabel(claim.event_date) + " — not automatically a decision, commencement or exercise date."));
    const boundary = el("section", null, "dialog-section");
    append(boundary, el("h3", "Conditions & qualifications"),
      field("Jurisdictions", detail?.jurisdictions.join(" · ") || "Not separately assessed"),
      field("Assessment note", detail?.assessment_note || "Not recorded"));
    append(boundary, field("Conditions", detail?.conditions.length ? "" : "No additional conditions encoded; this is not a finding of unconditional power."));
    if (detail?.conditions.length) boundary.append(list(detail.conditions));
    if (detail?.qualifiers.length) append(boundary, el("h3", "Preserved qualifiers"), list(detail.qualifiers));
    append(boundary, el("h3", "Original claim limits"), list(claim.limits));
    body.append(boundary);
    const dates = el("section", null, "dialog-section");
    append(dates, el("h3", "Dates by meaning"));
    if (detail?.dates.length) {
      for (const item of detail.dates) append(dates,
        field(words(item.kind), dateLabel(item.date)),
        paragraph(item.note, "note"),
        paragraph("Evidence: " + (item.evidence_refs.join(", ") || "None"), "note"));
    } else dates.append(paragraph("No additional typed dates recorded. An unknown date has not been filled from a source publication date."));
    body.append(dates);
    const evidence = el("section", null, "dialog-section");
    append(evidence, el("h3", "Evidence anchors"));
    for (const eid of claim.evidence_refs) {
      const anchor = ctx.evidence.get(eid);
      if (anchor) evidence.append(sourceEvidence(anchor));
    }
    if (!claim.evidence_refs.length) evidence.append(paragraph("No substantive evidence attached. This remains an unresolved question."));
    body.append(evidence);
    const locals = ctx.packet.local_evidence.filter(row => row.claim_ids.includes(id));
    if (locals.length) {
      const local = el("section", null, "dialog-section");
      append(local, el("h3", "Supplementary local context"));
      for (const row of locals) append(local, localLink(row.id, row.path),
        paragraph(row.description), field("Locator", row.locator),
        field("Limits", row.limits), el("div", "SHA-256 " + row.sha256, "hash"));
      body.append(local);
    }
    const links = ctx.case.connections.filter(edge => edge.claim_ids.includes(id));
    if (links.length) append(body, append(el("section", null, "dialog-section"),
      el("h3", "Connections using this claim"), ...links.map(connectionCard)));
    append(body, paragraph("Lens 0.2 review: " + words(ctx.packet.review.status) +
      ". Human approval: false. Case-level review does not approve the annotation layer.", "notice"));
    if (!$("claim-dialog").open) $("claim-dialog").showModal();
    $("claim-dialog").scrollTop = 0;
    $("close-dialog").focus();
  }
  function connectionCard(edge) {
    const detail = ctx.edgeDetails.get(edge.id);
    const node = el("article", null, "link-row");
    append(node, chips(chip(MODE_LABELS[detail?.mode] || words(edge.kind), detail?.mode),
      chip(edge.id, "mono")),
      el("h3", namedEntity(edge.from) + " → " + namedEntity(edge.to)),
      paragraph(edge.predicate),
      paragraph(detail?.note || "See supporting claims for scope and limits.", "note"),
      claimButtons(edge.claim_ids));
    return node;
  }
  function readingInlines(parent, inlines) {
    for (const inline of inlines || []) {
      if (inline.type === "link") {
        parent.append(inline.link_kind === "local" ? localLink(inline.text, inline.href) :
          externalLink(inline.text, inline.href));
      } else {
        parent.append(el(inline.type === "strong" ? "strong" : inline.type === "emphasis" ? "em" : "span", inline.text));
      }
    }
    return parent;
  }
  function renderReading(view) {
    const reading = ctx.packet.institutional_reading;
    if (!reading || !reading.sections?.length) {
      $("view-status").textContent = "Institutional Reading unavailable in this saved bundle · Existing case views are unaffected.";
      append(view, empty("No Institutional Reading is included in this saved bundle. The Situation, Claims and Provenance views remain available; rebuild the local reader to include a preserved reading."),
        button("Open the situation →", () => showView("situation", true), "primary"));
      return;
    }
    const article = el("article", null, "institutional-reading");
    const intro = el("header", null, "reading-intro");
    append(intro, paragraph("INSTITUTIONAL READING", "eyebrow"), el("h2", reading.title),
      paragraph(reading.note, "reading-note"));
    const source = reading.source || ctx.packet.parent;
    if (source) append(intro, localLink(reading.kind === "preserved_study" ?
      "Open the preserved local study ↗" : reading.kind === "authored_study" ?
        "Open the full local study ↗" : "Open the original reviewed packet ↗", source.path),
      disclosure("Local source integrity", el("div", source.path + "\nSHA-256 " + source.sha256, "hash")));
    const contents = el("nav", null, "reading-contents");
    contents.setAttribute("aria-label", "Institutional Reading contents");
    append(contents, paragraph("IN THIS READING", "eyebrow"));
    const entries = el("ol");
    for (const [sectionIndex, section] of reading.sections.entries()) {
      const entry = el("li");
      const link = el("a", section.title);
      link.href = "#reading-section-" + sectionIndex;
      entry.append(link);
      const headings = section.blocks.map((block, blockIndex) => ({block, blockIndex}))
        .filter(({block}) => block.type === "heading");
      if (headings.length) {
        const subEntries = el("ol");
        for (const {block, blockIndex} of headings) {
          const sublink = readingInlines(el("a"), block.inlines?.map(inline => ({type: "text", text: inline.text})));
          sublink.href = "#reading-section-" + sectionIndex + "-heading-" + blockIndex;
          subEntries.append(append(el("li"), sublink));
        }
        entry.append(subEntries);
      }
      entries.append(entry);
    }
    append(contents, entries);
    append(article, intro, contents);
    for (const [sectionIndex, section] of reading.sections.entries()) {
      const content = el("section", null, "reading-section" + (sectionIndex === 0 ? " reading-central" : ""));
      const heading = el("h2", section.title);
      heading.id = "reading-section-" + sectionIndex;
      heading.setAttribute("tabindex", "-1");
      content.setAttribute("aria-labelledby", heading.id);
      content.append(heading);
      for (const [blockIndex, block] of section.blocks.entries()) {
        if (block.type === "list") {
          const items = el("ul", null, "reading-prose");
          for (const inlines of block.items || []) items.append(readingInlines(el("li"), inlines));
          content.append(items);
        } else if (block.type === "heading") {
          const subheading = readingInlines(el("h3"), block.inlines);
          subheading.id = "reading-section-" + sectionIndex + "-heading-" + blockIndex;
          subheading.setAttribute("tabindex", "-1");
          content.append(subheading);
        } else if (block.type === "paragraph") {
          content.append(readingInlines(el("p", null, "reading-prose"), block.inlines));
        }
      }
      const related = (section.claim_ids || []).filter(id => ctx.claims.has(id));
      if (related.length) append(content, append(el("aside", null, "reading-related"),
        paragraph("Related claims—not sentence-level verification of this narrative", "note"), claimButtons(related)));
      article.append(content);
    }
    view.append(article);
  }
  function renderSituation(view) {
    const panel = el("section", null, "panel");
    append(panel, el("p", "THE SITUATION", "eyebrow"),
      el("h2", "Read the situation through its institutions"),
      paragraph(ctx.case.scope.summary, "lede"));
    const primary = ctx.sources.get(ctx.case.article.source_id);
    if (primary) append(panel, externalLink(primary.title, primary.url),
      paragraph("Primary source · " + dateLabel(primary.publication_date) + " · " + words(primary.access), "note"));
    append(panel, disclosure("Case scope & exclusions", list(ctx.case.scope.limitations)),
      paragraph("This is a reader for saved research, not a new article analysis or a live status update.", "note"));
    view.append(panel);
    const sections = ctx.case.report.slice(0, 2);
    const firstIDs = [...new Set(sections.flatMap(section => section.claim_ids))].slice(0, 4);
    append(view, sectionHeading("Start with the evidence", "Exact claims from the saved packet"));
    const cards = el("div", null, "cards");
    for (const id of firstIDs) {
      const claim = ctx.claims.get(id);
      if (claim) cards.append(claimCard(claim));
    }
    view.append(cards);
    append(view, button("Explore all " + ctx.case.claims.length + " claims →", () => showView("claims", true), "primary"));
    const boundary = el("div", null, "notice");
    append(boundary, paragraph("Time is part of the explanation."),
      paragraph("The article cutoff is " + ctx.case.article.cutoff +
        ". Later research is marked separately. Publication before the cutoff does not establish that a mutable page's current contents existed then."));
    view.append(boundary);
  }
  function renderClaims(view) {
    const visible = visibleClaims();
    const ids = new Set(visible.map(claim => claim.id));
    if (!visible.length) { view.append(empty("No claims match these filters. Reset the filters to see the complete case.")); return; }
    const rendered = new Set();
    for (const section of ctx.case.report) {
      const claims = section.claim_ids.filter(id => ids.has(id) && !rendered.has(id)).map(id => ctx.claims.get(id));
      if (!claims.length) continue;
      append(view, sectionHeading(section.heading, claims.length + " claims"));
      const cards = el("div", null, "cards");
      for (const claim of claims) { rendered.add(claim.id); cards.append(claimCard(claim)); }
      view.append(cards);
    }
  }
  function renderActors(view) {
    const claims = visibleClaims();
    const claimIDs = new Set(claims.map(claim => claim.id));
    const linkedIDs = new Set(claims.flatMap(claim => claim.entity_ids));
    const query = state.query.trim().toLocaleLowerCase();
    const unrestricted = state.mode === "all" && state.time === "all" && !query;
    const actors = ctx.case.entities.filter(actor =>
      discoveryMatches(actor, state.discovery) &&
      (unrestricted || linkedIDs.has(actor.id)));
    $("view-status").textContent = actors.length + " of " + ctx.case.entities.length +
      " entities shown · " + claims.length + " of " + ctx.case.claims.length +
      " claims match · Discovery is not proof of participation.";
    append(view, paragraph("Discovery describes why an entity entered this case. An unnamed institutional lead is not automatically an event participant.", "notice"),
      sectionHeading("Actors & other entities", actors.length + " shown"));
    const cards = el("div", null, "cards");
    for (const actor of actors) {
      const card = el("article", null, "entity-card");
      append(card, el("h3", actor.label),
        chips(chip(words(actor.kind), "context"), chip(DISCOVERY_LABELS[actor.discovery] || words(actor.discovery))),
        paragraph(actor.rationale),
        paragraph("Inventory: " + words(actor.inventory.status) + " · " + actor.id, "note"));
      const related = claims.filter(claim => claim.entity_ids.includes(actor.id));
      if (related.length) append(card, claimButtons(related.map(claim => claim.id)));
      else append(card, paragraph("No claim survives the current filters for this entity.", "note"));
      append(card, disclosure("Identity checks & discovery evidence",
        paragraph(actor.inventory.note),
        paragraph("Queries: " + (actor.inventory.queries.join("; ") || "Not checked")),
        ...actor.inventory.matches.map(match => paragraph(match.inventory_id + " · " + match.record_id + " · " + match.label + " · " + match.pointer, "hash")),
        ...actor.evidence_refs.map(id => ctx.evidence.get(id)).filter(Boolean).map(sourceEvidence)));
      cards.append(card);
    }
    view.append(actors.length ? cards : empty("No actors match the current filters."));
    const edges = ctx.case.connections.filter(edge => edge.claim_ids.every(id => claimIDs.has(id)));
    append(view, sectionHeading("Typed connections", edges.length + " shown"),
      paragraph("Connections reuse the packet's claims. Their labels distinguish proposals, announcements, powers and actions; they are not canonical relationships.", "note"));
    const links = el("div", null, "stack");
    for (const edge of edges) links.append(connectionCard(edge));
    view.append(edges.length ? links : empty("No fully supported connection survives these filters."));
  }
  function renderTimeline(view) {
    const visible = visibleClaims();
    const rows = visible.flatMap(claim => (ctx.details.get(claim.id)?.dates || []).map(item => ({claim, ...item})));
    rows.sort((a, b) => (a.date.value || "9999").localeCompare(b.date.value || "9999") || a.kind.localeCompare(b.kind));
    append(view, paragraph("Dates are sorted by their recorded precision. An announcement, legal commencement, application date and exercise of a power are different events. This is not a causal sequence or a claim that all stages occurred.", "notice"));
    const timeline = el("div", null, "timeline");
    for (const row of rows) {
      const date = el("div", row.date.value || "Unknown", "timeline-date");
      date.append(el("small", row.date.precision === "unknown" ? "not established" : row.date.precision + " precision"));
      const body = el("div", null, "timeline-body");
      append(body, chips(chip(words(row.kind), "context"), modeChip(row.claim), availabilityChip(row.claim)),
        paragraph(row.note), paragraph(row.claim.text, "note"), claimButtons([row.claim.id]));
      append(timeline, append(el("article", null, "timeline-item"), date, body));
    }
    view.append(rows.length ? timeline : empty("No typed dates match these filters."));
    const unknown = visible.filter(claim => !(ctx.details.get(claim.id)?.dates || []).length);
    if (unknown.length) append(view, disclosure(unknown.length + " claims have no additional typed dates",
      paragraph("Their original event date is retained in the claim detail. No date was invented to fill a legal or decision stage."),
      claimButtons(unknown.map(claim => claim.id))));
  }
  function renderRecommendations(view) {
    const coverage = ctx.packet.coverage;
    append(view, el("div", coverage.basis, "notice"));
    if (coverage.status === "not_applicable") {
      view.append(empty("An enumerated recommendation set is not applicable to this case. This is not a finding that the article contains no suggestions or policy implications."));
      return;
    }
    const represented = coverage.rows.filter(row => row.disposition === "represented").length;
    append(view, sectionHeading("Recommendation coverage", represented + " represented / " + coverage.rows.length + " enumerated"),
      paragraph("Representation is not endorsement, government adoption or implementation. A mechanism-check claim may explain a relevant power without establishing action on the recommendation.", "note"));
    for (const section of coverage.expected_sections) {
      const rows = coverage.rows.filter(row => row.section_id === section.id);
      append(view, sectionHeading(section.id, rows.length + " of " + section.expected_count + " expected"));
      const table = el("table");
      const head = el("thead"), header = el("tr");
      for (const title of ["Item / source", "Recommendation & qualifiers", "Disposition / checks"]) header.append(el("th", title));
      append(table, append(head, header));
      const body = el("tbody");
      for (const row of rows) {
        const tr = el("tr"), id = el("td"), content = el("td"), disposition = el("td");
        append(id, el("strong", row.id), paragraph(row.locator, "note"));
        const claim = ctx.claims.get(row.claim_id);
        append(content, paragraph(claim?.text || "Deferred: no claim assigned."));
        if (row.qualifiers.length) append(content, list(row.qualifiers));
        if (claim) content.append(claimButtons([claim.id]));
        append(disposition, chip(words(row.disposition), row.disposition === "deferred" ? "unknown" : "proposal"),
          paragraph(row.reason, "note"));
        if (row.check_claim_ids.length) append(disposition,
          paragraph("Bounded mechanism checks", "note"), claimButtons(row.check_claim_ids));
        append(body, append(tr, id, content, disposition));
      }
      table.append(body);
      view.append(append(el("div", null, "table-wrap"), table));
    }
  }
  function renderQuantities(view) {
    append(view, paragraph("These are selected quantity checks, not a full audit of a source's model. Numbers keep their subject, unit, period, scenario and edition. A computed discrepancy does not silently correct the source.", "notice"));
    if (!ctx.packet.quantities.length) {
      view.append(empty("No selected quantity checks are encoded for this case."));
      return;
    }
    const calculations = ctx.packet.quantity_results || [];
    if (calculations.length) {
      append(view, sectionHeading("Computed checks", "Deterministic arithmetic"));
      const cards = el("div", null, "cards");
      for (const result of calculations) {
        const spec = ctx.packet.calculations.find(row => row.id === result.id);
        const card = el("article", null, "quantity-card calculation");
        append(card, el("h3", result.id), chip(words(result.status), result.status === "discrepancy" ? "late" : "context"),
          el("div", displayNumber(result.calculated) +
            ((result.result_unit || spec?.result_unit) ? " " + (result.result_unit || spec.result_unit) : ""), "metric-value"),
          field("Reported comparison", result.reported === null || result.reported === undefined ? "No comparison quantity" : String(result.reported)),
          field("Discrepancy", result.discrepancy === null || result.discrepancy === undefined ? "Not applicable" :
            Number(result.discrepancy).toLocaleString("en", {maximumFractionDigits: 4}) +
            (spec?.result_unit === "%" ? " percentage points" : " " + (spec?.result_unit || ""))),
          paragraph(result.note || spec?.note || "Read input scope before interpreting this result.", "note"));
        append(card, disclosure("Exact calculation output",
          paragraph("Large number above is rounded to four decimal places for display.", "note"),
          field("Calculated", String(result.calculated)),
          field("Discrepancy", result.discrepancy === null || result.discrepancy === undefined ?
            "Not applicable" : String(result.discrepancy))));
        if (spec) append(card, field("Inputs", spec.input_ids.join(" · ")), field("Method", words(spec.kind)));
        cards.append(card);
      }
      view.append(cards);
    }
    append(view, sectionHeading("Recorded inputs", ctx.packet.quantities.length + " quantities"));
    const cards = el("div", null, "cards");
    for (const row of ctx.packet.quantities) {
      const card = el("article", null, "quantity-card");
      append(card, el("h3", row.subject), chip(row.id, "mono"),
        el("div", row.value + " " + row.unit, "metric-value"),
        field("Period", row.period), field("Scenario", row.scenario),
        field("Edition", row.edition), paragraph(row.note, "note"),
        claimButtons([row.claim_id]));
      cards.append(card);
    }
    view.append(cards);
  }
  function renderGaps(view) {
    append(view, paragraph("An open question means the research has not established an answer. It does not prove non-action, lack of authority or absence of an institution.", "notice"));
    for (const gap of ctx.case.gaps) {
      const panel = el("article", null, "panel");
      append(panel, chip(gap.id, "mono"), el("h2", gap.question),
        paragraph(gap.reason), field("What would reopen the question", gap.next_evidence),
        field("Entities", gap.entity_ids.map(namedEntity).join(" · ") || "Not assigned"));
      if (gap.evidence_refs.length) append(panel, disclosure("Related evidence",
        ...gap.evidence_refs.map(id => ctx.evidence.get(id)).filter(Boolean).map(sourceEvidence)));
      view.append(panel);
    }
    if (!ctx.case.gaps.length) view.append(empty("No gaps recorded in this packet. This is not proof of completeness."));
  }
  function renderProvenance(view) {
    const review = ctx.packet.review;
    const grid = el("div", null, "provenance-grid");
    const parent = el("section", null, "panel");
    append(parent, el("h2", ctx.packet.parent ? "Preserved original" : "New compatible case"),
      paragraph(ctx.packet.parent ?
        "The Lens 0.2 layer is separate from its original reviewed research. Reading this page changes neither packet nor ontology." :
        "This is a newly authored compatible case without a parent packet. Reading this page changes neither packet nor ontology."));
    if (ctx.packet.parent) append(parent,
      localLink("Open original packet", ctx.packet.parent.path),
      el("div", ctx.packet.parent.path + "\nSHA-256 " + ctx.packet.parent.sha256, "hash"));
    else append(parent, paragraph("This packet has no parent case.", "note"));
    append(parent, field("Inventory manifest", ctx.case.inventory_manifest),
      el("div", "SHA-256 " + ctx.case.inventory_sha256, "hash"),
      paragraph("Inventory matches concern identity only. They do not establish historical powers or event participation.", "note"));
    const current = el("section", null, "panel");
    append(current, el("h2", "Lens 0.2 review"),
      field("Status", words(review.status)),
      field("Reviewer / date", (review.reviewer || "Not assigned") + " / " + (review.reviewed_on || "Not recorded")),
      field("Scope", review.scope.join(" · ")),
      list(review.limitations),
      paragraph("Human approval: false. The original case's review is not a review of these new annotations.", "note"));
    if (review.content_sha256) append(current, el("div", "Reviewed content SHA-256\n" + review.content_sha256, "hash"));
    append(grid, parent, current);
    view.append(grid);
    append(view, disclosure(ctx.packet.parent ? "Original case review — historical metadata only" : "Compatible case-level review",
      paragraph(words(ctx.case.review.status) + " · " + (ctx.case.review.reviewer || "Not assigned") +
        " · " + (ctx.case.review.reviewed_on || "Not recorded")),
      paragraph(ctx.case.review.note),
      paragraph("This does not approve the Lens 0.2 additions.")));
    append(view, sectionHeading("Source register", ctx.case.sources.length + " sources"));
    const stack = el("div", null, "stack");
    for (const source of ctx.case.sources) {
      const detail = ctx.sourceDetails.get(source.id);
      const entry = el("article", null, "source-entry");
      append(entry, chips(chip(source.id, "mono"), chip(words(source.access), source.access === "full_text" ? "" : "partial"),
        chip(words(source.availability_at_cutoff), source.availability_at_cutoff === "after" ? "late" : "context")),
        el("h3", source.title), externalLink("Open source website ↗", source.url),
        field("Publication / retrieval", dateLabel(source.publication_date) + " / " + source.retrieved_on),
        paragraph(source.inspection_note));
      if (detail) {
        append(entry, field("Edition / content date", detail.edition + " · " + dateLabel(detail.content_date)),
          paragraph(detail.inspection_note, "note"));
        if (detail.artifact) append(entry,
          localLink("Open archived local source", detail.artifact.path),
          el("div", detail.artifact.path + "\nSHA-256 " + detail.artifact.sha256, "hash"));
        else append(entry, paragraph("No source artifact archived for this source.", "note"));
      }
      const anchors = ctx.case.evidence.filter(anchor => anchor.source_id === source.id);
      append(entry, disclosure(anchors.length + " evidence anchors",
        ...anchors.map(anchor => paragraph(anchor.id + " · " + anchor.role + " · " + anchor.locator + "\n" + anchor.paraphrase))));
      stack.append(entry);
    }
    view.append(stack);
    if (ctx.packet.local_evidence.length) {
      append(view, sectionHeading("Supplementary local evidence", "Context, not replacement support"));
      for (const row of ctx.packet.local_evidence) {
        const panel = el("section", null, "panel");
        append(panel, localLink(row.id, row.path), paragraph(row.description),
          field("Locator", row.locator), field("Limits", row.limits),
          el("div", row.path + "\nSHA-256 " + row.sha256, "hash"),
          claimButtons(row.claim_ids));
        view.append(panel);
      }
    }
  }
  const renderers = {reading: renderReading, situation: renderSituation, claims: renderClaims, actors: renderActors,
    timeline: renderTimeline, recommendations: renderRecommendations, quantities: renderQuantities,
    gaps: renderGaps, provenance: renderProvenance};
  function resetFilters() {
    Object.assign(state, {query: "", mode: "all", discovery: "all", time: "all"});
    $("search").value = "";
    $("mode").value = $("discovery").value = $("time").value = "all";
  }
  function render() {
    ctx = indexCase(data.cases[state.caseIndex]);
    $("case-help").textContent = data.cases.length + " research cases. No canonical imports.";
    $("case-title").textContent = ctx.case.title;
    $("case-eyebrow").textContent = "ARTICLE LENS / " + ctx.case.scope.jurisdictions.join(" · ");
    $("case-meta").textContent = "Article cutoff " + ctx.case.article.cutoff +
      " · Research as of " + ctx.case.scope.research_as_of + " · " + ctx.packet.packet_id;
    $("review-banner").classList.toggle("reviewed", ctx.packet.review.status === "assistant_reviewed");
    $("review-banner").textContent = ctx.packet.review.status === "assistant_reviewed" ?
      "Lens 0.2: bounded assistant review recorded. This is not human approval, legal advice or a complete factual audit. Open provenance for the review's scope." :
      (ctx.packet.parent ?
        "Lens 0.2 annotations are not yet reviewed. The original reviewed case is preserved; its review does not approve this new layer." :
        "Lens 0.2 annotations are not yet reviewed. This new case has no parent packet or inherited approval.");
    $("stats").replaceChildren();
    const countProposals = ctx.packet.claim_details.filter(detail => detail.mode === "proposal").length;
    for (const [number, label] of [[ctx.case.entities.length, "entities"], [ctx.case.claims.length, "claims"],
      [countProposals, "proposals"], [ctx.case.gaps.length, "open questions"]]) {
      $("stats").append(append(el("div", null, "stat"), el("strong", String(number)), el("span", label)));
    }
    for (const nav of $("navigation").querySelectorAll("button")) {
      if (nav.dataset.view === state.view) nav.setAttribute("aria-current", "page");
      else nav.removeAttribute("aria-current");
    }
    const filtering = FILTERED_VIEWS.has(state.view);
    $("filter-panel").hidden = !filtering;
    $("filter-note").textContent = state.time === "cutoff" ?
      "Strict publication filter: hides claims with any later or unknown-dated substantive source, including later dated content. Current pages are not necessarily historical captures." :
      "Later and uncertain-date evidence remains visible and labelled. Actor discovery and inventory matching are separate questions.";
    const visible = visibleClaims();
    $("view-status").textContent = filtering ?
      visible.length + " of " + ctx.case.claims.length + " claims match · Filters do not rewrite or delete the research." :
      "Complete saved " + (VIEWS.find(([name]) => name === state.view)?.[1].toLowerCase() || "view") +
      " · Claim filters do not hide records in this view.";
    const view = $("view");
    view.replaceChildren();
    renderers[state.view](view);
  }
  for (const [index, packet] of data.cases.entries()) {
    const option = el("option", packet.case.title);
    option.value = String(index);
    $("case-select").append(option);
  }
  $("case-select").value = String(state.caseIndex);
  for (const [index, [name, label]] of VIEWS.entries()) {
    const nav = button("", () => showView(name), "nav-button");
    nav.dataset.view = name;
    append(nav, el("span", String(index + 1).padStart(2, "0"), "nav-number"), el("span", label));
    $("navigation").append(nav);
  }
  $("case-select").addEventListener("change", event => {
    clearReadingFragment();
    state.caseIndex = Number(event.target.value);
    state.view = "reading";
    resetFilters();
    $("claim-dialog").close();
    render();
    window.scrollTo?.({top: 0, left: 0, behavior: "instant"});
  });
  $("audit-button").addEventListener("click", () => showView("provenance", true));
  $("search").addEventListener("input", event => { state.query = event.target.value; render(); });
  for (const key of ["mode", "discovery", "time"]) $(key).addEventListener("change", event => {
    state[key] = event.target.value; render();
  });
  $("reset").addEventListener("click", () => { resetFilters(); render(); });
  $("close-dialog").addEventListener("click", () => $("claim-dialog").close());
  $("claim-dialog").addEventListener("close", () => {
    if (lastDialogTrigger?.isConnected) lastDialogTrigger.focus();
  });
  render();
})();
