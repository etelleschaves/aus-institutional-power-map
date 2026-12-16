(function (root, factory) {
  "use strict";
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.AtlasCore = factory();
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const TYPES = ["organisation", "office", "person", "arrangement", "scheme", "product", "asset", "place", "reform"];
  const LENSES = ["all", "historical", "procurement"];
  const text = value => value == null ? "" : String(value);
  function safeURL(value) {
    if (typeof value !== "string" || !/^https:\/\/[^/]/i.test(value) || value !== value.trim() ||
        /[\u0000-\u0020\u007f-\u009f\\]/.test(value) || /%(?![0-9a-f]{2})/i.test(value)) return null;
    try { if (/[\u0000-\u001f\u007f-\u009f\\]/.test(decodeURIComponent(value))) return null; } catch (_) { return null; }
    try {
      const u = new URL(value);
      return u.protocol === "https:" && u.hostname && !u.username && !u.password ? u.href : null;
    } catch (_) { return null; }
  }
  function resolveNarrativeCitation(data, ref) {
    const fail = message => { throw new Error("Invalid narrative citation: " + message); };
    if (!ref || typeof ref !== "object" || Array.isArray(ref)) fail("a citation object is required.");
    if (ref.kind !== "case" && ref.kind !== "profile") fail("kind must be case or profile.");
    if (typeof ref.record_id !== "string" || !ref.record_id.trim()) fail("record_id must be a nonempty string.");
    if (!Number.isInteger(ref.evidence_index) || ref.evidence_index < 0) fail("evidence_index must be a nonnegative integer.");
    const records = ref.kind === "case" ? data?.narrative?.raw_case?.records : data?.neighborhood?.records;
    if (!Array.isArray(records)) fail(ref.kind + " records are unavailable.");
    const matches = records.filter(record => record?.id === ref.record_id);
    if (matches.length !== 1) fail((matches.length ? "ambiguous" : "unknown") + " " + ref.kind + " record " + ref.record_id + ".");
    const record = matches[0], evidence = record.evidence?.[ref.evidence_index];
    if (!Array.isArray(record.evidence) || !evidence || typeof evidence !== "object" || Array.isArray(evidence))
      fail("evidence_index does not select an evidence item for " + ref.record_id + ".");
    let source = null;
    if (ref.kind === "case") {
      if (typeof evidence.source_id !== "string" || !evidence.source_id.trim()) fail("case evidence has no source_id.");
      const sources = data?.narrative?.raw_case?.sources;
      if (!Array.isArray(sources)) fail("case sources are unavailable.");
      const found = sources.filter(item => item?.id === evidence.source_id);
      if (found.length !== 1) fail((found.length ? "ambiguous" : "unknown") + " case source " + evidence.source_id + ".");
      source = found[0];
    }
    return {kind: ref.kind, record, evidence, source};
  }
  function validateNarrative(data) {
    const narrative = data.narrative;
    if (!narrative || narrative.canonical_record !== false) throw new Error("Narrative must remain a noncanonical research record.");
    const rawCase = narrative.raw_case;
    if (!rawCase || rawCase.canonical_record !== false) throw new Error("Narrative case must remain a noncanonical research record.");
    const unique = (rows, key, label) => {
      if (!Array.isArray(rows) || rows.some(row => !row || typeof row[key] !== "string" || !row[key].trim()))
        throw new Error("Invalid narrative " + label + " IDs.");
      const ids = new Set(rows.map(row => row[key]));
      if (ids.size !== rows.length) throw new Error("Duplicate narrative " + label + " IDs.");
      return ids;
    };
    unique(narrative.paragraphs, "id", "section");
    if (!narrative.paragraphs.length) throw new Error("Narrative needs at least one paragraph.");
    unique(narrative.players, "actor_id", "player");
    const actorIDs = unique(rawCase.actors, "id", "case actor");
    unique(rawCase.records, "id", "case record");
    unique(rawCase.sources, "id", "case source");
    for (const player of narrative.players) {
      if (!actorIDs.has(player.actor_id)) throw new Error("Unknown narrative player actor " + player.actor_id + ".");
    }
    for (const item of [...narrative.paragraphs, ...narrative.players]) {
      if (!Array.isArray(item.citations) || !item.citations.length) throw new Error("Narrative sections and players need nonempty citations.");
      for (const ref of item.citations) resolveNarrativeCitation(data, ref);
    }
  }
  function validate(data) {
    if (!data || !data.ontology || !data.neighborhood) throw new Error("Atlas data is incomplete.");
    const ids = data.ontology.types.map(t => t.id);
    if (ids.length !== TYPES.length || new Set(ids).size !== TYPES.length || TYPES.some(id => !ids.includes(id)))
      throw new Error("The nine ontology types must match the frozen vocabulary.");
    if (new Set(data.ontology.predicates.map(p => p.name)).size !== data.ontology.predicates.length)
      throw new Error("Duplicate predicates.");
    for (const p of data.ontology.predicates) {
      if (!p.name || !p.subject_types.length || !p.object_types.length ||
          [...p.subject_types, ...p.object_types].some(t => !ids.includes(t))) throw new Error("Invalid predicate endpoints.");
    }
    const nodes = data.neighborhood.nodes, edges = data.neighborhood.edges;
    const nodeIDs = new Set(nodes.map(n => n.id));
    if (nodes.some(n => typeof n.id !== "string" || !n.id || !TYPES.includes(n.type))) throw new Error("Invalid node.");
    if (nodeIDs.size !== nodes.length || !nodeIDs.has(data.neighborhood.center_id)) throw new Error("Invalid neighbourhood identities.");
    if (new Set(edges.map(e => e.id)).size !== edges.length) throw new Error("Duplicate relationships.");
    for (const e of edges) {
      if (typeof e.id !== "string" || !e.id) throw new Error("Invalid relationship ID.");
      if (!nodeIDs.has(e.source) || !nodeIDs.has(e.target)) throw new Error("Dangling relationship.");
      const predicate = data.ontology.predicates.find(p => p.name === e.predicate);
      if (!predicate || !predicate.subject_types.includes(nodes.find(n => n.id === e.source).type) ||
          !predicate.object_types.includes(nodes.find(n => n.id === e.target).type)) throw new Error("Invalid relationship type.");
    }
    if (data.narrative !== undefined) validateNarrative(data);
    return true;
  }
  function schemaConnections(data, type, predicate = "all") {
    if (!TYPES.includes(type)) return [];
    return data.ontology.predicates.filter(p =>
      (predicate === "all" || p.name === predicate) &&
      (p.subject_types.includes(type) || p.object_types.includes(type))
    ).flatMap(p => p.subject_types.flatMap(source => p.object_types
      .filter(target => source === type || target === type)
      .map(target => ({id: `schema:${p.name}:${source}:${target}`, source, target, predicate: p.name, description: p.description}))
    ));
  }
  function filterNeighborhood(data, options = {}) {
    const lens = LENSES.includes(options.lens) ? options.lens : "all";
    const query = text(options.query).trim().toLocaleLowerCase();
    const byID = new Map(data.neighborhood.nodes.map(n => [n.id, n]));
    const edges = data.neighborhood.edges.filter(e => {
      const procurement = e.predicate === "PROCURES_FROM";
      if ((lens === "procurement" && !procurement) || (lens === "historical" && procurement)) return false;
      if (!query) return true;
      const haystack = [e.id, e.predicate, e.summary, byID.get(e.source)?.label, byID.get(e.target)?.label,
        e.raw?.notice_id, e.raw?.category, e.raw?.description, e.raw?.standing_offer_id].join(" ").toLocaleLowerCase();
      return haystack.includes(query);
    });
    const keep = new Set([data.neighborhood.center_id, ...edges.flatMap(e => [e.source, e.target])]);
    return {nodes: data.neighborhood.nodes.filter(n => keep.has(n.id)), edges};
  }
  function groupEdges(edges) {
    const groups = new Map();
    for (const edge of edges) {
      const key = JSON.stringify([edge.source, edge.target]);
      if (!groups.has(key)) groups.set(key, {source: edge.source, target: edge.target, edges: []});
      groups.get(key).edges.push(edge);
    }
    return [...groups.values()];
  }
  function dateLabel(value) { return value == null || value === "" ? "Not recorded" : String(value); }
  function humanPredicate(value) { return text(value).replaceAll("_", " ").toLowerCase(); }
  function typeLabel(value) { return text(value).charAt(0).toUpperCase() + text(value).slice(1); }
  function tour(data) {
    const historical = data.neighborhood.edges.find(e => e.predicate === "ADMINISTERS") ||
      data.neighborhood.edges.find(e => e.predicate !== "PROCURES_FROM");
    const procurement = data.neighborhood.edges.find(e => e.predicate === "PROCURES_FROM");
    return [
      {title: "Start with the office, not the person.", mode: "model", type: "office",
        body: "The model keeps an enduring position separate from whoever occupies it. Select a type to see the relationships it permits."},
      {title: "Power extends beyond government.", mode: "model", type: "organisation",
        body: "Departments, firms, unions and charities share an organisation type. Typed relationships describe their different roles; the map is not a ranking."},
      {title: "From a type to an evidenced connection.", mode: "neighborhood", edge: historical?.id, lens: "historical",
        body: "This is a saved APRA relationship, not a schema possibility. Open its evidence: the assertion, source passage, review states and date meanings stay distinct."},
      {title: "A notice is not a payment.", mode: "neighborhood", edge: procurement?.id, lens: "procurement",
        body: "The procurement lens shows the bounded notice cohort. Reported contract value does not establish expenditure, delivery or influence."},
      {title: "The unknowns belong on the map.", mode: "research",
        body: "The government spine is a separate research population. Accepted descriptions and findings are not automatically canonical entities or authority edges."}
    ];
  }
  return Object.freeze({TYPES, LENSES, safeURL, validate, resolveNarrativeCitation, schemaConnections, filterNeighborhood, groupEdges, dateLabel, humanPredicate, typeLabel, tour});
});
