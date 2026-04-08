"""
Demo: 虚拟试穿模型 + 视频生成快速测试

默认用 front_1.jpg × 1.jpg 测试所有试穿模型，并从最佳结果生成视频。

用法：
  python src/demo.py                          # 所有模型
  python src/demo.py --models idm,fashn       # 只用 IDM-VTON 和 FASHN
  python src/demo.py --video-model standard   # 用 Kling Standard 生视频
  python src/demo.py --no-video               # 只试穿不生视频
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from api.fal_client import ensure_auth
from api.video_generator import generate_video
from api.virtual_tryon import tryon_with_catvton, tryon_with_fashn, tryon_with_idm
from config import (
    ALL_TRYON_NAMES,
    ALL_VIDEO_NAMES,
    CATALOG_PATH,
    OUTPUT_DIR,
    PRODUCT_CATEGORIES,
    PRODUCT_CLOTH_TYPES,
    PRODUCT_DESCRIPTIONS,
    PRODUCT_DIR,
    STUDIO_DIR,
    TRYON_MODELS,
    VIDEO_MODELS,
)

# 每个模型的试穿调用
_TRYON_FNS = {
    "idm": lambda h, g, **kw: tryon_with_idm(h, g, description=kw["desc"]),
    "catvton": lambda h, g, **kw: tryon_with_catvton(h, g, cloth_type=kw["cloth_type"]),
    "fashn": lambda h, g, **kw: tryon_with_fashn(h, g, category=kw["category"]),
}


def main():
    parser = argparse.ArgumentParser(description="Quick demo: try-on + video")
    parser.add_argument("--models", type=str, default=None,
                        help=f"Comma-separated try-on models (default: all). Options: {','.join(ALL_TRYON_NAMES)}")
    parser.add_argument("--video-model", choices=ALL_VIDEO_NAMES, default="pro",
                        help="Video model tier (default: pro)")
    parser.add_argument("--no-video", action="store_true", help="Skip video generation")
    args = parser.parse_args()

    ensure_auth()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 解析要使用的模型
    if args.models:
        models = [m.strip() for m in args.models.split(",") if m.strip() in ALL_TRYON_NAMES]
        if not models:
            sys.exit(f"Invalid models. Choose from: {', '.join(ALL_TRYON_NAMES)}")
    else:
        models = ALL_TRYON_NAMES

    human = STUDIO_DIR / "front_1.jpg"
    garment = PRODUCT_DIR / "1.jpg"
    gname = garment.name

    desc = PRODUCT_DESCRIPTIONS.get(gname, "a fashion garment")
    cloth_type = PRODUCT_CLOTH_TYPES.get(gname, "upper")
    category = PRODUCT_CATEGORIES.get(gname, "auto")

    print(f"Demo: {human.name} × {gname}")
    print(f"Catalog: {CATALOG_PATH}")
    print(f"  description: {desc}")
    print(f"  cloth_type:  {cloth_type}")
    print(f"  category:    {category}")
    print(f"  try-on models: {', '.join(models)}")
    print(f"  video model:   {args.video_model}")
    print("=" * 60)

    results = {}
    tryon_kw = {"desc": desc, "cloth_type": cloth_type, "category": category}

    for i, name in enumerate(models):
        label = TRYON_MODELS[name]["name"]
        print(f"\n[{i + 1}/{len(models)}] {label}")
        try:
            r = _TRYON_FNS[name](human, garment, **tryon_kw)
            results[name] = r
            print(f"  Image: {r.image_url}")
            print(f"  Local: {r.local_path}")
        except Exception as e:
            print(f"  FAILED: {e}")

    # ── Summary ─────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("TRY-ON RESULTS")
    print("=" * 60)
    for name, r in results.items():
        status = "OK" if r.local_path else "URL only"
        print(f"  {name:10s} → {status} | {r.local_path or r.image_url}")

    if not results or args.no_video:
        if not results:
            print("  No successful results.")
        print(f"\nOutput directory: {OUTPUT_DIR}")
        return

    # ── Video ───────────────────────────────────────────────
    best_key = "idm" if "idm" in results else next(iter(results))
    best = results[best_key]
    use_pro = args.video_model == "pro"
    tier = VIDEO_MODELS[args.video_model]["name"]

    print(f"\n{'=' * 60}")
    print(f"VIDEO GENERATION ({tier}) from {best_key} result")
    print("=" * 60)

    try:
        source = best.local_path or best.image_url
        video = generate_video(
            source,
            prompt="A fashion model walking naturally on a runway, showcasing the outfit, professional lighting, smooth camera movement",
            duration="5",
            pro=use_pro,
        )
        print(f"  Video URL: {video.video_url}")
        print(f"  Local:     {video.local_path}")
    except Exception as e:
        print(f"  VIDEO FAILED: {e}")

    print(f"\n{'=' * 60}")
    print("DEMO COMPLETE")
    print(f"Output directory: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
