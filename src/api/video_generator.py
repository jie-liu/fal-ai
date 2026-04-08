"""
试穿视频生成模块

将试穿效果图通过 Kling v2.1 image-to-video 模型转换为展示视频。

二段式流程：
  试穿效果图 ──→ Kling v2.1 ──→ MP4 视频（5s / 10s）

输入：
  - tryon_image : 试穿效果图（URL 或本地路径）
  - prompt      : 动效描述，如 "model walking naturally, fashion show style"
  - duration    : "5" 或 "10"（秒）
  - aspect_ratio: "9:16"（竖屏）/ "16:9" / "1:1"

输出：
  - VideoResult 对象，包含视频 URL、本地保存路径
"""

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Optional

import fal_client

from api.virtual_tryon import TryOnResult
from config import KLING_VIDEO_DEFAULTS, MODEL_KLING_VIDEO, MODEL_KLING_VIDEO_PRO, OUTPUT_DIR
from utils.image_utils import download_video, upload_image


@dataclass
class VideoResult:
    video_url: str
    duration: str
    local_path: Optional[Path]


def _ensure_url(image: str | Path) -> str:
    """如果是本地路径则上传并返回 URL，否则原样返回。"""
    if isinstance(image, Path) or (isinstance(image, str) and not image.startswith("http")):
        return upload_image(Path(image))
    return image


def generate_video(
    tryon_image: str | Path,
    prompt: str = "A fashion model walking naturally on a runway, showcasing the outfit, professional lighting, smooth camera movement",
    duration: Literal["5", "10"] = "5",
    aspect_ratio: Literal["9:16", "16:9", "1:1"] = "9:16",
    pro: bool = False,
    **kwargs,
) -> VideoResult:
    """将试穿效果图生成展示视频。pro=True 使用 Kling Pro 模型。"""
    image_url = _ensure_url(tryon_image)
    model_id = MODEL_KLING_VIDEO_PRO if pro else MODEL_KLING_VIDEO

    arguments = {
        "image_url": image_url,
        "prompt": prompt,
        **KLING_VIDEO_DEFAULTS,
        "duration": duration,
        "aspect_ratio": aspect_ratio,
        **kwargs,
    }

    tier = "Pro" if pro else "Standard"
    print(f"  Calling Kling v2.1 {tier} (duration={duration}s)...")
    start = time.time()
    result = fal_client.subscribe(model_id, arguments=arguments)
    elapsed = time.time() - start
    print(f"  Done in {elapsed:.1f}s")

    video_url = result["video"]["url"]

    # 下载到本地
    local_path = None
    if isinstance(tryon_image, Path):
        out_name = f"{tryon_image.stem}.mp4"
    else:
        out_name = f"video_{int(time.time())}.mp4"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    local_path = download_video(video_url, OUTPUT_DIR / out_name)

    return VideoResult(video_url=video_url, duration=duration, local_path=local_path)


def batch_generate_video(
    tryon_results: list[TryOnResult],
    prompt: str = "A fashion model walking naturally on a runway, showcasing the outfit, professional lighting, smooth camera movement",
    duration: Literal["5", "10"] = "5",
    pro: bool = False,
) -> list[VideoResult]:
    """批量将试穿图生成视频。"""
    total = len(tryon_results)
    tier = "Pro" if pro else "Standard"
    print(f"Batch video generation: {total} images (Kling {tier})")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results: list[VideoResult] = []
    success = 0
    errors = 0

    for i, tryon in enumerate(tryon_results):
        source = tryon.local_path or tryon.image_url
        print(f"\n[{i + 1}/{total}] {source}")

        if tryon.local_path is None and not tryon.image_url:
            print(f"  SKIP: no image available")
            errors += 1
            continue

        try:
            video = generate_video(source, prompt=prompt, duration=duration, pro=pro)
            results.append(video)
            success += 1
            if video.local_path:
                print(f"  Saved: {video.local_path}")
        except Exception as e:
            print(f"  ERROR: {e}")
            errors += 1

    print(f"\nBatch video complete: {success} success, {errors} errors out of {total}")
    return results
