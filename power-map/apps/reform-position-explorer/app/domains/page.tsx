import { AppMasthead } from '../_components/domain-ui';
import { architectureLayers, domainRegistry, extensionRequirements } from '../_lib/domain-registry';

export default function DomainsPage() {
  return (
    <main className="domains-shell">
      <AppMasthead active="domains" />
      <section className="domains-hero">
        <div>
          <p className="eyebrow">MAW-AUS application architecture</p>
          <h1>One evidence architecture. Many institutional mechanisms.</h1>
          <p className="lede">The map is not a superannuation or procurement database. It is a reusable system for asking bounded questions about Australian institutions while keeping identity, time, evidence, review state and uncertainty visible.</p>
        </div>
        <aside>
          <strong>Two approved applications</strong>
          <p>Each domain has its own source population and semantics. Both use the same canonical evidence discipline.</p>
        </aside>
      </section>

      <section className="domain-directory" aria-labelledby="domain-directory-title">
        <div className="domain-section-heading"><p className="eyebrow">Application directory</p><h2 id="domain-directory-title">Current domains</h2></div>
        <div className="domain-card-grid">
          {domainRegistry.map((domain, index) => (
            <article className="domain-card" key={domain.id}>
              <div className="domain-card-topline"><span>0{index + 1}</span><span>{domain.status}</span></div>
              <p className="domain-mechanism">{domain.mechanism}</p>
              <h3>{domain.name}</h3>
              <p>{domain.question}</p>
              <dl>{domain.metrics.map((metric) => <div key={metric.label}><dt>{metric.value}</dt><dd>{metric.label}</dd></div>)}</dl>
              <div className="domain-card-meta"><span>Population</span><p>{domain.population}</p><span>Boundary</span><p>{domain.interpretationBoundary}</p></div>
              <a href={domain.route}>Open {domain.shortName.toLowerCase()} <span aria-hidden="true">→</span></a>
            </article>
          ))}
          <article className="domain-card domain-card-open">
            <div className="domain-card-topline"><span>03</span><span>unassigned</span></div>
            <p className="domain-mechanism">Next institutional mechanism</p>
            <h3>Extension slot</h3>
            <p>The next domain will be selected separately. It must satisfy the same population, identity, evidence and reconciliation gates before an application is added.</p>
            <span className="domain-open-label">No domain preselected</span>
          </article>
        </div>
      </section>

      <section className="architecture-section" aria-labelledby="architecture-title">
        <div className="domain-section-heading"><p className="eyebrow">Shared substrate</p><h2 id="architecture-title">Evidence travels through six controlled layers</h2></div>
        <div className="architecture-flow">
          {architectureLayers.map((layer) => <article key={layer.key}><span>{layer.key}</span><h3>{layer.name}</h3><p>{layer.description}</p></article>)}
        </div>
      </section>

      <section className="domain-comparison" aria-labelledby="comparison-title">
        <div className="domain-section-heading"><p className="eyebrow">Exact differences</p><h2 id="comparison-title">Shared controls, domain-specific meaning</h2></div>
        <div className="domain-comparison-scroll">
          <table>
            <thead><tr><th>Domain</th><th>Mechanism</th><th>Entity roles</th><th>Records</th><th>Filters</th></tr></thead>
            <tbody>{domainRegistry.map((domain) => <tr key={domain.id}><th>{domain.shortName}</th><td>{domain.mechanism}</td><td>{domain.entityRoles.join(' · ')}</td><td>{domain.recordTypes.join(' · ')}</td><td>{domain.filters.join(' · ')}</td></tr>)}</tbody>
          </table>
        </div>
      </section>

      <section className="extension-contract" aria-labelledby="extension-title">
        <div><p className="eyebrow">Extension contract</p><h2 id="extension-title">What every future domain must provide</h2><p>New applications extend the system only after satisfying these gates. The interface may change; the evidence discipline does not.</p></div>
        <ol>{extensionRequirements.map((requirement, index) => <li key={requirement}><span>{String(index + 1).padStart(2, '0')}</span>{requirement}</li>)}</ol>
      </section>

      <footer className="domains-footer"><strong>Evidence before inference.</strong><p>Cross-domain visibility does not collapse distinct institutional mechanisms into one causal story.</p></footer>
    </main>
  );
}
