(function () {
  "use strict";
  const inventory = JSON.parse(document.getElementById("overlap-data").textContent), basis = inventory.basis;
  const {queryInventory} = AppointmentsOverlap, {shortDate, safeExternalURL} = AppointmentsCore;
  const $ = id => document.getElementById(id);
  const bodyById = new Map(basis.bodies.map(b => [b.entity_id, b]));
  const evidenceById = new Map(basis.evidence.map(e => [e.anchor_id, e]));
  const controls = Object.fromEntries(["search", "mode", "from", "to", "body-a", "body-b"].map(id => [id, $("overlap-" + id)]));
  const countLabels = {distinct_people: "Distinct reviewed people", distinct_body_pairs: "Distinct body pairs", person_body_pair_results: "Person–body-pair results", witness_row_pairs: "Supporting row pairs"};
  const purposes = {person_identity: "Person identity", appointment: "Appointment event", membership: "Declared membership", body_context: "Body context"};
  let selected = null, current = null;
  function el(tag, text, className) { const node = document.createElement(tag); if (text != null) node.textContent = text; if (className) node.className = className; return node; }
  const paragraph = (parent, text, cls = "detail-text") => parent.append(el("p", text, cls));
  const intervalText = value => value.from === value.to ? shortDate(value.from) : `${shortDate(value.from)} — ${shortDate(value.to)}`;
  const bodyName = id => bodyById.get(id).name;
  function external(label, url) { const safe = safeExternalURL(url); if (!safe) return el("span", label + " (link unavailable)"); const node = el("a", label); node.href = safe; node.target = "_blank"; node.rel = "noopener noreferrer"; return node; }
  function details(parent, title, fill, open = false) { const node = el("details"), box = el("div"); node.append(el("summary", title), box); node.open = open; fill(box); parent.append(node); }
  function openBacking(row, label = "Open backing appointment") { const button = el("button", label, "quiet-button backing-link"); button.dataset.rowId = row.row_id; button.addEventListener("click", () => AppointmentsBrowser.openRow(row.row_id)); return button; }
  function showEvidence(parent, backing) {
    for (const link of backing.record_specific_evidence) {
      details(parent, `${purposes[link.purpose]} · ${link.anchor_ids.length} anchors`, box => {
        paragraph(box, link.record_id, "mono");
        for (const anchor of link.anchor_ids) {
          const item = evidenceById.get(anchor), card = el("article", null, "evidence-card");
          card.dataset.recordId = link.record_id; card.dataset.anchorId = anchor;
          card.append(external(item.title + " ↗", item.url));
          paragraph(card, `${item.publisher} · ${item.locator}`, "small");
          if (item.paraphrase) paragraph(card, item.paraphrase, "small");
          paragraph(card, `Evidence for this ${purposes[link.purpose].toLowerCase()} record only. Source registration: ${item.source_review_status} · Capture: ${item.snapshot_status}`, "small");
          paragraph(card, `Retrieved: ${item.retrieved_at}${item.published_at ? " · Published: " + item.published_at : ""}`, "small");
          paragraph(card, item.content_hash || "Reference-only; no archived content hash.", "mono");
          paragraph(card, `${item.source_id}\n${item.anchor_id}`, "mono"); box.append(card);
        }
      });
    }
  }
  function timeline(parent, witness) {
    const lanes = witness.backing_rows;
    const first = lanes.map(r => r.reviewed_term.from).sort()[0], last = lanes.map(r => r.reviewed_term.to).sort().at(-1);
    const ordinal = date => new Date(date + "T12:00:00Z").getTime() / 86400000;
    const span = ordinal(last) - ordinal(first) + 1;
    const axis = el("div", null, "timeline-axis"); axis.append(el("span", shortDate(first)), el("span", shortDate(last))); parent.append(axis);
    for (const row of lanes) {
      const lane = el("div", null, "timeline-lane");
      lane.append(el("p", `${bodyName(row.body_id)} · ${row.role}`, "lane-label"));
      const track = el("div", null, "timeline-track"); track.setAttribute("aria-hidden", "true");
      for (const [term, className] of [[row.reviewed_term, "declared-bar"], [witness.effective_overlap, "overlap-bar"]]) {
        const bar = el("span", null, className + (term.from === term.to ? " date-marker" : ""));
        bar.style.left = `${100 * (ordinal(term.from) - ordinal(first)) / span}%`;
        bar.style.width = `${100 * (ordinal(term.to) - ordinal(term.from) + 1) / span}%`; track.append(bar);
      }
      lane.append(track, el("p", `Backing declared term: ${intervalText(row.reviewed_term)}`, "small")); parent.append(lane);
    }
    paragraph(parent, "Pale bars: backing declared terms. Dark marks: selected intersection (a marker for one day). Exact intervals are stated in text; no duration or influence score is assigned.", "small");
  }
  function inspect(group, focus = false) {
    const box = $("overlap-detail"); box.replaceChildren();
    if (!group) return;
    selected = group.group_key;
    for (const button of $("overlap-pairs").children) button.setAttribute("aria-pressed", String(button.dataset.group === selected));
    box.append(el("h4", group.person_name, "detail-name"));
    paragraph(box, group.body_ids.map(bodyName).join(" ↔ "), "detail-body");
    box.append(el("span", "Computed · non-canonical", "tag"));
    paragraph(box, `Selected coverage: ${group.coverage_intervals.map(intervalText).join("; ")}`, "overlap-coverage");
    paragraph(box, "Pairwise intersections of reviewed declarations only. Input records are verified with medium confidence; that is not verification of actual concurrent service or a new causal claim.", "notice");
    group.witnesses.forEach((witness, index) => {
      const part = el("section", null, "witness"); part.dataset.witnessKey = witness.witness_key;
      part.append(el("h4", `Supporting appointment-row pair ${index + 1}`));
      paragraph(part, `Full declared-term intersection: ${intervalText(witness.full_overlap)}`, "full-overlap detail-text");
      paragraph(part, `Selected intersection: ${intervalText(witness.effective_overlap)}`, "effective-overlap detail-text");
      timeline(part, witness);
      for (const row of witness.backing_rows) {
        const record = el("div", null, "backing-record"); record.dataset.backingRowId = row.row_id;
        record.append(el("h4", `${bodyName(row.body_id)} · ${row.role}`));
        paragraph(record, row.review_assessment); paragraph(record, row.research_rationale, "small");
        record.append(openBacking(row));
        details(record, "Original source, identity & record-specific evidence", content => {
          const dl = el("dl", null, "source-cells"); ["Original role", "Original name", "Start value", "End value"].forEach((label, i) => dl.append(el("dt", label), el("dd", row.source.cells[i])));
          content.append(dl, external("Original Directory source ↗", row.source.url));
          paragraph(content, `${row.source.locator}\nRow hash: ${row.source.row_sha256}`, "mono");
          paragraph(content, row.identity_rationale); if (row.identity_group_assessment) paragraph(content, row.identity_group_assessment);
          paragraph(content, `Backing record review: ${row.input_review_status}; input confidence: ${row.input_confidence}. P's evidence review was agent-assisted; actual user approval is separate.`, "small");
          paragraph(content, `${row.row_id}\n${row.person_id}\n${row.event_id}\n${row.membership_id}`, "mono");
          showEvidence(content, row);
        }); part.append(record);
      }
      box.append(part);
    });
    if (focus) { $("overlap-inspector-title").focus({preventScroll: true}); $("overlap-inspector").scrollIntoView({block: "start"}); }
  }
  function matrix(groups) {
    const box = $("overlap-matrix"); box.replaceChildren();
    const table = el("table"); table.append(el("caption", "Reviewed backing appointments for the displayed person–body pairs"));
    const head = el("thead"), heading = el("tr"); const first = el("th", "Reviewed person"); first.scope = "col"; heading.append(first);
    for (const body of basis.bodies) { const th = el("th", body.name); th.scope = "col"; heading.append(th); }
    head.append(heading); table.append(head); const tbody = el("tbody");
    const people = [...new Set(groups.map(g => g.person_id))];
    for (const id of people) {
      const selectedGroups = groups.filter(g => g.person_id === id), tr = el("tr"), person = el("th", selectedGroups[0].person_name); person.scope = "row"; tr.append(person);
      for (const body of basis.bodies) {
        const td = el("td"), rows = new Map();
        for (const group of selectedGroups) for (const witness of group.witnesses) for (const row of witness.backing_rows) {
          if (row.body_id === body.entity_id && !rows.has(row.row_id)) rows.set(row.row_id, {row, group});
        }
        if (!rows.size) td.append(el("span", "No eligible row", "no-eligible-row"));
        for (const {row, group} of rows.values()) {
          const button = el("button", null, "matrix-record");
          button.append(el("strong", row.role), el("span", intervalText(row.reviewed_term)), el("span", "Inspect pair →"));
          button.addEventListener("click", () => inspect(group, true)); td.append(button);
        }
        tr.append(td);
      }
      tbody.append(tr);
    }
    table.append(tbody); box.append(table);
  }
  function refresh() {
    const windowMode = controls.mode.value === "within_window";
    $("overlap-end-label").hidden = !windowMode; controls.to.disabled = !windowMode;
    $("overlap-start-label").textContent = windowMode ? "Window start" : "Date";
    let error = null;
    try { current = queryInventory(inventory, {mode: controls.mode.value, from: controls.from.value, to: windowMode ? controls.to.value : controls.from.value,
      body_ids: [controls["body-a"].value, controls["body-b"].value].filter(Boolean), search: controls.search.value}); }
    catch (failure) { error = failure.message; current = null; }
    $("overlap-error").hidden = !error; $("overlap-error").textContent = error || "";
    const metrics = $("overlap-metrics"); metrics.replaceChildren();
    for (const [key, label] of Object.entries(countLabels)) { const item = el("div"); item.append(el("strong", current ? String(current.result_counts[key]) : "—"), el("span", label)); metrics.append(item); }
    $("overlap-empty").hidden = Boolean(!current || current.groups.length);
    $("overlap-results").hidden = Boolean(!current || !current.groups.length);
    $("overlap-summary").textContent = current ? `${windowMode ? "Within" : "On"} ${intervalText(current.query)} · ${current.groups.length} person–body-pair results · frozen 1 Oct 2026 cohort` : "Correct the filters to calculate a result. No zero-result claim is made for invalid input.";
    $("overlap-window-note").textContent = windowMode ? "Window results are pairwise. Different cells may cover different dates; this does not establish joint simultaneity." : "All displayed pairs include the selected calendar date as a declared term, not proven service.";
    $("overlap-pairs").replaceChildren(); $("overlap-detail").replaceChildren(); $("overlap-matrix").replaceChildren();
    if (!current) return;
    for (const group of current.groups) {
      const button = el("button", null, "pair-button"); button.dataset.group = group.group_key; button.setAttribute("aria-pressed", "false"); button.setAttribute("aria-controls", "overlap-inspector");
      button.append(el("strong", group.person_name), el("span", group.body_ids.map(bodyName).join(" ↔ ")), el("span", group.coverage_intervals.map(intervalText).join("; ")));
      button.addEventListener("click", () => inspect(group, true)); $("overlap-pairs").append(button);
    }
    if (current.groups.length) { matrix(current.groups); inspect(current.groups.find(g => g.group_key === selected) || current.groups[0]); }
    else selected = null;
  }
  function reset() { controls.mode.value = "on_date"; controls.from.value = controls.to.value = inventory.provenance.snapshot_date; controls.search.value = controls["body-a"].value = controls["body-b"].value = ""; selected = null; refresh(); }
  for (const body of basis.bodies) for (const key of ["body-a", "body-b"]) { const option = el("option", body.name); option.value = body.entity_id; controls[key].append(option); }
  for (const [key, control] of Object.entries(controls)) control.addEventListener(key === "search" ? "input" : "change", refresh);
  $("overlap-reset").addEventListener("click", reset);
  $("shared-view").addEventListener("click", () => {
    $("appointments-panel").hidden = true; $("shared-panel").hidden = false;
    for (const id of ["reviewed-view", "held-view"]) $(id).setAttribute("aria-pressed", "false");
    $("shared-view").setAttribute("aria-pressed", "true"); $("view-description").textContent = "Computed from declarations · not canonical";
    document.querySelector(".skip").href = "#shared-title"; refresh();
  });
  const excluded = $("overlap-exclusions");
  paragraph(excluded, "Six held rows and two vacancies remain outside the calculation. These are exclusions from this bounded input, not proof that the appointments do not exist.");
  for (const row of basis.held_rows) { const item = el("div", null, "excluded-row"); paragraph(item, `${row.name} · ${bodyName(row.body_id)}`); paragraph(item, row.release_condition, "small"); item.append(openBacking(row, "Inspect held source row")); excluded.append(item); }
  for (const row of basis.vacancies) paragraph(excluded, `Captured vacancy: ${basis.bodies.find(b => b.page_id === row.page_id).name} · ${row.role_as_reported}`, "small");
  const provenance = $("overlap-provenance");
  inventory.limits.forEach(limit => paragraph(provenance, limit, "small"));
  for (const [key, value] of Object.entries(inventory.provenance)) paragraph(provenance, `${key}: ${value}`, "mono");
  paragraph(provenance, "D1–D8 approved by the user for local implementation only. Result kind: computed_declared_term_overlap. Canonical record: false. No database connection or deployment.", "small");
  reset();
})();
