"""
配置模块

管理 fal.ai API Key、默认参数、输入/输出路径等全局配置。
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ── fal.ai 凭证 ──────────────────────────────────────────────
# 通过环境变量注入，不要硬编码 Key
FAL_KEY: str = os.environ.get("FAL_KEY", "")

# ── 路径配置 ─────────────────────────────────────────────────
ROOT_DIR = Path(__file__).parent.parent
IMAGES_DIR = ROOT_DIR / "images"
PRODUCT_DIR = IMAGES_DIR / "product"
STUDIO_DIR = IMAGES_DIR / "studio"
OUTPUT_DIR = ROOT_DIR / "output"

# ── 模型 ID ──────────────────────────────────────────────────
MODEL_IDM_VTON = "fal-ai/idm-vton"          # 图像试穿（带文本描述）
MODEL_CAT_VTON = "fal-ai/cat-vton"          # 图像试穿（带服装类型）
MODEL_KLING_VIDEO = "fal-ai/kling-video/v2.1/standard/image-to-video"  # 图生视频

# ── IDM-VTON 默认参数 ─────────────────────────────────────────
IDM_VTON_DEFAULTS = {
    "num_inference_steps": 30,
    "seed": 42,
}

# ── CATVTon 默认参数 ──────────────────────────────────────────
CAT_VTON_DEFAULTS = {
    "image_size": "portrait_4_3",
    "num_inference_steps": 30,
    "guidance_scale": 2.5,
}

# ── Kling 视频默认参数 ────────────────────────────────────────
KLING_VIDEO_DEFAULTS = {
    "duration": "5",
    "aspect_ratio": "9:16",
    "cfg_scale": 0.5,
}

# ── 商品描述（IDM-VTON 需要） ──────────────────────────────────
# 检查 images/product/ 中的实际图片后可细化描述
PRODUCT_DESCRIPTIONS: dict[str, str] = {
    "1.jpg": "a white short-sleeve t-shirt",
    "2.jpg": "a black cropped tank top",
    "3.jpg": "a striped long-sleeve blouse",
    "4.jpg": "a denim jacket with button closure",
    "5.jpg": "a floral print chiffon top",
    "6.jpg": "a casual hoodie sweatshirt",
    "7.jpg": "a knit cardigan sweater",
    "8.jpg": "a lightweight summer camisole",
}
