import { AdmissionStandard } from "./EvalAdmission";
import { Link, useSearchParams } from "react-router-dom";
import { CASE_GROUPS } from "../../lib/evalSuite";

export function EvalCaseCatalog(): JSX.Element {
  const [params] = useSearchParams();
  const active = CASE_GROUPS.find(group => group.subject === params.get("subject"));
  const selected = active?.sections.find(s => s.category?.id === params.get("category"));
  return <section className="test-case-data" aria-label="Test Case 案例库">
    <AdmissionStandard />
    <nav className="case-filter" aria-label="按主测对象筛选">
      <Link to="/evals/dataset" aria-current={!active ? "page" : undefined}>全部</Link>
      {CASE_GROUPS.map(group => <Link key={group.subject} to={"/evals/dataset?subject=" + group.subject}
        aria-current={active === group ? "page" : undefined}>{group.label}</Link>)}
    </nav>
    {(active ? [active] : CASE_GROUPS).map(group => <section key={group.subject} className="case-group">
      <h2>{group.label} <small>{selected?.cases.length ?? group.items.length}</small></h2>
      {(selected ? [selected] : group.sections).map(({category, cases}) =>
        <section key={category?.id ?? group.subject} aria-label={category?.label}>
          {category && <h3><Link to={category.path}>{category.label}</Link> <small>{cases.length}</small></h3>}
          {cases.map(item => <div key={item.id} className="test-case-finding">
            <Link to={item.path} aria-label={item.label}><code>{item.id}</code> {item.label}</Link>
            <p>{item.brief.purpose}{item.defect === "visual-dominance" && <strong> 仅适用于 9:16 竖屏内容。</strong>}</p>
          </div>)}
        </section>)}
    </section>)}
  </section>;
}
