import { navigationLabel } from "../../lib/navigationLabel";
import { useEffect, useState } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import { EVAL_MODULES, EVAL_ROOT, CASE_GROUPS } from "../../lib/evalSuite";
import "./EvalSuite.css";
import { EvalRunNav } from "./EvalRunNav";

export function EvalSuiteNav({ collapseVersion = 0 }: {collapseVersion?: number}): JSX.Element {
  const { pathname } = useLocation();
  const active = pathname === EVAL_ROOT || pathname.startsWith(EVAL_ROOT + "/");
  const [expanded, setExpanded] = useState(active);
  useEffect(() => { if (collapseVersion) setExpanded(false); }, [collapseVersion]);
  return <nav className="test-case-nav" aria-label="Eval Suite 导航">
    <button type="button" data-nav-root="Eval Suite" aria-expanded={expanded} onClick={() => setExpanded(!expanded)}>
      <span aria-hidden="true">{expanded ? "▾" : "▸"}</span> Eval Suite
    </button>
    {expanded && <>
    <NavLink to={EVAL_ROOT} end>总览</NavLink>
    <NavLink to="/evals/flow">测试执行流程图</NavLink>
    <NavLink to="/evals/isolated">隔离盲测</NavLink>
    <ul>{EVAL_MODULES.map(module => <li key={module.id}>
      <NavLink to={`${EVAL_ROOT}/${module.id}`} end>{navigationLabel(module.label)}</NavLink>
      {module.id === "dataset" && <ul>{CASE_GROUPS.map(group => <li key={group.subject}>
        <strong className="case-nav-label">{navigationLabel(group.label)}</strong>
        {group.sections.map(({category, cases}) => <div key={category?.id ?? group.subject}>
          {category && <Link className="case-nav-category" to={category.path}>{navigationLabel(category.label)}</Link>}
          {cases.map(item => <NavLink key={item.id} aria-label={navigationLabel(item.label)} to={item.path}>
            <code>{item.id}</code> {navigationLabel(item.label)}
          </NavLink>)}
        </div>)}
      </li>)}</ul>}
      {module.id === "runner" && pathname.startsWith(`${EVAL_ROOT}/runner`) && <EvalRunNav />}
    </li>)}</ul>
    </>}
  </nav>;
}
