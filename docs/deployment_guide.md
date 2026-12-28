# 部署手册

MPSU 作为命令行组件运行。本手册说明如何在同一台 Linux 主机上运行三个角色。三方分工和数据流见[系统架构图](overall_architecture.pdf)，各组端口和文件约束见[实际接口](interface-design/mpsu.md)。

## 1　准备环境

| 项目 | 要求及本次验证条件 |
| --- | --- |
| 操作系统 | x86_64 Linux。新目录已在 WSL 2 Ubuntu 22.04.5、g++ 11.5、CMake 3.22.1、Python 3.10.13 编译验证 |
| 指令集 | 本地构建使用 AES、AVX2、SSE4.1 和 PCLMUL。建议在目标主机编译。尚未验证 ARM |
| 工具 | 建议 GCC 11、CMake 3.22 或更高版本、Python 3.8 或更高版本、Bash、coreutils。覆盖率使用 gcov-11 |
| 主机资源 | 基线单机测试环境为 8 个逻辑 CPU、41 GiB 内存。它只描述一次测试配置，尚未测量最低配置 |
| 网络 | 三方离线用 1312、1412、1413。在线示例使用 10100、10200、10201。均在本机回环。三方示例不能并行启动多套 |
| 磁盘 | 构建和临时目录需可写。每方 16,384 项时，单次测试的六份三元组文件共 35,045,376 字节，另需洗牌材料、输入和日志空间 |

以下命令均在仓库根目录执行。根据已有依赖选择一种构建方式。切换编译器或依赖版本时，使用新的工作目录，避免复用上一次的 CMake 缓存。

## 2　使用预装的 volePSI

`VOLEPSI_PREFIX` 指向兼容的完整安装前缀，包含头文件、CMake 包和库文件。需要启用 Boost、GMW。下列脚本生成 `main`、`testBeaver`、`unit` 和 `components`。

```bash
test -r "$VOLEPSI_PREFIX/include/volePSI/config.h"
test -r "$VOLEPSI_PREFIX/lib/cmake/volePSI/volePSIConfig.cmake"
export LD_LIBRARY_PATH="$VOLEPSI_PREFIX/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
JOBS=4 bash build/scripts/build_cached.sh
ctest --test-dir build/native --output-on-failure
```

[预装库构建脚本](../build/scripts/build_cached.sh)使用根目录的 [CMakeLists.txt](../CMakeLists.txt)。`JOBS` 控制编译并发数，默认 3。`BUILD_TESTING` 默认为 ON，若设为 OFF 则只构建应用。CMake 3.20 以前的版本请在构建目录中运行 `ctest --output-on-failure`。

## 3　从源码安装依赖

在干净的 Ubuntu 22.04 环境准备软件包。联网构建需要访问 GitHub 和依赖下载站点。该路径仍待无缓存环境复测。

```bash
sudo apt-get update
sudo apt-get install -y build-essential gcc-11 g++-11 cmake git python3 ca-certificates \
  curl wget autoconf automake libtool pkg-config libssl-dev libgmp-dev unzip bzip2
JOBS=3 bash build/scripts/build_native.sh
python3 -B test/testcase/run_mpsu.py
```

[源码构建脚本](../build/scripts/build_native.sh)从 [内置 volePSI](../supply-chain/third-party/volepsi) 构建，开启 Boost 与 GMW，关闭 CPSI 和 OPPRF，安装到仓库内的 `libvolepsi/`，随后调用预装库构建脚本。

## 4　使用已缓存的底层依赖

`MPSU_PREFIX` 指向下层依赖的安装前缀。需要 libOTe、cryptoTools、sodium、coproto、Boost、macoro、BitPolyMul 静态库及 sparsehash、libdivide、function2 等头文件。此方式会重编随仓的 volePSI 源文件，详见[离线构建配置](../build/cmake/offline/CMakeLists.txt)。

```bash
test -r "$MPSU_PREFIX/include/libOTe/config.h"
cmake -S build/cmake/offline -B build/local -DCMAKE_CXX_COMPILER=g++-11 -DFOCAL_COMPAT=OFF
cmake --build build/local -j4
python3 -B test/testcase/run_mpsu.py --exe build/local/main
```

当前 WSL 环境复测时使用 OFF。历史 Ubuntu 20.04.3 环境使用较新 glibc 构建的既有缓存，曾以 `FOCAL_COMPAT=ON` 选择兼容路径。[历史库文件摘要](../supply-chain/cache-sha256.txt)仅对应当次环境。使用当前主机原生库时保持 OFF。

## 5　容器配置

[Dockerfile](../deploy/Dockerfile)以仓库根为构建上下文。[Compose](../deploy/docker-compose.yml)使用容器内回环、临时工作区和只读根文件系统。已用 Docker Compose v2.34.0 解析配置，镜像构建及运行尚未验证。分发镜像前须另核对[第三方许可](../supply-chain/compliance.md)。

```bash
docker compose -f deploy/docker-compose.yml config --quiet
docker compose -f deploy/docker-compose.yml build
docker compose -f deploy/docker-compose.yml run --rm mpsu
```

## 6　运行与已复现的问题

组件按任务启动，计算完成后退出。按[调用手册](user_manual.md)执行。使用 `ss -ltn` 检查端口，使用 `df -h .` 查看磁盘。包装脚本超时后回收本次子进程。手工运行时仅停止本次记录的进程。

| 现象 | 原因和处理 |
| --- | --- |
| 离线提示 `No values were set for tags { in }` | [main.cpp](../src/mpso/main.cpp) 在按分支执行之前解析 `-in`。生成 SC 和三元组时也要传本方输入文件路径 |
| 提示 `multiple definition of enum volePSI::Mode` | 先前同时加载安装目录及源码树中的两份头文件。当前工程通过 CMake 统一搜索路径，使用同一份 `volePSI/fileBased.h`，另从安装目录读生成的配置头 |
