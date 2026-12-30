import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, MemoryRouter } from "react-router-dom";
import App from "./App";
import "./styles.css";

const container = document.getElementById("root");
if (!container) throw new Error("root element missing");
const host = window.parent !== window && location.pathname === "/__navigation" && window.parent.origin === location.origin
  ? window.parent.location : null;
createRoot(container).render(
  <StrictMode>
    {host ? <MemoryRouter initialEntries={[host.pathname + host.search + host.hash]}>
      <App host={host} />
    </MemoryRouter> : <BrowserRouter><App /></BrowserRouter>}
  </StrictMode>,
);
