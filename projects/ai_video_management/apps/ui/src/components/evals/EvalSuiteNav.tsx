import { Link, NavLink, useLocation } from "react-router-dom";
import { EVAL_MODULES, EVAL_ROOT, CASE_GROUPS } from "../../lib/evalSuite";
import "./EvalSuite.css";
import { EvalRunNav } from "./EvalRunNav";

export function EvalSuiteNav(): JSX.Element {
  const { pathname } = useLocation();
  return <nav className="test-case-nav" aria-label="Eval Suite 导航">
    <NavLink to={EVAL_ROOT} end>Eval Suite</NavLink>
    <NavLink to="/evals/flow">测试执行流程图</NavLink>
    <NavLink to="/evals/isolated">隔离盲测</NavLink>
    <ul>{EVAL_MODULES.map(module => <li key={module.id}>
      <NavLink to={`${EVAL_ROOT}/${module.id}`} end>{module.label}</NavLink>
      {module.id === "dataset" && <ul>{CASE_GROUPS.map(group => <li key={group.subject}>
        <strong className="case-nav-label">{group.label}</strong>
        {group.sections.map(({category, cases}) => <div key={category?.id ?? group.subject}>
          {category && <Link className="case-nav-category" to={category.path}>{category.label}</Link>}
          {cases.map(item => <NavLink key={item.id} aria-label={item.label} to={item.path}>
            <code>{item.id}</code> {item.label}
          </NavLink>)}
        </div>)}
      </li>)}</ul>}
      {module.id === "runner" && pathname.startsWith(`${EVAL_ROOT}/runner`) && <EvalRunNav />}
    </li>)}</ul>
  </nav>;
}
