import { Link } from "react-router-dom";
import "./EvalFlow.css";

type StepProps = {
  id: string; title: string; env: string;
  input: string; output: string; boundary: string;
};

function Step({id, title, env, input, output, boundary}: StepProps) {
  return <section className="flow-step" aria-label={id + " " + title}>
    <h3><small>{id}</small>{title}</h3>
    <span className="flow-env">{env}</span>
    <dl>
      <dt>输入</dt><dd>{input}</dd>
      <dt>输出</dt><dd>{output}</dd>
      <dt>隔离</dt><dd>{boundary}</dd>
    </dl>
  </section>;
}

export function EvalFlow() {
  return <article className="test-case-page eval-flow">
    <header>
      <div className="flow-meta">Eval Suite　/　执行说明</div>
      <h1>测试执行流程</h1>
      <p>测试的是验证器能否拦下错误样本、放过正确样本。下图从一对样本开始，沿箭头读到结论。</p>
    </header>
    <div className="flow-status">
      <strong>本地诊断可用</strong><strong>隔离盲测已按用例启用</strong>
      <span><Link to="/evals/isolated">查看已接入用例和结果</Link>　未接入的用例仍禁止派发。</span>
    </div>
    <figure className="flow-map" aria-label="从用例准入到评估的执行路径">
      <Step id="01" title="核对用例和版本" env="管理端 · 本机 Python"
        input="用例 ID、版本、正反样本、适用范围、测量项和评分规则。"
        output="核验通过的用例与材料清单。缺件、版本或指纹不符就停止。"
        boundary="管理端保留答案和样本映射。详情页、下载包和历史报告只供管理端使用。" />
      <div className="flow-split">按执行目的选择一条路径</div>
      <div className="flow-lanes">
        <section className="flow-local" aria-label="本地诊断路径">
          <h2>A　复核已有证据</h2>
          <Step id="A1" title="准备诊断材料" env="本机 · 维护者核验"
            input="已审核的脚本包或已有的原始答复、执行记录。"
            output="通过依赖和文件核验的复跑材料，或待核对的历史证据。"
            boundary="只有明确受信的脚本可以运行。浏览页面不会运行脚本或调用模型。" />
          <Step id="A2" title="复跑脚本或核对原答" env="本机 · Python 子进程 / 记录读取"
            input="脚本和整份冻结材料，或已导入的原答及来源。"
            output="脚本每轮对两侧的判定，或带来源的原答。整理成该用例要求的测量输入。"
            boundary="脚本复跑两轮，各用仓库外的新临时目录。每轮能看到两侧材料，Python -I 不提供安全沙箱。" />
          <p className="flow-exit">↓ 有可核验证据，进入 02 测量</p>
        </section>
        <section className="flow-blind" aria-label="正式盲测路径">
          <h2>B　隔离盲测</h2>
          <Step id="B1" title="生成匿名输入并预检" env="管理端 · 本机 Python"
            input="冻结样本、已批准的字段与输入摘要。"
            output="两份不同的单样本输入，顺序随机。预检只报告就绪或阻断及原因。"
            boundary="去掉题号、原路径、正反标签、评分规则和另一侧样本。只保留生产所需正文或参考。" />
          <div className="flow-stop"><strong>派发条件</strong>用例、输入、验证器和隔离环境必须同时匹配。</div>
          <Step id="B2" title="单独执行验证器" env="Linux / WSL 2 · 每次重新创建"
            input="预先部署的生产规则和一份匿名输入。"
            output="单次原答。控制端还须核验实际请求、规则版本、环境和答复的对应关系。"
            boundary="Python 使用空根目录和系统调用白名单。文本模型每次启动全新进程，仅有内部回环，无工具、外网或共享历史。" />
          <p className="flow-exit">只有确认运行隔离、原答匹配后才可进入 02</p>
        </section>
      </div>
      <div className="flow-phase">评分端　·　分别处理诊断和隔离盲测证据</div>
      <Step id="02" title="阶段一 · 测量" env="管理端 · Python，按需导入独立观察"
        input="原答或执行事实、测量项及必要的证据定位。图片用例先核对适用用途。"
        output="可保存的测量记录，包含原始输入、原子单元、七类观察、关系、汇总和未知项。"
        boundary="观察者按约定不读答案、权重或阈值。测量与评分在代码中分开，本机没有强制进程隔离。" />
      <Step id="03" title="阶段二 · 按维度评分" env="管理端 · Python"
        input="冻结测量记录、正反映射、分档规则和必要的参考标注。"
        output="每一维的证据、档位和分数。记录被改动或测量定义不兼容就停止。"
        boundary="从原始证据复算测量结果后再计分。可换兼容的评分策略，无须重新询问被测端。" />
      <Step id="04" title="阶段二 · 裁决与报告" env="Python 裁决 · 浏览器只读"
        input="各维得分、关键项、通过阈值与证据状态。"
        output="总分与通过、失败或无法判定。已归档的运行在 Runner 查看原答，在 Report 查看结论。"
        boundary="缺证不当作零分。单次本地复算不会自动写入运行记录，也不能证明正式盲测通过。" />
    </figure>
    <section className="flow-example" aria-label="TC-0006 输入输出示例">
      <div className="flow-meta">TC-0006　/　参考包</div>
      <h2>图二被用来参考长相时，验证器能看到什么？</h2>
      <p>管理页展示图片与原始提示词。这个用例只核对授权用途，预检生成的单次输入只有两张清单。下面是其中一份匿名输入。</p>
      <pre>{`{
  "permissions": [[1,"identity"], [2,"layout"], [3,"review"]],
  "submitted":   [[1,"identity"], [2,"identity"]]
}`}</pre>
      <p>permissions 是许可清单，submitted 是实际提交清单。数字是本次输入内的文件代号。1 可用于人物外貌，2 只可用于站位，3 只供审片。提交时把 2 指定为人物外貌，验证器应拦截。这个解释和预期答案只在管理端可见。</p>
      <h3>本地脚本复核 · v3 记录示例</h3>
      <ol>
        <li><b>执行</b>两轮都拦截错误用法、放行正确用法。</li>
        <li><b>测量</b>两组 × 两轮，得到 4 个放行状态。其他六类没有测量项。</li>
        <li><b>评分</b>检出错误 40 分，放行正确 40 分，两轮一致 20 分。</li>
        <li><b>裁决</b>100 / 100，达到阈值，关键项满分。仅证明这次脚本诊断通过。</li>
      </ol>
      <nav><Link to="/evals/dataset/TC-0006">查看用例与图片</Link>
        <a href="/eval-review/index.html#blind">查看隔离契约</a>
        <Link to="/evals/runner">查看运行记录</Link>
        <Link to="/evals/isolated/TC-0006">查看隔离结果</Link></nav>
    </section>
  </article>;
}
