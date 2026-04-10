"""
商品图→视频 批量生成器

从 docs/product_video_tasks.md 读取任务表格，对每行任务：
  用所有视频模型（或指定模型）分别生成视频

用法：
  python src/run_product_video.py                      # 执行全部任务，所有模型
  python src/run_product_video.py --task 1             # 只跑 task_id=1
  python src/run_product_video.py --model kling25      # 只用 Kling v2.5
  python src/run_product_video.py --model sora2,veo31  # 用 Sora 2 和 Veo 3.1
"""

import argparse
import sys
import time
from pathlib import Path

import fal_client

sys.path.insert(0, str(Path(__file__).parent))

from api.fal_client import ensure_auth
from config import ALL_PRODUCT_VIDEO_NAMES, OUTPUT_DIR, PRODUCT_VIDEO_MODELS, ROOT_DIR
from utils.image_utils import download_video, upload_image

TASKS_PATH = ROOT_DIR / "docs" / "product_video_tasks.md"


def parse_tasks(path: Path) -> list[dict]:
    """解析 product_video_tasks.md 中的 Tasks 表格。"""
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


def _build_arguments(model_cfg: dict, image_url: str, prompt: str, duration: str) -> dict:
    """根据模型配置构建 API 调用参数。"""
    image_key = model_cfg["image_key"]
    args = {
        image_key: image_url,
        "prompt": prompt,
    }

    # 合并模型特有的额外参数（分辨率、aspect_ratio 等）
    args.update(model_cfg.get("extra", {}))

    mode = model_cfg["duration_mode"]
    dur = int(float(duration))

    if mode == "fixed":
        # Kling 系列: 有效值 5/10
        valid = [5, 10]
        closest = min(valid, key=lambda x: abs(x - dur))
        args["duration"] = str(closest)
    elif mode == "sora":
        # Sora 2: duration 为 int，有效值 4/8/12/16/20
        valid = [4, 8, 12, 16, 20]
        closest = min(valid, key=lambda x: abs(x - dur))
        args["duration"] = closest
    elif mode == "veo":
        # Veo 3.1: duration 为 "4s"/"6s"/"8s"
        valid = [4, 6, 8]
        closest = min(valid, key=lambda x: abs(x - dur))
        args["duration"] = f"{closest}s"
    elif mode == "integer":
        # PixVerse V6 (1-15) / Wan 2.7 (2-15): duration 为 int
        args["duration"] = max(1, min(15, dur))
    elif mode == "string_integer":
        # Seedance 2.0: duration 为 string "4"-"15"
        args["duration"] = str(max(4, min(15, dur)))

    return args


def run_video(task: dict, model_name: str) -> tuple[Path | None, float | None]:
    """对单个任务用指定模型生成视频。返回 (output_path, elapsed_seconds)。"""
    tid = task["task_id"]
    product = ROOT_DIR / task["product_image"]
    out_path = OUTPUT_DIR / f"pvideo_task{tid}_{model_name}.mp4"

    if not product.exists():
        print(f"    SKIP: product not found: {product}")
        return None, None

    model_cfg = PRODUCT_VIDEO_MODELS[model_name]
    model_id = model_cfg["id"]
    display_name = model_cfg["name"]

    try:
        print(f"    Uploading {product.name}...")
        image_url = upload_image(product)

        duration = task.get("duration", model_cfg["default_duration"] or "5")
        arguments = _build_arguments(model_cfg, image_url, task["prompt"], duration)

        print(f"    Calling {display_name}...")
        start = time.time()
        result = fal_client.subscribe(model_id, arguments=arguments)
        elapsed = time.time() - start
        print(f"    Done in {elapsed:.1f}s")

        video_url = result["video"]["url"]
        download_video(video_url, out_path)
        return out_path, elapsed
    except Exception as e:
        print(f"    ERROR ({display_name}): {e}")
        return None, None


def main():
    parser = argparse.ArgumentParser(description="Product image → video generator")
    parser.add_argument("--task", type=str, default=None, help="Run only this task_id")
    parser.add_argument("--model", type=str, default=None,
                        help=f"Comma-separated models (default: all). Options: {','.join(ALL_PRODUCT_VIDEO_NAMES)}")
    args = parser.parse_args()

    ensure_auth()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    tasks = parse_tasks(TASKS_PATH)
    if not tasks:
        sys.exit("No tasks found in product_video_tasks.md")

    if args.task:
        tasks = [t for t in tasks if t["task_id"] == args.task]
        if not tasks:
            sys.exit(f"Task {args.task} not found")

    models = ALL_PRODUCT_VIDEO_NAMES
    if args.model:
        models = [m.strip() for m in args.model.split(",") if m.strip() in ALL_PRODUCT_VIDEO_NAMES]
        if not models:
            sys.exit(f"Invalid models. Choose from: {', '.join(ALL_PRODUCT_VIDEO_NAMES)}")

    total_tasks = len(tasks)
    total_models = len(models)
    print(f"Tasks file: {TASKS_PATH}")
    print(f"Tasks: {total_tasks}, Models per task: {total_models}")
    print(f"Expected output: up to {total_tasks * total_models} videos")
    print("=" * 60)

    summary = {"ok": 0, "fail": 0}
    timing: dict[str, list[float]] = {m: [] for m in models}
    all_start = time.time()

    for ti, task in enumerate(tasks):
        tid = task["task_id"]
        print(f"\n{'=' * 60}")
        print(f"TASK {tid} [{ti + 1}/{total_tasks}]")
        print(f"  Product: {task['product_image']}")
        print(f"  Prompt:  {task['prompt'][:80]}...")
        print("=" * 60)

        for mi, model_name in enumerate(models):
            print(f"\n  [{mi + 1}/{total_models}] {model_name.upper()}")
            video_path, elapsed_s = run_video(task, model_name)
            if video_path:
                print(f"    Saved: {video_path}")
                summary["ok"] += 1
                if elapsed_s is not None:
                    timing[model_name].append(elapsed_s)
            else:
                summary["fail"] += 1

    elapsed = time.time() - all_start
    print(f"\n{'=' * 60}")
    print("SUMMARY")
    print("=" * 60)
    print(f"  Videos:  {summary['ok']} ok, {summary['fail']} failed")
    print(f"  Time:    {elapsed:.0f}s")
    print(f"  Output:  {OUTPUT_DIR}")

    # 按模型统计运行时间
    if any(timing[m] for m in timing):
        print(f"\n  {'Model':<15} {'Count':>5} {'Min(s)':>8} {'Max(s)':>8} {'Avg(s)':>8}")
        print(f"  {'-'*15} {'-'*5} {'-'*8} {'-'*8} {'-'*8}")
        for m in models:
            times = timing[m]
            if times:
                print(f"  {m:<15} {len(times):>5} {min(times):>8.1f} {max(times):>8.1f} {sum(times)/len(times):>8.1f}")
            else:
                print(f"  {m:<15} {'0':>5} {'N/A':>8} {'N/A':>8} {'N/A':>8}")

    print("=" * 60)


if __name__ == "__main__":
    main()
