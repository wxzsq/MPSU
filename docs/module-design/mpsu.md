# MPSU 核心模块设计

[总体架构](../overall_architecture.md) · [接口规范](../interface-design/mpsu.md) · [部署手册](../deployment_guide.md) · [下载 PDF](mpsu.pdf)

每章先说明技术范式，再按参与方列出代码位置和操作。源码链接固定到 [4f92770](https://github.com/wxzsq/MPSU/tree/4f92770e09a939668240ec2e20b165d7ac6397c0)。图中的小集合用于说明原理，仓库中的可运行样例见第 7、9 章。

## 1　求并分解与协议入口

将并集分解成互不重叠的增量，按元素第一次出现的参与方确定归属。

### 1.1　技术范式　从并集到逐方差集

设 P1 至 Pk 各持一个含 n 个互异元素的集合。P1 保留自己的集合，后续每方只贡献早先所有集合中都没有的元素。三方时，并集可以写成 X₁ ∪ (X₂ ∖ X₁) ∪ (X₃ ∖ (X₁ ∪ X₂))。

![图 1　按首次出现位置划分贡献](../assets/mpsu-union.png)

*图 1　按首次出现位置划分贡献。依据演示稿第 12、19 页重绘，字母仅用于说明集合关系。*

实现保留固定长度的候选向量。P2 到 Pk 每方各占 n 个槽，所有参与方各持一份长 m = (k−1)n 的份额。图中 a 虽然重复，仍占用 P2 的第一个槽，直到重构时才被排除。

### 1.2　代码对应　参数、通道与角色

| 代码位置 | 参与方或用例 | 主要操作 |
| --- | --- | --- |
| [`src/mpso/main.cpp` L167–193](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/main.cpp#L167-L193) | 命令行 | 解析 k、角色 r、n 和线程数。分派前读取 `-in` 参数，离线阶段也需传入路径。 |
| [`src/mpso/main.cpp` L195–207](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/main.cpp#L195-L207) | 调度端 | `-psu` 分支先判断 `-genSC`，再判断 `-genTriple`，均未指定时进入 `MPSU_test`。 |
| [`src/mpso/main.cpp` L10–34](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/main.cpp#L10-L34) | 各方 | 建链前检查全部 k 份 SC 文件能否打开。按对端编号升序建立 k−1 条通道，跳过本方。 |
| [`src/mpso/main.cpp` L43–68](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/main.cpp#L43-L68) | 各方 | 通过 `hexToBlock` 读入本方 CSV，将 `User_Set` 交给 `MPSUParty`，由 P1 打印结果。 |
| [`src/mpso/MPSU.h` L8–9](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.h#L8-L9) | 集成方 | 直接调用 `MPSUParty(idx, k, n, set, nt, false, false, chl)`，提供已连接通道，返回元素向量。 |
| [`src/mpso/MPSU.cpp` L15–33](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L15-L33) | 各方 | 读取本方洗牌材料，构造 `LowMC`、8 字节散列器和初值为零的 `share` 向量。 |

> **编号约定**
>
> 文中的 Pi、Pj 从 1 编号，且 i < j。参数 `idx` 和 `-r` 从 0 编号。对端 p < `idx` 时取 `chl[p]`，p > `idx` 时取 `chl[p−1]`。下文 t 表示从 0 起的元素下标。

## 2　离线材料与在线读取

洗牌需要全体参与方相关的置换和掩码，布尔电路需要两两关联的三元组。

### 2.1　技术范式　按使用者组织预处理数据

洗牌相关材料（SC）由一次调用集中生成。每方获得一个长度为 m 的置换 π 和若干掩码向量。生成器按后续洗牌的顺序推导末方修正量 δ，使前面引入的掩码在最终异或时抵消。

| 使用者 | 文件内字段顺序 | 字节数 | 在线用途 |
| --- | --- | --- | --- |
| 首方 P1 | π、a′、b | 36m | 开始置换链，保存输出份额 b。 |
| 中间方 | π、a、a′、b | 52m | 掩盖输入，继续置换并保留 b。 |
| 末方 Pk | π、a、δ | 36m | 掩盖输入，用 δ 修正最后的向量。 |

置换下标为 4 字节，掩码每槽 16 字节。另一类文件由每对参与方协作生成，双方各存一份。每份按 20 轮逆 S 盒、一次范围判定排列，各段依次存 A、B、C、D 四组数据。 两类文件均为内部二进制格式，样例为每次运行创建新目录。

### 2.2　代码对应　生成、落盘与读取

| 代码位置 | 参与方或用例 | 主要操作 |
| --- | --- | --- |
| [`src/shuffle/ShareCorrelationGen.cpp` L32–82](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/shuffle/ShareCorrelationGen.cpp#L32-L82) | 生成端 | generate 汇总各方 a，依次执行置换和 a′ 掩码操作，经末方置换后再异或各 b 得到 δ。 |
| [`src/shuffle/ShareCorrelationGen.cpp` L84–124](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/shuffle/ShareCorrelationGen.cpp#L84-L124) | 生成端 | `writeToFile` 按角色写入 k 份文件。例 `sc/sc_3_2048_P1` 的 2048 指候选槽数 m。 |
| [`src/shuffle/MShuffle.cpp` L6–38](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/shuffle/MShuffle.cpp#L6-L38) | 各方 | 直接调用 `MPSUParty` 时，只由 `getShareCorrelation` 读取本方文件，交给 `MShuffleParty::run`。 |
| [`src/circuit/TripleGen.cpp` L41–84](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/circuit/TripleGen.cpp#L41-L84) | 每对两端 | `tripleGenParty` 建链后按对端生成文件。如 `triple/triple_3_1024_P12` 属于 P1，对端为 P2。 |
| [`src/circuit/TripleGen.cpp` L4–39](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/circuit/TripleGen.cpp#L4-L39) | 每对两端 | `twoPartyTripleGen` 按电路执行顺序写入。k 方共生成 k(k−1) 份本地文件。 |
| [`test/testcase/run_mpsu.py` L63–91](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/test/testcase/run_mpsu.py#L63-L91) | 测试脚本 | 核验 3 份 SC 和 6 份三元组的文件长度。若文件打开失败或日志出现 fake triples，则测试失败。 |

> **三元组文件长度**
>
> 当 n = 2^ℓ 时，每文件字节数为 ⌈n/128⌉ × 64 × (20 × 30 + 127 − ℓ)。n = 1,024 时，逆 S 盒占 307,200 字节，范围判定占 59,904 字节，合计 367,104 字节。

## 3　批量秘密共享成员测试

mq-ssPMT 将一批元素的成员关系转换为两份对齐的位向量。

### 3.1　技术范式　用编码表批量查询

Pi 对本地每个位置 t 生成密文 Enc(Ki, t)，以集合元素 `Xi[t]` 为键、位置密文为值，构造不经意键值存储（OKVS）。当查询键命中时，解码结果对应一个合法位置的密文。未命中时，解码值通常无法解密到有效位置。

![图 2　以 P1 和 P2 为例](../assets/mpsu-membership.png)

*图 2　以 P1 和 P2 为例。两方分别保留 u 和 v，图中的异或只用于解释语义。参考演示稿第 14 页。*

Pj 按本方元素顺序解码。双方共同判定位置是否有效。忽略误判概率，命中时 `u[t]` ⊕ `v[t]` = 1，未命中时为 0。双方直接使用各自的选择位，不公开查询结果。

### 3.2　代码对应　一个表服务多个后继方

| 代码位置 | 参与方或用例 | 主要操作 |
| --- | --- | --- |
| [`src/common/Defines.h` L39–47](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/common/Defines.h#L39-L47) | 公共参数 | 定义 `Baxos` 参数及用于 ROT 的 `fieldBits` = 5。双方共享相同的表配置与种子。 |
| [`src/mpso/MPSU.cpp` L41–72](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L41-L72) | Pi | 线程分段加密位置并写入 `ct`。`Baxos::solve` 使用单线程，将 set 和 `ct` 编为大小为 `baxos.size()` 的 `okvs`。 |
| [`src/mpso/MPSU.cpp` L78–95](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L78-L95) | 非末方 | 对编号更大的对端发送同一张表，对更小的对端执行查询。`choice` 与 `chl` 的对端下标一致。 |
| [`src/mpso/MPSU.cpp` L219–230](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L219-L230) | 末方 | 只执行查询分支，按每个较早方分别记录一份 `choice`。 |
| [`src/mpso/mqssPMT.cpp` L3–10](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/mqssPMT.cpp#L3-L10) | Pi | `mqssPMTSend` 发送 `okvs`，构造零份额矩阵并以持钥方身份调用 `ssVODMRecv`。 |
| [`src/mpso/mqssPMT.cpp` L13–31](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/mqssPMT.cpp#L13-L31) | Pj | `mqssPMTRecv` 接表并执行 `decode`。将 n 个密文块逐个转成位集，调用 `ssVODMSend`。 |

> **数据约定**
>
> 两端 `Baxos` 使用相同的 `binSize` = 16384、w = 3、ssp = 40、GF128 和 `ZeroBlock`。解码矩阵 `mMatrix<mblock>` 为 n 行 1 列。每对参与方各得到长度 n 的 `BitVector`。

## 4　共享解密与有效域判定

ssVODM 在两方之间计算“解密后是否为合法下标”，只交付判断位的份额。

### 4.1　技术范式　把解密拆成局部运算和交互电路

Pj 持有解码后的密文，Pi 持有对应的密钥。双方以异或份额表示中间状态。逆线性变换可分别在本地执行，轮常量与轮密钥分别由一端加入。逆 S 盒含非线性运算，双方通过 GMW 布尔电路和预处理三元组协作完成。

| 计算环节 | Pj · 电路角色 0 | Pi · 电路角色 1 |
| --- | --- | --- |
| 初始矩阵 | 填入本方解码的密文。 | 以全零份额配合本方轮密钥。 |
| 逆向执行 20 轮 | 加入轮常量，执行逆线性变换。 | 加入轮密钥，执行逆线性变换。 |
| 每轮的逆 S 盒 | 调整位序，共同计算逆 S 盒层。 | 参与相同电路，恢复位序。 |
| 末轮与判定 | 参与高位归约，取得位份额 v。 | 加入第 0 轮密钥，判定后得到 u。 |

若 n = 2^ℓ，合法下标的高 128−ℓ 位必定全零。例如 n = 1,024 时，0 至 1,023 都只需低 10 位表示。电路将高 118 位分层做 OR，再取反，得到判定所需的布尔量。

### 4.2　代码对应　位序、电路及输出极性

| 代码位置 | 参与方或用例 | 主要操作 |
| --- | --- | --- |
| [`src/lowMC/LowMC.h` L10–15](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/lowMC/LowMC.h#L10-L15) | 参数定义 | 分组为 128 位，每轮 10 个 S 盒，共 20 轮。固定矩阵与常量见同目录 parameter.h。 |
| [`src/lowMC/lowmcDecGmw.cpp` L7–25](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/lowMC/lowmcDecGmw.cpp#L7-L25) | 双方 | `mblockReverse` 反转 128 位的位序，使位集布局与电路的输入输出顺序一致。 |
| [`src/lowMC/lowmcDecGmw.cpp` L28–75](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/lowMC/lowmcDecGmw.cpp#L28-L75) | Pj | `lowMCDecryptGmwSend` 处理密文侧份额，按轮读取逆 S 盒三元组。 |
| [`src/lowMC/lowmcDecGmw.cpp` L78–128](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/lowMC/lowmcDecGmw.cpp#L78-L128) | Pi | `lowMCDecryptGmwRecv` 处理密钥侧份额，逆向逐轮计算后补入第 0 轮密钥。 |
| [`src/circuit/Circuit.cpp` L3–68](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/circuit/Circuit.cpp#L3-L68) | 电路定义 | `inverse_of_S_box_layer` 每轮使用 30 个非线性门。`lessthanN` 使用 127−ℓ 个非线性门。 |
| [`src/mpso/ssVODM.cpp` L4–51](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/ssVODM.cpp#L4-L51) | Pj | 共享解密后跳过逆 S 盒段，装入比较段。文件打开失败会提示 using fake triples，并继续执行。 |
| [`src/mpso/ssVODM.cpp` L54–103](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/ssVODM.cpp#L54-L103) | Pi | 执行配对计算并在第 102 行反相本方输出。组合语义由组件测试 C3 核对。 |

> **规模限制**
>
> 代码按向上取整的 log₂ n 确定保留位数。若 n 不是 2 的幂，高位判零也会接受部分越界值。当前示例限定 n 为 2 的幂。电路角色只对这一次两方调用有效。

## 5　候选编码与重复项筛选

每个候选占一个固定槽。双方用各自的选择位处理同一槽，共同决定它能否通过校验。

### 5.1　技术范式　用随机不经意传输实现条件保留

Pj 把第 t 个元素 x 放入全局槽 (j−2)n + t。每个 128 位块的低 64 位存 x，高 64 位存校验值 H(x)。Pi、Pj 分别持有成员测试给出的位 u、v。随机不经意传输（ROT）的方向与编码表传输相反。Pj 作为发送方生成 R₀、R₁，Pi 取得 Rᵤ。

![图 3　选取一组可能的份额，展示两种掩码组合](../assets/mpsu-selection.png)

*图 3　选取一组可能的份额，展示两种掩码组合。按演示稿第 15 页的选择原理和本仓库的 ROT 实现重绘。*

Pj 将 Rᵥ 异或到本方候选上，Pi 将 Rᵤ 放入相同槽位。两份位相同时掩码抵消，位不同时候选被掩盖。对所有 i < j 重复此过程。P3 的 e 和 f 只有在 P1、P2 两次检查中都未命中时才保留。

### 5.2　代码对应　两种角色写入同一逻辑槽

| 代码位置 | 参与方或用例 | 主要操作 |
| --- | --- | --- |
| [`src/mpso/MPSU.cpp` L101–111](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L101-L111) | 中间方 | 按 (`idx`−1) × n 计算起点。复制 set，用 `hash64` 填充高半部。P1 跳过本方候选初始化。 |
| [`src/mpso/MPSU.cpp` L124–158](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L124-L158) | Pj | `SoftSpokenShOtSender` 生成 n 对随机块。按本方 `choice` 位选择 `sMsgs` 中的一项，异或到本方分段。 |
| [`src/mpso/MPSU.cpp` L163–191](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L163-L191) | Pi | `SoftSpokenShOtReceiver` 按本方选择位接收随机块，写入后继方相应分段。 |
| [`src/mpso/MPSU.cpp` L235–241](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L235-L241) | 末方 | 末方同样为自己的候选填入低位元素与高位校验值，起点为 (k−2)n。 |
| [`src/mpso/MPSU.cpp` L245–282](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L245-L282) | 末方 | 逐对与所有较早方执行发送分支。各对端的选择位均按末方输入顺序对齐。 |

> **实现与接口约束**
>
> 命令行在线示例传 `-genBase` 且省略 `-fakeTriple`。C++ 示例显式传入 false、false，覆盖两个布尔参数的默认值。上图描述掩码的代数关系，多对端线程对同一分段的更新需另行验证并发正确性。

## 6　多方洗牌与份额更新

MShuffle 将各方的候选份额变成新份额，同时改变重构后元素的位置。

### 6.1　技术范式　对共享向量做复合置换

筛选后，候选仍按来源分段排列。若直接交给 P1 重构，槽号会指向提供候选的参与方。各方因此对整段 m 个槽依次施加本方置换，并用预处理掩码更新本地份额。

![图 4　按演示稿第 19 页重绘](../assets/mpsu-shuffle.png)

*图 4　按演示稿第 19 页重绘。两行表示各方份额异或后的逻辑值，实际运行中各方只操作份额和掩码。*

记 xᵢ 为输入份额，yᵢ 为输出份额。先逐槽异或所有 xᵢ，再依次应用 P1 至 Pk 的置换，应与直接逐槽异或所有 yᵢ 相同。末方使用的 δ 保证沿途添加的掩码和各方保留的 b 在重构时抵消。

### 6.2　代码对应　掩盖、接力置换与本地输出

| 代码位置 | 参与方或用例 | 主要操作 |
| --- | --- | --- |
| [`src/mpso/MPSU.cpp` L191–206](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L191-L206) | 非末方 | 等待本阶段线程完成后执行 shuffleParty.`run`(`chl`, `share`)，在原向量中接收新的本地份额。 |
| [`src/mpso/MPSU.cpp` L280–291](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L280-L291) | 末方 | 从末方分支进入同一洗牌过程。传入的 `share` 向量同样包含 m 个槽。 |
| [`src/shuffle/MShuffle.cpp` L65–92](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/shuffle/MShuffle.cpp#L65-L92) | P1 | 收集非首方发来的 xᵢ ⊕ aᵢ，异或本方输入，执行置换并加 a′，发送给 P2，本地保留 b。 |
| [`src/shuffle/MShuffle.cpp` L98–118](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/shuffle/MShuffle.cpp#L98-L118) | 中间方 | 向 P1 发送掩盖后的份额。从前驱接收向量，置换后异或 a′，转发给后继，本地保留 b。 |
| [`src/shuffle/MShuffle.cpp` L123–141](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/shuffle/MShuffle.cpp#L123-L141) | 末方 | 向 P1 发送掩盖后的份额。置换前驱发来的向量，再异或 δ，保留为末方份额。 |
| [`src/common/util.cpp` L3–9](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/common/util.cpp#L3-L9) | 各方 | `permute` 使用 `dst[t]` = `src[π[t]`]。π 中存的是输出位置应读取的输入下标。 |

> **如何复核置换方向**
>
> 图中从 [r, c, e, f] 变到 [e, r, f, c] 的等效下标表为 [2, 0, 3, 1]。r 是重复项 a 被掩盖后的占位值。它与有效候选一起经过洗牌，不会在此阶段被删除。

## 7　结果重构与功能核验

P1 在洗牌后恢复候选，按校验结果追加元素。其他参与方返回空向量。

### 7.1　技术范式　先重构，再校验

各方完成洗牌后，只有 P1 汇集所有份额并逐槽异或。P1 复制 X₁ 作为结果初值，取每个重构块的低 64 位 x，重新计算 H(x)。仅当结果与高 64 位一致时，才把 x 追加到输出。

| 示例阶段 | P1 看到的值或动作 | 集合内容 |
| --- | --- | --- |
| 初始化 | 复制自己的两个元素。 | {a, b} |
| 检查四个槽 | 按 e、r、f、c 检查，假设 r 校验失败。 | 依次追加 e、f、c |
| 输出 | 仅比较元素和数量，忽略输出顺序。 | {a, b, c, e, f}，共 5 项 |

校验使用 `RandomOracle(8)` 产生无密钥散列，作用是识别被掩盖的槽。随机块仍有误通过的可能。实现没有在返回前再做一次集合去重，因此各方的输入必须在本地先去重。

### 7.2　代码对应　接收、追加与返回

| 代码位置 | 参与方或用例 | 主要操作 |
| --- | --- | --- |
| [`src/mpso/MPSU.cpp` L295–307](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L295-L307) | 非首方 | 通过 `chl[0]` 发出本方最终份额，统计通信量，关闭通道，返回空向量。 |
| [`src/mpso/MPSU.cpp` L312–331](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L312-L331) | P1 | 按对端接收与本地 `share` 等长的向量，将所有份额逐槽异或，恢复洗牌后的候选。 |
| [`src/mpso/MPSU.cpp` L336–353](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L336-L353) | P1 | 从本方集合开始逐槽校验。匹配时打印新增元素，将低半部还原为元素并追加。 |
| [`src/mpso/MPSU.cpp` L359–375](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L359-L375) | P1 | 完成计时和通信统计，关闭连接，返回并集向量。 |

### 7.3　从示意数据到可运行输入

仓库的三方 CSV 样例每方有 1,024 项。P1 已有 0 至 1,023，P2 贡献新值 1,024，P3 贡献新值 1,025。筛选前共有 2,048 个候选槽，预期并集为 0 至 1,025，共 1,026 项。

> **结果核对**
>
> 仅核对 `union size` 可能漏掉错项。验证脚本还会核对输出行数、元素集合以及非首方日志。C++ 测试使用另一组偶数输入，检查高半部清零和两个空返回值。

## 8　从输入到重构的关键语句

以下原文摘自前七章对应的 C++ 文件。行号链接指向完整上下文，各段分别阅读。

### 01　把每行十六进制输入转换为元素

[`src/mpso/main.cpp` L55–57](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/main.cpp#L55-L57)

```cpp
std::string buffer;
while (std::getline(file, buffer))
    User_Set.push_back(volePSI::hexToBlock(buffer));
```

### 02　生成范围判定所需的三元组

[`src/circuit/TripleGen.cpp` L27–30](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/circuit/TripleGen.cpp#L27-L30)

```cpp
BetaCircuit cir2 = lessthanN(numElements);
volePSI::Gmw gmw;
gmw.init(numElements, cir2, numThreads, myIdx > idx, sysRandomSeed());
coproto::sync_wait(gmw.generateTriple(1 << 24, numThreads, chl));
```

### 03　加密位置下标，形成编码表的值

[`src/mpso/MPSU.cpp` L51–53](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L51-L53)

```cpp
tmp = j;
cipher.encrypt(tmp);
bitsetToBlock(tmp, ct[j]);
```

### 04　持钥方提取输出位并反相

[`src/mpso/ssVODM.cpp` L98–102](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/ssVODM.cpp#L98-L102)

```cpp
out.resize(numElements);
for (u32 i = 0; i < numElements; ++i){
    out[i] = mOut(i, 0) & 1;
}
out = ~out;
```

### 05　发送方按选择位叠加掩码

[`src/mpso/MPSU.cpp` L151–153](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L151-L153)

```cpp
for (size_t j = 0; j < numElements; j++){
    share[offset + j] ^= sMsgs[j][choice[i][j]];
}
```

### 06　首方执行置换，再加入本方掩码

[`src/shuffle/MShuffle.cpp` L85–88](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/shuffle/MShuffle.cpp#L85-L88)

```cpp
permute(mPi, zprime);
for (i = 0; i < mNumElements; ++i){
    zprime[i] ^= maprime[i];
}
```

### 07　重算校验值，仅追加通过的元素

[`src/mpso/MPSU.cpp` L346–352](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/src/mpso/MPSU.cpp#L346-L352)

```cpp
hash64.Update(share[i].mData[0]);
hash64.Final(mac);
hash64.Reset();
if (share[i].mData[1] == mac){
    std::cout << "add element to union: " << share[i].mData[0] << std::endl;
    setUnion.emplace_back(share[i].mData[0]);
}
```

## 9　验证索引与设计依据

从关键断言反查实现，区分示意数据、组件测试与命令行测试。

### 9.1　按测试定位设计约定

| 代码位置 | 参与方或用例 | 主要操作 |
| --- | --- | --- |
| [`test/testcase/unit.cpp` L19–85](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/test/testcase/unit.cpp#L19-L85) | U1–U5 | 检查数据表示与位序、置换方向、非线性门数量、`LowMC` 往返和三种角色的 SC 重载。 |
| [`test/testcase/components.cpp` L27–49](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/test/testcase/components.cpp#L27-L49) | C1 | 在 256 个槽上，独立计算复合置换，逐槽比对三个洗牌输出份额的异或值。 |
| [`test/testcase/components.cpp` L52–64](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/test/testcase/components.cpp#L52-L64) | C2 | 配对生成 P12 和 P21 两份三元组。n = 1,024 时每份应为 367,104 字节。 |
| [`test/testcase/components.cpp` L65–87](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/test/testcase/components.cpp#L65-L87) | C3 | 较早集合为 0 至 1,023，查询为 512 至 1,535。前 512 个份额异或为 1，其余为 0。 |
| [`test/testcase/components.cpp` L92–122](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/test/testcase/components.cpp#L92-L122) | C4 | 以三对本地通道调用 `MPSUParty`，要求 P1 恰得 0 至 2,050 的全部偶数，P2 和 P3 返回空向量。 |
| [`test/testcase/run_mpsu.py` L18–28](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/test/testcase/run_mpsu.py#L18-L28) | CSV | `parse_csv` 校验文本、行数与单方唯一性。输入文件的高 64 位须为零。 |
| [`test/testcase/run_mpsu.py` L70–101](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/test/testcase/run_mpsu.py#L70-L101) | CLI | 生成材料并启动三个进程，按独立参考并集核对 P1 的元素和行数，检查其他方没有结果输出。 |
| [`test/testcase/run_mpsu.py` L113–129](https://github.com/wxzsq/MPSU/blob/4f92770e09a939668240ec2e20b165d7ac6397c0/test/testcase/run_mpsu.py#L113-L129) | 规模 | 脚本按参数选择三方测试规模和线程数，覆盖 n = 1,024 或 16,384 的样例。 |

### 9.2　阅读与复现

源码链接固定在 wxzsq/MPSU 的 `4f92770` 提交。点击代码位置可打开对应行。已完成构建的环境可在仓库根目录执行以下命令，构建和运行条件见部署手册。

```bash
ctest --test-dir build/native --output-on-failure
python3 -B test/testcase/run_mpsu.py
```

### 9.3　设计依据与图示来源

Xiang Liu, Ying Gao. Scalable Multi-party Private Set Union from Multi-Query Secret-Shared Private Membership Test. ASIACRYPT 2023. DOI [10.1007/978-981-99-8721-4_8](https://doi.org/10.1007/978-981-99-8721-4_8)。

论文图 7、8、9 分别对应有效域判定、成员测试与整体协议，图 12、13 对应洗牌相关性与多方洗牌。本文图 1 至图 4 据同题演示稿第 12、14、15、19 页重绘，示例按代码角色统一标注。

[返回技术文档目录](../README.md)
