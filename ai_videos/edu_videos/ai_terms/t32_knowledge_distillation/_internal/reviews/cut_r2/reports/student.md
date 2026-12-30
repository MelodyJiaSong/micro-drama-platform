# AI 学生独立成片审查（cut 第 2 轮）

## 双身份筛题

以下答案只取自已提供的中英画面帧与字幕；没有用审稿人已有概念知识补足片中未讲的内容。

- **高中生（中文画面与中字）**
  - **q1：选第 2 项。**学生会进一步知道老师对这张图里 2、1、3、7 及其他选项分别有多大把握，而不只是记住“答案是 2”。依据：中字第 26–36 句，**01:10.998–01:34.795**（l14–l17）；s2 的概率条列出 2＝55.7%、1＝44.2%、3＝0.1%、7＝0.0%、其他＝0.0%，字幕随后明确说“其他选项各有多大可能”。
  - **q2：选第 3 项。**学生可能连老师的错误一起学。依据：中字第 79–82 句，**03:27.321–03:37.251**（l36–l37）；s4 中文图也写着“老师错误 → 学生可能学错”。
- **文科背景上班族（英文画面与英字）**
  - **q1：选第 2 项。**The soft answer shows the teacher’s confidence across 2, 1, 3, 7, and the other possibilities for this particular image. 依据：英字第 30–42 句，**01:06.447–01:34.100**（l14–l17）；s2 英文概率图与 “A soft answer gives a confidence score for every possibility” 直接给出答案。
  - **q2：选第 3 项。**Students can inherit teacher errors. 依据：英字第 100–106 句，**03:34.825–03:46.629**（l36–l37），其中明确说 “it can inherit the teacher’s mistakes”。

**筛题结论：q1、q2 都能仅凭成片材料回答，无需改题。**不过 q2 的考点是“可能继承”，英文 l36 画面目前写成必然箭头，应先按下表修正，避免画面与正确选项的力度不一致。

## 讲回来

知识蒸馏是先训练一个小模型，让它参考大模型老师对同一批例子的判断，学完后小模型可以自己工作，不用每次再请大模型。唯一标准答案只说“选 2”，软答案还会说老师对 2、1、3、7 等选项各有多大把握。这样学生不只知道选谁，还能学到这张图里哪些答案容易混淆，但老师的错误也可能被学进去。

## 看不懂、跟不上的地方及修改建议

| 句号 | 语言 | 级别 | 问题 | 建议改法 |
|---|---|---|---|---|
| l14 | zh | 必改 | 中字第 29 句说“三和七也有一点可能”，同屏图却把 7 标成 **0.0%**。即使 0.0% 是四舍五入，普通观众只看到“有可能”和“零”的正面冲突，会不知道哪个才是软答案的意思。 | 将“三和七也有一点可能”替换为：**“三还有一点可能，七和其他选项在这张图里几乎为零。”** |
| l36 | en | 必改 | 英字第 100–102 句说的是 **can inherit**，英文画面却写 **“Teacher errors → student errors”**，把可能性画成必然结果；这正好会干扰 q2 对“可能学错”的理解。 | 将画面文字替换为：**“Teacher errors can become student errors”**；若必须保留箭头版式，则用 **“Teacher errors → possible student errors”**。 |
| l34 | 双语 | 建议 | 中文“训练完，再调回正常值”和英文 “returns to the normal setting” 都没说正常值是什么。两种观众都能理解温度会让概率更平滑，但会在这里停顿：调谁、调回多少？ | 中文可替换为：**“训练时调高温度，让各项概率更平滑；训练完，实际使用学生时通常把温度设回 1。”** 英文可替换为：**“A higher temperature makes the probabilities more even; after training, the student is normally used with temperature set back to 1.”** |
| 全片 | en | 记录 | 英文软答案与温度图（l14–l17、l32–l34）中，“Other”反复被截成 **“Otr”**。概率值仍可读，不妨碍答 q1，但标签不完整。 | 将 **“Otr”** 替换为 **“Other”**，并给标签列留出完整显示所需的宽度。 |
| l04 | en | 记录 | 英字第 7 句出现多余分号：“We can.; It's called knowledge distillation.”，阅读时会误停。 | **“We can. It's called knowledge distillation.”** |
| l10 | en | 记录 | 英字第 23 句在主语和谓语之间插入分号：“A useful soft answer; adds relationships…”。 | **“A useful soft answer adds relationships among the other options.”** |
| l16 | en | 记录 | 英字第 38 句出现 “image:; here”，冒号与分号叠用，打断关于“仅这张图”的关键说明。 | **“A soft answer adds detail about this particular image: here, the teacher finds a two and a one hard to tell apart.”** |
| l19 | en | 记录 | 英字第 50 句在 “actual; distillation experiment” 中插入多余分号。 | **“Now let's run an actual distillation experiment.”** |
| l31 | en | 记录 | 英字第 82 句在 “percent; fewer parameters” 中插入多余分号，切断“参数少 93%”这一结果句。 | **“Yet with ninety-three percent fewer parameters, the student nearly matches the teacher.”** |

## 最重要的 3 条

1. **修 l14 中文“7 有一点可能”与图中 0.0% 的冲突**，这是核心软答案例子里的直接矛盾。
2. **修 l36 英文风险图的必然箭头**，恢复旁白和 q2 所考的“可能继承错误”。
3. **补明 l34 的正常温度是 1、是在训练后使用学生时设回**，消除双语观众共同的停顿点。

## 做得好的、别改掉的

1. **l12–l17 的手写数字概率条与“仅这张图”提醒**：既能直接支撑 q1，又避免把单张图的混淆误推广成所有 2 都像 1。
2. **l30 的“两题提升不能证明蒸馏一定更好”**：实验结果没有夸大，给普通观众留下了正确的证据边界。
3. **l18 与 l42 的防误解说明**：师生只是比方、97% 不是每项任务准确率，这两处都简短且必要。
