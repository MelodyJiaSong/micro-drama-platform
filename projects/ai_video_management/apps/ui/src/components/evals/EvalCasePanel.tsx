import { CaseGuide, CaseIntro, useCaseGuide } from "./EvalCaseGuide";
import type { CaseExamples } from "./EvalAdmission";

export function EvalCasePanel({ folder, examples }: { folder: string; examples: CaseExamples }) {
  const { guide, guideError } = useCaseGuide(folder, "visual");
  if (guideError) return <p role="alert">{guideError}</p>;
  if (!guide) return <p role="status">正在读取案例说明…</p>;
  return <article className="test-case-page">
    <CaseIntro guide={guide} examples={examples} />
    <CaseGuide guide={guide} folder={folder} />
  </article>;
}
