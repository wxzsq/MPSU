# MPSU 第三方开源软件合规复核

**建议按源码范围对接。** 平台准入、贡献授权和二进制分发条件仍需核对。本文记录工程证据，权利归属及最终分发许可由授权负责人复核。

| 使用场景 | 核实的内容 | 本轮建议 |
| --- | --- | --- |
| 交付本目录的源码与文档 | 内含作者代码、改编实现、参数及 65 个 volePSI 文件。无 BitPolyMul、macoro 的源码、库、可执行文件及镜像，仅附相关许可原文 | 保留 LICENSE、NOTICE、许可目录和文件头。确认本项目有权以现有条件发布，以及平台是否接受外部构建依赖 |
| 团队内部编译验证 | 两套构建的 main 都用到了 BitPolyMul。WSL 构建还有 macoro 头文件和符号 | 保留测试记录与来源，厘清 macoro 对使用、修改及分发的许可范围。对外移交程序前另行检查 |
| 向其他单位提供 main、测试程序、SDK 或镜像 | 预编译程序可能已带入库代码。镜像还可能含下载源码、构建缓存、系统库及各层内容 | 暂缓。按实际制品逐个生成清单，解决 macoro 授权，完成 LGPL 方案和可复核的重链接测试。不能直接套用源码包的“未分发”列 |

[八列清单](open_source_compliance.csv)保留原 14 项顺序，第 15、16 项分别追溯参数和 cppcoro 的间接来源。新增两行没有引入新的构建库。“是否分发”指本源码副本实际包含的第三方软件或数据。仅附许可文本单独记录。[许可原文索引](evidence/license-index.csv)包含对应上游链接、Git 文件标识和本地 SHA-256。

## 1　BitPolyMul 的 LGPL 使用及分发说明

### 使用证据

- [volepsi 获取 libOTe](third-party/volepsi/thirdparty/getLibOTe.cmake)指定 `d5586711`。[libOTe 的下载脚本](https://github.com/osu-crypto/libOTe/blob/d55867114c78272be7142bd67ebdcb346fec8621/thirdparty/getBitpolymul.cmake#L3-L4)指定 BitPolyMul `ba351330`。该库的 [CMake 定义](https://github.com/ladnir/bitpolymul/blob/ba351330f397ce758757f7858d5c479f35a340b4/bitpolymul/CMakeLists.txt#L1-L4)为 STATIC。
- [源文件头](https://github.com/ladnir/bitpolymul/blob/ba351330f397ce758757f7858d5c479f35a340b4/bitpolymul/bitpolymul.h#L1-L19)与[生成代码文件头](https://github.com/ladnir/bitpolymul/blob/ba351330f397ce758757f7858d5c479f35a340b4/bitpolymul/bc_to_lch_gen_code.cpp#L1-L18)标注 LGPL 第 3 版或后续版本。21 个库源文件中 17 个有该说明，其余 4 个未见独立声明。已补列 2018 年 Wen-Ding Li，保留 2017 年 Ming-Shing Chen。libOTe 的 MIT 包装层不能替代下层库的许可。
- [Ubuntu 20.04 链接摘要](linked.txt)与 [WSL 链接复核](evidence/wsl-link.json)都有 `libbitpolymul.a`。WSL 链接器选入 bc、bc_to_lch_gen_code、bc_to_mono_gen_code、btfy 和 encode 五个目标文件。从源码包排除库及生成的程序是本次采取的范围控制措施。尚未实现动态链接隔离。
- 依据 [LGPLv3 第 3、4 条](https://spdx.org/licenses/LGPL-3.0-or-later.html)及 [GPLv3 第 2、6 条](https://spdx.org/licenses/GPL-3.0-only.html)，应结合实际交付内容判断义务。BitPolyMul 上游同时有 [COPYING](licenses/BitPolyMul-COPYING.txt) 和 [COPYING.LESSER](licenses/BitPolyMul-COPYING.LESSER.txt)，两份文本需配合阅读。不能因此判定整仓为 GPL，也没有证据表明技术团队已批准 LGPL 依赖。

### 若分发组合程序，按 LGPLv3 准备

1. 显著说明使用 BitPolyMul 且其使用受 LGPL 约束。随程序交付 GPLv3 与 LGPLv3 原文。程序若运行时展示版权信息，在相应位置增加库的声明和许可文本入口。
2. 确认分发条款允许修改相应库部分，并允许为调试这些修改进行必要的逆向工程。若有库文件修改，另行保留改动、日期及相应声明。检查包含库头文件材料时第 3 条是否适用。
3. **维持静态链接**时，按第 4(d)(0) 条及 GPLv3 第 6 条准备最小对应源码、可供重链接的应用目标文件或源码、构建工具说明、必要数据、补丁及脚本。用接口兼容的修改版库重新链接并复跑样例，记录重链接过程和结果。仅提供仓库网址及两份许可原文不能证明可重链接。
4. **改用共享库**时，按第 4(d)(1) 条验证程序运行时能够使用用户系统已有且可替换的接口兼容库。保留共通声明和测试证据。若分发包还带有该库本身，另查库的交付义务。
5. 适用时按第 4(e) 条补充安装信息。若平台明令禁止该类依赖，改用获准的组件或另获许可，重建后重新检查目标文件、依赖清单和功能。不得仅凭关闭选项或改扩展名宣称已移除。

## 2　macoro 的许可范围尚不明确

[固定版本说明](https://github.com/ladnir/macoro/blob/6869ffa31f9e94211815f9fc3921d2a924ab8646/readme.md#L1-L3)指出与 cppcoro 的关系。[coproto 下载脚本](https://github.com/ladnir/coproto/blob/adcfcc47e86190fd26be49d37caefcff9020f6b9/thirdparty/getMacoro.cmake#L2-L8)默认指定 `6869ffa3`，实际可被构建参数覆盖。仓库根未找到统一许可文本。51 个库目录的 .h/.cpp 中，23 个载有 Lewis Baker 的 MIT 声明，例如 [task.h](https://github.com/ladnir/macoro/blob/6869ffa31f9e94211815f9fc3921d2a924ab8646/macoro/task.h#L2-L3)。其余 28 个未检出同类许可头。未检出声明不代表逐个都没有授权，也不能从另一个仓库的许可推定整库为 MIT。

[调用点](../src/mpso/mqssPMT.cpp)第 5 和 16 行使用 `coproto::sync_wait`。[coproto 转引](https://github.com/ladnir/coproto/blob/adcfcc47e86190fd26be49d37caefcff9020f6b9/coproto/Common/macoro.h#L11-L21)进入 [macoro/sync_wait.h](https://github.com/ladnir/macoro/blob/6869ffa31f9e94211815f9fc3921d2a924ab8646/macoro/sync_wait.h#L206-L218)。该文件属于待核范围。WSL 的应用编译记录包含 24 个 macoro 头文件，其中 23 个与固定源码逐字节对应，另一个是生成的 config.h。23 个中 18 个缺少独立许可头。虽然链接器未从 libmacoro.a 抽入成员，最终程序仍有包含 `macoro::sync_wait` 的已定义符号。仅检查静态库名会漏掉头文件路径。

**处理建议**　整库许可标记为 NOASSERTION，表示当前证据不足。随附 [cppcoro MIT 原文](licenses/cppcoro-MIT.txt)以保存已知的上游声明。请权利人明确该固定版本所覆盖文件、适用许可、可否构建及分发含模板实例的二进制，保存回复或覆盖该版本的正式授权证据。若无法取得，评估替代版本并重新测试。可参见 [GitHub 对未声明许可的说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)。

## 3　随包源代码和参数

主项目根 [LICENSE](../LICENSE) 保留基线的 MIT 原文。另附 [MPSU](licenses/MPSU-MIT.txt)、[LowMC](licenses/LowMC-MIT.txt)、[volePSI](third-party/volepsi/LICENSE) 的原始声明，见 [MIT 许可条件](https://opensource.org/license/mit)。[参数来源复核](parameter-origin.md)说明两套参数的标签、取值、文件内改动说明和 Apache-2.0、MIT 文本。不能用根目录的一份 MIT 文本替代所有上游声明。原作者贡献和团队新代码的权属由项目负责人核实。

## 4　如何复查

- [本机依赖检出记录](evidence/local-checkouts.csv)列出九个源码目录的 HEAD。对应版本与构建脚本的预期一致。已安装库没有完整的构建证明，不能把源码目录当前提交当作每个静态库的确切编译来源。
- [头文件及逐文件检查](evidence/header-audit.csv)列出 macoro、BitPolyMul 的源码路径、文件声明、安装文件一致性和项目编译依赖。仅检查已知仓库版本，未把文件头检查等同于正式法律确认。
- [本机链接复核](evidence/wsl-link.json)保存链接器抽取的归档成员、所检查静态库的 SHA-256、ELF 直接依赖和符号匹配数。对照 [Ubuntu 20.04 缓存摘要](cache-sha256.txt)，两环境的静态库摘要不同。数值证据分开记录。
- [复现步骤](evidence/README.md)说明如何重查。构建用系统工具、运行库和容器层未随源码交付，如改变制品范围，需要按实际输出补列并重新检查。libsodium 及其所含第三方文件的逐项核验仍是二进制分发前的工作。
