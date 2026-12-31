# MPSU 第三方开源软件合规复核

**当前唯一不符合本项目依赖要求的组件是 BitPolyMul。** 项目已确认可使用 macoro。以下结论适用于清单所列版本和本次源码交付范围。

| 依赖 | 项目使用结论 | 当前构建与交付情况 |
| --- | --- | --- |
| BitPolyMul 1.0.1（第 9 项） | **不符合要求，需处理** | 两套已验证构建均静态链接该库。源码包不含该库或编译产物，构建依赖仍然存在。 |
| macoro 0.1.2（第 11 项） | **已确认可用** | 经 coproto 使用头文件，保留已有版权和许可声明。本次无需更换。 |

源码包保留项目源码、参数、65 个 volePSI 文件及相应声明，不含这两个外部库的源码、静态库、程序或镜像。若交付范围扩展到可执行程序、SDK 或镜像，应依据实际制品和适用授权另行核查分发条件。

[八列清单](open_source_compliance.csv)保留原 14 项顺序，第 15、16 项分别追溯参数和 cppcoro 的间接来源。新增两行没有引入新的构建库。“是否分发”指本源码副本实际包含的第三方软件或数据。仅附许可文本单独记录。[许可原文索引](evidence/license-index.csv)包含对应上游链接、Git 文件标识和本地 SHA-256。

## 1　BitPolyMul 的处理要求

当前构建通过 libOTe 引入 BitPolyMul，离线构建也在 [CMake 配置](../build/cmake/offline/CMakeLists.txt)中显式链接该库。移除或替换时，应同步检查两条构建路径。

1. 调整依赖和构建配置，使用新的构建目录和依赖前缀重新编译。检查获取脚本、编译依赖及链接映射，确认没有直接或间接引入 BitPolyMul。
2. 运行单元、组件和三方求并测试，核对输出集合、数量和各角色返回值。
3. 保存新构建的依赖清单、链接记录和测试结果，再更新本项状态。历史记录继续保留以便追溯。

### 使用证据

- [volepsi 获取 libOTe](third-party/volepsi/thirdparty/getLibOTe.cmake)指定 `d5586711`。[libOTe 的下载脚本](https://github.com/osu-crypto/libOTe/blob/d55867114c78272be7142bd67ebdcb346fec8621/thirdparty/getBitpolymul.cmake#L3-L4)指定 BitPolyMul `ba351330`。该库的 [CMake 定义](https://github.com/ladnir/bitpolymul/blob/ba351330f397ce758757f7858d5c479f35a340b4/bitpolymul/CMakeLists.txt#L1-L4)为 STATIC。
- [源文件头](https://github.com/ladnir/bitpolymul/blob/ba351330f397ce758757f7858d5c479f35a340b4/bitpolymul/bitpolymul.h#L1-L19)与[生成代码文件头](https://github.com/ladnir/bitpolymul/blob/ba351330f397ce758757f7858d5c479f35a340b4/bitpolymul/bc_to_lch_gen_code.cpp#L1-L18)标注 LGPL 第 3 版或后续版本。21 个库源文件中 17 个有该说明，其余 4 个未见独立声明。已补列 2018 年 Wen-Ding Li，保留 2017 年 Ming-Shing Chen。libOTe 的 MIT 包装层不能替代下层库的许可。
- [Ubuntu 20.04 链接摘要](linked.txt)与 [WSL 链接复核](evidence/wsl-link.json)都有 `libbitpolymul.a`。WSL 链接器选入 bc、bc_to_lch_gen_code、bc_to_mono_gen_code、btfy 和 encode 五个目标文件。从源码包排除库及生成的程序是本次采取的范围控制措施。尚未实现动态链接隔离。
- 依据 [LGPLv3 第 3、4 条](https://spdx.org/licenses/LGPL-3.0-or-later.html)及 [GPLv3 第 2、6 条](https://spdx.org/licenses/GPL-3.0-only.html)，应结合实际交付内容判断义务。BitPolyMul 上游同时有 [COPYING](licenses/BitPolyMul-COPYING.txt) 和 [COPYING.LESSER](licenses/BitPolyMul-COPYING.LESSER.txt)，两份文本需配合阅读。

### 现有组合程序的 LGPLv3 分发说明

以下内容供核查既有构建使用。仅补充许可文本、提供重链接材料或改为共享链接，均不能消除本项目对该依赖的限制。

1. 显著说明使用 BitPolyMul 且其使用受 LGPL 约束。随程序交付 GPLv3 与 LGPLv3 原文。程序若运行时展示版权信息，在相应位置增加库的声明和许可文本入口。
2. 确认分发条款允许修改相应库部分，并允许为调试这些修改进行必要的逆向工程。若有库文件修改，另行保留改动、日期及相应声明。检查包含库头文件材料时第 3 条是否适用。
3. **维持静态链接**时，按第 4(d)(0) 条及 GPLv3 第 6 条准备最小对应源码、可供重链接的应用目标文件或源码、构建工具说明、必要数据、补丁及脚本。用接口兼容的修改版库重新链接并复跑样例，记录重链接过程和结果。仅提供仓库网址及两份许可原文不能证明可重链接。
4. **改用共享库**时，按第 4(d)(1) 条验证程序运行时能够使用用户系统已有且可替换的接口兼容库。保留共通声明和测试证据。若分发包还带有该库本身，另查库的交付义务。
5. 适用时按第 4(e) 条补充安装信息。

## 2　macoro 已确认可用于本项目

使用结论适用于本项目所采用的 macoro 0.1.2（`6869ffa3`）。清单的 `NOASSERTION` 仅表示未对整库作统一许可证标识。部分文件的 MIT 声明和 [cppcoro 的许可文本](licenses/cppcoro-MIT.txt)按来源保留。

[固定版本说明](https://github.com/ladnir/macoro/blob/6869ffa31f9e94211815f9fc3921d2a924ab8646/readme.md#L1-L3)指出与 cppcoro 的关系。[coproto 下载脚本](https://github.com/ladnir/coproto/blob/adcfcc47e86190fd26be49d37caefcff9020f6b9/thirdparty/getMacoro.cmake#L2-L8)默认指定 `6869ffa3`，实际可被构建参数覆盖。仓库根未找到统一许可文本。库目录的 51 个头文件和源文件中，23 个载有 Lewis Baker 的 MIT 声明，例如 [task.h](https://github.com/ladnir/macoro/blob/6869ffa31f9e94211815f9fc3921d2a924ab8646/macoro/task.h#L2-L3)。其余 28 个文件未检出同类许可头，逐项记录见[文件头检查表](evidence/header-audit.csv)。

[调用点](../src/mpso/mqssPMT.cpp)第 5 和 16 行使用 `coproto::sync_wait`。[coproto 转引](https://github.com/ladnir/coproto/blob/adcfcc47e86190fd26be49d37caefcff9020f6b9/coproto/Common/macoro.h#L11-L21)进入 [macoro/sync_wait.h](https://github.com/ladnir/macoro/blob/6869ffa31f9e94211815f9fc3921d2a924ab8646/macoro/sync_wait.h#L206-L218)。WSL 的应用编译记录包含 24 个 macoro 头文件，其中 23 个与固定源码逐字节对应，另一个是生成的 config.h。23 个中 18 个缺少独立许可头。虽然链接器未从 libmacoro.a 抽入成员，最终程序仍有包含 `macoro::sync_wait` 的已定义符号。仅检查静态库名会漏掉头文件路径。

## 3　随包源代码和参数

主项目根 [LICENSE](../LICENSE) 保留基线的 MIT 原文。另附 [MPSU](licenses/MPSU-MIT.txt)、[LowMC](licenses/LowMC-MIT.txt)、[volePSI](third-party/volepsi/LICENSE) 的原始声明，见 [MIT 许可条件](https://opensource.org/license/mit)。[参数来源复核](parameter-origin.md)说明两套参数的标签、取值、文件内改动说明和 Apache-2.0、MIT 文本。不能用根目录的一份 MIT 文本替代所有上游声明。原作者贡献和团队新代码的权属由项目负责人核实。

## 4　如何复查

- [本机依赖检出记录](evidence/local-checkouts.csv)列出九个源码目录的 HEAD。对应版本与构建脚本的预期一致。已安装库没有完整的构建证明，不能把源码目录当前提交当作每个静态库的确切编译来源。
- [头文件及逐文件检查](evidence/header-audit.csv)列出 macoro、BitPolyMul 的源码路径、文件声明、安装文件一致性和项目编译依赖。仅检查已知仓库版本，未把文件头检查等同于正式法律确认。
- [本机链接复核](evidence/wsl-link.json)保存链接器抽取的归档成员、所检查静态库的 SHA-256、ELF 直接依赖和符号匹配数。对照 [Ubuntu 20.04 缓存摘要](cache-sha256.txt)，两环境的静态库摘要不同。数值证据分开记录。
- [复现步骤](evidence/README.md)说明如何重查。构建用系统工具、运行库和容器层未随源码交付，如改变制品范围，需要按实际输出补列并重新检查。libsodium 及其所含第三方文件的逐项核验仍是二进制分发前的工作。
