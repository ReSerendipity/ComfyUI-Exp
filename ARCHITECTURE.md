# 架构 — ComfyUI-Exp

> 治理定位：`delivery=tool`、`lifecycle=active`（`governance/desired-state.json`）。
> 本文按 2027-01-01 的目录结构复核；数据流与边界须由维护者在实现变更时同步复核。

## 1. 定位

**ComfyUI 采样器/调度器受控实验 + 工作流结构改造工具箱**：围绕一台本机 ComfyUI 的脚本集合（不是 ComfyUI 自定义节点，不装进 `custom_nodes/`）。入口在根级 `run.py` / `run.bat` / `start.bat`，业务按编号轨道分目录：参数实验轨 `01_工作流扁平化/` → `02_调度器sigma分析/` → `03_受控跑测/` → `04_结果分析/`（样张与数据在 `07_样例输出与数据/`），结构改造轨 `05_结构改造脚本/` + `08_官方模板对齐/`，共享结论内核在 `06_文档与结论/`，浏览器入口在 `09_Web面板/`，独立横评轨在 `10_模型家族横评/` 与 `11_版式化文生图/`，工作流原件库在 `12_工作流库/`。

## 2. 组件与依赖方向

| 组件 | 目录 | 职责 | 代表文件 |
|---|---|---|---|
| 总入口 | `/`（根级） | 子命令分发、环境变量与公共入口 | `run.py`, `run.bat`, `start.bat`, `requirements-lock.txt` |
| `01_工作流扁平化` | `01_工作流扁平化/` | 子图容器压平成可提交 API prompt、反向还原与结构 lint | `01_工作流扁平化/README.md`, `01_工作流扁平化/api_to_ui.py`, `01_工作流扁平化/build_prompt.py` |
| `02_调度器sigma分析` | `02_调度器sigma分析/` | 不跑图，离线 σ 风险矩阵与调度器适配判定 | `02_调度器sigma分析/README.md`, `02_调度器sigma分析/sigma_matrix.py`, `02_调度器sigma分析/sigma_model_matrix.json` |
| `03_受控跑测` | `03_受控跑测/` | 控制变量跑测、参数矩阵、视频时长档位与显存降档 | `03_受控跑测/README.md`, `03_受控跑测/adapters.json`, `03_受控跑测/cfg_probe.py` |
| `04_结果分析` | `04_结果分析/` | 客观指标、相似度与拼版结论 | `04_结果分析/README.md`, `04_结果分析/analyze_models.py`, `04_结果分析/focus_sheet.py` |
| `05_结构改造脚本` | `05_结构改造脚本/` | 备份 → 官方模板对齐 → 加槽位 → verify | `05_结构改造脚本/README.md`, `05_结构改造脚本/add_flux2_8.py`, `05_结构改造脚本/add_ref_images.py` |
| `06_文档与结论` | `06_文档与结论/` | 两轨共享结论内核（采样器/调度器主文档等） | `06_文档与结论/README.md`, `06_文档与结论/调度器名称.md`, `06_文档与结论/采样器和调度器的组合推荐.md` |
| `07_样例输出与数据` | `07_样例输出与数据/` | 样张、指标/相似度日志与可复算数据 | `07_样例输出与数据/README.md`, `07_样例输出与数据/cfg_probe_log.json`, `07_样例输出与数据/family_bench_20261006/README.md` |
| `08_官方模板对齐` | `08_官方模板对齐/` | 当前工作流 vs 官方模板的 diff 快照（11 份） | `08_官方模板对齐/README.md`, `08_官方模板对齐/Qwen_image_2_1_t2i.json.diff.md`, `08_官方模板对齐/Flux.2_Klein-9B-Distilled.json.diff.md` |
| `09_Web面板` | `09_Web面板/` | 纯标准库浏览器面板（端口 8189，四页覆盖参数轨） | `09_Web面板/README.md`, `09_Web面板/index.html`, `09_Web面板/panel.py` |
| `10_模型家族横评` | `10_模型家族横评/` | 同底座换权重的单变量横评、台账与门禁 | `10_模型家族横评/README.md`, `10_模型家族横评/analyze_family.py`, `10_模型家族横评/bench_family.py` |
| `11_版式化文生图` | `11_版式化文生图/` | 版式化 T2I：版式骨架、API 驱动与样张 | `11_版式化文生图/README.md`, `11_版式化文生图/ab_matrix.html`, `11_版式化文生图/build_ab.py` |
| `12_工作流库` | `12_工作流库/` | 三族模型可运行 UI 工作流原件副本 | `12_工作流库/README.md`, `12_工作流库/minimaxh3/video_minimax_h3_t2v.json`, `12_工作流库/moss/image_moss_image_color_depth_control.json` |
| `99_归档` | `99_归档/` | 合并前旧文档与去重副本（历史，仅追溯） | `99_归档/README.md`, `99_归档/02_经验文档-重复副本-已去重-20260924/调度器名称.md` |
| 项目归档 | `_archive/` | 项目级归档索引 | `_archive/INDEX.md` |
| `docs` | `docs/` | 治理/贡献/发布/脚本索引与 Agent 契约 | `docs/INDEX.md`, `docs/CONTRIBUTING.md`, `docs/agent-contract.md`, `docs/SCRIPT_INDEX.md` |
| `tests` | `tests/` | 纯标准库 unittest（CI Gate ⑦） | `tests/test_flatten.py`, `tests/test_logutil.py`, `tests/test_panel_api.py` |
| `.github` | `.github/` | CI/Secret 扫描/发布/自动合并工作流与仓库配置 | `.github/workflows/ci.yml`, `.github/workflows/gitleaks.yml`, `.github/workflows/release.yml`, `.github/CODEOWNERS` |
| `local` | `local/` | 本地维护层；仅两份台账入库 | `local/agents/GOTCHAS.md`, `local/agents/REVISION_LOG.md` |

依赖方向（由 `.github/workflows/ci.yml` 的 Gate ⑥ 强制）：`01` / `02` / `04` / `05` / 根入口不得跨轨 import；`03_受控跑测/` 只准 import `01_工作流扁平化/`；`09_Web面板/` 只准 import `01`、`02`（`03` 轨走子进程）；`10_模型家族横评/` 只准 import `01`；同轨互 import 放行，`tests/` 豁免。反向引用不允许。

## 3. 数据流

`12_工作流库/` 的 UI 工作流原件 → `01_工作流扁平化/` 压平成 API prompt → `02_调度器sigma分析/` 离线 σ 风险筛（不跑图）→ `03_受控跑测/` 提交本机 ComfyUI 并把日志/样张落到 `07_样例输出与数据/` → `04_结果分析/` 计算客观指标与拼版；`09_Web面板/panel.py` 用四个页面把 ①–④ 串起来。结构改造轨由 `05_结构改造脚本/` 读取 `08_官方模板对齐/` 的对照快照，对工作流做备份 → 对齐 → 加槽位 → verify。独立横评轨为 `10_模型家族横评/`（同底座换权重）与 `11_版式化文生图/`（版式化 T2I）。

## 4. 外部依赖

| 依赖 | 用途 | 不可用时 |
|---|---|---|
| 本机 ComfyUI（`127.0.0.1:8188`，`comfy.*` 模块） | 工作流执行宿主；σ 计算需要 `comfy.model_sampling` / `comfy.samplers` | `02_调度器sigma分析/` 离线 σ 与 `09_Web面板/` 的 ①② 页可离线；`03_受控跑测/` 无法跑图 |
| Python 3.11+ 与 `requirements-lock.txt`（numpy 2.3.5 / Pillow 13.0.0） | 01–04、09–11 等脚本运行时；CI 用 3.11 | 脚本无法执行；锁文件解析与 SCA 由 `.github/workflows/ci.yml` 检查 |
| git | CI Gate ⑤/⑥ 用 `git ls-files` 枚举 tracked 源文件 | 门禁解析到 0 文件即判失败 |
| GitHub Actions + gitleaks | `.github/workflows/ci.yml`、`gitleaks.yml`、`release.yml`、`automerge.yml` 远端检查 | 无远端门禁；本地可跑 `tests/` 与各脚本 `--selftest` |
| ffmpeg（可选） | `10_模型家族横评/lib_video_qc.py` 的时域/音轨质检 | 质检降级 SKIP，不判失败 |

## 5. 边界与非目标

- 不做长期在线服务；`09_Web面板/` 只绑定 `127.0.0.1:8189`，不对外网开放，离线即可完成主要工作。
- 不引入与工具体积不匹配的重型运行时；`09_Web面板/` 零第三方依赖（标准库 `http.server`），第三方运行时仅 `requirements-lock.txt` 中的 numpy / Pillow。
- 不入库：密钥 / token / 口令 / 连接串、本机绝对路径、`local/` 与 `AGENTS.md`、构建产物。
- 治理正文只在 `ReSerendipity/.github/governance`，本仓不复制规则正文。

## 6. 变更影响面

| 改什么 | 必须同步 | 由谁校验 |
|---|---|---|
| 目录结构 / 入口（`run.py`、`01_…`–`12_…`） | 本文「组件与依赖方向」与「数据流」、`docs/SCRIPT_INDEX.md` | 维护者 |
| CI 与门禁（`.github/workflows/ci.yml`） | 本仓 `README.md` 的测试命令；治理仓 §20 远端载体口径 | `audit-drift.py` |
| 依赖清单（`requirements-lock.txt`） | 锁文件与 `.github/dependabot.yml` 的生态段 | Dependabot / `lock-consistency` |
| README 展示图（`docs/assets/`） | §8.1 真实性红线（图必须来自真实运行） | 治理仓 `readme-image-provenance` |
