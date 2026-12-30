---
worker_id: inn128
stage: 3
role: validator
level: character-performance
work_unit_id: c1_k2008_wake06_r3
status: complete
blockers:
  - "k2008 g01 缺收腿过渡，背面腰带、侧面、斜前和俯视有误"
  - "k2009 g01 三个方向的指向或透视有误，俯视投影冲突"
  - "k2010 g01 提前护头，末帧未收脚，俯视投影冲突"
  - "k2011 g01 开门时序、膝脚支撑、腰带和机位不符"
confidence: high
---

# 李逍遥 · 客栈四组电影图独立复审

本轮核完 g01 全部 38 张，16 张入选、22 张退回。四条 Unity 替身动作维持原签通过，四套电影图均有明确退回项。完成状态指本轮已审完。单图入选不等于整组通过。正式 Web 由主会话核，本人未审。用户尚未确认，未批准正片。

## 证据范围

- 沿用本人在 98 柔情版中先看实机、后开工程的独立原签。先核对三份原签及其审计副本，再核每项的冻结字节、ZIP 和包内清单。四项共 341 个清单条目全部相符。冻结及原片 AB 对照表均与本人的首次冻结相同。本轮没有新增实机进程或重复打开已签的 Unity 工程。
- 原实机 `inn128_a`、`inn128_b` 两个新游戏进程分别为 57896、56668，`frames.dat` 的 SHA-256 均为 `180f2a56efeb80058e3989b8bdddfe04e7f666a0f0e6c51dbb1274017cd91824`。本轮重读四段冻结，回看本人留存的实机关键帧，合计覆盖冻结范围 386 次刷新。
- 原签 `output.md` 为 `579d925ea2271dc04fe8931d952bc383f28dc7e17e64236db182f4671f650d66`，`return02.md` 为 `8eb2a990391625a0c4ac00eb7f41eccf7af5418c48125075ee9a50b0e1d4bf71`，`sleeve07.md` 为 `58d5d666b9b1c085e7b623b40225b5e5f3677c34c976766779aa355278dd139a`。上一轮 k2009 的证据清单中仅动作说明页 `k2009_抱臂比剑.md` 已改变，旧摘要 `7727d14f72ff99c8dcc0de3baf09b4afb13ccfa1e18af55e24effbfd62f65a67`，本轮读到 `6239523d1dac1f29cbf4e5c5937e260ef97023b50d2940fad29e4af2ea31ef21`。现页含电影图入口，不将说明页当作未变原件。动作本身由同版工程、时序表和本人旧签确认。
- 对每张新图用同名机位同一 U 帧的工程 Composite 原图逐张对看，另看放大的发束、本人左右、手腕和脚底。44 个 Wide 节点的 Composite 与 Body 逐对同字节。四项都以可见的身体或道具变化为主，无独立外放效果，完整与裸动作同帧对照可复用已签工程，不要求做两张相同的电影图。电影图另按真人质感、关键动作、接触前后、五个实际观察方向和光影判断。
- 造型以 c1_X48B-01 中性正脸、登记肖像和三视图为准。参考图依次为 `143c3c8099e9b44f9e3474c9f22e58aeb1d84db2de9abb5fdb31ccc2552337f5`、`a1201f1dd3b8394afb4c6b1fe34068ea2b4458bfb83490dc950718a96b2b72de`、`c72112de0985184a7fd0030e1f3a898f45ea5b8190fe83275ee050dbffbabf6f`。核对额前碎发、眉眼、颌线、高束马尾和浅色系带、麻衣毛边、白袖接深色缠臂、右前腰封带尾。侧背或遮脸画面只判断实际可见特征。未见新增兵器、文字或标注。
- 多张正反图沿用同一侧的窗、床和立柱。这里按人物资产判断可用的演员视向，保留图不得单独用于推断客栈的反打布景或拼接连续背景。修订时应让背景随观察角度变化。各条退回项为本轮美术阻断项，未复测新版。建议只重做不合格的单图，再用同一时刻、同一版本的参照复验全组。
- 四项都是本人首次签电影图，检查前各自均无 `cinema-checked.tsv`，因此没有旧签表可备份。下表只列实际检查的 g01。每个 `_internal/cinema-checked.tsv` 只留三列，逐项意见和工程图摘要另存该目录的 `rooms05/逐图意见.tsv`，校准和回读凭据列入 `rooms05/证据摘要.tsv`。以下摘要均为完整 SHA-256，时间为本版 U 帧对应的表演时间，实机刷新号仅作对位。

## k2008 榻边惊醒 · wake06

结论 k2008 wake06 动作=通过 美术=退回

work_unit_id `c1_k2008_wake06_r3`。沿用 `return02.md` 中同版原作、工程复用、替身动作与效果、彩色和白模结论。本轮 `g01` 入选 4 张，退回 5 张。

F291（11.712 秒）头在画左、脚在画右，床前仰卧。F292（11.912 秒）立起上身但下盘很低，F293（12.072 秒）站定。工程将中间过程拆成 U33 收腿、U43 撑坐，右掌撑地是表演补充。全景的起卧、支撑、站定可留，但缺能读出收腿的姿势。U43 五机位目前仅正面入选。无新敲打或外放光效。

|本条绑定|SHA-256|
|---|---|
|`k2008_wake06_Unity.zip`|`0ab79b55b61a6700560cb674902771fabdfcdda2f70a495e9216e6dfc1168232`|
|`SHA256SUMS`|`18e34ab635142c191fc080fe50579638b9fed3d67c38e4a459469997cd067bfc`|
|`冻结.md`|`41db08d189f71d30581a955294fadc9e61613382c7b450fa3b1934371d8815d5`|
|`原片AB.tsv`|`91ddb0042dfc3e817b060568053be4e10508c756ec964fd7a3b1869ec1ac3750`|
|`k2008_inn05/放大.png`|`6b7d1e3ffafbd29337a6cd81112b6ce433b100fc536df7afbd071db72c7a9b40`|
|`逐帧对照.tsv`|`5dc5925ebc3642977041737798249696b1bfd3eb3a1a9bf0903b88a6b55c9c14`|
|`_internal/cinema-checked.tsv`|`bd3c3635846c65462dcf0af8ad1e63df2e4f18701c2762b6e28c95eee55a740e`|
|`_internal/rooms05/逐图意见.tsv`|`ce24f7bcf4ee173f7842bdab6377da2375b78a2565a9728c9fd3024f0ad496f4`|
|`_internal/rooms05/证据摘要.tsv`|`5a0664a50417fc8997b4cb2b8cd391362d649653603721408df8cf2fa91aa56f`|

|本次处置|电影图|表演时刻与原片锚点|意见与修订建议|
|---|---|---|---|
|入选通过|`g01/Wide_0001.png`|U1 · 20 毫秒 · F254|床脚地板仰卧，头左脚右，闭眼，手贴身。米色系带摊在木地面，未误放到床上。|
|退回|`g01/Wide_0033.png`|U33 · 660 毫秒 · F291|已坐直前探，右掌和两只鞋都已压实，几乎重复 U43。请保留收腿时后仰的胸背、屈膝翘起的鞋尖和右手往后找支点的过程。|
|入选通过|`g01/Wide_0043.png`|U43 · 860 毫秒 · F292|本人右掌在髋后支地，左手前伸，右膝较高，躯干开始向前。与 F292 的低姿和本版撑坐一致。|
|入选通过|`g01/Wide_0089.png`|U89 · 1780 毫秒 · F314|已直起并收脚，头发和双靴都在画内。摊手抬颌是接抱怨时的表演补充。|
|退回|`g01/FieldBack_0043.png`|U43 · 860 毫秒 · F292|背面右掌支地正确，但两根深色腰带尾从本人左后腰垂下。应回到本人右前腰，背面只见缠叠腰封和独立浅色发带。|
|入选通过|`g01/FieldFront_0043.png`|U43 · 860 毫秒 · F292|正面右掌在画左落地，左手在画右伸出，膝和鞋不重叠，额前发束和交领清楚。|
|退回|`g01/FieldSide_0043.png`|U43 · 860 毫秒 · F292|仍朝画右，近侧看见撑地右手，重复主视方向。按本版从本人左侧拍向画左，左手靠近镜头，右掌在远侧。|
|退回|`g01/FieldThree_0043.png`|U43 · 860 毫秒 · F292|与主视及侧图同为右向侧姿。改为工程中从本人左前上方看见脸与双膝、两靴向画左下伸出的斜前视角。|
|退回|`g01/FieldTop_0043.png`|U43 · 860 毫秒 · F292|右掌和左手方向可辨，但头肩影向画上，支撑脚和躯干的长影向画左下。请统一窗光投影，并让两靴保持在身前。|

|电影图与同机位参照|电影图 SHA-256|Unity 对照 PNG SHA-256|
|---|---|---|
|`Wide_0001` · `sequence/Wide_Composite_0001.png`|`b8202da5834812c47810f602cf3f66500a05fd9db48ec47d73bc017cc5d029aa`|`687560d229f8d85c07e17ca72b129fe5f668acd9c845c8bdb4be0fda240f4e9f`|
|`Wide_0033` · `sequence/Wide_Composite_0033.png`|`9c08bcdde9ee920b9b62ef92bc4cacda7d71c4b357e23fb8c117a0e2ecb3d668`|`bce4cbff30341a64b7756a52cfc1518f73e651f444674be61195633c88a3b973`|
|`Wide_0043` · `sequence/Wide_Composite_0043.png`|`a9f7ab969453a2970b5fb996b047fdcd2cce9f1d618bea0064e9682614617605`|`1fccb46f843acbba3190c7c9021202059d528ba34c5b7808f5b30d96efbe39bd`|
|`Wide_0089` · `sequence/Wide_Composite_0089.png`|`ab93bb0c65b21e7dd09aa9afe8ea17bd0b1faa71bcea65027c3de329cc54471b`|`b8e154faae7508a0169d192fb58d70c3d71da8654d93bd19b57406533b0f55bd`|
|`FieldBack_0043` · `space/FieldBack_Composite_0043.png`|`68d3c8f9c8b247b28d5c1047a4dbc6875f6be9939f92c98c34d1fb7773b897bc`|`2e9a61c7e7a4c38a2a7ca6d2351b1bf5e63ade18951d6953ff6009d9432fdf9f`|
|`FieldFront_0043` · `space/FieldFront_Composite_0043.png`|`73350bb8fc158fc185e699a3cecc1be9f61cf25a46915ec305bea875d5734668`|`8b36cf30f4ef5a5f3fdbe98a25277d37e23cd1f82841b1dbd47a125eaf108425`|
|`FieldSide_0043` · `space/FieldSide_Composite_0043.png`|`dcca0b12d6749238d11c8f987e9d5dbb66ee0f3174609fe6393b893e09b2904b`|`42bbb30580f43158662066676e7e29c8f61a4a93341e83ba8b8c1e2027c8d4d2`|
|`FieldThree_0043` · `space/FieldThree_Composite_0043.png`|`c6e718f0dc047c6408b105d5018a3324b8350a12a3a3b4272167749a2e981c8d`|`628ea63998433fd25fa97a901d4e82454e10b4b053a2f95419bea9a1789f5bd4`|
|`FieldTop_0043` · `space/FieldTop_Composite_0043.png`|`c97d0b79f304ace339cc5ad0a66deb3cd438c8fce656a2f0e58acc8bb31a9d56`|`a7b76bcdf5c1c0396894dfe4ed7938ab6db2098ac5c5d877478a4853efb319c4`|

|本人核查图页|SHA-256|
|---|---|
|`rooms05/F1.jpg`|`d899efcd210fadd7d7b7641e094e3524263a6642502f397c98a256c0446c8884`|
|`rooms05/F2.jpg`|`20400b987493c6c7c8bb5a786b8f833a795a4addde7866a861423433f43569ed`|
|`rooms05/FieldBack_0043.jpg`|`3dedf5b9bea4d88e17d3e7d053bbcdd550088b153cbcad965e68d293e2fa134d`|
|`rooms05/FieldTop_0043.jpg`|`b14f1163e56cab4a4b4993522a10b1b757549c09083f7954f75c4af4a660c54a`|
|`rooms05/look.jpg`|`b5372ffc86688c98e273482f9206e9be7cddd29a4a0cafd2824acfc6888fb885`|
|`rooms05/Near0.jpg`|`5de2a1db71e1d65e6d54345d9dab0d159e584ffef5a9b4da96a8b56dbfc39dce`|
|`rooms05/Near1.jpg`|`9b867b3ee0c2be68385c8eb6212883828cb13aeb662b9318c1e22d2a939a2dc3`|
|`rooms05/orig.jpg`|`8bce849e6e3d9520e01d5f4e72aaf1d099161cb0b9b7cf3b8fb72708c979d0c7`|
|`rooms05/W1.jpg`|`f00bc2cd67beeacbf086dbc087b5162b1e6def576d0e81d79513d275e197d4ba`|
|`rooms05/W2.jpg`|`e2e8ab9ed14f82ff432b3bc8eac12f90091bce2c2cdf84cf1d1f9b3dcea047d2`|

## k2009 抱臂比剑 · sleeve07

结论 k2009 sleeve07 动作=通过 美术=退回

work_unit_id `c1_k2009_sleeve07_r4`。沿用 `sleeve07.md` 中同版原作、工程复用、替身动作与效果、彩色和白模结论。本轮 `g01` 入选 5 张，退回 4 张。

F733（31.212 秒）仍窄站，F734（31.372 秒）抱臂。F759 与 F760 同在 32.964 秒，随后两腿分开、画左臂朝左下伸、另一手举至耳旁，至 F810 仍未收。实机看不清手序和指节，由同版工程确定右手在下、左前臂在外，解开后由本人右手并指、左手举耳旁。四张全景可读出这条动作。背、正、侧三个视角改变了出臂方向，俯视的投影需重做。全程空手，无剑光和受方。

|本条绑定|SHA-256|
|---|---|
|`k2009_sleeve07_Unity.zip`|`dc02411be7701d917e4f7ac7d4375d11363a99754f59d7f9e2522df805fffe42`|
|`SHA256SUMS`|`b013b6b4848e097ac31bb5b3a457ba0c8e4ed04db98060db84463ad4afc5da83`|
|`冻结.md`|`c6f240dbf9fdf1caed067aecd721035774d8266a4575080e2a79c6e346d3bff8`|
|`原片AB.tsv`|`586104baaad658ed464b57f6d5125775a60d9910d8905dff8e0645dbd7ab90a2`|
|`k2009_inn05/放大.png`|`fe424ddd94bd6626b246afc808cba89c6956ff0018a44cc7263030ec24e5044c`|
|`逐帧对照.tsv`|`f3e6e45cb0fd1c14d2a089c8558308eb0e58d3af3d7f6152783d007e2295662b`|
|`_internal/cinema-checked.tsv`|`02500ac116e5e0f401c3032077d668e2e9b12249084e53cd8be8370724a4f9d9`|
|`_internal/rooms05/逐图意见.tsv`|`74896cc3e7c9d07091916af03da62ac57eb597221bd94a0f7ffe90f12c5ac347`|
|`_internal/rooms05/证据摘要.tsv`|`e8ab0852cde9568be58c43557ce8dc35f6e6414fb90e317de39f32b873131617`|

|本次处置|电影图|表演时刻与原片锚点|意见与修订建议|
|---|---|---|---|
|入选通过|`g01/Wide_0001.png`|U1 · 20 毫秒 · F718|自然立着听话，手低垂，尚未跨步。米麻衣、交领和本人右前的两条带尾清楚。|
|入选通过|`g01/Wide_0027.png`|U27 · 540 毫秒 · F734|本人右手自下托向左上臂，左前臂在外，袖缘与护腕分离。抬颌的得意神情成立。|
|入选通过|`g01/Wide_0066.png`|U66 · 1320 毫秒 · F760|右脚跨向画左，右臂和并指斜向画左下，左手举至耳侧。步子略宽，空手逞强仍然清楚。|
|入选通过|`g01/Wide_0103.png`|U103 · 2060 毫秒 · F810|右指略低于肩线并朝画左下，左掌未收，脚仍分开。与下一句同一手序，保留姿势参考。|
|退回|`g01/FieldBack_0066.png`|U66 · 1320 毫秒 · F760|从背后看，右臂像在身体右侧横平展开。工程里右臂向前下方伸，在背面明显缩短。应使指向与右脚共同向前，避免变成侧平举。|
|退回|`g01/FieldFront_0066.png`|U66 · 1320 毫秒 · F760|本人右指抬到肩高，几乎指向观众，双脚近横排。请向前下方送指，腕尖压到胸下，保留右脚在前的纵深。|
|退回|`g01/FieldSide_0066.png`|U66 · 1320 毫秒 · F760|侧脸朝画左正确，手臂却几乎与肩齐平，身体又偏向正面。按侧机位让耳旁左掌在近处，远侧的右指落到腰封上方。|
|入选通过|`g01/FieldThree_0066.png`|U66 · 1320 毫秒 · F760|前侧能同时看清右手向下的并指、左掌和右膝屈伸关系。与主视方向相近，仍可用于查前胸与手臂关系。|
|退回|`g01/FieldTop_0066.png`|U66 · 1320 毫秒 · F760|俯视能辨左右手和脚距，双靴却同时投出向画右下的长影，头顶上方另有朝反向的完整头肩与伸臂影。应从鞋底起统一为一个方向。|

|电影图与同机位参照|电影图 SHA-256|Unity 对照 PNG SHA-256|
|---|---|---|
|`Wide_0001` · `sequence/Wide_Composite_0001.png`|`16c7269698e52fcde99e30587ba0f1ba1b53481640c4d7570e714b98e6a021ed`|`77f26d2fd9ddeac01b1399b9fbf841142eabf5327357b6a2a929d4d7a00a38d3`|
|`Wide_0027` · `sequence/Wide_Composite_0027.png`|`605182c8a3f96940bb200560354fcc7bab16736d66e4655c8c20d3ed8d2e2184`|`0266e27e0f0a6fec29b71075201a0a16551a4490158d1167b1f6e1d5ab4610e6`|
|`Wide_0066` · `sequence/Wide_Composite_0066.png`|`32915a4ee84db5204a25757e01a39887b25b5767a9f1de26def7fa5a119e83a7`|`aa313ae48dec2572b49d6186251a579f0046caf4f8c40d6626051e9eb5dab415`|
|`Wide_0103` · `sequence/Wide_Composite_0103.png`|`6e71a72b7dafa8619cf73ef542bab9426b5d7354f5c1244326f3e4f74a500f91`|`5edf7505414a120ecddb5b76060e3cebfe4ec498f1d802b0f4a5ff32b12f079b`|
|`FieldBack_0066` · `space/FieldBack_Composite_0066.png`|`913a83985f218aa029b53277544f0866894bd3b8065fa824542bd2d1a0d04053`|`502a7329d6df0940e485d28f70d10d0cdb49242aa2a1169c10574bf9c5efb573`|
|`FieldFront_0066` · `space/FieldFront_Composite_0066.png`|`8d2dcf1c76cb65fabdbda9287f3401cae160e4801cd7eec716f84d8e5b49e533`|`3e5cce37c4cac4ca61664434b3d37616ef8fb2984255e78ca492260b98bce828`|
|`FieldSide_0066` · `space/FieldSide_Composite_0066.png`|`28f5db96a757e457beaa9c21f0b06add0874b615130749a16cd57a97dd73028e`|`8f3deb5042c4c777c850aa6a40e0cc08b6272e3a7599f0a8b9d50f9f905043f3`|
|`FieldThree_0066` · `space/FieldThree_Composite_0066.png`|`367c09d458c425c5c2314cf680d24c5b497a349593e1f49418e776afee9737f9`|`afdf6472702db85c2e6e5441bc3d5f7f16fe912222b2bd66c888fc340bb66ca3`|
|`FieldTop_0066` · `space/FieldTop_Composite_0066.png`|`4269a3fba66127e75d7aea578b5264f04a0925b683b93f13d3e33c70de6b5efa`|`9189494f5b7a151afbeac7dbec25897b3ac18d5c9c55e2b6718a79fde0a90792`|

|本人核查图页|SHA-256|
|---|---|
|`rooms05/F1.jpg`|`848ea8e04d75c13c0d32e1f38b79c933e19cd7df0062da777bf8abbcbe93f803`|
|`rooms05/F2.jpg`|`3352a545db9adbeb9435e8278ead28c28dc5762f8fc2b152d8b51507d57b5c3e`|
|`rooms05/FieldTop_0066.jpg`|`21fe8e29a1cf0a7168632d56f96a5b4d2757904bb9148e9d5acb82dbd8797581`|
|`rooms05/Near0.jpg`|`c64bca398c034e6302158828d8262699b0f6c4ec548a8f79586bae4f53ba75b8`|
|`rooms05/Near1.jpg`|`fe9f4b8a84e4b7ca743c44a484716072733a15ee8319e51e268617ee5a720d5e`|
|`rooms05/orig.jpg`|`142cfea3f319c5308dde7d789bfe727f39ca9a35c94388b35b7f5ff31b6aa55c`|
|`rooms05/W1.jpg`|`f0bf1915d7feea90b24990facbfb1d13773b8aad922465d9d4c9bc92edc44560`|
|`rooms05/W2.jpg`|`e79c9cdcc3fbd4f5fc1d7007643db8c736c19e89b258977cc7bfbd626ecd50a1`|

## k2010 挨敲护头 · reply06

结论 k2010 reply06 动作=通过 美术=退回

work_unit_id `c1_k2010_reply06_r3`。沿用 `return02.md` 中同版原作、工程复用、替身动作与效果、彩色和白模结论。本轮 `g01` 入选 7 张，退回 3 张。

F810（35.192 秒）仍在比划。F811–812 短闪，F813（35.692 秒）肩头已缩，画左伸出的手还未回到头上，F814（35.792 秒）两手才护头。F900 仍护，F901（40.748 秒）已放手收脚。U26 与 U100 两个转折错位，U33 的五机位还缺合格俯视。本项按已签受方表演核查，实机中的器具、施力者和短闪只作时间参照，工程未加入这些效果，无须新增第二人或闪光。现实排练不据图推断碰触力度。

|本条绑定|SHA-256|
|---|---|
|`k2010_reply06_Unity.zip`|`5cfed11c040f73866563c89eba59fb8635eb80562c4703823e176ff46447a021`|
|`SHA256SUMS`|`dddc65b6a2442e5fdded094da988a9a55c85c9547607182d2d6471fa70015432`|
|`冻结.md`|`c213238c938d2e1d926caf43af77ea504593509c98379e49a487c2219aa1832d`|
|`原片AB.tsv`|`3003ac2b7b2e1746097e8c9110975b95123f55210eb6ef6f5366e2ddc9f31a05`|
|`k2010_inn05/放大.png`|`b3c8a30afdc3dd5fedbe2bcf26773752254c67865bd4cbb5b44cb2b8ed3d7b52`|
|`逐帧对照.tsv`|`06af08b32a8d38620cacd056edd6a604064c843dbfcab69f46115bf8dd6da567`|
|`_internal/cinema-checked.tsv`|`5d9f114b91e7d8c8454ef2c87a442b2bd155253fbad851c24d4ea4de1a77a699`|
|`_internal/rooms05/逐图意见.tsv`|`1867ebf4c0c692111bfbfd91094feb0c4595b71e28843879a843c2cc248abbb2`|
|`_internal/rooms05/证据摘要.tsv`|`c8c65d506b9ca9a43679d143105dd4a5c1650d2457b77b7c3dae9cfa49f60e63`|

|本次处置|电影图|表演时刻与原片锚点|意见与修订建议|
|---|---|---|---|
|入选通过|`g01/Wide_0001.png`|U1 · 20 毫秒 · F805|本人右手在画左伸出，左掌尚在耳边，岔步未收。动作承接前句，栏杆背景变化不作接景依据。|
|退回|`g01/Wide_0026.png`|U26 · 520 毫秒 · F813|双掌已经扣在发顶，漏掉 F813 收肩而伸臂仍在的反应。右腕应先在画左折回，右肘仍在身外，左手先近耳侧。|
|入选通过|`g01/Wide_0033.png`|U33 · 660 毫秒 · F814|头下缩，双肘外张，手分别从两边护住发顶，双脚尚未合拢。对应 F814。|
|入选通过|`g01/Wide_0069.png`|U69 · 1380 毫秒 · F895|保持弯腰护头，眉下露出试探眼神。与刚闭眼的一拍能区分，未多加一次受击。|
|退回|`g01/Wide_0100.png`|U100 · 2000 毫秒 · F907|已放手但脚仍宽跨，膝深屈，身体没站回。请按 F901 以后的站姿收回右脚，伸膝直腰，双手回身侧。|
|入选通过|`g01/FieldBack_0033.png`|U33 · 660 毫秒 · F814|背面可见双臂从两侧围向头顶，后颈和两根浅色发带分得开，右脚位置稍前。|
|入选通过|`g01/FieldFront_0033.png`|U33 · 660 毫秒 · F814|正面能辨两手护头和双肘外展，头在两肩之间缩下，腰结仍在本人右前。腿比工程张得宽，作为护头正面参考保留。|
|入选通过|`g01/FieldSide_0033.png`|U33 · 660 毫秒 · F814|侧面朝画左，后脑、拢手、弓背和屈膝组成连续轮廓，手臂没有穿过头部。|
|入选通过|`g01/FieldThree_0033.png`|U33 · 660 毫秒 · F814|斜前角同时可见压低的眉眼、并在头顶两侧的手和朝外的肘，支撑与主视同向。|
|退回|`g01/FieldTop_0033.png`|U33 · 660 毫秒 · F814|两手和发髻边界清楚，但鞋底影朝画右下，头肩和马尾影却延向画右上。请使头、肘与鞋底的地面投影符合同一束窗光。|

|电影图与同机位参照|电影图 SHA-256|Unity 对照 PNG SHA-256|
|---|---|---|
|`Wide_0001` · `sequence/Wide_Composite_0001.png`|`75c6544c18f38baaeb2a8e47ee3b8658ca89445d5a7998ca48e9f401d064e6ac`|`aaf90fc0956f55f3939ab670051bbcc40170ff66fa73e7dfc0dc18c92437ab04`|
|`Wide_0026` · `sequence/Wide_Composite_0026.png`|`bbceb5b3812fde926f44fcd466b1b5a0f7733767e2779afb80c4573edc126a1c`|`ff908f28e6c4675f4c29da86ede30437eb547ad79c6cd72427e4aa21be2d2c6e`|
|`Wide_0033` · `sequence/Wide_Composite_0033.png`|`a30f86cbdb58ad15594fb9f94f3991b31b0894a3f08168e7ed524f2c9c36ef06`|`211b00ed36a77f2a58d88f41fcb176a7c1e6e2d9aa6f31760d91c24f2bbdaee4`|
|`Wide_0069` · `sequence/Wide_Composite_0069.png`|`f5ac5d0d7c554eefcc47578f7977481f8a314c2b2920cffcf135ba94995199d1`|`91aefee9a8f4c1b77a6e862f2396b82e54c20548aea6823854cc501ad858317d`|
|`Wide_0100` · `sequence/Wide_Composite_0100.png`|`da7a614b1d05a38bf04949d00e35f38409890dcc1a775427643e95fe943e8445`|`2587f5bfcf1ccf2c75682207f119b38460dcb170c0e948452e68ad7e17a2dc77`|
|`FieldBack_0033` · `space/FieldBack_Composite_0033.png`|`1cc0272f34b13f5f2dc85e5bc41d12764a09685b2429dad863ddaec85ac65da6`|`ec003d1943cea3d628f7d2f183185b1d5a7033a9fe631a2aabaed62ddd032160`|
|`FieldFront_0033` · `space/FieldFront_Composite_0033.png`|`bf5e14df23a49991e469d7c4e8944bb87cbc5bb6a5fa877d433f36a2492303ae`|`1c1a1709f7e65d648d58aff1ebcf089a08c4b6a24264aa3406b80c43c26ca7bc`|
|`FieldSide_0033` · `space/FieldSide_Composite_0033.png`|`eb7594f9137a02fbfd7e0e6adf81ec792ea06bf69765b84637945efe1fb389f8`|`2006b75e581b94287af7a722227af72c78bff2ba35ff64dc5e601adfdcfd9e60`|
|`FieldThree_0033` · `space/FieldThree_Composite_0033.png`|`305d43214ce03880c3fbf844f8b2a6bd52295d200072ed09327722c1f6b2d69e`|`617591d88f6b398deef709e4b9002e15fc5b21d8251c078e60dcf41b3caa8f66`|
|`FieldTop_0033` · `space/FieldTop_Composite_0033.png`|`400483111881e3d1468ccd56a50c6cf8937c02251d657c4e3dc0721cced9511a`|`0521a2f24810ae6072b17cd1946817d4fc7e8bdee0953d7d6552615481ac0d63`|

|本人核查图页|SHA-256|
|---|---|
|`rooms05/F1.jpg`|`d32bb6ad1460e30cf7dd89dba2f50019530a231e900cfbb3616b20367f73667d`|
|`rooms05/F2.jpg`|`fbef35e10a5bb09ff9e220ba07176174ae7d3e54861491bc04f1e668e8180759`|
|`rooms05/FieldTop_0033.jpg`|`06b6389b89d9abec31d85e96dd4a58de0c26950ff975660607e3db04a8d20657`|
|`rooms05/Near0.jpg`|`32e3baa6b2e0b01e68b31ff97baf5defc8cf6ae8ed1168e39f421ee6df59bb29`|
|`rooms05/Near1.jpg`|`138c7cf4e333acb1b44a244cccd80fa1e9ec4981022ede60346cd756b773492f`|
|`rooms05/orig.jpg`|`d8277c558f476f13a7697b7a3bed3e425b8579a259f697715473ba35b2b6f4ea`|
|`rooms05/W1.jpg`|`66fa7840664ede85827efbb38805be81c45f8595758551a87a121b38fe1ce2e0`|
|`rooms05/W2.jpg`|`149df45de8dec2ea00116f0433f7b856df328dd7c2f501bbba7b3f9c9b0f8470`|

## k2011 掀暗门被喊停 · inn05

结论 k2011 inn05 动作=通过 美术=退回

work_unit_id `c1_k2011_inn05_r2`。沿用 `output.md` 中同版原作、工程复用、替身动作与效果、彩色和白模结论。本轮 `g01` 入选 0 张，退回 10 张。

F1026 直立，F1029–1031 转身并低伏到床脚。F1032–1035（48.716–48.896 秒）以 60 毫秒间隔由窄缝变成洞口。F1117 仍低，F1118 起身，F1120 转回画左应声，洞未闭，人未入洞。U43 应刚开第一条缝。U57 用手、板和拉手的关系按工程示意，机关做法属于改编。送审图提前开洞，把折腿跪伏改成弓步蹲，多张把腰结移至背后，末段又转错方向。主机位和五视角均需修订。

|本条绑定|SHA-256|
|---|---|
|`k2011_inn05_Unity.zip`|`3e1398ba63803b688e0aa5f91674249d6a9c99cde3621f2965f0b5bd4a750a20`|
|`SHA256SUMS`|`ae1ae75b28d1fdb140b14f020700a6950d52988c56bece5fe2e81fcc199f4843`|
|`冻结.md`|`05f1dee32ea300a303c6a48cab69095b3a169a5ebc52f4e44e8403017b75ea49`|
|`原片AB.tsv`|`9edd8967326241c07f12d1b9a36821fe361ad48f87463d4596d279bbf92e7f57`|
|`k2011_inn05/放大.png`|`3253462c3d020894569a0e28d2f4f780fa42eb485cd6bdea2f39db5e671d0f36`|
|`逐帧对照.tsv`|`a35c81ad8a8a72e197213aebf9130c38c785aa8a06c2964b610c0c0328d37fe2`|
|`_internal/cinema-checked.tsv`|`ba1f06a5fb9ed6adac52ea1627ac909d5cf70d612c1036a212bb79d5d5970e39`|
|`_internal/rooms05/逐图意见.tsv`|`296e9064683b1b90d17c866ebccfae1d4f6d0b5fcb51909ac0f867f958538311`|
|`_internal/rooms05/证据摘要.tsv`|`df0f9dc24373046d4f8c482b0ebaf17af05b2e2153251a0ba7e4593581abb257`|

|本次处置|电影图|表演时刻与原片锚点|意见与修订建议|
|---|---|---|---|
|退回|`g01/Wide_0001.png`|U1 · 20 毫秒 · F1026|开场已经伏下抓拉手，地面已露洞。F1026 时应站立朝画左，双手放下，画右盖板合严。|
|退回|`g01/Wide_0043.png`|U43 · 860 毫秒 · F1032|露洞已接近 U57，右脚在身前蹬地。按 F1032 改成跪低、腿折在身后，右手刚推开第一条细缝。|
|退回|`g01/Wide_0057.png`|U57 · 1140 毫秒 · F1034|洞已露出且右手扶环，但成了一脚在前的弓步蹲，腰带尾落在背后。请双膝低伏、双靴折后，腰带移至右前，左手在膝侧稳身。|
|退回|`g01/Wide_0085.png`|U85 · 1700 毫秒 · F1118|虽已松手回看，双腿仍以脚掌撑开的蹲姿着地，双带尾垂在背后。应从原跪姿松开右手、抬头，板停在开启端。|
|退回|`g01/Wide_0116.png`|U116 · 2320 毫秒 · F1128|洞仍在，人已站起，但身脚仍朝画右、回望镜头，背后挂着腰带。按 U116 完成转身，朝画左应答，腰结归右前。|
|退回|`g01/FieldBack_0057.png`|U57 · 1140 毫秒 · F1034|背向机位和右手方向对，但右膝高耸，靠鞋底蹲着，背后有一长一短腰带。改为双膝着地、双脚向后，腰后仅见腰封。|
|退回|`g01/FieldFront_0057.png`|U57 · 1140 毫秒 · F1034|标为正面却仍见背和后腰，盖板仍在画右。移到正面略俯，画左应看到本人的右手与盖板，画右为扶膝左手。|
|退回|`g01/FieldSide_0057.png`|U57 · 1140 毫秒 · F1034|拍成右后斜角，面向画右，近脚仍踩在前方。改从本人左侧横看，头和板向画左，折起的小腿、鞋跟在画右。|
|退回|`g01/FieldThree_0057.png`|U57 · 1140 毫秒 · F1034|仍是与主视相同的右后背视点。改从左前上方斜看，板在画左下，右手向下压环，近侧左手稳膝，头低向暗口。|
|退回|`g01/FieldTop_0057.png`|U57 · 1140 毫秒 · F1034|板和手可辨，但身体是开腿蹲，腰带尾在后腰，右脚收在身体前下方。俯视应能读出双腿折后、两膝留在洞外、右手在板上，腰带藏到身前。|

|电影图与同机位参照|电影图 SHA-256|Unity 对照 PNG SHA-256|
|---|---|---|
|`Wide_0001` · `sequence/Wide_Composite_0001.png`|`aa85a0dfc8c0bdf6dae6921e51d5d4623b73cf6e92a05eb404ab33ad40379fb2`|`1cf67c48775627f404b7cb9d41457c6b678a1857f57a521ba479eaf76651c0cf`|
|`Wide_0043` · `sequence/Wide_Composite_0043.png`|`7a438e25ccf8474d23ef0dc25ec8948bc39eccdf4877c094ac7f50cf2e7c411e`|`529fb25fc0abb452a8452b390226af787527a66e312162d3efa009181bddfc0e`|
|`Wide_0057` · `sequence/Wide_Composite_0057.png`|`7a09b43fb00a8598c3861e0a44a15b172c47d2d034a1d739d387640389df8d5e`|`29abe9b547396aed9993f3eb0fe282a0b92b77cf09b52b015f0cb58c7d97968f`|
|`Wide_0085` · `sequence/Wide_Composite_0085.png`|`7a8ad46c21e02b09b06cbd5806613b8e3b9d6a950cad0b3697f3fead6daeada3`|`63060ace07e4d92d157da9b717a52735e71957474c69362294d33a3eb0d0912d`|
|`Wide_0116` · `sequence/Wide_Composite_0116.png`|`af270e315a574399fe58db81a6ebb5eadf07769ab4cfbaf97132ecf1656a6120`|`3acfcf6cd6294fbc7b8c73a7f8e982438e2fa7df61066bba1caeb2760e916a64`|
|`FieldBack_0057` · `space/FieldBack_Composite_0057.png`|`5e5832ab88cf6d73595ccf34fe0c2f7d2ceaa51a45eb3b570fba56464f7f247a`|`a88702dccf69341cf300b939e951e61601fd23019d536c36aa85175a1dba5006`|
|`FieldFront_0057` · `space/FieldFront_Composite_0057.png`|`96164550f7b846c383d3a4c58501680de08356aa66fac1ff7b0aa836e0755983`|`6f30821bf0332c8a586c2fad272a0fc1529a9a00796553198cc3f4fc1accb489`|
|`FieldSide_0057` · `space/FieldSide_Composite_0057.png`|`79cb43fcdc4963f8e777f4a13d98b1d3745c414acc9e743a28ab580667ebc7a4`|`b7701fa88322face0adea794992a8e43ccba531e27beec50ba95985c213792ec`|
|`FieldThree_0057` · `space/FieldThree_Composite_0057.png`|`25c163df535d92ed549d69a5fc6b2ea5ec23a015c4dc39a511176a644dc5fd37`|`d11fc368e28a7cf0277698dae7cf5698884dee4f31b8c85e9dc518f177be2036`|
|`FieldTop_0057` · `space/FieldTop_Composite_0057.png`|`904e33765ac8d74ed82472a52219b119e0f9ddb24fd051eda43a6e261d5fdd24`|`a27f981b152e5d1bd0891494c6461a0b18e9c818a12c36d3e296f9918fe34ad1`|

|本人核查图页|SHA-256|
|---|---|
|`rooms05/F1.jpg`|`161c23cbd409a312e8675a591e0bdd8349b4d976ebeca81a0d45db599d7f28cc`|
|`rooms05/F2.jpg`|`844cf959d25d037855c259546c57fe25059da6588d57ccb2d4018c8867ecd886`|
|`rooms05/Near0.jpg`|`7e549266be67541bb789184a48de9e07543d67cbd9420774c984149ae93254b5`|
|`rooms05/Near1.jpg`|`5d7debb48b3c3d2da552f4a12e49dc5031b2a1259cc1099a3ad2e4a2412c75a2`|
|`rooms05/orig.jpg`|`f13056bd92748db4ae75720447eb16baaeb8a812e9817b5c2c5349059785eda4`|
|`rooms05/W1.jpg`|`71e66d9b1b24de473c5f15cb485545f41f7107bfd47ad13996598c5a39005f13`|
|`rooms05/W2.jpg`|`7f409cd56bffa2f3ad0378b2c4e89f43fc28d817774e5b7cc02d0455dc24551a`|
