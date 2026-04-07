"""
Demo: 使用 top 3 虚拟试穿模型 + 视频生成测试

测试组合：front_1.jpg (模特) × 1.jpg (商品)
模型：
  1. IDM-VTON   — 经典 VTON，需文字描述
  2. CATVTon    — 支持服装类型指定
  3. FASHN      — 第三方高精度 VTON
  4. Kling v2.1 Pro — 从最佳试穿图生成走秀视频

用法：
  python src/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from api.fal_client import ensure_auth
from api.video_generator import generate_video
from api.virtual_tryon import tryon_with_catvton, tryon_with_fashn, tryon_with_idm
from config import (
    CATALOG_PATH,
    MODEL_KLING_VIDEO_PRO,
    OUTPUT_DIR,
    PRODUCT_CATEGORIES,
    PRODUCT_CLOTH_TYPES,
    PRODUCT_DESCRIPTIONS,
    PRODUCT_DIR,
    STUDIO_DIR,
)


def main():
    ensure_auth()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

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
    print("=" * 60)

    results = {}

    # ── 1. IDM-VTON ─────────────────────────────────────────
    print("\n[1/3] IDM-VTON")
    try:
        r = tryon_with_idm(human, garment, description=desc)
        results["idm"] = r
        print(f"  Image: {r.image_url}")
        print(f"  Local: {r.local_path}")
    except Exception as e:
        print(f"  FAILED: {e}")

    # ── 2. CATVTon ──────────────────────────────────────────
    print("\n[2/3] CATVTon")
    try:
        r = tryon_with_catvton(human, garment, cloth_type=cloth_type)
        results["catvton"] = r
        print(f"  Image: {r.image_url}")
        print(f"  Local: {r.local_path}")
    except Exception as e:
        print(f"  FAILED: {e}")

    # ── 3. FASHN ────────────────────────────────────────────
    print("\n[3/3] FASHN")
    try:
        r = tryon_with_fashn(human, garment, category=category)
        results["fashn"] = r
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

    if not results:
        print("  No successful results. Skipping video generation.")
        return

    # ── 4. Video from best result (IDM-VTON preferred) ──────
    best_key = "idm" if "idm" in results else next(iter(results))
    best = results[best_key]
    print(f"\n{'=' * 60}")
    print(f"VIDEO GENERATION (Kling v2.1 Pro) from {best_key} result")
    print("=" * 60)

    try:
        # Use the image URL directly to avoid re-upload
        source = best.local_path or best.image_url
        video = generate_video(
            source,
            prompt="A fashion model walking naturally on a runway, showcasing the outfit, professional lighting, smooth camera movement",
            duration="5",
            pro=True,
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
