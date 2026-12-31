# MPSU 技术文档

按接入顺序查阅。示例均使用三方合成集合，三个角色在同一台 Linux 主机运行。

| 阅读目的 | 文档 | 主要内容 |
| --- | --- | --- |
| 理解技术方案 | [总体架构设计](overall_architecture.md) · [PDF](overall_architecture.pdf) | 系统边界、分层架构图、模块接口和任务生命周期 |
| 定位核心实现 | [核心模块设计](module-design/mpsu.md) · [PDF](module-design/mpsu.pdf) | 三方求并示例、技术范式、源码行号与摘录、测试断言 |
| 确定接入方式 | [接口规范](interface-design/mpsu.md) | 命令行、CSV、C++ 函数、端口及错误处理 |
| 安装并运行 | [部署手册](deployment_guide.md) | 软硬件要求、构建步骤、配置、启停和已复现问题 |
| 核验一次并集 | [组件调用示例与操作截图](user_manual.md) | 预检、三方调用、输出校验与测试命令 |
| 评审与回归 | [评审 PDF](code_review.pdf) · [代码说明](code_review.md) · [测试报告](../test/reports/README.md) · [行覆盖率](../test/coverage/README.md) | 基线统计、测试范围与复核方法 |
| 查阅第三方声明 | [清单](../supply-chain/open_source_compliance.csv) · [许可说明](../supply-chain/compliance.md) | 随包范围、macoro 使用结论和 BitPolyMul 处理要求 |

[返回仓库首页](../README.md)
