import { useParams } from "react-router-dom";
import { RegeneratePanel } from "./RegeneratePanel";

export function StagePage(): JSX.Element {
  const params = useParams<{
    projectType: string;
    projectName: string;
    stage: string;
  }>();
  const projectType = params.projectType ?? "";
  const projectName = params.projectName ?? "";
  const stage = params.stage ?? "";
  if (!projectType || !projectName || !stage) {
    return <div className="muted">Missing project type, name, or stage.</div>;
  }
  return (
    <div className="project-page" data-testid="stage-page">
      <header>
        <h1>
          {projectType} / {projectName} / {stage}
        </h1>
      </header>
      <RegeneratePanel
        projectType={projectType}
        projectName={projectName}
        stageId={stage}
        initiallyOpen={true}
      />
    </div>
  );
}
