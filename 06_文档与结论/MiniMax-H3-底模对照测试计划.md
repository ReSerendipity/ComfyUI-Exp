# MiniMax-H3 底模对照测试计划（控制变量法）

> 版本：v1 ｜ 日期：2026-12-05 ｜ 目标：为 AI 漫剧制作选出主力底模与配套参数

## 1. 目的

在**同一批真实漫剧镜头**上，用控制变量法对比以下候选底模，得出可复现的结论：

| 编号 | 底模 | 定位 |
|---|---|---|
| M1 | `minimax_h3_ref2va_XUELUO_int8_convrot`（现有） | ref2va 特调，参考图一致性向 |
| M2 | `Minimax-h3_Singularity_ref2va_Pruned_v1.3_int8`（新） | ref2va 通用画质/中英文理解增强 |
| M3 | `Sulphur3_..._TriPRISM_TurboFusion_realism_int8_convrot`（新） | 写实 merge + 8 步 Turbo 加速 |
| M0 | `10Eros_Max_h3_TURBO-hybrid_beta5_int8`（现有） | 对照基准（偏速度/hybrid） |

## 2. 控制变量设计

### 2.1 全程固定（所有组一致）
- **TE**：`qwen3vl_32b_h3_ultra_uncensored_heretic_int8_convrot.safetensors`
- **VAE**：`minimax_h3_video_vae_fp16.safetensors`
- **提示词**：同一套（含正向/负向）
- **参考图**：同一张 AI 娘立绘（角色一致性测试用）
- **分辨率/帧率/时长**：统一（默认 768p，16+1 帧级别，先以最短时长压成本）
- **采样器/调度器**：统一（res_multistep / beta，按各模型推荐值微调时须单独标注）
- **种子**：每个镜头固定 4 个种子 `[1001,1002,1003,1004]`，逐组复用
- **LoRA**：阶段一全部关闭；阶段二全部使用同一组合
- **其他**：关闭无关 embedding / controlnet（阶段三再单独测）

### 2.2 唯一变量
**仅底模**。一次只更换一个组件，其余保持不变，确保差异可归因。

### 2.3 允许的例外（需记录）
- M3 自带 TurboFusion 蒸馏，若官方推荐步数与 M1/M2 不同，按"各自推荐步数"与"统一 28 步"两种条件各跑一轮，分别记录，用于区分「模型差异」与「步数差异」。

## 3. 测试镜头集（每模型 × 每镜头 × 4 种子）

| 用例 | 类型 | 考察点 |
|---|---|---|
| C1 | 对话正反打：双人半身，视线交流 | 角色一致性、多人关系 |
| C2 | 单人动作：转身/伸手等明确动作 | 运动合理性、物理 |
| C3 | 大景别运动：全景行走/环境移动 | 构图稳定、场景一致性 |
| C4 | 面部特写：表情变化 | 细节、伪影控制 |
| C5 | 风格化镜头：强氛围（雨/光效） | 画风上限、氛围渲染 |

- 第一阶段：C1–C4（核心能力）；第二阶段加入 C5 与 LoRA 组合。

## 4. 执行方式

1. **ComfyUI API 模式**（端口 8188）：批量提交工作流，无需人工守屏。
2. **目录归档**：`test_runs/2026-12-05/<模型>/<用例>/seed_<n>/`（视频 + 元数据 json + 缩略图）。
3. **元数据**：记录底模名、LoRA 列表及强度、步数、CFG、种子、耗时、报错。
4. **评分表**：`评分表.csv`，每人（或单人按量表）对每个维度 1–5 分 + 可用/不可用标记。

## 5. 评价维度（每片段）

| 维度 | 说明 | 权重 |
|---|---|---|
| 角色一致性 | 与参考图相似度、跨镜头稳定性 | ★★★ |
| 运动/物理 | 动作合理、无畸变闪烁 | ★★★ |
| 指令遵循 | 分镜元素命中率、时序正确 | ★★ |
| 画质 | 清晰度、伪影、色彩 | ★★ |
| 出稿率 | 4 种子中可直接用的比例 | ★★ |
| 速度 | 单片段耗时（影响量产） | ★ |

## 6. 阶段安排

- **阶段一 · 裸测基线**：M1/M2/M3 × C1–C4 × 4 种子 = 48 片段（不含 M0；M0 视情况抽查）
- **阶段二 · 叠加 LoRA**：主力候选 + `h3_character_swap_v1.5` + `anime_anime2d` + `pose-transfer`，验证组合表现
- **阶段三 · 专项**：embeddings（kiss_camera 等）与 controlnet 2.0 单独增量测试

## 7. 产出

- `评分表.csv`（原始数据）
- `对照报告.md`：结论 + 每个模型的适用方向 + 推荐工作流参数
- 归档视频（可选保留/清理）

## 8. 风险与前置条件

- GPU 显存/时长预算：48+ 片段需评估总时长，必要时分批
- ComfyUI 需处于 API 可访问状态
- 参考图素材需确认（AI-Girls-Assets 中选哪张）
- 特调底模 license 仅限非商用地区/条款允许范围

## 9. 执行记录（2026-12-06）

- **管线复用**：直接挂到 toolbox 的 `run_durations.py` 引擎（adapter `minimax_h3_t2v`），不改动仓库代码；pilot 脚本放在工作区 `_pilot_h3_ab.py`。
- **固定项**：TE=`qwen3vl_32b_h3_ultra_uncensored_heretic_int8_convrot`、VAE=video_fp16+audio_fp32、combo=`5s_1344x768`（124 帧）、提示词（雨夜街头回眸，英文，含运镜/声音）、工作流链路（fl2v_turbo_4step@1.0 + realism@0.6，各组相同）。
- **变量**：DiT = {M1 XUELUO, M2 Singularity v1.3 pruned int8, M3 TriPrism-TurboFusion}；seed = {1111119, 1111120, 1111121, 1111122}（seed 注入点：节点 1015 `RandomNoise.noise_seed`）。
- **冒烟**：M1 × 1111119 成功，341 秒，产物 `test_runs/2026-12-05-pilot/M1_XUELUO/seed_1111119/`。
- **全量**：12 组已启动（独立进程），日志 `_pilot_log.jsonl`，ETA ≈ 70 分钟。
- **修复记录**：首轮 M2/M3 提交后 10s 内报 `json.loads` 空 conf / safetensors 解析段错误。经 paths-info + SHA256 逐一校验，确认这两个大文件（以及 controlnet）在下载时发生**静默数据损坏**（字节数正确、内容错误）。已全部重下并逐文件哈希校验通过后替换；LoRA×4、embeddings×10 复核完好。
- **pilot 结果（13 片段，5s@1344×768，124 帧）**：三模型各 4 种子全部出片、零执行错误。单片的平均耗时：M1 XUELUO ≈ 291s，M2 Singularity ≈ 214s（最快），M3 TriPrism ≈ 295s。
- **归档**：`test_runs/2026-12-05-pilot/<模型>/seed_<n>/`（13 支 mp4）；逐条元数据 `_pilot_log.jsonl`。

## 10. 阶段二执行方案（2026-12-06）

- **链路**：r2v 参考图→视频（复用 toolbox `12_工作流库/minimaxh3/video_minimax_h3_r2v.json`；在 pilot 脚本内联适配器，未改动仓库）。
- **固定项**：TE=Qwen3VL-32B Heretic INT8；VAE=video_fp16+audio_fp32；5s_1344×768（124 帧）；8 步 res_multistep/simple；参考图=`minimax_front.png`（AI-Girls-Assets 的 MiniMax 娘立绘，同时置于 `<Picture 1>`/`<Picture 2>`）；提示词=雨夜街头回眸·anime film style（引用 `<Picture 1>`）。
- **变量**：DiT={M1, M2, M3} × 配置={C1 裸 ref2va, C2 +h3_character_swap_v1.5@1.0} × seed=1111119 → **6 片**。
- **注入实现要点**：flatten 输出键为 `t<原id>`；`build_api` 的 overrides 需 **int 原始 ID**；采样链经 `t126.guider.model` 切换到 `t145.LoraLoaderModelOnly`（裸组直连 `t127`）。
- **说明**：姿势迁移 LoRA 属图像链路（H3-Image 出图用），不在本阶段视频链路内；anime2D 风格化留待下一轮叠加。
- **阶段二结果（6/6 全部出片）**：M1 660.9 / 661.1s（裸/+CS），M2 580.7 / 590.7s，M3 570.7 / 570.6s。r2v 链路排序 M3≈M2 &lt; M1（与 t2v 的 M2&lt;M1&lt;M3 不同）；角色替换 LoRA 额外开销 ≤10s。归档 `test_runs/2026-12-05-s2/`，日志 `_pilot_s2_log.jsonl`，报告页 `MiniMax-H3-S2-report.html`。

## 11. 阶段三A · anime2D 风格化对照（2026-12-06）

- **设置**：沿用阶段二链路，仅把 LoRA 换为 `anime_anime2d_h3_v1_anime2d_h3_v1.safetensors@1.0`；裸组基线复用阶段二 C1（同配置）。变量 = DiT × {裸, +anime2D} × seed 1111119；本轮实跑 3 片增量。
- **事件**：首次启动时首片导致 ComfyUI 执行器卡死（GPU 0%、history 空白、队列不推进，连带堵塞用户的海报批次任务），重启 ComfyUI 后恢复正常（判断为执行器状态问题，非 LoRA 本身报错）。
- **结果（3/3 成功）**：M1 601.2s，M2 490.6s，M3 490.7s。抽帧审查：三组均明显风格化（赛璐璐/平面化）、角色一致性保持、首末帧稳定；招牌伪文字依旧。
- 归档 `test_runs/2026-12-06-s3/`，日志 `_pilot_s3_log.jsonl`，报告页 `MiniMax-H3-S3-report.html`。

## 12. 阶段三B · 分镜控制专项（2026-12-06）

- **B1 embeddings 对照（已完成）**：M1 × {无, kiss_camera, bullet_time} × seed 1111119 = 3 片（570.7 / 590.8 / 620.8s）。抽帧审查：三者构图差异显著（E0 近景 / E1 大远景 / E2 全景+人群环绕），官方 embedding 是**有效的构图/运镜控制手段**；与底模关系小。归档 `test_runs/2026-12-06-s4/`。
- **B2 fun controlnet union 2.0（受阻，原因明确）**：链路已打通（ModelPatchLoader 加载 patch → MiniMaxH3FunControlNetApply 挂到采样模型；`VHS_LoadVideoPath` 输出 IMAGE 帧作 control_video）。执行时报 **adaln 形式不匹配**：controlnet 为 curve-basis（width 8），而手头三个特调底模均为 full timestep embedding（width 2688）。需要将 controlnet 转换成与底模一致的形式、或改用 curve-basis 底模才能继续——本项挂起，不计入结论。
- 技术记录：原生 `LoadVideo` 扫描目录不含用户放入的文件；`VHS_LoadVideoPath` 支持绝对路径直接加载（mp4/webm/mkv/gif/mov）。

## 13. 阶段三C · 真实漫剧压力场景（2026-12-06，进行中）

- **用例 A 双人对话正反打**：<Picture 1>=minimax 娘，<Picture 2>=deepseek 娘（蓝发女仆+鲸尾），over-the-shoulder 台词场景，5s。
- **用例 B 长镜头**：单角色 8s（192 帧）河畔步道行走+回眸+后退跟拍。
- 变量 = DiT{M1,M2,M3} × 用例{A,B} × seed 1111119 = 6 片；日志 `_pilot_s6_log.jsonl`，归档 `test_runs/2026-12-06-s6/`。
- **结果（6/6 成功）**：A 对话 M1 610.9 / M2 580.8 / M3 590.9s；B 长镜头 M1 1151.5 / M2 1052.2 / M3 1063.1s（8s 档约为 5s 档的 1.8~1.9 倍）。抽帧审查：三者均正确区分两位参考角色（无串味）、over-the-shoulder 成立；8s 长镜头连续稳定无崩坏。M3 人物占比最大、M2 信息密度高、M1 最含蓄但最慢。报告页 `MiniMax-H3-S6-pressure-report.html`；embeddings 页 `MiniMax-H3-S4-embeddings-report.html`。
