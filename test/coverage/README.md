# 行覆盖率与代码统计

## 阶段快照

| 执行到此阶段 | 执行行 / 可执行行 | 行覆盖率 | 记录 |
| --- | ---: | ---: | --- |
| 仅单元测试 U1–U5 | 317 / 1588 | 19.96% | [ut.csv](ut.csv) |
| 累加进程内组件测试 C1–C4 | 733 / 1588 | 46.16% | [module.csv](module.csv) |
| 再加一次三进程 CLI 测试 | 832 / 1588 | 52.39% | [combined.csv](combined.csv) |

[新目录的本机复测](../reports/raw/coverage-rerun.txt)与 Ubuntu 20.04 基线各阶段总数相同。三行是累积快照，不可相加。原则门槛为 UT 高于 40%。仅单元测试尚未达到。组件用例通过内存通道实际执行多角色逻辑，是否计入 UT 需由评审组确认。按当前分母，单测至少需命中 636 行，距离严格超过 40% 还差 319 行。优先补齐参数、文件校验和独立协议模块测试。

## 复测

按[部署手册](../../docs/deployment_guide.md)设置 `MPSU_PREFIX`。在 WSL 2 Ubuntu 22.04.5 的底层库缓存环境中，从仓库根目录运行下列命令。

```bash
FOCAL_COMPAT=OFF JOBS=3 bash test/coverage/run.sh
python3 -B test/coverage/count_source.py
```

脚本创建新的 `build/coverage.*` 目录，使用 g++-11 的 `-O0 -g --coverage -fprofile-update=atomic` 编译应用，再以 gcov-11 的 JSON 逐文件汇总已执行的源行。每个 `.cpp` 按行号去重。每个阶段均包含未触及的源文件，早期缺少 `.gcda` 的编译单元按零命中统计。此处测得的是行覆盖率，不与分支覆盖率或语句覆盖率等同。

分母覆盖 common、circuit、lowMC、mpso、shuffle 中 12 个原始 `.cpp`，包含 MPSI 与其他未运行分支。排除头文件、三方依赖、测试及生成代码。核心结果以 [U 组](../reports/raw/unit.txt)、[C 组](../reports/raw/components.txt) 和[插桩 CLI](../reports/raw/coverage-smoke.txt) 对照。插桩计时不用于性能报告。

[lines.csv](lines.csv) 另按原仓 26 个 `.cpp/.h` 统计物理行、非空行、纯注释、净代码和混合注释。纯注释行包括被注释掉的旧代码，混合行归代码。统计脚本仅保留原有的 Beaver_test.cpp，新增测试不计入历史代码量。
