# ComfyUI-Exp 总览与脚本索引

> 适用范围：编号产线 `01`–`07`；`08`–`11` 作为相邻能力列出。本仓是 ComfyUI 之外的脚本工具箱，不是自定义节点插件。

## 1. 目录职责树

```text
ComfyUI-Exp/
├── run.py / run.bat             统一入口与 Windows 启动器
├── 01_工作流扁平化/             UI/子图工作流 → API prompt、反向 UI 转换、离线拓扑体检
├── 02_调度器sigma分析/          模型 × 调度器 σ 曲线与风险矩阵
├── 03_受控跑测/                 固定变量提交、等待、收图与 append-only 日志
├── 04_结果分析/                 图像指标、相似度与拼版
├── 05_结构改造脚本/             工作流手术、备份、dry-run、verify
├── 06_文档与结论/               两轨共享的结论与方法论文档
├── 07_样例输出与数据/           历史跑测的指标、日志、相似度与审计副本
├── 08_官方模板对齐/             当前工作流与官方模板的 diff 快照
├── 09_Web面板/                  本机浏览器入口，复用 01–04 能力
├── 10_模型家族横评/             同底座权重横评、台账、门禁、趋势与质检
├── 11_版式化文生图/             提示词结构驱动的版式与短篇漫画产线
├── 12_工作流库/                 三族可运行 UI 格式工作流原件副本（minimaxh3 / moss / qwen2.1）
├── tests/                       纯标准库 unittest
└── docs/                        契约、贡献、发布与索引文档
```

## 2. 七条产线的输入输出契约

| 产线 | 输入 | 输出 | 主要副作用 | 失败边界 |
|---|---|---|---|---|
| `01 工作流扁平化` | ComfyUI UI/子图工作流 JSON；可选 overrides | API prompt、应用记录、可选 UI 工作流、拓扑报告 | 仅在你显式指定输出路径时写文件 | 损坏 JSON、悬空引用、环、未知 class 应失败 |
| `02 调度器sigma分析` | ComfyUI Python、模型预设、调度器实现 | stdout、`sigma_model_matrix.json`、`sigma_schedules.json` | 覆盖两个参考 JSON | 缺少 `comfy.*` 或模型类时退出；不应静默换模型采样类 |
| `03 受控跑测` | 工作流、固定提示词/种子、组合表 | ComfyUI 输出图、仓库外副本、JSONL 唯一事实源与 JSON 合并视图 | 提交 `/prompt`、创建目录、复制图片、追加日志 | 服务死亡、提交拒绝、执行错误、超时、无输出都必须记录并返回非零 |
| `04 结果分析` | 已落盘 PNG 目录 | 指标 JSON、相似度 JSON、拼版图 | 写分析与拼版产物 | 空目录、缺基线、损坏图片应明确报错 |
| `05 结构改造` | 当前/官方工作流、节点指纹配置 | 备份、改造后的工作流、manifest、verify 结果 | 修改工作流文件；默认生成备份 | 先 dry-run；换工作流必须重写 CONFIG；verify 失败不交付 |
| `06 文档与结论` | 实拍、离线计算、源码证据 | Markdown 结论与方法论 | 改文档 | 结论必须带证据等级；社区经验不能升级为实拍 |
| `07 样例输出与数据` | `03/04/10` 的历史产物 | 指标、日志、相似度、脱敏台账等审计副本 | 当前目录按历史参考数据维护 | 当前没有 API/UI 工作流；拓扑扫描必须 `INVALID_EMPTY`，不能报 PASS |

## 3. 关键入口与脚本

| 入口 | 脚本 | 用途 |
|---|---|---|
| `run.py list` | `run.py` | 列出统一子命令 |
| `run.py flatten <wf>` | `01_工作流扁平化/flatten.py` | 子图工作流扁平化 |
| `workflow_lint.py` | `01_工作流扁平化/workflow_lint.py` | API/UI 拓扑校验、JSON 报告、结构基线与差异 |
| `derive_api.py` | `01_工作流扁平化/derive_api.py` | 开关折叠、不可达裁剪、`/object_info` 契约校验 |
| `api_to_ui.py` | `01_工作流扁平化/api_to_ui.py` | API prompt 反向转换 UI 工作流 |
| `run.py sigma` | `02_调度器sigma分析/sigma_matrix.py` | 多模型调度器风险矩阵 |
| `sigma_report.py` | `02_调度器sigma分析/sigma_report.py` | 单模型 σ 曲线诊断 |
| `run.py unify` | `03_受控跑测/unify_prompt_seed.py` | 统一提示词与种子，默认 dry-run |
| `run.py models` | `03_受控跑测/run_models.py` | 跨模型受控跑测 |
| `run_combos.py` | `03_受控跑测/run_combos.py` | 单模型采样器 × 调度器矩阵 |
| `run.py analyze` | `04_结果分析/analyze_models.py` | 跨模型指标与拼版 |
| `run.py panel` | `09_Web面板/panel.py` | 本机 Web 面板 |
| `run.py full` | `run.py` | 默认零 ComfyUI 提交的串联入口；仍会写分析产物 |
| `run.py fgate/fverify` | `10_模型家族横评/lib_inventory_gate.py`、`lib_ledger_verify.py` | 库存漂移与台账对账 |
| `run.py lay/layrun` | `11_版式化文生图/gen_types.py`、`layout_runner.py` | 版式化文生图 |

## 4. 构建、运行与测试命令

本仓没有传统编译构建步骤；Python 脚本直接运行。

```bat
:: 语法检查
python -m compileall -q .

:: 列出入口
python run.py list

:: 离线 σ 分析（需 ComfyUI 自带 Python）
python run.py sigma

:: 受控跑测（先 dry-run，确认后才 --apply）
python run.py unify --dry-run
python run.py unify --apply
python run.py models

:: 结果分析
python run.py analyze

:: 工作流拓扑体检与结构回归
python -X utf8 "01_工作流扁平化/workflow_lint.py" "05_结构改造脚本/sample_workflow_minimal.json"
python -X utf8 "01_工作流扁平化/workflow_lint.py" "07_样例输出与数据" --report "workflow_structure_07.json"
python -X utf8 "01_工作流扁平化/workflow_lint.py" <工作流目录> --write-baseline workflow_structure_baseline.json
python -X utf8 "01_工作流扁平化/workflow_lint.py" <工作流目录> --baseline workflow_structure_baseline.json

:: 最小验证
python -X utf8 -m unittest discover -s tests -v
python "05_结构改造脚本/verify_upgrade.py" --selftest
python "10_模型家族横评/lib_ledger_verify.py" --selftest
```

## 5. 运行边界

- ComfyUI 默认只访问 `127.0.0.1:8188`；Web 面板只绑定 `127.0.0.1:8189`。
- `03` 的 JSONL 是唯一事实源，JSON 是可由 JSONL 重建的合并视图。
- `05` 是强依赖本机节点指纹的手术脚本；换工作流必须重写配置并先在样本目录演练。
- `07` 是历史审计副本，不是活数据；复算以 `03/04/10` 脚本为准。
- 本索引不替代各轨 README、`06_文档与结论/` 与 `docs/agent-contract.md`。
