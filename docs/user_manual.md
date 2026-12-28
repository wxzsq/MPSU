# 组件调用示例与操作截图

面向调用多方求并组件的开发者。先按[部署手册](deployment_guide.md)完成构建。示例使用预装库构建的 `build/native/main`。如果按下层依赖缓存方式构建，请给 Python 求并命令追加 `--exe build/local/main`，分步示例也替换可执行文件路径。

## 1　检查 CSV 输入

从仓库根目录查看三方[样例文件](../test/testcase/csv-1024)。每方 1,024 行，每行 32 个十六进制字符，前 16 个字符为零，文件内无重复。每行的具体含义见[输入约定](interface-design/mpsu.md)。

```bash
wc -l test/testcase/csv-1024/P*.csv
head -n 3 test/testcase/csv-1024/P1.csv
```

![输入检查，三份样例各 1024 行](assets/input.png)

## 2　启动三方并核对结果

```bash
python3 -B test/testcase/run_mpsu.py
python3 -B test/testcase/run_mpsu.py --lg 14 --threads 4
```

![三方命令行求并，两个样例均通过逐项校验](assets/terminal.png)

两张图来自[WSL 2 实测终端会话](../test/reports/raw/cli-session.txt)的 xterm.js 回放截图。脚本按与样例文件相同的规则生成合成输入，在临时目录生成三份洗牌材料和六份三元组，启动三个角色后检查全部元素并清理临时目录。

| 每方元素数 | 预期结果 | 判断依据 |
| ---: | ---: | --- |
| 1,024 | 1,026 | P1 集合覆盖 0–1,025，P2 和 P3 无并集输出 |
| 16,384 | 16,386 | P1 集合覆盖 0–16,385，P2 和 P3 无并集输出 |

两次都应看到 `exact=yes`。各轮耗时和并集元素输出顺序可能变化。脚本不上传任何输入、结果或日志。

## 3　分步调用命令行

直接运行[完整示例脚本](../test/reports/manual-example.sh)，或在同一个 Bash 终端中依次执行以下步骤。示例会保留本轮临时目录供检查。离线、在线各阶段的三个角色须分别并发。

```bash
bash test/reports/manual-example.sh
```

以下是对应的分步命令。先生成输入和 SC，再离线生成三元组，最后在线求并。

```bash
set -euo pipefail
umask 077
ulimit -c 0
root=$PWD
exe=$root/build/native/main
work=$(mktemp -d)
python3 -B test/testcase/run_mpsu.py --samples "$work/demo"
cd "$work/demo"
mkdir sc triple
"$exe" -psu -k 3 -nn 10 -nt 1 -genSC -in P1.csv

run_three() {
  local phase=$1
  shift
  local pids=() r pid status=0
  for r in 0 1 2; do
    timeout 240 "$exe" -psu -k 3 -nn 10 -nt 1 -r "$r" \
      -in "P$((r+1)).csv" "$@" >"$phase-$r.log" 2>&1 &
    pids+=("$!")
  done
  for pid in "${pids[@]}"; do wait "$pid" || status=1; done
  return "$status"
}
run_three offline -genTriple
ls -l sc triple
run_three online -genBase -ip 127.0.0.1:10000
tail -n 1 online-0.log
```

此时当前目录是本轮演示目录。确认 `union size: 1026` 后，继续执行下列独立核验。保留 P1、P2、P3 的输入文件供对照，避免将逐项明文日志转发给无关人员。

```bash
python3 - <<'PY'
import pathlib, re
p = pathlib.Path
ref = set().union(*(set(p(f"P{i}.csv").read_text().splitlines()) for i in (1,2,3)))
logs = [p(f"online-{i}.log").read_text() for i in range(3)]
found = re.findall(r"^[0-9a-fA-F]{32}$", logs[0], re.M)
assert not any("fake triples" in t.lower() for t in logs)
assert len(found) == len(ref) == 1026
assert set(x.lower() for x in found) == ref
assert logs[0].splitlines()[-1] == "union size: 1026"
print("PASS  exact union = 1026")
PY
cd "$root"
```

## 4　其他调用场景

| 目标 | 在 `run_mpsu.py` 后追加 | 检查 |
| --- | --- | --- |
| 三方集合相同 | `--case same` | 1,024 项 |
| 各方互不重叠 | `--case disjoint` | 3,072 项 |
| 覆盖 64 位无符号上界 | `--case high` | 1,026 项，含 2^64−1 |
| 较大集合 | `--lg 14 --threads 4` | 16,386 项 |

手工接入时，换成每方单独的合成 CSV 并同步修改所有阶段的 n。其他协议入口和文件格式见[接口规范](interface-design/mpsu.md)。本示例未提供多机编排、业务账户或鉴权服务。


通过 C++ 集成时，见 [MPSUParty 参数](interface-design/mpsu.md)及[三角色组件调用](../test/testcase/components.cpp)。
