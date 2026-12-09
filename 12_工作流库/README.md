# 12_工作流库 · 现役工作流原件副本

本目录存放三族模型**可直接导入 ComfyUI 运行的 UI 格式工作流原件副本**（`nodes` / `links` 结构，非 API 格式）。

与相邻目录的职责区分：

| 目录 | 内容性质 | 是否可现役运行 |
|---|---|---|
| `08_官方模板对齐/` | 与官方模板的 diff 快照（`.diff.md`） | 否，对照物 |
| `05_结构改造脚本/` | 改造流水线的 CONFIG 指纹与脚本 | 否，改造工具 |
| **`12_工作流库/`** | **模型官方/现役工作流 JSON 原件** | **是，直接导入即用** |

`08` 是「差异快照」，本目录是「原件本体」——当外部原件路径不可达时，这里可作为可运行的兜底来源，而不再只有不可运行的 diff 文本。

## 目录树

```
12_工作流库/
├── README.md
├── minimaxh3/   15 个  · MiniMax H3 云端 API 节点（视频 / 图像）
├── moss/         6 个  · MOSS-Image 本地推理
└── qwen2.1/      5 个  · Qwen-Image 2.1 本地推理
```

## minimaxh3（15）

纯 API 节点工作流，不加载本地权重，调用云端服务，输出 `SaveVideo` / `SaveImage`。需预先配置 API 凭据节点。

| 文件 | 节点 | 用途 |
|---|---|---|
| `api_minimax_h3_t2v.json` | 2 | 文生视频 |
| `api_minimax_h3_r2v.json` | 3 | 参考图生视频 |
| `api_minimax_h3_flf2v.json` | 4 | 首尾帧生视频 |
| `api_minimax_h3_image_t2i.json` | 2 | 文生图 |
| `api_minimax_h3_image_image_edit.json` | 4 | 图像编辑 |
| `api_minimax_h3_max_t2v.json` | 13 | Max · 文生视频 |
| `api_minimax_h3_max_i2v.json` | 15 | Max · 图生视频 |
| `api_minimax_h3_max_flf2v.json` | 16 | Max · 首尾帧生视频 |
| `api_minimax_h3_max_r2v.json` | 15 | Max · 参考图生视频 |
| `api_minimax_h3_max_lipsync.json` | 5 | Max · 对口型 |
| `api_minimax_h3_max_recast.json` | 5 | Max · 角色替换 |
| `api_minimax_h3_max_reframe.json` | 4 | Max · 画面重构 |
| `api_minimax_h3_max_camera_control.json` | 7 | Max · 运镜控制 |
| `api_minimax_h3_max_turbo_t2v.json` | 13 | Max Turbo · 文生视频 |
| `api_minimax_h3_max_turbo_i2v.json` | 15 | Max Turbo · 图生视频 |

## moss（6）

MOSS-Image 本地推理，主链路为 `UNETLoader` + `CLIPLoader(qwen3.5_9b)` + `VAELoader(flux2-vae)` + `SamplerCustom`。量化版走 `int8_convrot` / `w4a8_gptq`，bf16 版为全精度对照。

| 文件 | 节点 | 用途 | 关键权重 |
|---|---|---|---|
| `image_moss_image_t2i.json` | 6 | SFT 文生图 | `moss_image_sft_int8_convrot` + SFT LoRA(blocks 21–49, rank 512) |
| `image_moss_image_t2i_bboxes.json` | 10 | SFT 文生图 + bbox 布局控制 | 同上 |
| `image_moss_image_base_t2i.json` | 6 | Base 文生图 | `moss_image_base_int8_convrot` + SFT LoRA |
| `image_moss_image_base_t2i_bboxes.json` | 10 | Base 文生图 + bbox 布局控制 | 同上 |
| `image_moss_image_edit.json` | 17 | 图像编辑 | `moss_image_sft` + `moss_image_edit_lora_rank_64_bf16` |
| `image_moss_image_color_depth_control.json` | 25 | 照片转色彩/深度控制 | `moss_image_color_depth_control` + `moge_3_vitg/vitl` 深度估计 |

## qwen2.1（5）

Qwen-Image 2.1 本地推理，主链路 `qwen_image_2.1` + `qwen3vl_8b` 文本编码 + `qwen_image_2.1_vae`。带 Prompt Enhancer 节点的工作流额外依赖 `qwen3.5_9b_qwen_image_2.1_pe_t2i/i2i`。

| 文件 | 节点 | 用途 | 关键权重 |
|---|---|---|---|
| `image_qwen_image_2_1_t2i.json` | 6 | 文生图（含提示词增强） | `qwen_image_2.1_int8_convrot` + `pe_t2i` |
| `image_qwen_image_2_1_image_edit.json` | 8 | 图像编辑（含提示词增强） | `qwen_image_2.1_int8_convrot` + `pe_i2i` |
| `image_qwen_image_2_1_turbo_t2i.json` | 6 | Turbo 文生图 | `qwen_image_2.1_turbo_int8_convrot` |
| `image_qwen_image_2_1_turbo_image_edit.json` | 7 | Turbo 图像编辑 | `qwen_image_2.1_turbo_int8_convrot` + `pe_i2i` |
| `image_qwen_image_2_1_background_removal.json` | 6 | 背景移除 | `qwen_image_2.1_int8_convrot` |

## 使用约定

- **导入**：ComfyUI 界面直接拖入 JSON。工作流内引用的是权重**文件名**，不含本机绝对路径，换机器只需保证 `models/` 下同名权重就位。
- **公开仓红线**：本目录全部文件已通过 `.py/.json/.md` 本机绝对路径与凭据形状扫描，符合 CI Gate ⑤。
- **不新增 `99_归档/` 副本**：旧版本靠 git 历史追溯，不再落 `.bak` 文件。
- **新增工作流归位**：按模型族放入对应子目录，并同步更新本 README 的表格；族目录尚无则新建并登记。
