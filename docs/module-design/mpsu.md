# 核心模块设计与代码定位

引用 Xiang Liu、Ying Gao 的 [ASIACRYPT 2023 论文](https://doi.org/10.1007/978-981-99-8721-4_8)。以下页码按论文 PDF 从首页计数，行号以 GitHub `3ed5034c` 为准。

## 1　为何只需追加新元素

记三方集合为 X₁、X₂、X₃。P1 持有 X₁，只需再保留 X₂ 中未在 X₁ 出现的元素，以及 X₃ 中未在 X₁ 或 X₂ 出现的元素。推广到 k 方时，每个客户方贡献 n 个候选槽，共 m=(k−1)n 个。程序在共享状态下处理重复候选，最后统一洗牌和校验。输入集合内部应先去重。

## 2　离线状态与数据布局

| 位置 | 任务 | 输出与约束 |
| --- | --- | --- |
| `src/shuffle/ShareCorrelationGen.cpp` 32–124 | `generate` 产生置换及掩码，`writeToFile` 按角色写出 | 每方有 m 个 u32 置换下标。首方另有 a′、b，中间方有 a、a′、b，末方有 a、δ。掩码数组每项为 16 字节 block |
| `src/shuffle/MShuffle.cpp` 6–39 | `getShareCorrelation` 依角色读取 | 首、末方各 36m 字节，中间方 52m 字节。输入长度按文件预检 |
| `src/circuit/TripleGen.cpp` 4–84 | `tripleGenParty` 配对，`twoPartyTripleGen` 写各方向材料 | 每方向先写 20 轮逆 S 盒，再写比较电路，各段按 A、B、C、D 顺序保存 |
| `src/circuit/Circuit.cpp` 3–68 | `inverse_of_S_box_layer`、`lessthanN` | 每轮 10 个 S 盒共 30 个非线性门。对 n=2^ℓ，比较电路使用 127−ℓ 个非线性门 |

当前布局下每个方向的三元组文件长度为 `ceil(n/128) × 64 × (20 × 30 + 127 − ℓ)` 字节。n=1024 时为 367,104 字节。二进制文件是内部中间数据，未定义跨平台交换格式。一次完整测试使用新目录。

## 3　在线流程

| 阶段 | 函数和行号 | 输入、操作与产物 |
| --- | --- | --- |
| 接入 | `src/mpso/main.cpp` 10–68、140–207 | 读取 `-in`，在 `MPSU_test` 中先建链再逐行解析，实际传入 `User_Set`。同函数中的合成数组未传给 PSU |
| 编码 | `src/mpso/MPSU.cpp` 30–72 | 除最后一方，各方加密位置 j 而非元素值，生成 ct[j]。以元素作键，Baxos.solve 将键值对写入 OKVS。编码线程实参为 1 |
| 查询 | `src/mpso/mqssPMT.cpp` 3–31，`MPSU.cpp` 76–97、219–230 | i<j 时 Pi 发送 OKVS，Pj 用自己的键解码密文。解码方进入 ssVODM 发送端，持钥方进入接收端 |
| 成员份额 | `src/mpso/ssVODM.cpp` 4–103，`src/lowMC/lowmcDecGmw.cpp` 28 起 | 双方使用 GMW 逆向计算和高位判零，产生两份 BitVector。接收端对本地输出取反。测试 C3 验证异或重构的 1 对应成员 |
| 候选筛选 | `src/mpso/MPSU.cpp` 101–193、234–282 | 客户端对应槽先存 64 位元素和 64 位散列校验。Pj 发随机 OT、Pi 收，与 OKVS 方向相反。选择位驱动异或份额更新 |
| 洗牌 | `src/shuffle/MShuffle.cpp` 41–150，`MPSU.cpp` 206、291 | P1 汇合掩码份额，按 P1 至 Pk 的顺序传递并置换，各方留下新份额。C1 逐槽核对重构结果和置换顺序 |
| 输出 | `src/mpso/MPSU.cpp` 294–375 | P1 收齐其余份额并异或，核对散列后追加元素。客户端返回空向量。比较结果时忽略顺序，同时核对长度和重复项 |

## 4　参数与判定边界

- `src/common/Defines.h` 定义 binSize=16384、w=3、ssp=40、fieldBits=5，`src/lowMC/LowMC.h` 指定 128 位分组、20 轮。参数常量在 `src/lowMC/parameter.h`。
- `lessthanN` 按 `ceil(log₂ n)` 确定比较范围。示例只选二的幂。原输入路径不会自动检查行数、同方重复或高 64 位。
- `MPSU.cpp` 中的散列检查用于识别候选元素。此处没有对恶意参与方、网络认证或侧信道开展验收。
- 论文第 14 页图 7–8 对应成员测试与 ssVODM，第 28–29 页图 12–13 对应洗牌相关材料。当前 `-genSC` 在一处生成全部角色文件，不能当作多机分布式预处理的证明。
