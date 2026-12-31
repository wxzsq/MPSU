# 证据复查方法

本次仅核对提交版 main 的已知构建和当前源码副本。Ubuntu 20.04 的旧记录是历史摘要，当前版本另在 WSL 2 进行复测。链接复核在本机 WSL 2 Ubuntu 22.04.5、g++ 11.5.0、CMake 3.22.1 上离线完成。

## 核对源码和许可

- [许可索引](license-index.csv)使用上游 Git blob ID 识别文件，使用 SHA-256 校验本地副本。Boost 与 function2 的固定版许可原文相同，索引的两行指向同一份文件。MPC4J 许可原文已与其固定提交的结尾换行方式统一。
- [源码目录](local-checkouts.csv)使用 `git rev-parse HEAD` 和 `git --no-optional-locks status --porcelain -uno` 记录。工作树无已跟踪改动不能排除未跟踪文件，也不等于二进制构建来源证明。
- 文件头检查保留采集时的原文。其中“待核，未检出许可头”描述单个文件的扫描结果。项目已确认可使用 macoro，当前唯一不符合要求的依赖为 BitPolyMul，详见[项目使用结论](../compliance.md)。
- [逐文件记录](header-audit.csv)检查固定版 macoro、bitpolymul 库目录内已跟踪 .h/.cpp 的开头，结合上游文件核对许可。已安装同路径文件用字节比较，未安装的 .cpp 不据此判断使用情况。`config.h` 由构建生成。文件是否进入本项目翻译单元以 .o.d 为准，第三方预编译库内部依赖可能不会出现在这些记录中。

## 在独立副本生成链接证据

按[部署手册](../../docs/deployment_guide.md)设置 VOLEPSI_PREFIX 和动态库路径。在仓库根运行以下命令，确保使用本轮新建的构建目录。当前 CMake 已指定随仓头文件路径。检索依赖时同时检查 main 和 mpsu_core 两个目标。

```bash
set -eu
out=$(mktemp -d)
cmake -S . -B "$out" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="$VOLEPSI_PREFIX" \
  -DvolePSI_DIR="$VOLEPSI_PREFIX/lib/cmake/volePSI" \
  -DCMAKE_EXE_LINKER_FLAGS="-Wl,-Map=$out/main.map"
cmake --build "$out" --target main -j4
sed '/Merging program properties/q; /Discarded input sections/q' "$out/main.map" \
  | grep -E 'lib(bitpolymul|macoro)\.a\(' || true
find "$out/CMakeFiles/main.dir" "$out/CMakeFiles/mpsu_core.dir" -name '*.o.d' -exec grep -hoE 'macoro/[a-zA-Z0-9_./-]+\.h' {} + | sort -u
nm --defined-only -C "$out/main" | grep -F -c 'macoro::sync_wait' || true
readelf -d "$out/main" | grep NEEDED
sha256sum "$VOLEPSI_PREFIX/lib/libbitpolymul.a" "$VOLEPSI_PREFIX/lib/libmacoro.a"
for c in overlap same disjoint high; do
  python3 -B test/testcase/run_mpsu.py --exe "$out/main" --case "$c"
done
python3 -B test/testcase/run_mpsu.py --exe "$out/main" --lg 14 --threads 4
```

原链接摘要记录目录整理前的测试。对照原始副本与仅改变参数来源注释的副本，两次抽取的库成员、应用编译器头文件清单、符号匹配数、ELF 直接依赖和缓存库摘要相同。五组功能用例在复核版通过。归档成员证据使用 GNU ld 映射开头的归档抽取记录，未把链接命令中仅出现库名或 LOAD 的行当作实际抽取。符号为 nm 解码行的文本匹配数，不能解释为独立函数个数。检查结果见 [wsl-link.json](wsl-link.json)。此处未执行可替换库或重链接合规验收。
