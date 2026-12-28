# LowMC 参数文件的出处与变更

**处理结论**　随源码保留两组上游的许可文本和署名。在 [parameter.h](../src/lowMC/parameter.h) 文件内给出格式变更说明。本文中的提交是用于核验的版本，未认定为团队当年直接取用的版本。

## 文件来源要分开记录

| 本项目文件 | 可核对的陈述 | 已处理 |
| --- | --- | --- |
| [LowMC.cpp](../src/lowMC/LowMC.cpp) 和 [LowMC.h](../src/lowMC/LowMC.h) | 两个文件首行标明改编自 [LowMC/lowmc](https://github.com/LowMC/lowmc)。[上游许可](https://github.com/LowMC/lowmc/blob/e847fb160ad8ca1f373efd91a55b6d67f7deb425/LICENSE.md)列出 2016 tyti | 保留源码头，附 [MIT](licenses/LowMC-MIT.txt) |
| [parameter.h](../src/lowMC/parameter.h) | 与 [MPC4J 资源](https://github.com/alibaba-edu/mpc4j/blob/adee91f7966a3166f6e662f6b4a321ea36fcf39d/mpc4j-common-tool/src/main/resources/low_mc/lowmc_128_128_20.txt)的值和标签对应。MPC4J 在 [README 第 70 行](https://github.com/alibaba-edu/mpc4j/blob/adee91f7966a3166f6e662f6b4a321ea36fcf39d/README.md#L70) 说明使用了 mobile_psi_cpp 的 LowMC 参数和实现 | 保留 [Apache-2.0](licenses/MPC4J-Apache-2.0.txt)，补充文件级变更说明 |
| 同一组参数的更早来源 | 与 [mobile_psi_cpp 的 LowMC 表](https://github.com/contact-discovery/mobile_psi_cpp/blob/6458cab5add75d592861d9a1ee253cc07b3ab829/droidCrypto/lowmc/lowmc_128_128_20.c#L10-L4105)一致。上游 [说明第 55 行](https://github.com/contact-discovery/mobile_psi_cpp/blob/6458cab5add75d592861d9a1ee253cc07b3ab829/Readme.md#L55) 另指向 Picnic | 分别保留 [LowMC 子目录 MIT](licenses/mobile-psi-lowmc-MIT.txt) 和 [项目根 MIT](licenses/mobile-psi-root-MIT.txt)。没有引入整套手机端工程 |

子目录的版权人为 Graz University of Technology（2016–2018）及 Angela Promitzer（2017）。项目根的版权声明为 Daniel Kales（2019–2021）。上游原文另见 [子目录](https://github.com/contact-discovery/mobile_psi_cpp/blob/6458cab5add75d592861d9a1ee253cc07b3ab829/droidCrypto/lowmc/LICENSE)和[根目录](https://github.com/contact-discovery/mobile_psi_cpp/blob/6458cab5add75d592861d9a1ee253cc07b3ab829/LICENSE)。这些声明与 tyti 的算法实现声明分别保存。

## 比对记录

| 对象 | 固定提交或文件摘要 | 结果 |
| --- | --- | --- |
| GitHub `3ed5034c` 的原始头文件 | SHA-256 `c3c0a0b2eafccd9bc4e205923a327d2a2a72b7a38f40d45677168a17f925c59d` | 61 组标签，10,536 个 64 位字 |
| MPC4J `adee91f7` 的文本文件 | Git blob `7722ea2117ba5e688c48905efd867631940f6dd6` | 5,268 行 128 位值。每行由左至右拆成两段，各 16 个十六进制字符 |
| mobile_psi_cpp `6458cab5` 的参数文件 | Git blob `7ed93669d9b7d4be4d0e3fc8f41aa785b55d3eff` | 对照第 10–4105 行的对应表，标签、顺序和 10,536 个值均一致 |
| 当前仓库 | SHA-256 `aadf7ea894b9bb7ef3f8494f759b48d63f3cd6f0ba469667add233034ef17e8c` | 仅将第 2 行空注释替换为格式和出处说明。编译内容、数值及行号不变 |

复核以文件对应关系为限。仅凭参数一致无法确认团队是直接取用这些仓库，还是经由作者版继承。原始参数表与 MPSU 作者版逐字节一致。应由项目负责人结合历史提交记录确认最初取得方式。

## 为什么还要在文件中说明

按 [Apache License 2.0 第 4 条](https://www.apache.org/licenses/LICENSE-2.0)审慎处理时，须保留许可及适用声明，并在改动文件中明确记录修改。如果上游附有 NOTICE，还要保留适用的归属内容。固定提交的 MPC4J 根目录及 mpc4j-common-tool 目录下未找到名为 NOTICE 或 NOTICE.txt 的文件。已在[本包声明](../NOTICE)中明确来源。这里没有把参数自身的法律属性或权利归属认定为已定案。
