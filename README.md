# MPSU · 多方隐私集合求并

三方各提供一份等长、内部无重复的集合。计算结束后，P1 获得去重并集，P2 与 P3 只输出运行状态。示例使用 Linux 同机三进程和合成数据，适用于组件集成与功能核对。P1 会打印明文结果，请在隔离的测试环境运行。

[总体架构](docs/overall_architecture.md) · [核心模块与源码](docs/module-design/mpsu.md) · [实际接口](docs/interface-design/mpsu.md) · [部署手册](docs/deployment_guide.md) · [调用示例](docs/user_manual.md) · [测试报告](test/reports/README.md)

![MPSU 逻辑架构，展示调用方、接入与编排、离线准备、在线协议和基础支撑](docs/assets/architecture.png)

[总体架构 PDF](docs/overall_architecture.pdf) · [核心模块设计 PDF](docs/module-design/mpsu.pdf)

## 快速验证

从仓库根目录执行。以下命令适用于已经安装兼容 volePSI 的 Linux 环境。首次构建及容器选项见[部署手册](docs/deployment_guide.md)。

```bash
# VOLEPSI_PREFIX 指向已有安装前缀，包含 include/ 和 lib/
export LD_LIBRARY_PATH="$VOLEPSI_PREFIX/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
JOBS=4 bash build/scripts/build_cached.sh
python3 -B test/testcase/run_mpsu.py
ctest --test-dir build/native --output-on-failure
```

第一组数据与[随附的三个 CSV 文件](test/testcase/csv-1024)相同。各方依次持有 0–1023、1–1024、2–1025。脚本在独立临时目录生成离线文件，启动三方并将 P1 的每个输出元素与本地并集比对。预期看到 `union=1026` 和 `exact=yes`。

## 仓库目录

| 路径 | 内容 |
| --- | --- |
| [src/](src) | 协议入口、成员测试、电路、洗牌、数据结构和公共函数 |
| [build/scripts/](build/scripts) · [build/cmake/](build/cmake) | 源码、预装库和离线依赖三种构建入口。编译产物不入库 |
| [docs/](docs) | 技术方案、架构图、模块、接口、部署和调用说明 |
| [test/](test) | 单元测试、组件测试、三方样例、原始记录与覆盖率 |
| [deploy/](deploy) | Dockerfile 和 Compose 配置，镜像构建仍需验证 |
| [supply-chain/](supply-chain) | 依赖清单、许可文本、来源证据及内置 volePSI |

## 接入与评审

- 使用 `-psu` 读取 CSV。每行 32 个十六进制字符，前 16 个为零。离线命令也应传 `-in`。在线示例显式启用 `-genBase`，禁止模拟三元组回退。详见[参数与异常处理](docs/interface-design/mpsu.md)。
- 其他三个协议入口使用内部测试集合。当前的外部 CSV 验证只覆盖 `-psu`。查看[测试范围](test/reports/README.md)和[覆盖率](test/coverage/README.md)。
- [代码评审 PDF](docs/code_review.pdf) · [评审说明](docs/code_review.md) · [编码约定](docs/coding_standard.md) · [变更记录](CHANGELOG.md)
- 本项目已确认可使用 macoro。当前唯一不符合项目要求的依赖是 BitPolyMul，现有构建仍静态链接该库。详见[依赖处理要求](supply-chain/compliance.md)。
- [第三方清单 CSV](supply-chain/open_source_compliance.csv) · [Excel](supply-chain/open_source_compliance.xlsx) · [分发说明](supply-chain/compliance.md) · [许可证](LICENSE) · [版权声明](NOTICE)

## 参考

Xiang Liu 与 Ying Gao，[Scalable Multi-party Private Set Union from Multi-Query Secret-Shared Private Membership Test](https://doi.org/10.1007/978-981-99-8721-4_8)，ASIACRYPT 2023。作者实现及上游改编来源列于 [NOTICE](NOTICE)。
