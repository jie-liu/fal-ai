"""
配置模块

管理 fal.ai API Key、默认参数、输入/输出路径等全局配置。
商品描述从 docs/image_catalog.md 自动加载，修改该文件即可生效。
"""

import os
import re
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
# 试穿模型
MODEL_IDM_VTON = "fal-ai/idm-vton"
MODEL_CAT_VTON = "fal-ai/cat-vton"
MODEL_FASHN_TRYON = "fal-ai/fashn/tryon/v1.5"
MODEL_IMAGEAPPS_TRYON = "fal-ai/image-apps-v2/virtual-try-on"

# 视频模型（Legacy — 仅供 demo.py / main.py / run_video_tasks.py 使用）
MODEL_KLING_VIDEO = "fal-ai/kling-video/v2.1/standard/image-to-video"
MODEL_KLING_VIDEO_PRO = "fal-ai/kling-video/v2.1/pro/image-to-video"

# 视频模型（当前使用）
MODEL_KLING_VIDEO_V3 = "fal-ai/kling-video/v3/pro/image-to-video"
MODEL_KLING_VIDEO_V25 = "fal-ai/kling-video/v2.5-turbo/pro/image-to-video"
MODEL_SORA2_VIDEO = "fal-ai/sora-2/image-to-video/pro"
MODEL_VEO31_VIDEO = "fal-ai/veo3.1/image-to-video"
MODEL_PIXVERSE_VIDEO = "fal-ai/pixverse/v6/image-to-video"
MODEL_WAN27_VIDEO = "fal-ai/wan/v2.7/image-to-video"
MODEL_SEEDANCE2_VIDEO = "bytedance/seedance-2.0/image-to-video"

# ── 可用模型注册表 ────────────────────────────────────────────
TRYON_MODELS = {
    "idm": {"id": MODEL_IDM_VTON, "name": "IDM-VTON", "input": "description"},
    "catvton": {"id": MODEL_CAT_VTON, "name": "CATVTon", "input": "cloth_type"},
    "fashn": {"id": MODEL_FASHN_TRYON, "name": "FASHN v1.5", "input": "category"},
    "imageapps": {"id": MODEL_IMAGEAPPS_TRYON, "name": "Image Apps V2", "input": "none"},
}

# ── 商品图→视频 模型注册表 ──────────────────────────────────────
PRODUCT_VIDEO_MODELS = {
    "kling3": {
        "id": MODEL_KLING_VIDEO_V3,
        "name": "Kling Video 3.0 Pro",
        "image_key": "start_image_url",
        "duration_mode": "fixed",        # duration="5"/"10"
        "default_duration": "10",
        "extra": {"aspect_ratio": "16:9"},
    },
    "kling25": {
        "id": MODEL_KLING_VIDEO_V25,
        "name": "Kling Video 2.5 Turbo Pro",
        "image_key": "image_url",
        "duration_mode": "fixed",        # duration="5"/"10"
        "default_duration": "10",
        "extra": {"aspect_ratio": "16:9"},
    },
    "sora2": {
        "id": MODEL_SORA2_VIDEO,
        "name": "Sora 2",
        "image_key": "image_url",
        "duration_mode": "sora",         # duration=int (4/8/12/16/20)
        "default_duration": "8",
        "extra": {"resolution": "true_1080p", "aspect_ratio": "16:9"},
    },
    "veo31": {
        "id": MODEL_VEO31_VIDEO,
        "name": "Veo 3.1",
        "image_key": "image_url",
        "duration_mode": "veo",          # duration="4s"/"6s"/"8s"
        "default_duration": "8",
        "extra": {"resolution": "4k"},
    },
    "pixverse": {
        "id": MODEL_PIXVERSE_VIDEO,
        "name": "PixVerse V6",
        "image_key": "image_url",
        "duration_mode": "integer",       # duration=int (1-15)
        "default_duration": "5",
        "extra": {"resolution": "1080p"},
    },
    "wan27": {
        "id": MODEL_WAN27_VIDEO,
        "name": "Wan 2.7",
        "image_key": "image_url",
        "duration_mode": "integer",       # duration=int (2-15)
        "default_duration": "5",
        "extra": {"resolution": "1080p"},
    },
    "seedance2": {
        "id": MODEL_SEEDANCE2_VIDEO,
        "name": "Seedance 2.0",
        "image_key": "image_url",
        "duration_mode": "string_integer",  # duration=str "4"-"15"
        "default_duration": "15",
        "extra": {"resolution": "720p", "generate_audio": True},
    },
}

# Legacy — 仅供 demo.py / main.py / run_video_tasks.py 使用
VIDEO_MODELS = {
    "standard": {"id": MODEL_KLING_VIDEO, "name": "Kling v2.1 Standard"},
    "pro": {"id": MODEL_KLING_VIDEO_PRO, "name": "Kling v2.1 Pro"},
}
ALL_VIDEO_NAMES = list(VIDEO_MODELS.keys())

ALL_TRYON_NAMES = list(TRYON_MODELS.keys())                    # ["idm", "catvton", "fashn"]
ALL_PRODUCT_VIDEO_NAMES = list(PRODUCT_VIDEO_MODELS.keys())    # 6 models

# ── IDM-VTON 默认参数 ─────────────────────────────────────────
IDM_VTON_DEFAULTS = {
    "num_inference_steps": 30,
    "seed": 42,
}

# ── CATVTon 默认参数 ──────────────────────────────────────────
CAT_VTON_DEFAULTS = {
    "image_size": "square_hd",
    "num_inference_steps": 30,
    "guidance_scale": 2.5,
}

# ── FASHN 默认参数 ──────────────────────────────────────────
FASHN_DEFAULTS = {
    "category": "tops",
    "mode": "quality",
    "garment_photo_type": "flat-lay",
    "num_samples": 1,
    "seed": 42,
    "output_format": "png",
}

# ── Kling 视频默认参数 ────────────────────────────────────────
KLING_VIDEO_DEFAULTS = {
    "duration": "5",
    "aspect_ratio": "9:16",
    "cfg_scale": 0.5,
}

# ── 图片目录文件 ────────────────────────────────────────────────
CATALOG_PATH = ROOT_DIR / "docs" / "image_catalog.md"


def _parse_catalog(catalog_path: Path) -> dict:
    """从 docs/image_catalog.md 解析商品和模特图片信息。

    返回:
        {
            "product": {
                "1.jpg": {"cloth_type": "lower", "category": "bottoms", "description": "..."},
                ...
            },
            "studio": {
                "front_1.jpg": {"pose": "front", "scene": "...", "description": "..."},
                ...
            },
        }
    """
    result = {"product": {}, "studio": {}}
    if not catalog_path.exists():
        return result

    text = catalog_path.read_text(encoding="utf-8")
    # 匹配 markdown 表格行: | value | value | ... |
    table_row = re.compile(r"^\|\s*(.+?)\s*\|", re.MULTILINE)

    section = None
    headers: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        # 识别当前段落
        if "images/product/" in line:
            section = "product"
            headers = []
            continue
        elif "images/studio/" in line:
            section = "studio"
            headers = []
            continue

        if section is None:
            continue

        # 跳过非表格行
        if not line.startswith("|"):
            if line.startswith("#") or line.startswith("---") or line.startswith(">") or line == "":
                if line.startswith("#"):
                    section = None
                continue
            continue

        cells = [c.strip() for c in line.split("|")[1:-1]]

        # 表头行
        if not headers:
            headers = [c.lower() for c in cells]
            continue
        # 分隔行
        if all(set(c) <= {"-", ":"} for c in cells):
            continue

        if len(cells) != len(headers):
            continue

        row = dict(zip(headers, cells))
        filename = row.get("filename", "")
        if filename:
            result[section][filename] = {k: v for k, v in row.items() if k != "filename"}

    return result


_CATALOG = _parse_catalog(CATALOG_PATH)

# ── 商品信息（从 catalog 加载） ──────────────────────────────────
PRODUCT_CATALOG: dict[str, dict] = _CATALOG.get("product", {})
STUDIO_CATALOG: dict[str, dict] = _CATALOG.get("studio", {})

# 向后兼容：PRODUCT_DESCRIPTIONS 仅包含 description 字段
PRODUCT_DESCRIPTIONS: dict[str, str] = {
    k: v.get("description", "a fashion garment") for k, v in PRODUCT_CATALOG.items()
}
# 商品类型映射
PRODUCT_CLOTH_TYPES: dict[str, str] = {
    k: v.get("cloth_type", "upper") for k, v in PRODUCT_CATALOG.items()
}
# FASHN category 映射
PRODUCT_CATEGORIES: dict[str, str] = {
    k: v.get("category", "auto") for k, v in PRODUCT_CATALOG.items()
}
