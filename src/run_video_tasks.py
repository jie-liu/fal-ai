"""
视频生成任务批量执行器

从 docs/video_tasks.md 读取任务表格，对每行任务：
  1. 用 IDM-VTON / CATVTon / FASHN v1.5 分别生成试穿图
  2. 用 Kling v2.1 Pro 为每张试穿图生成走秀视频

用法：
  python src/run_video_tasks.py                  # 执行全部任务
  python src/run_video_tasks.py --task 1         # 只跑 task_id=1
  python src/run_video_tasks.py --models idm     # 只用 IDM-VTON
  python src/run_video_tasks.py --video-only     # 跳过试穿，直接生视频（需已有图）
"""

import argparse
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from api.fal_client import ensure_auth
from api.virtual_tryon import tryon_with_catvton, tryon_with_fashn, tryon_with_idm
from config import ALL_TRYON_NAMES, ALL_VIDEO_NAMES, OUTPUT_DIR, ROOT_DIR, VIDEO_MODELS
from utils.image_utils import download_image


TASKS_PATH = ROOT_DIR / "docs" / "video_tasks.md"


def parse_tasks(path: Path) -> list[dict]:
    """解析 video_tasks.md 中的 Tasks 表格。"""
    if not path.exists():
        sys.exit(f"Tasks file not found: {path}")

    text = path.read_text(encoding="utf-8")
    tasks = []
    headers: list[str] = []
    in_tasks_section = False

    for line in text.splitlines():
        stripped = line.strip()

        if stripped.startswith("## Tasks"):
            in_tasks_section = True
            continue

        if in_tasks_section and stripped.startswith("## "):
            break

        if not in_tasks_section or not stripped.startswith("|"):
            continue

        cells = [c.strip() for c in stripped.split("|")[1:-1]]

        if not headers:
            headers = [c.lower().replace(" ", "_") for c in cells]
            continue

        if all(set(c) <= {"-", ":", " "} for c in cells):
            continue

        if len(cells) != len(headers):
            continue

        row = dict(zip(headers, cells))
        if row.get("task_id"):
            tasks.append(row)

    return tasks


def run_tryon(task: dict, model_name: str) -> Path | None:
    """执行单个试穿任务，返回本地图片路径。"""
    tid = task["task_id"]
    garment = ROOT_DIR / task["garment_image"]
    human = ROOT_DIR / task["model_image"]
    out_path = OUTPUT_DIR / f"task{tid}_{model_name}.jpg"

    if not garment.exists():
        print(f"    SKIP: garment not found: {garment}")
        return None
    if not human.exists():
        print(f"    SKIP: model not found: {human}")
        return None

    try:
        if model_name == "idm":
            r = tryon_with_idm(human, garment, description=task["garment_description"])
        elif model_name == "catvton":
            r = tryon_with_catvton(human, garment, cloth_type=task.get("cloth_type", "upper"))
        elif model_name == "fashn":
            r = tryon_with_fashn(human, garment, category=task.get("category", "auto"))
        else:
            return None

        download_image(r.image_url, out_path)
        return out_path
    except Exception as e:
        print(f"    TRYON ERROR ({model_name}): {e}")
        return None


def run_video(image_path: Path, prompt: str, duration: str, video_model: str = "pro") -> Path | None:
    """从试穿图生成视频。"""
    from utils.image_utils import download_video, upload_image

    out_video = image_path.with_suffix(".mp4")
    try:
        image_url = upload_image(image_path)
        import fal_client
        from config import KLING_VIDEO_DEFAULTS

        model_id = VIDEO_MODELS[video_model]["id"]
        tier = VIDEO_MODELS[video_model]["name"]

        arguments = {
            "image_url": image_url,
            "prompt": prompt,
            **KLING_VIDEO_DEFAULTS,
            "duration": duration,
        }
        print(f"    Calling {tier} (duration={duration}s)...")
        start = time.time()
        result = fal_client.subscribe(model_id, arguments=arguments)
        elapsed = time.time() - start
        print(f"    Done in {elapsed:.1f}s")

        video_url = result["video"]["url"]
        download_video(video_url, out_video)
        return out_video
    except Exception as e:
        print(f"    VIDEO ERROR: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Video generation task runner")
    parser.add_argument("--task", type=str, default=None, help="Run only this task_id")
    parser.add_argument("--models", type=str, default=None,
                        help=f"Comma-separated try-on models (default: all). Options: {','.join(ALL_TRYON_NAMES)}")
    parser.add_argument("--video-model", choices=ALL_VIDEO_NAMES, default="pro",
                        help="Video model tier (default: pro)")
    parser.add_argument("--video-only", action="store_true", help="Skip try-on, generate videos from existing images")
    args = parser.parse_args()

    ensure_auth()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    tasks = parse_tasks(TASKS_PATH)
    if not tasks:
        sys.exit("No tasks found in video_tasks.md")

    if args.task:
        tasks = [t for t in tasks if t["task_id"] == args.task]
        if not tasks:
            sys.exit(f"Task {args.task} not found")

    models = ALL_TRYON_NAMES
    if args.models:
        models = [m.strip() for m in args.models.split(",") if m.strip() in ALL_TRYON_NAMES]
        if not models:
            sys.exit(f"Invalid models. Choose from: {', '.join(ALL_TRYON_NAMES)}")

    total_tasks = len(tasks)
    total_models = len(models)
    print(f"Tasks file: {TASKS_PATH}")
    print(f"Tasks: {total_tasks}, Models per task: {total_models}")
    print(f"Expected output: up to {total_tasks * total_models} images + {total_tasks * total_models} videos")
    print("=" * 60)

    summary = {"tryon_ok": 0, "tryon_fail": 0, "video_ok": 0, "video_fail": 0}
    all_start = time.time()

    for ti, task in enumerate(tasks):
        tid = task["task_id"]
        print(f"\n{'=' * 60}")
        print(f"TASK {tid} [{ti + 1}/{total_tasks}]")
        print(f"  Garment: {task['garment_image']}")
        print(f"  Model:   {task['model_image']}")
        print(f"  Desc:    {task['garment_description']}")
        print(f"  Prompt:  {task['video_prompt'][:80]}...")
        print("=" * 60)

        for mi, model_name in enumerate(models):
            print(f"\n  [{mi + 1}/{total_models}] {model_name.upper()}")

            # ── Try-on ──
            image_path = OUTPUT_DIR / f"task{tid}_{model_name}.jpg"

            if args.video_only:
                if not image_path.exists():
                    print(f"    SKIP: no existing image at {image_path}")
                    summary["tryon_fail"] += 1
                    continue
                print(f"    Using existing: {image_path}")
            else:
                print(f"    Try-on...")
                image_path = run_tryon(task, model_name)
                if image_path is None:
                    summary["tryon_fail"] += 1
                    continue
                print(f"    Saved: {image_path}")
                summary["tryon_ok"] += 1

            # ── Video ──
            duration = task.get("video_duration", "5")
            print(f"    Video (duration={duration}s)...")
            video_path = run_video(image_path, task["video_prompt"], duration, args.video_model)
            if video_path:
                print(f"    Saved: {video_path}")
                summary["video_ok"] += 1
            else:
                summary["video_fail"] += 1

    elapsed = time.time() - all_start
    print(f"\n{'=' * 60}")
    print("SUMMARY")
    print("=" * 60)
    print(f"  Try-on:  {summary['tryon_ok']} ok, {summary['tryon_fail']} failed")
    print(f"  Videos:  {summary['video_ok']} ok, {summary['video_fail']} failed")
    print(f"  Time:    {elapsed:.0f}s")
    print(f"  Output:  {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
