import { assetUrl, type Take } from "../lib/sceneShots";
import { creditText, type originalTakes, seconds, versionName } from "../lib/shotUsage";

type Originals = ReturnType<typeof originalTakes>;

export function VersionLegend() {
  return <span>剪前原片秒数 → 本镜剪后秒数。点数字看原片，<strong className="ss-used">红色下划线</strong>表示采用。同一原片跨镜只扣一次。</span>;
}

function History({ originals, after, pending, onChoose }: {
  originals: Originals; after?: number; pending?: string; onChoose: (id:string) => void;
}) {
  const { billed, used, external, sourceOnly, sourceBills, sourceCredits }=originals;
  const inputs=sourceOnly ? originals.sources : billed;
  const receiptTitle=(t:Take) => "原片 "+t.submit.slice(0,8)+" · "+t.generatedSeconds+" 秒 · "+creditText(t.credits)
    +(t.usedIn.length>1 ? " · "+t.usedIn.map(s=>s.toUpperCase()).join("、")+" 使用同一笔扣费" : "");
  return <div className="ss-summary">
    <div className="ss-durations">
      <span className="ss-equation">
        {inputs.length ? <span className="ss-input-list">
          {inputs.map((t,i) => {
            const adopted=used.has(t.submit);
            const label=sourceOnly ? receiptTitle(t)+(adopted?" · 本镜采用":"") :
              ["第 "+(i+1)+" 次",t.generatedSeconds+" 秒",creditText(t.credits),adopted ? "本镜采用" : ""].filter(Boolean).join(" · ");
            return <span key={t.submit}>{i>0 && <span className="ss-plus">+</span>}
              <button type="button" className={adopted?(sourceOnly?"ss-used ss-insert":"ss-used"):undefined}
                data-version={sourceOnly?undefined:t.id} data-source={sourceOnly?t.id:undefined}
                data-adopted={adopted} title={label} aria-label={label} onClick={()=>onChoose(t.id)}>
                {t.generatedSeconds}
              </button>
            </span>;
          })}
        </span> : <small>{originals.first ? "可看原片" : "尚未生成"}</small>}
        {after !== undefined && <span className="ss-output" title="本镜剪后总时长"> → <b>{seconds(after).replace(".00 "," ")}</b></span>}
      </span>
      {!sourceOnly && external.length>0 && <span className="ss-adopted-sources">剪入原片
        {external.map(t=><button className="ss-used ss-insert" data-source={t.id} key={t.submit}
          title={receiptTitle(t)} aria-label={versionName(t,originals)+" · "+receiptTitle(t)}
          onClick={()=>onChoose(t.id)}>{t.generatedSeconds} 秒 · {creditText(t.credits)}</button>)}
      </span>}
    </div>
    <div className="ss-counts">
      {originals.missing || (sourceOnly && sourceCredits===undefined) ? <span>扣费记录待核对</span> :
        sourceOnly ? <><span>原片扣费 {sourceBills.length} 次</span><span>共 {creditText(sourceCredits)}</span>
          {sourceBills.some(t=>t.usedIn.length>1) && <span className="ss-reused" title={sourceBills.map(receiptTitle).join(" / ")}>同笔只计一次</span>}</> :
          <><span>本镜扣费 {billed.length} 次</span><span>共 {creditText(originals.credits)}</span>
          {billed.length>0 && pending !== "尚未剪辑" && <span className="ss-unused">本版未用 {creditText(originals.unusedCredits)}</span>}</>}
      {pending && <span>{pending}</span>}
    </div>
  </div>;
}

export function ShotHeading({ id, title, active, originals, take, after, pending, poster, toggle, onChoose }: {
  id:string; title:string; active:boolean; originals:Originals; take?:Take; after?:number;
  pending?:string; poster?:string; toggle:()=>void; onChoose:(id:string)=>void;
}) {
  const thumb=take?.rawPoster && take.rawPosterSha ? assetUrl(take.rawPoster,take.rawPosterSha) : undefined;
  return <div className="ss-heading">
    <h3><button className="ss-rowhead" id={id+"-label"} aria-expanded={active} aria-controls={id+"-body"} onClick={toggle}>
      <b>{id.toUpperCase()}</b>
      {!active && (thumb || poster) && <span className="ss-thumbs">
        <span><img loading="lazy" alt="" src={thumb ?? poster}/><i>{thumb?"原片":"分镜"}</i></span>
      </span>}
      <span className="ss-ident"><strong>{title}</strong>
      </span>
    </button></h3>
    <History originals={originals} after={after} pending={pending} onChoose={onChoose}/>
    <button className="ss-arrow" aria-label={(active?"收起":"展开")+id.toUpperCase()} onClick={toggle}
      aria-controls={id+"-body"} aria-expanded={active}>{active?"⌃":"⌄"}</button>
  </div>;
}
