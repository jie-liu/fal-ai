"""
虚拟试穿图像生成模块

提供两种试穿策略：
1. IDM-VTON：需要商品文字描述，输出试穿图 + 遮罩图
2. CATVTon：需要指定服装类型（upper/lower/overall/inner/outer），输出试穿图

输入：
  - human_image  : 模特图（本地路径 or 公网 URL）
  - garment_image: 商品图（本地路径 or 公网 URL）
  - 附加参数      : description（IDM-VTON）或 cloth_type（CATVTon）

输出：
  - TryOnResult 对象，包含图像 URL、遮罩 URL（IDM-VTON）、本地保存路径
"""

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Optional

import fal_client

from config import (
    CAT_VTON_DEFAULTS,
    FASHN_DEFAULTS,
    IDM_VTON_DEFAULTS,
    MODEL_CAT_VTON,
    MODEL_FASHN_TRYON,
    MODEL_IDM_VTON,
    MODEL_IMAGEAPPS_TRYON,
    OUTPUT_DIR,
    PRODUCT_CLOTH_TYPES,
    PRODUCT_DESCRIPTIONS,
    PRODUCT_DIR,
    STUDIO_DIR,
)
from utils.image_utils import download_image, list_images, upload_image, validate_image

ClothType = Literal["upper", "lower", "overall", "inner", "outer"]


@dataclass
class TryOnResult:
    image_url: str
    mask_url: Optional[str]       # 仅 IDM-VTON 返回
    local_path: Optional[Path]


def _ensure_url(image: str | Path) -> str:
    """如果是本地路径则上传并返回 URL，否则原样返回。"""
    if isinstance(image, Path) or (isinstance(image, str) and not image.startswith("http")):
        return upload_image(Path(image))
    return image


def tryon_with_idm(
    human_image: str | Path,
    garment_image: str | Path,
    description: str = "a fashion garment, upper body",
    **kwargs,
) -> TryOnResult:
    """使用 IDM-VTON 进行虚拟试穿。"""
    human_url = _ensure_url(human_image)
    garment_url = _ensure_url(garment_image)

    arguments = {
        "human_image_url": human_url,
        "garment_image_url": garment_url,
        "description": description,
        **IDM_VTON_DEFAULTS,
        **kwargs,
    }

    print(f"  Calling IDM-VTON...")
    start = time.time()
    result = fal_client.subscribe(MODEL_IDM_VTON, arguments=arguments)
    elapsed = time.time() - start
    print(f"  Done in {elapsed:.1f}s")

    image_url = result["image"]["url"]
    mask_url = result.get("mask", {}).get("url")

    # 下载到本地
    local_path = None
    if isinstance(human_image, Path) and isinstance(garment_image, Path):
        out_name = f"{human_image.stem}_x_{garment_image.stem}.jpg"
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        local_path = download_image(image_url, OUTPUT_DIR / out_name)

    return TryOnResult(image_url=image_url, mask_url=mask_url, local_path=local_path)


def tryon_with_catvton(
    human_image: str | Path,
    garment_image: str | Path,
    cloth_type: ClothType = "upper",
    **kwargs,
) -> TryOnResult:
    """使用 CATVTon 进行虚拟试穿。"""
    human_url = _ensure_url(human_image)
    garment_url = _ensure_url(garment_image)

    arguments = {
        "human_image_url": human_url,
        "garment_image_url": garment_url,
        "cloth_type": cloth_type,
        **CAT_VTON_DEFAULTS,
        **kwargs,
    }

    print(f"  Calling CATVTon...")
    start = time.time()
    result = fal_client.subscribe(MODEL_CAT_VTON, arguments=arguments)
    elapsed = time.time() - start
    print(f"  Done in {elapsed:.1f}s")

    image_url = result["image"]["url"]

    local_path = None
    if isinstance(human_image, Path) and isinstance(garment_image, Path):
        out_name = f"{human_image.stem}_x_{garment_image.stem}_cat.jpg"
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        local_path = download_image(image_url, OUTPUT_DIR / out_name)

    return TryOnResult(image_url=image_url, mask_url=None, local_path=local_path)


def tryon_with_fashn(
    human_image: str | Path,
    garment_image: str | Path,
    category: str = "tops",
    **kwargs,
) -> TryOnResult:
    """使用 FASHN 进行虚拟试穿。"""
    human_url = _ensure_url(human_image)
    garment_url = _ensure_url(garment_image)

    arguments = {
        "model_image": human_url,
        "garment_image": garment_url,
        **FASHN_DEFAULTS,
        "category": category,
        **kwargs,
    }

    print(f"  Calling FASHN v1.5 tryon...")
    start = time.time()
    result = fal_client.subscribe(MODEL_FASHN_TRYON, arguments=arguments)
    elapsed = time.time() - start
    print(f"  Done in {elapsed:.1f}s")

    # FASHN v1.5 returns {"images": [{"url": ...}]}
    image_url = result["images"][0]["url"]

    local_path = None
    if isinstance(human_image, Path) and isinstance(garment_image, Path):
        out_name = f"{human_image.stem}_x_{garment_image.stem}_fashn.jpg"
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        local_path = download_image(image_url, OUTPUT_DIR / out_name)

    return TryOnResult(image_url=image_url, mask_url=None, local_path=local_path)


def tryon_with_imageapps(
    human_image: str | Path,
    garment_image: str | Path,
    **kwargs,
) -> TryOnResult:
    """使用 Image Apps V2 进行虚拟试穿（4K 输出）。"""
    human_url = _ensure_url(human_image)
    garment_url = _ensure_url(garment_image)

    arguments = {
        "person_image_url": human_url,
        "clothing_image_url": garment_url,
        "preserve_pose": True,
        "aspect_ratio": {"ratio": "3:4"},
        **kwargs,
    }

    print(f"  Calling Image Apps V2...")
    start = time.time()
    result = fal_client.subscribe(MODEL_IMAGEAPPS_TRYON, arguments=arguments)
    elapsed = time.time() - start
    print(f"  Done in {elapsed:.1f}s")

    image_url = result["images"][0]["url"]

    local_path = None
    if isinstance(human_image, Path) and isinstance(garment_image, Path):
        out_name = f"{human_image.stem}_x_{garment_image.stem}_imageapps.jpg"
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        local_path = download_image(image_url, OUTPUT_DIR / out_name)

    return TryOnResult(image_url=image_url, mask_url=None, local_path=local_path)


def batch_tryon(
    studio_dir: Path = STUDIO_DIR,
    product_dir: Path = PRODUCT_DIR,
    strategy: Literal["idm", "catvton"] = "idm",
    cloth_type: ClothType = "upper",
) -> list[TryOnResult]:
    """批量对 studio × product 全量组合执行试穿。"""
    humans = list_images(studio_dir)
    garments = list_images(product_dir)
    total = len(humans) * len(garments)

    print(f"Batch try-on: {len(humans)} models × {len(garments)} products = {total} combinations")
    print(f"Strategy: {strategy}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results: list[TryOnResult] = []
    success = 0
    errors = 0

    for i, human in enumerate(humans):
        for j, garment in enumerate(garments):
            idx = i * len(garments) + j + 1
            print(f"\n[{idx}/{total}] {human.name} × {garment.name}")

            if not validate_image(human) or not validate_image(garment):
                print(f"  SKIP: invalid image")
                errors += 1
                continue

            try:
                if strategy == "idm":
                    desc = PRODUCT_DESCRIPTIONS.get(garment.name, "a fashion garment")
                    result = tryon_with_idm(human, garment, description=desc)
                else:
                    ct = PRODUCT_CLOTH_TYPES.get(garment.name, cloth_type)
                    result = tryon_with_catvton(human, garment, cloth_type=ct)
                results.append(result)
                success += 1
                if result.local_path:
                    print(f"  Saved: {result.local_path}")
            except Exception as e:
                print(f"  ERROR: {e}")
                errors += 1

    print(f"\nBatch complete: {success} success, {errors} errors out of {total}")
    return results
