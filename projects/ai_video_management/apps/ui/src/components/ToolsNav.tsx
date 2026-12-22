import { Link, useLocation, useSearchParams } from "react-router-dom";
import { CREATION_MODES, creationMode } from "../lib/toolWorkbench";
import "./ToolsPage.css";

export function ToolsNav(): JSX.Element {
  const { pathname } = useLocation();
  const [params] = useSearchParams();
  const mode = pathname === "/tools" ? creationMode(params) : null;
  return <nav className="creation-nav" aria-label="创作工作台">
    <Link to="/tools" className="creation-nav-heading">✦ 创作工作台</Link>
    <ul>{CREATION_MODES.map(item => <li key={item.mode}>
      <Link to={`/tools?mode=${item.mode}`} aria-current={mode === item.mode ? "page" : undefined}>
        <span aria-hidden="true">{item.icon}</span>{item.label}
      </Link>
    </li>)}</ul>
  </nav>;
}
