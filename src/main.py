"""
主入口

提供命令行接口，支持以下模式：
  1. 单张试穿（single）   : 指定 1 模特图 + 1 商品图 → 输出效果图
  2. 批量试穿（batch）    : 遍历 images/studio/ × images/product/ 全量组合
  3. 视频生成（video）    : 在试穿图基础上生成展示视频
  4. 全流程（full）       : 批量试穿 + 全量视频生成

用法示例：
  python src/main.py single --model front_1.jpg --product 1.jpg --cloth-type upper
  python src/main.py batch --strategy idm
  python src/main.py video --image output/front_1_x_1.jpg
  python src/main.py full
"""

import argparse
import sys
from pathlib import Path

# 确保无论从哪个目录运行，模块导入都能正常工作
sys.path.insert(0, str(Path(__file__).parent))

from api.fal_client import ensure_auth
from api.video_generator import batch_generate_video, generate_video
from api.virtual_tryon import batch_tryon, tryon_with_catvton, tryon_with_idm
from config import OUTPUT_DIR, PRODUCT_DESCRIPTIONS, PRODUCT_DIR, STUDIO_DIR


def cmd_single(args):
    """单张试穿。"""
    human = STUDIO_DIR / args.model
    garment = PRODUCT_DIR / args.product

    if not human.exists():
        sys.exit(f"Model image not found: {human}")
    if not garment.exists():
        sys.exit(f"Product image not found: {garment}")

    print(f"Single try-on: {human.name} × {garment.name} (strategy={args.strategy})")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.strategy == "idm":
        desc = args.description or PRODUCT_DESCRIPTIONS.get(garment.name, "a fashion garment, upper body")
        result = tryon_with_idm(human, garment, description=desc)
    else:
        result = tryon_with_catvton(human, garment, cloth_type=args.cloth_type)

    print(f"\nResult:")
    print(f"  Image URL: {result.image_url}")
    if result.mask_url:
        print(f"  Mask URL:  {result.mask_url}")
    if result.local_path:
        print(f"  Saved to:  {result.local_path}")


def cmd_batch(args):
    """批量试穿。"""
    results = batch_tryon(
        strategy=args.strategy,
        cloth_type=args.cloth_type,
    )
    print(f"\n{'=' * 40}")
    print(f"Total results: {len(results)}")
    for r in results:
        if r.local_path:
            print(f"  {r.local_path.name}")


def cmd_video(args):
    """视频生成。"""
    if args.image.startswith("http"):
        image_input = args.image
        print(f"Video generation from URL")
    else:
        image_input = Path(args.image)
        if not image_input.exists():
            sys.exit(f"Image not found: {image_input}")
        print(f"Video generation: {image_input.name}")

    result = generate_video(
        image_input,
        prompt=args.prompt,
        duration=args.duration,
    )
    print(f"\nResult:")
    print(f"  Video URL: {result.video_url}")
    if result.local_path:
        print(f"  Saved to:  {result.local_path}")


def cmd_full(args):
    """全流程：批量试穿 + 视频生成。"""
    print("=" * 50)
    print("PHASE 1: Batch Virtual Try-On")
    print("=" * 50)
    tryon_results = batch_tryon(
        strategy=args.strategy,
        cloth_type=args.cloth_type,
    )

    if not tryon_results:
        sys.exit("No try-on results to generate videos from.")

    print(f"\n{'=' * 50}")
    print("PHASE 2: Batch Video Generation")
    print("=" * 50)
    video_results = batch_generate_video(
        tryon_results,
        duration=args.duration,
    )

    print(f"\n{'=' * 50}")
    print("SUMMARY")
    print("=" * 50)
    print(f"  Try-on images: {len(tryon_results)}")
    print(f"  Videos:        {len(video_results)}")


def main():
    parser = argparse.ArgumentParser(
        description="fal.ai Virtual Try-On CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # ── single ──
    sp_single = subparsers.add_parser("single", help="Single image try-on")
    sp_single.add_argument("--model", required=True, help="Model image filename (in images/studio/)")
    sp_single.add_argument("--product", required=True, help="Product image filename (in images/product/)")
    sp_single.add_argument("--strategy", choices=["idm", "catvton"], default="idm", help="VTON model (default: idm)")
    sp_single.add_argument("--cloth-type", default="upper", help="Cloth type for CATVTon (default: upper)")
    sp_single.add_argument("--description", default=None, help="Garment description for IDM-VTON")

    # ── batch ──
    sp_batch = subparsers.add_parser("batch", help="Batch try-on (all combinations)")
    sp_batch.add_argument("--strategy", choices=["idm", "catvton"], default="idm", help="VTON model (default: idm)")
    sp_batch.add_argument("--cloth-type", default="upper", help="Cloth type for CATVTon (default: upper)")

    # ── video ──
    sp_video = subparsers.add_parser("video", help="Generate video from try-on image")
    sp_video.add_argument("--image", required=True, help="Path to try-on image")
    sp_video.add_argument("--prompt", default="A fashion model walking naturally on a runway, showcasing the outfit", help="Video prompt")
    sp_video.add_argument("--duration", choices=["5", "10"], default="5", help="Video duration in seconds")

    # ── full ──
    sp_full = subparsers.add_parser("full", help="Full pipeline: batch try-on + video generation")
    sp_full.add_argument("--strategy", choices=["idm", "catvton"], default="idm", help="VTON model (default: idm)")
    sp_full.add_argument("--cloth-type", default="upper", help="Cloth type for CATVTon (default: upper)")
    sp_full.add_argument("--duration", choices=["5", "10"], default="5", help="Video duration in seconds")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    ensure_auth()

    commands = {
        "single": cmd_single,
        "batch": cmd_batch,
        "video": cmd_video,
        "full": cmd_full,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
