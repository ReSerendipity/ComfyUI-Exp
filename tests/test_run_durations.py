# -*- coding: utf-8 -*-
"""通用视频时长档位跑测器单元测试（E4，2026-10-16）。

覆盖：适配器加载（跳过 `_` 说明键）、两种帧数换算网格可插拔（H3 的 17k+5、
示例适配器的 8k+1）、档位元组展开。全部读仓内 adapters.json，不依赖本机 ComfyUI。
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "03_受控跑测"))
sys.path.insert(0, os.path.join(ROOT, "01_工作流扁平化"))

import run_durations  # noqa: E402

WF_I2V = os.path.expandvars(
    r"%USERPROFILE%\APP\ComfyUI-aki-v3.2\ComfyUI\user\default\workflows\Video\video_minimax_h3_i2v.json")


class AdapterLoading(unittest.TestCase):
    def test_private_keys_are_not_adapters(self):
        """adapters.json 顶层有 `_comment` 说明键，不能当适配器返回。"""
        data = run_durations.load_adapters()
        self.assertIn("minimax_h3_t2v", data)
        self.assertTrue(all(isinstance(v, dict) for v in data.values()))
        self.assertTrue(all(not k.startswith("_") for k in data))

    def test_h3_adapter_shape(self):
        ad = run_durations.load_adapters()["minimax_h3_t2v"]
        self.assertEqual(ad["fps"], 24)
        self.assertEqual(ad["nodes"]["i2v"], 104)
        self.assertEqual(len(run_durations._combos(ad)), 5)
        # combos 必须是 5 元组（tag/duration/width/height/note）
        for c in run_durations._combos(ad):
            self.assertEqual(len(c), 5)


class FramesRule(unittest.TestCase):
    """帧数换算式必须可插拔：换模型只换规则，不换代码。"""

    def test_h3_grid_17k_plus_5(self):
        ad = run_durations.load_adapters()["minimax_h3_t2v"]
        # base = max(5, round(sec*24)); frames = base + (5 - base%17)%17
        for sec, want in ((5.0, 124), (8.0, 192), (10.0, 243), (11.0, 277), (15.0, 362)):
            self.assertEqual(run_durations.frames_for(ad, sec), want, "sec=%s" % sec)

    def test_demo_grid_8k_plus_1_at_16fps(self):
        """示例适配器：16fps、8k+1 网格、下限 9 帧 —— 与 H3 规则完全不同但同一套代码。"""
        ad = run_durations.load_adapters()["ltxv_demo"]
        # 2s -> base=32 -> 32+(1-0)%8=33 ; 5s -> base=80 -> 80+(1-0)%8=81
        self.assertEqual(run_durations.frames_for(ad, 2.0), 33)
        self.assertEqual(run_durations.frames_for(ad, 5.0), 81)
        # 极短时长受 min 下限保护：0.1s -> base=max(9, 2)=9 -> 9+(1-1)%8=9
        self.assertEqual(run_durations.frames_for(ad, 0.1), 9)

    def test_min_floor_applies(self):
        ad = {"fps": 24, "frames_rule": {"type": "grid", "k": 17, "offset": 5, "min": 5}}
        self.assertEqual(run_durations.frames_for(ad, 0.0), 5)


class I2vAdapter(unittest.TestCase):
    """i2v 适配器：图像口 + 首帧注入（2026-12-05）。"""

    def test_i2v_shape(self):
        ad = run_durations.load_adapters()["minimax_h3_i2v"]
        self.assertEqual(ad["nodes"]["i2v"], 104)
        self.assertEqual(ad["image"]["node"], 114)
        self.assertTrue(ad["image"]["required"])
        self.assertEqual(len(run_durations._combos(ad)), 10)   # 16:9 五档 + 9:16 五档
        self.assertTrue(run_durations.image_spec(ad))

    def test_t2v_has_no_image_spec(self):
        ad = run_durations.load_adapters()["minimax_h3_t2v"]
        self.assertIsNone(run_durations.image_spec(ad))

    def test_tier_dims_keeps_orientation(self):
        """显存阶梯按横屏标定：竖屏档位必须交换长短边，不能把 9:16 改成 16:9。"""
        self.assertEqual(run_durations.tier_dims(1344, 768, 0), (1344, 768))
        self.assertEqual(run_durations.tier_dims(768, 1344, 0), (768, 1344))
        self.assertEqual(run_durations.tier_dims(640, 1152, 1), (640, 1152))
        self.assertEqual(run_durations.tier_dims(544, 960, 2), (544, 960))

    def test_stage_image_unique_and_idempotent(self):
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, "我的 首帧.png")
            with open(src, "wb") as fh:
                fh.write(b"fake-png")
            inp = os.path.join(td, "input")
            name = run_durations.stage_image(src, inp)
            self.assertTrue(name.startswith("vid_"))
            self.assertTrue(name.endswith(".png"))
            self.assertNotIn(" ", name)                      # 非 ASCII/空格已归一
            self.assertTrue(os.path.isfile(os.path.join(inp, name)))
            self.assertEqual(run_durations.stage_image(src, inp), name)   # 幂等，不换名
            self.assertEqual(os.path.getsize(os.path.join(inp, name)), 8)


@unittest.skipUnless(os.path.exists(WF_I2V), "本机无 i2v 工作流（CI 跳过）")
class I2vBuild(unittest.TestCase):
    """真实 i2v 工作流：首帧接线 + 档位覆盖 + 容器提示词不被模板默认值覆盖。"""

    def test_first_frame_wired_and_combo_applied(self):
        ad = run_durations.load_adapters()["minimax_h3_i2v"]
        api, applied, frames = run_durations.build_api(
            ad, WF_I2V, ("5s_1344x768", 5.0, 1344, 768, ""),
            image="vid_frame_abc.png", prompt="P01 empty classroom.")
        self.assertEqual(frames, 124)
        self.assertEqual(api["1104"]["inputs"]["first_frame"], ["t114", 0])
        self.assertEqual(api["t114"]["inputs"]["image"], "vid_frame_abc.png")
        self.assertEqual(api["1104"]["inputs"]["width"], 1344)
        self.assertEqual(api["1104"]["inputs"]["height"], 768)
        self.assertEqual(api["1104"]["inputs"]["length"], 124)
        self.assertEqual(api["1104"]["inputs"]["prompt"], "P01 empty classroom.")
        self.assertTrue(applied)

    def test_template_prompt_is_placeholder(self):
        ad = run_durations.load_adapters()["minimax_h3_i2v"]
        api, _, _ = run_durations.build_api(
            ad, WF_I2V, ("5s_1344x768", 5.0, 1344, 768, ""),
            image="vid_frame_abc.png")
        self.assertTrue(api["1104"]["inputs"]["prompt"].startswith("Editorial tech product film"))


if __name__ == "__main__":
    unittest.main()
