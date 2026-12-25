---
type: Guide
title: MACA 构建环境变量、cu-bridge 工具链与容器设备注入
description: 记录 MetaX MACA/cu-bridge 源码构建的环境初始化（MACA_PATH/CUCC_PATH/CUDA_PATH/CUCC_CMAKE_ENTRY/CUCC_TARGETS/PATH/LD_LIBRARY_PATH）、vLLM-metax→vLLM 与 sglang_kernel→SGLang 的固定构建命令链、容器运行所需设备注入与默认运行时环境变量、内部包镜像的配置方式（正文不写内网主机名），以及版本边界和失败反例。
tags:
- task.implementation
- task.lookup
- topic.compilation
- topic.runtime
- topic.tooling
- topic.deployment
status: stable
created_at: '2026-12-21'
updated_at: '2026-12-21'
sources:
- key: vllm-build-env
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/maca-vllm-source-build/scripts/build_vllm.py#L56-L69
  role: implementation
- key: vllm-build-flow
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/maca-vllm-source-build/scripts/build_vllm.py#L71-L147
  role: implementation
- key: vllm-build-019
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/maca-vllm-source-build/references/maca-vllm-0.19.0.md#L3-L21
  role: primary
- key: vllm-build-source
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/maca-vllm-source-build/references/source-v1.md#L5-L38
  role: reference
- key: sglang-build-env
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/maca-sglang-source-build/scripts/build_sglang.py#L49-L59
  role: implementation
- key: sglang-build-flow
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/maca-sglang-source-build/scripts/build_sglang.py#L114-L135
  role: implementation
- key: sglang-build-ref
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/maca-sglang-source-build/references/maca-sglang-build.md#L1-L37
  role: primary
- key: kernel-build-script
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L15-L40
  role: implementation
- key: kernel-build-cmd
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L162-L191
  role: implementation
- key: kernel-build-defaults
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L502-L506
  role: constraint
- key: container-exec-flags
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-exec/scripts/container_exec.py#L14-L50
  role: implementation
- key: container-exec-docker
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/metax-container-exec/scripts/container_exec.py#L122-L131
  role: implementation
- key: python-install-ref
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/python-install/references/source-v1.md#L51-L75
  role: reference
- key: python-install-apt
  resource: sources/evidence/agent4kernel-plugin/manifest.tsv
  observation: obs-agent4kernel-plugin-manifest-20261221
  locator: metax_atomic_skills/skills/python-install/references/source-v1.md#L126-L169
  role: reference
aliases:
- MACA build env
- cu-bridge environment variables
- CUCC_TARGETS xcore1000 xcore1500
- MACA container flags
- MACA_QUEUE_SCHEDULE_POLICY
platforms:
- c500
- c550
- c600u
vendor: metax
hardware_binding: vendor_specific
claims:
- id: maca-env-vars
  kind: code
  section: MACA 与 cu-bridge 环境变量
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-build-env
  - sglang-build-env
  - kernel-build-defaults
  locator: metax_atomic_skills/skills/maca-vllm-source-build/scripts/build_vllm.py#L56-L69; metax_atomic_skills/skills/maca-sglang-source-build/scripts/build_sglang.py#L49-L59; metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L502-L506
  note: vLLM 构建脚本导出 MACA_PATH=/opt/maca、CUCC_PATH=/opt/maca/tools/cu-bridge、CUDA_PATH=/root/cu-bridge/CUDA_DIR、CUCC_CMAKE_ENTRY=2；PATH 前置 ${MACA_PATH}/tools/cu-bridge/tools、${MACA_PATH}/mxgpu_llvm/bin、${MACA_PATH}/bin、${CUCC_PATH}/tools、${CUCC_PATH}/bin；LD_LIBRARY_PATH 前置 ${MACA_PATH}/lib、${MACA_PATH}/ompi/lib、${MACA_PATH}/mxgpu_llvm/lib。SGLang 构建脚本以 ${CUDA_PATH:-/root/cu-bridge/CUDA_DIR} 保留外部覆盖，并额外导出 CUCC_TARGETS="xcore1000,xcore1500"；kernel_build.py 的 --cucc-targets 默认值同样是 xcore1000,xcore1500。容器目标且 install_git 为真（vLLM-metax 命令）时追加 apt-get update && apt-get install -y git。
- id: vllm-build-chain
  kind: code
  section: vLLM-metax 与 vLLM 源码构建链
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-build-flow
  - vllm-build-019
  - vllm-build-source
  locator: metax_atomic_skills/skills/maca-vllm-source-build/scripts/build_vllm.py#L71-L147; metax_atomic_skills/skills/maca-vllm-source-build/references/maca-vllm-0.19.0.md#L3-L21; metax_atomic_skills/skills/maca-vllm-source-build/references/source-v1.md#L5-L38
  note: 前置校验：vllm_ref 与 metax_ref 剥去 refs/heads/、refs/tags/、origin/ 前缀后必须同名；每个仓库只能给 URL 或已有源码目录之一；指定 commit 时生成 git merge-base --is-ancestor <commit> <ref> 校验，非零说明不可达（NEED_USER）；host/container 目标需 server_name，container 还需既有容器名。构建顺序为 vLLM-metax 先：git clone/checkout（无 commit 时 vllm 可 --depth 1，指定 commit 不浅克隆）→ python use_existing_metax.py → pip install -r requirements/build.txt → pip install . --no-build-isolation；随后 vllm：python use_existing_torch.py → pip install -r requirements/build.txt → VLLM_TARGET_DEVICE=empty pip install . --no-build-isolation → pip install 'numpy<2' → python -c "import vllm; print(vllm.__version__)"。固定 0.19.0 文档明确仅允许 numpy<2 自动修复，不创建环境/镜像/容器、不启动服务或下载模型。
- id: sglang-build-chain
  kind: code
  section: SGLang 内核与 SGLang 源码构建链
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - sglang-build-flow
  - sglang-build-ref
  - kernel-build-cmd
  - kernel-build-defaults
  locator: metax_atomic_skills/skills/maca-sglang-source-build/scripts/build_sglang.py#L49-L59,L114-L135; metax_atomic_skills/skills/maca-sglang-source-build/references/maca-sglang-build.md#L5-L37; metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L162-L191
  note: 固定流程先校验 KERNELPATH/setup.py 与 SGLPATH/python 存在，清空 KERNELPATH/dist/* 后 python setup.py bdist_wheel，要求产生匹配 dist/sglang_kernel*.whl（否则构建失败），再 pip install --force-reinstall dist/sglang_kernel* --no-deps；随后 pip install -e "python[all]" --no-deps -v --no-build-isolation，最后用 python -c "import sgl_kernel; print(dir(sgl_kernel))" 验证。传入 --python-executable 时构建、wheel 校验、导入验证均用该解释器，安装用其 -m pip，避免 shell 默认 PATH 装到另一环境。kernel_build.py 另提供容器内 ensure_image/ensure_container（pull policy never/missing/always）与 kernel/package 两种模式，先配置 pip global.index/index-url/install.trusted-host（内网镜像地址正文省略），再导出 CUCC_TARGETS 并执行 wheel/SGLang 安装：其 kernel 模式同样构建并安装 sglang_kernel wheel；但 editable 步骤为 pip install -e "python[all]" --no-deps -v（未带 --no-build-isolation，与 build_sglang.py 固定流程不同），验证命令额外导入 sglang；package 模式跳过 kernel wheel 构建与安装，仅 editable 安装 SGLang。
- id: container-run
  kind: config
  section: 容器运行设备注入与默认环境变量
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - container-exec-flags
  - container-exec-docker
  - kernel-build-script
  locator: metax_atomic_skills/skills/metax-container-exec/scripts/container_exec.py#L14-L50,L122-L131; metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L15-L40
  note: container_exec.py 与 kernel_build.py 的 docker run flags 相同：--device=/dev/dri、--device=/dev/mxcd、--device=/dev/infiniband、--device=/dev/mem、--group-add video、--network=host、--security-opt seccomp=unconfined、--security-opt apparmor=unconfined、--privileged=true、--shm-size 100gb、--ulimit memlock=-1，并挂载 /usr/local、/home、/mnt、/data；容器以 docker run -dit --name <name> <flags> <image> /bin/bash 创建。docker exec 时注入 FEATURE_MERGE_IN_CONTAINER=1 与默认运行时环境变量（允许宿主同名变量覆盖）：MACA_SMALL_PAGESIZE_ENABLE=1、TRITON_ENABLE_MACA_CHAIN_DOT_OPT=1、TRITON_ENABLE_MACA_OPT_MOVE_DOT_OPERANDS_OUT_LOOP=1、MACA_QUEUE_SCHEDULE_POLICY=1、PYTORCH_ENABLE_PG_HIGH_PRIORITY_STREAM=1；值为空则跳过该 -e。这些是工作流脚本的默认约定，不等同硬件最小必需集合；其中 privileged/unconfined 等高权限 flags 只解释含义与安全成本，不推荐直接照抄执行。
- id: package-mirror
  kind: config
  section: 依赖镜像与安装约定
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - python-install-ref
  - python-install-apt
  - kernel-build-defaults
  - vllm-build-source
  locator: metax_atomic_skills/skills/python-install/references/source-v1.md#L51-L75,L126-L169; metax_atomic_skills/skills/sglang-kernel-build-verify/scripts/kernel_build.py#L502-L506; metax_atomic_skills/skills/maca-vllm-source-build/references/source-v1.md#L5-L38
  note: python-install 参考给出遇到网络错误时的一次性安装（pip install -i <内网PyPI> --trusted-host <内网host>）与永久配置（pip config set global.index <legacy index>、global.index-url <simple index>、install.trusted-host <host>），以及 apt 源替换到内网镜像并处理 [trusted=yes] 的离线源；本卡按来源要求不复制具体内网主机名。kernel_build.py 默认将 pip 三项指向内网镜像（参数可覆盖）。兼容修复边界只允许自动执行 pip install 'numpy<2'，其他依赖问题返回 NEED_USER，不得自行升降级；SDK 检查契约中的 dpkg 观察项属于另一检查流程，本卡不把它当作安装许可。
- id: boundary
  kind: doc
  section: 适用范围与反例
  scope:
    platforms:
    - c500
    - c550
    - c600u
  evidence:
  - vllm-build-019
  - vllm-build-source
  - sglang-build-ref
  locator: metax_atomic_skills/skills/maca-vllm-source-build/references/maca-vllm-0.19.0.md#L3-L21; metax_atomic_skills/skills/maca-vllm-source-build/references/source-v1.md#L5-L38; metax_atomic_skills/skills/maca-sglang-source-build/references/maca-sglang-build.md#L1-L37
  note: 固定流程来自源仓脚本与 0.19.0/SGLang 文档，不是全版本兼容矩阵；源仓无 Git 元数据。反例：vllm 与 vLLM-metax ref 不同名却混版本构建；浅克隆后尝试校验 commit 可达性；URL 与 source_dir 同时给或都不给；在目标容器外执行却未传 python-executable 导致装到另一 Python 环境；裸 pip install 触发 build isolation 从公网拉依赖而失败；误以为 CUDA_PATH 在各脚本一致（vLLM/SGLang 脚本默认 /root/cu-bridge/CUDA_DIR，LMCache env.sh 模板为 ${CUCC_PATH}，见 LMCache 卡）；忽略 --privileged/seccomp unconfined 的安全影响；把内网镜像 host 写进公开文档。未执行任何构建或容器操作。
---
# MACA 构建环境变量、cu-bridge 工具链与容器设备注入

本卡整理源仓 `maca-vllm-source-build`、`maca-sglang-source-build`、`sglang-kernel-build-verify`、`metax-container-exec`、`python-install` 中记录的 MACA/cu-bridge 构建环境、固定构建链与容器运行约定。步骤来自源码与参考文档（固定 0.19.0 / SGLang 流程），不是跨版本兼容矩阵，也没有本卡的实机构建结果；来源无 Git 元数据。内网镜像与软件源主机名不写入正文。

**结论与跳转**：先按目标脚本确认环境变量与 ref 校验，再执行对应构建链；若你要先冻结主机/容器/镜像的 SDK、驱动与包版本证据，跳转到 [MACA 版本探测与依赖证据](maca-version-evidence-and-alignment.md)；若只需在既有容器里重装当前 `vLLM-metax` checkout（wheel/editable），见 [vLLM-MetaX 构建与安装](../../../inference/vllm/guides/build-install.md)；若要把这套环境用于 LMCache 适配，跳到 [LMCache 的 MetaX 适配与构建验证](../../../inference/shared/guides/lmcache-metax-adaptation-and-build.md)（注意其 env.sh 的 `CUDA_PATH` 变体不同）。

## MACA 与 cu-bridge 环境变量

vLLM 构建脚本 `_environment_commands()` 输出（`maca-vllm-source-build/scripts/build_vllm.py:56-69`）：

```bash
export MACA_PATH=/opt/maca
export CUCC_PATH=/opt/maca/tools/cu-bridge
export CUDA_PATH=/root/cu-bridge/CUDA_DIR
export CUCC_CMAKE_ENTRY=2
export PATH=${MACA_PATH}/tools/cu-bridge/tools:${MACA_PATH}/mxgpu_llvm/bin:${MACA_PATH}/bin:${CUCC_PATH}/tools:${CUCC_PATH}/bin:${PATH}
export LD_LIBRARY_PATH=${MACA_PATH}/lib:${MACA_PATH}/ompi/lib:${MACA_PATH}/mxgpu_llvm/lib:${LD_LIBRARY_PATH}
```

SGLang 构建脚本沿用同一组变量，但 `CUDA_PATH="${CUDA_PATH:-/root/cu-bridge/CUDA_DIR}"` 允许外部覆盖，并额外设置 `CUCC_TARGETS="xcore1000,xcore1500"`（`maca-sglang-source-build/scripts/build_sglang.py:49-59`）。`kernel_build.py` 的 `--cucc-targets` 默认值同为 `xcore1000,xcore1500`（`kernel_build.py:502-506`）。`build_vllm.py` 在 `target=container` 且 `install_git` 为真时追加 `apt-get update && apt-get install -y git`；`host`/`agent` 使用已有 Git。注意 LMCache 的 `env.sh` 模板把 `CUDA_PATH` 写为 `${CUCC_PATH}`，与本组脚本的默认路径不同，跨工具复用时应以各自脚本为准。

## vLLM-metax 与 vLLM 源码构建链

`build_vllm.py` 生成两条 `&&` 串联命令，先 vLLM-metax 后 vllm（`build_vllm.py:71-147`、`source-v1.md:5-22`）：

**前置校验（任一不过返回 `NEED_USER`）**

- `vllm_ref` 与 `metax_ref` 规范化（剥去 `refs/heads/`、`refs/tags/`、`origin/`）后必须同名，禁止混版本构建。
- 每个仓库二选一：源码 URL 或已有源码目录（已有目录需含 `.git`，不 clone）；两者都给或都不给都拒绝。
- 可选 commit：在 checkout 前生成 `git merge-base --is-ancestor <commit> <ref>` 校验；失败说明 commit 不在 ref 历史内，不强制 checkout。
- target 三选一：`agent`（本机）、`host`、`container`；`host`/`container` 必须提供既有 `server_name`，`container` 还必须提供既有容器名（可先列 `docker ps -a --no-trunc`）。

**vLLM-metax 构建**

```bash
git clone --branch <ref> <url> <dir>   # 或使用已有源码目录
git -C <dir> checkout <ref>
# 指定 commit 时：git -C <dir> merge-base --is-ancestor <commit> <ref> && git checkout <commit>
cd <dir>
python use_existing_metax.py
pip install -r requirements/build.txt
pip install . --no-build-isolation
```

**vllm 构建**

```bash
# URL 模式且未指定 commit 时保留 --depth 1；指定 commit 时不浅克隆
git clone --branch <ref> [--depth 1] <url> <dir>
git -C <dir> checkout <ref>
cd <dir>
python use_existing_torch.py
pip install -r requirements/build.txt
VLLM_TARGET_DEVICE=empty pip install . --no-build-isolation
pip install 'numpy<2'
python -c "import vllm; print(vllm.__version__)"
```

固定 0.19.0 文档明确：只在确认两 ref 同名后使用该流程，使用已有环境、不创建 Conda/Python 环境/镜像/容器；仅允许自动执行兼容修复 `pip install 'numpy<2'`；只用 `python -c "import vllm; print(vllm.__version__)"` 做冒烟；不启动 `vllm serve`、不下载模型、不执行推理（`maca-vllm-0.19.0.md:5-21`、`source-v1.md:32-38`）。每条命令非零退出即失败，保留源码与日志，不自动重试；`merge-base --is-ancestor` 失败映射 `NEED_USER`。

## SGLang 内核与 SGLang 源码构建链

`build_sglang.py` 面向目标环境里已存在的 KERNELPATH 与 SGLPATH（`build_sglang.py:114-135`、`maca-sglang-build.md:5-37`）：

```bash
# 校验 $KERNELPATH/setup.py 与 $SGLPATH/python 存在
cd "$KERNELPATH"
mkdir -p dist && rm -f dist/*
python setup.py bdist_wheel
# 必须存在 dist/sglang_kernel*.whl，否则构建失败
pip install --force-reinstall dist/sglang_kernel* --no-deps
cd "$SGLPATH"
pip install -e "python[all]" --no-deps -v --no-build-isolation
python -c "import sgl_kernel; print(dir(sgl_kernel))"
```

`--python-executable /abs/python` 被指定时，wheel 构建、wheel 校验、导入验证都使用该解释器，安装使用其 `-m pip`；不指定则保留 `python`/`pip`，但可能因 shell 默认 PATH 把产物装到另一环境（`maca-sglang-build.md:35-37`）。

`sglang-kernel-build-verify/scripts/kernel_build.py` 是另一条容器化执行器：同一组 flags 创建/启动容器（`ensure_image` 按 `never/missing/always` 决定是否 `docker login --username ... --password-stdin` 与 `docker pull`），`docker exec` 内先在 `build_command` 中设置 pip `global.index`、`global.index-url`、`install.trusted-host`（默认值为节点内网镜像，参数可覆盖，正文省略主机名），再导出 `CUCC_TARGETS` 执行与固定流程相同的 wheel/SGLang 安装；`mode=package` 只做 SGLang editable 安装（`kernel_build.py:162-215`、`502-506`）。脚本还提供 `submit`/`status` 后台任务控制文件（pid/rc/driver.log）与返回码约定（PASS 0、FAIL 1、NOT_SUBMITTED 3、NEEDS_AGENT 10）。

## 容器运行设备注入与默认环境变量

`metax-container-exec/scripts/container_exec.py` 与 `kernel_build.py` 使用相同的 `DOCKER_RUN_FLAGS`（`container_exec.py:14-39`、`kernel_build.py:15-40`）。以下仅转录来源脚本的 flags 以解释其含义与风险，不是可直接复制执行的推荐命令：

```text
--device=/dev/dri --device=/dev/mxcd --device=/dev/infiniband --device=/dev/mem
--group-add video --network=host
--security-opt seccomp=unconfined --security-opt apparmor=unconfined
--privileged=true --shm-size 100gb --ulimit memlock=-1
-v /usr/local/:/usr/local/ -v /home/:/home/ -v /mnt/:/mnt/ -v /data/:/data/
```

容器以 `docker run -dit --name <name> <flags> <image> /bin/bash` 创建；`docker exec` 时注入 `FEATURE_MERGE_IN_CONTAINER=1` 以及默认运行时环境变量（宿主同名变量可覆盖，值非空才传 `-e`）：`MACA_SMALL_PAGESIZE_ENABLE=1`、`TRITON_ENABLE_MACA_CHAIN_DOT_OPT=1`、`TRITON_ENABLE_MACA_OPT_MOVE_DOT_OPERANDS_OUT_LOOP=1`、`MACA_QUEUE_SCHEDULE_POLICY=1`、`PYTORCH_ENABLE_PG_HIGH_PRIORITY_STREAM=1`（`container_exec.py:40-46,122-131`）。`--recreate` 会停止并删除同名容器，具破坏性，执行前应确认容器名与数据；`docker_login` 仅在提供用户名和密码且需要拉取时调用 `docker login --username <u> --password-stdin`，凭据不应出现在命令行或日志。

**边界**：这些是工作流辅助脚本的约定，不是硬件最小必需集合；`--privileged=true` 给容器接近宿主 root 的能力，seccomp/apparmor unconfined 关闭内核安全约束，`--network=host` 暴露宿主网络，挂载 `/usr/local`、`/home`、`/mnt`、`/data` 暴露可写宿主目录，`/dev/mem` 与 device 映射亦扩大访问面；这些选项只解释含义与风险，不推荐直接照抄执行，应按环境安全要求审查并优先最小权限。唯一明确的设备节点是 `/dev/dri`、`/dev/mxcd`、`/dev/infiniband`、`/dev/mem` 与 video 组。未在目标机执行过容器创建。

## 依赖镜像与安装约定

`python-install/references/source-v1.md:51-75` 记录网络受限时的两类处理：一次性 `pip install ... -i <内网 PyPI simple> --trusted-host <内网 host>`，或永久 `pip config set global.index <legacy> / global.index-url <simple> / install.trusted-host <host>`；apt 将官方源替换为内网镜像地址并对 PPA 使用 `[trusted=yes]`，最后 `apt-get update && apt-get install -y`。`kernel_build.py` 默认把 pip 的三项配置指向同一类内网镜像（`kernel_build.py:502-506`）。正文按要求不写出具体内网主机名。

安装约定与防误用：

- 若需使用已选定的专用 Python 环境，向 `build_sglang.py`/`kernel_build.py` 传 `--python-executable`；脚本使用其 `-m pip`，否则可能按默认 PATH 装到另一环境。
- 仅允许自动执行 `pip install 'numpy<2'` 这一兼容修复；其它依赖问题返回 `NEED_USER`，不得自行升级/降级其它包（`source-v1.md:21,36`）。
- 不创建 Conda/Python 环境、镜像或容器（`build_vllm.py` 可复用既有容器/宿主机）；不启动服务、不下载模型、不执行推理。
- 构建失败保留完整日志并定位首个有效编译错误；不自动删除源码工作目录，只清理 `KERNELPATH/dist/*`。

## 适用范围与反例

- **版本边界**：vLLM 固定流程只对应 0.19.0 文档；SGLang/kernel 流程只对应脚本生成的固定步骤，不是其他版本/型号的兼容性矩阵。脚本不区分 C500/C550/C600-U，且本次没有按 SKU 验证或构建；平台字段只表示 MACA 软件栈通用背景，不构成各型号支持声明。
- **反例**：vllm 与 vLLM-metax ref 不同名却混版本构建；浅克隆后校验 commit 可达性失败；同为 URL 或同为源码目录的非法组合；在目标容器外执行且未指定 `python-executable`；裸 `pip install` 进入 build isolation 并从不可达公网拉依赖；套用不同脚本的 `CUDA_PATH` 默认值；把 `--privileged`/unconfined 当成必须项；将内网镜像主机名复制进公开卡；忽略 `--container` 与 `--repo` 参数而沿用脚本里的示例默认名/路径。
- **证据边界**：本卡只整理源仓脚本与参考文档，未执行构建、容器创建或网络访问；源仓无 Git 元数据。对应版本探测卡见 [MACA 版本探测与依赖证据](maca-version-evidence-and-alignment.md)，SGLang 分支构建说明见 [MACA 构建差异与工具链](../../../inference/sglang/guides/build.md)。

## 相关卡

- [MACA 版本探测与依赖证据](maca-version-evidence-and-alignment.md)
- [mxcc 编译器与 MACA 目标](mxcc.md)
- [MACA 执行模型](../../../metax/hardware/guides/maca-execution-model.md)
- [SGLang 镜像版本与依赖溯源](../../../inference/sglang/guides/image-version-and-dependency-provenance.md)
- [vLLM-MetaX 构建与安装](../../../inference/vllm/guides/build-install.md)
