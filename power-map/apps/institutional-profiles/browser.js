(function () {
  "use strict";
  const bundle = JSON.parse(document.getElementById("profile-data").textContent);
  const {filterNotices, shortDate, money, safeExternalURL, safeNotePath, getProfile} = ProfileCore;
  const $ = id => document.getElementById(id);
  let model, adapter, context;
  function el(tag, text, cls) { const node = document.createElement(tag); if (text != null) node.textContent = text; if (cls) node.className = cls; return node; }
  function p(parent, text, cls = "small") { parent.append(el("p", text, cls)); }
  function external(text, url) { const safe = safeExternalURL(url); if (!safe) return el("span", text + " (link unavailable)"); const a = el("a", text); a.href = safe; a.target = "_blank"; a.rel = "noopener noreferrer"; return a; }
  function note(record, label = "Open canonical note ↗") { const safe = safeNotePath(record.note_path); if (!safe) return el("span", "Canonical note unavailable"); const a = el("a", label, "note-link"); a.href = safe; return a; }
  function details(parent, title, fill) { const d = el("details"), box = el("div"); d.append(el("summary", title), box); fill(box); parent.append(d); return d; }
  function evidence(parent, record, label) {
    const d = details(parent, `${label} · ${record.evidence.length} evidence ${record.evidence.length === 1 ? "anchor" : "anchors"}`, box => {
      p(box, `Canonical ${record.kind} review: ${record.review_status} · Confidence: ${record.confidence}`, "record-meta");
      p(box, record.id, "mono"); box.append(note(record));
      for (const item of record.evidence) {
        const card = el("article", null, "evidence-card"); card.dataset.recordId = record.id; card.dataset.anchorId = item.anchor_id; card.dataset.sourceId = item.source_id;
        card.append(external(item.title + " ↗", item.url));
        p(card, `${item.publisher} · ${item.locator}`); if (item.paraphrase) p(card, item.paraphrase);
        p(card, `Source registration: ${item.source_review_status} · Capture: ${item.snapshot_status}. This anchor is attached to the ${label.toLowerCase()} record, not to every section in this profile.`);
        p(card, `Retrieved: ${item.retrieved_at} · Published: ${item.published_at || "Not recorded"}`);
        p(card, item.content_hash || "No archived content hash recorded.", "mono");
        p(card, `${item.source_id}\n${item.anchor_id}`, "mono"); box.append(card);
      }
    }); d.dataset.evidenceRecord = record.id;
  }
  function entityInfo(parent, entity, label) {
    p(parent, `${entity.type} · ${entity.id}`, "mono");
    for (const id of entity.identifiers) p(parent, `${id.system}: ${id.value} · Valid from ${shortDate(id.valid_from)} · Valid to ${shortDate(id.valid_to)}`, "small");
    if (!entity.identifiers.length) p(parent, "No external identifier recorded for this entity in the frozen snapshot.");
    evidence(parent, entity.record, label);
  }

  let selected = null;
  function inspect(row, focus = false) {
    const box = $("notice-detail"); box.replaceChildren();
    if (!row) { p(box, "Choose a matching notice to inspect its records and evidence."); return; }
    selected = row.notice_id;
    for (const button of $("notice-list").children) button.setAttribute("aria-pressed", String(button.dataset.noticeId === selected));
    box.dataset.noticeId = row.notice_id;
    box.append(el("h4", row.notice_id, "detail-name")); p(box, row.supplier.name, "supplier-name");
    p(box, row.description); p(box, row.category);
    p(box, "Reported notice value · AUD", "detail-label"); p(box, money(row.reported_value_aud), "detail-value"); p(box, model.procurement.value_semantics);
    p(box, `Contract dates: ${shortDate(row.start_date)} — ${shortDate(row.end_date)}`, "notice-dates");
    p(box, `Publish date: ${shortDate(row.publish_date)} · ${row.standing_offer_id} · Source row ${row.source_row}`);
    p(box, `Contracting organisation: ${row.agency_id}\nSupplier: ${row.supplier.id}`, "mono");
    box.append(note(row.supplier.record, "Open supplier identity note ↗"));
    evidence(box, row.event_record, "Contract-notice event"); evidence(box, row.relationship_record, "Contractual relationship"); evidence(box, row.supplier.record, "Supplier identity");
    if (focus) { $("notice-inspector-title").focus({preventScroll: true}); $("notice-inspector").scrollIntoView({block: "start"}); }
  }
  function refresh() {
    const rows = filterNotices(model.procurement.notices, $("notice-search").value), box = $("notice-list"); box.replaceChildren();
    $("notice-count").textContent = `${rows.length} of ${model.procurement.notices.length} notices · ${model.procurement.relationship_count} relationships in full selection`;
    $("notice-empty").hidden = rows.length !== 0; $("notice-detail").removeAttribute("data-notice-id");
    for (const row of rows) {
      const button = el("button", null, "notice-row"); button.dataset.noticeId = row.notice_id; button.setAttribute("aria-pressed", "false"); button.setAttribute("aria-controls", "notice-inspector");
      button.append(el("strong", row.notice_id), el("span", row.supplier.name), el("span", row.description), el("span", `${shortDate(row.start_date)} — ${shortDate(row.end_date)}`));
      button.addEventListener("click", () => inspect(row, true)); box.append(button);
    }
    inspect(rows.find(r => r.notice_id === selected) || rows[0]);
  }

  function renderProfile(key) {
    $("profile-content").hidden = true;
    $("selection-error").hidden = true;
    try {
      ({model, adapter, context} = getProfile(bundle, key));
    } catch (error) {
      model = null; adapter = null; context = null; selected = null;
      $("profile-content").removeAttribute("data-institution");
      for (const id of ["identity-content","reform-roles","reform-events","body-context","body-row-links","body-rows","excluded-body-ids","limits-list","provenance","notice-list","notice-detail"]) $(id).replaceChildren();
      $("selection-error").textContent = error.message;
      $("selection-error").hidden = false;
      $("institution-status").textContent = "No institution selected. Choose APRA or ACCC above.";
      return;
    }
    // A full successful render clears every data-bearing area before inserting this institution.
    for (const id of ["identity-content","reform-roles","reform-events","body-context","body-row-links","body-rows","excluded-body-ids","limits-list","provenance"]) $(id).replaceChildren();
    selected = null; $("notice-search").value = ""; $("notice-detail").removeAttribute("data-notice-id");
    $("profile-content").dataset.institution = adapter.key;
    $("organisation-name").textContent = model.organisation.name;
    $("organisation-id").textContent = model.organisation.id;
    $("snapshot-description").textContent = "A bounded view of " + adapter.label + ", not a live register or a complete account of the institution.";
    $("legacy-app").href = adapter.legacy_path; $("legacy-app").textContent = "Open the preserved " + adapter.label + " pilot ↗";
    $("institution-status").textContent = adapter.label + " selected · same frozen 1 October 2026 evidence · no combined totals";
    document.title = adapter.label + " · Shared institutional profiles · MAW-AUS";
    for (const [id, section] of Object.entries(adapter.sections)) {
      $(id + "-title").textContent = section.title;
      $(id + "-inclusion").textContent = "Inclusion rule: " + section.inclusion_rule;
      $(id).dataset.sectionState = section.state;
    }
    entityInfo($("identity-content"), model.organisation, "Organisation identity");
    const historical = model.historical_reform;
    const observed = adapter.sections.reform.state === "observed_records";
    $("reform").classList.toggle("empty-section", !observed);
    $("reform-message").textContent = observed ? historical.reform.name : historical.message;
    $("reforms-searched").textContent = observed ? "Selected historical reform: " + historical.reform.id : "Searched reform IDs: " + historical.reform_ids_searched.join("; ");
    $("reform-relationship-count").textContent = historical.relationships.length;
    $("reform-event-count").textContent = historical.events.length;
    $("reform-events-title").hidden = !historical.events.length;
  for (const row of model.historical_reform.relationships) {
    const card = el("article", null, "record-card"); card.dataset.relationshipId = row.record.id;
    card.append(el("span", row.assertion_type + " relationship", "tag"), el("h3", `${row.predicate} → ${row.object.name}`));
    p(card, `Valid from ${shortDate(row.valid_from)} · ${row.valid_to ? "Recorded end " + shortDate(row.valid_to) : "No recorded end—not confirmation of current validity"}`, "role-dates");
    const list = el("ul"); row.functions.forEach(text => list.append(el("li", text))); card.append(list);
    p(card, `Subject: ${row.subject_id}\nObject: ${row.object.id}`, "mono"); card.append(note(row.object.record, "Open target entity note ↗"));
    evidence(card, row.record, "Reform relationship"); $("reform-roles").append(card);
  }
  for (const row of model.historical_reform.events) {
    const card = el("article", null, "record-card"); card.dataset.eventId = row.record.id;
    card.append(el("span", row.event_type.replaceAll("_", " "), "tag"), el("h3", row.name));
    p(card, `Event date: ${shortDate(row.event_date)} · Event end: ${shortDate(row.event_end_date)}`, "event-dates");
    p(card, row.description); p(card, `Recorded ${adapter.label} participation: ${row.roles.map(r => r.replaceAll("_", " ")).join("; ")}`);
    evidence(card, row.record, "Historical event"); $("reform-events").append(card);
  }


    refresh();
    $("notice-empty").textContent = "No matching notice in this " + model.procurement.notices.length + "-notice " + adapter.label + " selection.";
    $("positions-message").textContent = model.positions_2026.message;
    $("positions-reform-id").textContent = "Selected reform: " + model.positions_2026.reform_id;
    $("body-title").textContent = context.body.name;
    $("body-warning").textContent = "No canonical organisation–body relationship exists in this snapshot. This " + adapter.body_noun + " is a separate arrangement. Its members do not inherit " + adapter.label + "'s contracts, functions or positions through this page.";
    $("role-semantics").textContent = adapter.role_semantics;
    $("excluded-body-rows").textContent = adapter.excluded_held_row_ids.length
      ? adapter.excluded_held_row_ids.length + " held " + adapter.body_noun + " rows remain excluded. No accepted term or canonical membership is inferred for these rows."
      : "No held rows for this separate body in the selected appointment review. Global holds remain unchanged.";
    adapter.excluded_held_row_ids.forEach(id => $("excluded-body-ids").append(el("li", id, "mono")));
  p($("body-context"), context.body.id, "mono"); p($("body-context"), context.rationale);
  p($("body-context"), `Agent-assisted P assessment: ${context.review_assessment}`);
  const reviewLink = el("a", "Read the preserved body-review record ↗"); reviewLink.href = "../../09-appointments-interlocks/review/outputs/p-review.2026-10-01/p-review.json"; $("body-context").append(reviewLink);
  evidence($("body-context"), context.body.record, "Separate body identity");
  for (const row of context.rows) {
    const card = el("article", null, "record-card"); card.id = adapter.key + "-" + row.row_id; card.dataset.rowId = row.row_id; card.tabIndex = -1;
    const jump = el("a", row.person.name); jump.href = "#" + card.id;
    jump.addEventListener("click", () => card.focus({preventScroll: true})); $("body-row-links").append(jump);
    card.append(el("h3", row.person.name), el("span", row.role, "tag context-tag"));
    p(card, `Reviewed declared term: ${shortDate(row.term.from)} — ${shortDate(row.term.to)}`, "appointment-term");
    p(card, row.review_assessment); p(card, row.research_rationale); p(card, row.row_id, "mono");
    card.append(note(row.event_record, "Open exact appointment note ↗"));
    details(card, "Original source row & identity reasoning", box => {
      const dl = el("dl", null, "source-cells"); ["Role", "Name", "Start value", "End value"].forEach((label, i) => dl.append(el("dt", label), el("dd", row.source_cells[i]))); box.append(dl);
      box.append(external("Original Directory source ↗", row.source_url)); p(box, `${row.source_locator}\nRow SHA-256: ${row.source_row_sha256}`, "mono"); p(box, row.identity_rationale);
    });
    evidence(card, row.person.record, "Person identity"); evidence(card, row.event_record, "Appointment event"); evidence(card, row.membership_record, "Declared membership");
    $("body-rows").append(card);
  }

  model.limits.forEach(text => $("limits-list").append(el("li", text)));
  const excluded = model.exclusions;
  $("exclusions").textContent = `Outside this profile: ${excluded.held_appointment_rows} held appointment rows (${excluded.held_appointment_queue_items} open review items), ${excluded.vacancies} captured vacancies and ${excluded.procurement_open_source_records} procurement source/review items. All ${excluded.total_existing_open_review_items} existing open review items remain unchanged. No Treasury identities were combined and no RBA or parent records were created.`;
  for (const [key, value] of Object.entries(model.provenance)) {
    if (key === "source_fingerprints") for (const item of value) p($("provenance"), `${item.key}: ${item.path}\nSHA-256: ${item.sha256}`, "mono");
    else p($("provenance"), `${key}: ${value}`, "mono");
  }

    p($("provenance"), "Preserved source model: " + bundle.profiles[key].source_model.path + "\nSHA-256: " + bundle.profiles[key].source_model.sha256, "mono");
    p($("provenance"), "Shared-renderer approval SHA-256: " + bundle.approval_sha256, "mono");
    $("profile-content").hidden = false;
  }
  $("notice-search").addEventListener("input", () => { if (model) refresh(); });
  $("clear-search").addEventListener("click", () => { if (model) { $("notice-search").value = ""; selected = null; refresh(); } });
  $("institution-select").addEventListener("change", () => renderProfile($("institution-select").value));
  const initial = new URLSearchParams(location.search).get("institution") || "apra";
  $("institution-select").value = initial;
  renderProfile(initial);
})();
