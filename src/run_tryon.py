"""
虚拟试穿 批量生成器

从 docs/tryon_tasks.md 读取任务表格，对每行任务：
  用所有试穿模型（或指定模型）分别生成试穿效果图

用法：
  python src/run_tryon.py                      # 执行全部任务，所有模型
  python src/run_tryon.py --task 1             # 只跑 task_id=1
  python src/run_tryon.py --model idm          # 只用 IDM-VTON
  python src/run_tryon.py --model idm,fashn    # 用 IDM-VTON 和 FASHN
"""

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from api.fal_client import ensure_auth
from api.virtual_tryon import tryon_with_catvton, tryon_with_fashn, tryon_with_idm, tryon_with_imageapps
from config import ALL_TRYON_NAMES, OUTPUT_DIR, ROOT_DIR
from utils.image_utils import download_image

TASKS_PATH = ROOT_DIR / "docs" / "tryon_tasks.md"


def parse_tasks(path: Path) -> list[dict]:
    """解析 tryon_tasks.md 中的 Tasks 表格。"""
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
    garment = ROOT_DIR / task["product_image"]
    human = ROOT_DIR / task["model_image"]
    out_path = OUTPUT_DIR / f"tryon_task{tid}_{model_name}.jpg"

    if not garment.exists():
        print(f"    SKIP: product not found: {garment}")
        return None
    if not human.exists():
        print(f"    SKIP: model not found: {human}")
        return None

    try:
        print(f"    Try-on...")
        start = time.time()

        if model_name == "idm":
            r = tryon_with_idm(human, garment, description=task["garment_description"])
        elif model_name == "catvton":
            r = tryon_with_catvton(human, garment, cloth_type=task.get("cloth_type", "upper"))
        elif model_name == "fashn":
            r = tryon_with_fashn(human, garment, category=task.get("category", "auto"))
        elif model_name == "imageapps":
            r = tryon_with_imageapps(human, garment)
        else:
            return None

        elapsed = time.time() - start

        # 下载到标准输出路径
        download_image(r.image_url, out_path)
        print(f"    Done in {elapsed:.1f}s")
        return out_path
    except Exception as e:
        print(f"    ERROR ({model_name}): {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Virtual try-on batch generator")
    parser.add_argument("--task", type=str, default=None, help="Run only this task_id")
    parser.add_argument("--model", type=str, default=None,
                        help=f"Comma-separated models (default: all). Options: {','.join(ALL_TRYON_NAMES)}")
    args = parser.parse_args()

    ensure_auth()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    tasks = parse_tasks(TASKS_PATH)
    if not tasks:
        sys.exit("No tasks found in tryon_tasks.md")

    if args.task:
        tasks = [t for t in tasks if t["task_id"] == args.task]
        if not tasks:
            sys.exit(f"Task {args.task} not found")

    models = ALL_TRYON_NAMES
    if args.model:
        models = [m.strip() for m in args.model.split(",") if m.strip() in ALL_TRYON_NAMES]
        if not models:
            sys.exit(f"Invalid models. Choose from: {', '.join(ALL_TRYON_NAMES)}")

    total_tasks = len(tasks)
    total_models = len(models)
    print(f"Tasks file: {TASKS_PATH}")
    print(f"Tasks: {total_tasks}, Models per task: {total_models}")
    print(f"Expected output: up to {total_tasks * total_models} images")
    print("=" * 60)

    summary = {"ok": 0, "fail": 0}
    all_start = time.time()

    for ti, task in enumerate(tasks):
        tid = task["task_id"]
        print(f"\n{'=' * 60}")
        print(f"TASK {tid} [{ti + 1}/{total_tasks}]")
        print(f"  Product: {task['product_image']}")
        print(f"  Model:   {task['model_image']}")
        print(f"  Desc:    {task['garment_description']}")
        print("=" * 60)

        for mi, model_name in enumerate(models):
            print(f"\n  [{mi + 1}/{total_models}] {model_name.upper()}")
            image_path = run_tryon(task, model_name)
            if image_path:
                print(f"    Saved: {image_path}")
                summary["ok"] += 1
            else:
                summary["fail"] += 1

    elapsed = time.time() - all_start
    print(f"\n{'=' * 60}")
    print("SUMMARY")
    print("=" * 60)
    print(f"  Images:  {summary['ok']} ok, {summary['fail']} failed")
    print(f"  Time:    {elapsed:.0f}s")
    print(f"  Output:  {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
