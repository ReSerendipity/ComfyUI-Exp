# MiniMax-H3 选型结论（总报告）

> 项目：AI 漫剧用底模选型 · 平台：ComfyUI 0.46.0 / RTX 5070 Ti Laptop（可用显存 11.91GB）
> 日期：2026-12-05 ～ 12-06 ｜ 方法：控制变量（固定 TE/VAE/提示词/档位，仅换目标变量）

## 一、结论

**主力底模：M3 `Sulphur3_10ErosMax_SingularityV2_TriPRISM_TurboFusion_realism_int8_convrot`**
**备选：M2 `Minimax-h3_Singularity_ref2va_Pruned_v1.3_int8`（A/B 双跑保留）｜ M1 XUELUO 备查**

依据：全部六轮实验中 M3 与 M2 速度同档（均显著快于 M1）；画面信息量与人物占比最大、长镜头与风格化下稳定，符合"写实丰满"的漫剧取向。

| 模型 | 定位 | t2v 裸测 | r2v | 压力场景(A/B) | 一句话画像 |
|---|---|---|---|---|---|
| **M3 TriPrism** | 写实 merge + Turbo | 295s | **570.7s** | 590.9 / 1063.1s | 细节最丰富、人物最突出、最均衡 ✅主力 |
| M2 Singularity | ref2va 通用特调 | **214s** | 585.7s | 580.8 / 1052.2s | 街景密度高、速度同级最快、日系清淡备选 |
| M1 XUELUO | ref2va 参考图向（原有） | 279s | 661.0s | 610.9 / 1151.5s | 最含蓄、各链路最慢 |

## 二、实验矩阵（全部完成 25 片，零执行失败*）

| 阶段 | 链路 | 变量 | 规模 | 结果要点 |
|---|---|---|---|---|
| 一 · pilot | t2v | DiT×seed(×4) | 12 | 三模型均能出片；速度 M2<M1<M3 |
| 二 · 角色一致 | r2v | DiT×{裸,+CS LoRA} | 6 | 角色还原度高；CS LoRA 开销≤10s；排序 M3≈M2<M1 |
| 三A · 风格化 | r2v | DiT×{裸,+anime2D} | 3+3基线 | 风格化生效、角色一致性保持、稳定 |
| 三B1 · embeddings | r2v | M1×{无,kiss,bullet} | 3 | 构图分化显著 → embedding 是有效分镜开关 |
| 三B2 · controlnet | r2v | M1×{+CN} | 挂起 | **adaln 形式不兼容**（curve-basis vs full），见§五 |
| 三C · 压力场景 | r2v | DiT×{双人对话, 8s长镜头} | 6 | 双角色无串味；8s 连续稳定；耗时≈帧数线性 |

\* 曾出现两轮数据问题已闭环：大文件下载静默损坏（SHA256 校验抓出并重下）、ComfyUI 执行器假死（重启解决）。

## 三、推荐生产配置

| 项 | 选择 | 备注 |
|---|---|---|
| 底模 | M3 int8_convrot | 备选 M2；单底模 19.6 GiB |
| TE | qwen3vl_32b_h3_ultra_uncensored_heretic_int8_convrot | 中文/英文均可；勿随意降配小 TE |
| VAE | minimax_h3_video_vae_fp16 + audio_vae_fp32 | 架构绑定，量化版影响极小 |
| 角色一致 | h3_character_swap_v1.5 @1.0 | 会把角色往前推、强化身份 |
| 画风 | anime_anime2d_h3_v1 @1.0（按需） | 与 CS 可叠加，未做组合验证 |
| 分镜控制 | 官方 embeddings 点名（如 `embedding:minimaxh3_bullet_time`） | 有效且廉价 |
| 参数 | res_multistep / simple / 8 步 / CFG 默认 | 全阶段统一，未做 CFG 扫描 |
| 提效备选 | pi-H3 2/4 步蒸馏适配器（Lakonik） | 未在本项目验证 |

## 四、能力边界（做漫剧必须知道）

1. **字幕**：不支持生成字幕，需后期按台本烧录。
2. **语音**：提示词写"talking"会生成人声，但语言/台词**不可控**（ASR 转写为无意义谐音），对白请走后期配音（TTS/真人）。
3. **画面文字**：招牌/店招会渲染伪文字（汉字型/拉丁型随机），需要准确文字须留白或后期合成。
4. **姿势控制**：fun controlnet union 2.0 与当前特调底模 adaln 形式不兼容（curve-basis width8 vs full width2688）；替代方案是多参考图工作流（multiframe_reference）。
5. **音频**：环境音/氛围声达标，语义人声不达标。

## 五、已知问题清单

| 问题 | 状态 | 处理 |
|---|---|---|
| hf-mirror 大文件静默损坏 | 已解决 | 重下 + SHA256 逐一校验；后续凡大文件必校验 |
| ComfyUI 执行器假死（GPU 0%、队列冻结） | 已解决 | 重启；排查看 GPU 利用率与 history |
| controlnet 2.0 adaln 不兼容 | 挂起 | 需转换 controlnet 或换 curve-basis 底模 |
| LoRA 与工作流自带 turbo LoRA 冲突 | 已规避 | 裸组时移除 t145 节点 |
| H3 Community License | 须知 | 排除美/欧/英/韩，商用条款另计 |

## 六、产物索引

- 计划与执行记录：[MiniMax-H3-底模对照测试计划.md](./MiniMax-H3-底模对照测试计划.md)
- 报告页：[pilot](../07_样例输出与数据/minimax_h3_ab/MiniMax-H3-AB-pilot-report.html) · [二](../07_样例输出与数据/minimax_h3_ab/MiniMax-H3-S2-report.html) · [三A](../07_样例输出与数据/minimax_h3_ab/MiniMax-H3-S3-report.html) · [三B1](../07_样例输出与数据/minimax_h3_ab/MiniMax-H3-S4-embeddings-report.html) · [三C](../07_样例输出与数据/minimax_h3_ab/MiniMax-H3-S6-pressure-report.html) · [导航首页](../07_样例输出与数据/minimax_h3_ab/MiniMax-H3-AB-index.html)
- 视频归档：`test_runs/`（2026-12-05-pilot / 12-05-s2 / 12-06-s3 / 12-06-s4 / 12-06-s6）
- 原始日志：`_pilot_log.jsonl`、`_pilot_s2/s3/s4/s5/s6_log.jsonl`

## 七、方法学与局限

- 所有对比均控制单一变量（DiT 或 LoRA 或用例），种子固定（1111119 主，pilot 用 4 个）。
- 画质评估基于抽帧静评 + 目测，非逐帧/非全量；动态质量（闪烁、畸变）以抽样为准。
- 结论外推需谨慎：样本集中在 5~8s、1344×768、单/双角色；更长时长、更复杂群戏未覆盖。
