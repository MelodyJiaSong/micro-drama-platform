import { useCallback, useEffect, useMemo, useState } from "react";
import { useAutonomousMode } from "../lib/autonomousMode";
import { fetchStages, postRegenPrompt } from "../api";
import { ApiError, type RegenResult, type Stage } from "../types";

export interface RegeneratePanelProps {
  projectType: string;
  projectName: string;
  /** when set, panel only shows the named stage (per-stage mode); when null shows all stages (project-page) */
  stageId: string | null;
  initiallyOpen?: boolean;
}

export function RegeneratePanel(props: RegeneratePanelProps): JSX.Element | null {
  if (props.projectType !== "development") return null;
  return <DevelopmentPanel key={JSON.stringify([props.projectName, props.stageId])} {...props} />;
}

function DevelopmentPanel(props: RegeneratePanelProps): JSX.Element {
  const [stagesShown, setStagesShown] = useState<Stage[]>([]);
  const [catalogError, setCatalogError] = useState(false);
  const [revision, setRevision] = useState(0);
  const [open, setOpen] = useState<boolean>(props.initiallyOpen ?? false);
  const [autonomous, setAutonomous] = useAutonomousMode();
  const [selectedStageIds, setSelectedStageIds] = useState<Set<string>>(new Set());
  const [selectedModules, setSelectedModules] = useState<Record<string, Set<string>>>({});
  const [building, setBuilding] = useState<boolean>(false);
  const [result, setResult] = useState<RegenResult | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [softWrap, setSoftWrap] = useState<boolean>(true);
  const [copied, setCopied] = useState<boolean>(false);

  useEffect(() => {
    let alive = true;
    setCatalogError(false);
    fetchStages(props.projectType, props.projectName)
      .then((stages) => {
        if (!alive) return;
        const shown = props.stageId === null ? stages : stages.filter(
          (s) => s.id === props.stageId || s.folder === props.stageId,
        );
        if (!shown.length) throw new Error("No matching outputs");
        const initial: Record<string, Set<string>> = {};
        for (const stage of shown) initial[stage.id] = new Set(stage.modules.map((m) => m.id));
        setStagesShown(shown);
        setSelectedStageIds(new Set(shown.map((s) => s.id)));
        setSelectedModules(initial);
      })
      .catch(() => {
        if (alive) setCatalogError(true);
      });
    return () => { alive = false; };
  }, [props.projectType, props.projectName, props.stageId, revision]);

  const canBuild = selectedStageIds.size > 0 &&
    [...selectedStageIds].every((id) => selectedModules[id]?.size > 0);

  const buildPrompt = useCallback(async () => {
    if (!canBuild || building) return;
    setBuilding(true);
    setError(null);
    setResult(null);
    setSoftWrap(true);
    setCopied(false);
    const stageIds = Array.from(selectedStageIds);
    const modules: Record<string, string[]> = {};
    for (const id of stageIds) {
      const set = selectedModules[id];
      modules[id] = set ? Array.from(set) : [];
    }
    try {
      const res = await postRegenPrompt({
        project_type: props.projectType,
        project_name: props.projectName,
        stages: stageIds,
        modules,
        autonomous,
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err : new Error(String(err)));
    } finally {
      setBuilding(false);
    }
  }, [autonomous, building, canBuild, props.projectName, props.projectType, selectedModules, selectedStageIds]);

  const toggleStage = (stageId: string): void => {
    setResult(null);
    setSelectedStageIds((prev) => {
      const next = new Set(prev);
      if (next.has(stageId)) next.delete(stageId);
      else next.add(stageId);
      return next;
    });
  };

  const toggleModule = (stageId: string, moduleId: string): void => {
    setResult(null);
    setSelectedModules((prev) => {
      const set = new Set(prev[stageId] ?? []);
      if (set.has(moduleId)) set.delete(moduleId);
      else set.add(moduleId);
      return { ...prev, [stageId]: set };
    });
  };

  const copyPrompt = useCallback(async () => {
    if (!result) return;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(result.prompt);
      }
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // clipboard may be unavailable
    }
  }, [result]);

  const breakdown = useMemo(() => {
    if (!result) return null;
    const kb = (result.bytes / 1024).toFixed(1);
    return `${result.selected_stages_count} stages selected, ${result.follow_ups_count} follow-ups inlined, autonomous=${result.autonomous}, ${kb} KB`;
  }, [result]);

  return (
    <details
      className="regen-panel"
      open={open}
      onToggle={(e) => setOpen((e.currentTarget as HTMLDetailsElement).open)}
    >
      <summary className="regen-panel-summary">
        Regenerate {props.stageId ? `(stage: ${props.stageId})` : "(project-wide)"}
      </summary>
      <div className="regen-panel-body">
        {catalogError ? (
          <div role="alert">
            Development outputs unavailable for this selection.{" "}
            <button type="button" onClick={() => setRevision((n) => n + 1)}>Retry</button>
          </div>
        ) : !stagesShown.length ? <div role="status">Loading outputs…</div> : null}
        {stagesShown.map((stage) => (
          <fieldset key={stage.id} className="regen-stage" disabled={building}>
            <legend>
              {props.stageId === null ? (
                <label>
                  <input
                    type="checkbox"
                    checked={selectedStageIds.has(stage.id)}
                    onChange={() => toggleStage(stage.id)}
                  />{" "}
                  {stage.label}
                </label>
              ) : (
                <span>{stage.label}</span>
              )}
            </legend>
            <div className="regen-modules">
              {stage.modules.map((m) => (
                <label key={m.id} className="regen-module">
                  <input
                    type="checkbox"
                    checked={(selectedModules[stage.id] ?? new Set()).has(m.id)}
                    onChange={() => toggleModule(stage.id, m.id)}
                  />{" "}
                  {m.label}
                </label>
              ))}
            </div>
          </fieldset>
        ))}
        <div className="regen-controls">
          <label className="regen-autonomous">
            <input
              type="checkbox"
              role="switch"
              checked={autonomous}
              aria-checked={autonomous}
              disabled={building}
              onChange={(e) => { setResult(null); setAutonomous(e.target.checked); }}
            />{" "}
            Autonomous mode
          </label>
          <button
            type="button"
            className="regen-build"
            onClick={() => void buildPrompt()}
            disabled={building || !canBuild}
          >
            {building ? "Building…" : "Build prompt"}
          </button>
          {breakdown ? <span className="regen-breakdown">{breakdown}</span> : null}
        </div>
        {error ? (
          <div className="regen-error" role="alert">
            {formatRegenError(error)}
          </div>
        ) : null}
        {result?.warning ? (
          <div className="regen-warning" role="alert">
            Approaching ceiling: {result.warning.bytes.toLocaleString()} bytes (soft limit{" "}
            {result.warning.soft_limit.toLocaleString()})
          </div>
        ) : null}
        {result && !error ? (
          <div className="regen-prompt-block">
            <div className="regen-prompt-header">
              <span className="regen-prompt-title">Assembled prompt</span>
              <label className="regen-wrap-toggle">
                <input
                  type="checkbox"
                  role="switch"
                  checked={softWrap}
                  aria-checked={softWrap}
                  onChange={(e) => setSoftWrap(e.target.checked)}
                />{" "}
                Wrap
              </label>
              <button
                type="button"
                className="regen-copy"
                aria-live="polite"
                onClick={() => void copyPrompt()}
              >
                {copied ? "Copied!" : "Copy"}
              </button>
            </div>
            <pre
              className="regen-prompt-pre"
              style={{
                whiteSpace: softWrap ? "pre-wrap" : "pre",
                overflowX: softWrap ? "hidden" : "auto",
              }}
            >
              {result.prompt}
            </pre>
          </div>
        ) : null}
      </div>
    </details>
  );
}

function formatRegenError(error: Error): string {
  if (error instanceof ApiError) {
    if (error.status === 413) return "Prompt is too large to assemble (≥1 MB)";
    return `Build failed (${error.status})`;
  }
  return `Build failed: ${error.message}`;
}
