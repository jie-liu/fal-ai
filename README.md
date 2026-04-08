# fal.ai Virtual Try-On Evaluation

Validate fal.ai's AI-powered virtual try-on APIs for SHEIN product imagery. Two independent applications:

1. **Virtual Try-On** — product image + model image → try-on image
2. **Product Video** — product image + text prompt → video

**DCP**: [USAI-39](https://dcp.sheincorp.cn/jira/browse/USAI-39)
**GitLab**: [us-ai-ce/fal-ai](https://gitlab.sheincorp.cn/us-ai-ce/fal-ai)

## Table of Contents

- [Available Models](#available-models)
- [Quick Start](#quick-start)
- [Application 1: Virtual Try-On](#application-1-virtual-try-on-run_tryonpy)
- [Application 2: Product Video](#application-2-product-video-run_product_videopy)
- [Legacy Scripts](#legacy-scripts)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Benchmarks](#benchmarks)
- [References](#references)

## Available Models

### Try-On Models (Image Generation)

| Short Name | Model ID | Description | Key Input | Output | Cost |
|-----------|----------|-------------|-----------|--------|------|
| `idm` | `fal-ai/idm-vton` | IDM-VTON — classic virtual try-on | `description` (garment text) | 1024×1024 JPG + mask | ~$0/call |
| `catvton` | `fal-ai/cat-vton` | CATVTon — cloth-type aware try-on | `cloth_type` (upper/lower/overall) | portrait 4:3 JPG | ~$0/call |
| `fashn` | `fal-ai/fashn/tryon/v1.5` | FASHN v1.5 — high-precision try-on | `category` (tops/bottoms/one-pieces) | 576×864 PNG | $0.075/call |

### Product Video Models (Image → Video)

| Short Name | Model ID | Description | Max Resolution | Duration | Cost |
|-----------|----------|-------------|---------------|----------|------|
| `kling3` | `fal-ai/kling-video/v3/pro/image-to-video` | Kling v3 Pro — latest, supports audio | 4K | 5/10s | $0.112/s |
| `kling25` | `fal-ai/kling-video/v2.5-turbo/pro/image-to-video` | Kling v2.5 Turbo Pro — high fluidity | 4K | 5/10s | $0.07/s |
| `sora2` | `fal-ai/sora-2/image-to-video` | Sora 2 (OpenAI) — longest duration | 720p | 4/8/12/16/20s | $0.10/s |
| `veo31` | `fal-ai/veo3.1/image-to-video` | Veo 3.1 (Google) — highest quality | 4K | 4/6/8s | $0.20/s |
| `pixverse` | `fal-ai/pixverse/v6/image-to-video` | PixVerse V6 — budget-friendly | 1080p | 1-15s | $0.025-$0.115/s |
| `wan27` | `fal-ai/wan/v2.7/image-to-video` | Wan 2.7 (Alibaba) — flexible duration | 720p | 2-15s | $0.10/s |

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env in project root (NOT committed)
echo "FAL_KEY=your_fal_api_key" > .env

# 3. Virtual try-on — product + model → image
python src/run_tryon.py

# 4. Product video — product + text → video
python src/run_product_video.py
```

## Application 1: Virtual Try-On (`run_tryon.py`)

Generate try-on images from product photos + model photos.

**Input**: `docs/tryon_tasks.md`

```markdown
## Tasks
| task_id | product_image | model_image | garment_description | cloth_type | category |
|---------|---------------|-------------|---------------------|-----------|----------|
| 1 | images/product/1.jpg | images/studio/front_1.jpg | 白色高腰百褶迷你短裙 | lower | bottoms |
```

**Usage**:

```bash
python src/run_tryon.py                      # all tasks × all models
python src/run_tryon.py --model idm,fashn    # specific models
python src/run_tryon.py --task 1             # specific task
```

| Flag | Default | Description |
|------|---------|-------------|
| `--model` | all (`idm,catvton,fashn`) | Comma-separated try-on models |
| `--task` | all | Run only the specified task_id |

**Output**: `output/tryon_task{id}_{model}.jpg`

## Application 2: Product Video (`run_product_video.py`)

Generate videos from product photos + text descriptions. Supports Chinese and English prompts.

**Input**: `docs/product_video_tasks.md`

```markdown
## Tasks
| task_id | product_image | prompt | duration |
|---------|---------------|--------|----------|
| 1 | images/product/1.jpg | 白色百褶裙在T台上展示，镜头缓慢环绕... | 5 |
```

**Usage**:

```bash
python src/run_product_video.py                      # all tasks × all models
python src/run_product_video.py --model kling25,sora2 # specific models
python src/run_product_video.py --task 1              # specific task
```

| Flag | Default | Description |
|------|---------|-------------|
| `--model` | all (6 models) | Comma-separated video models |
| `--task` | all | Run only the specified task_id |

**Output**: `output/pvideo_task{id}_{model}.mp4`

## Legacy Scripts

### `demo.py` — Quick Multi-Model Demo

```bash
python src/demo.py [--models idm,catvton,fashn] [--video-model standard|pro] [--no-video]
```

### `run_video_tasks.py` — Try-On + Video Pipeline

```bash
python src/run_video_tasks.py [--task ID] [--models idm,catvton,fashn] [--video-model standard|pro] [--video-only]
```

### `main.py` — Core CLI

```bash
python src/main.py single --model front_1.jpg --product 1.jpg [--strategy idm|catvton|fashn]
python src/main.py batch [--strategy idm|catvton|fashn]
python src/main.py video --image output/front_1_x_1.jpg [--video-model standard|pro]
python src/main.py full [--strategy idm|catvton|fashn] [--video-model standard|pro]
```

## Architecture

```
docs/tryon_tasks.md ──parse──→ run_tryon.py
                                 └─→ idm / catvton / fashn  → tryon_taskN_*.jpg

docs/product_video_tasks.md ──parse──→ run_product_video.py
                                        └─→ kling3 / kling25 / sora2
                                             / veo31 / pixverse / wan27  → pvideo_taskN_*.mp4

docs/image_catalog.md ──parse──→ config.py
                                   ├─→ PRODUCT_DESCRIPTIONS   (idm)
                                   ├─→ PRODUCT_CLOTH_TYPES    (catvton)
                                   └─→ PRODUCT_CATEGORIES     (fashn)

config.py  ──registry──→ TRYON_MODELS          {"idm", "catvton", "fashn"}
                          PRODUCT_VIDEO_MODELS  {"kling3", "kling25", "sora2", "veo31", "pixverse", "wan27"}
```

## Project Structure

```
fal-ai/
├── src/
│   ├── config.py               # Config, model registries, catalog parser
│   ├── run_tryon.py            # App 1: virtual try-on batch runner
│   ├── run_product_video.py    # App 2: product video batch runner
│   ├── main.py                 # Legacy CLI (single / batch / video / full)
│   ├── demo.py                 # Quick multi-model demo
│   ├── run_video_tasks.py      # Legacy try-on + video pipeline
│   ├── api/
│   │   ├── fal_client.py       # Auth verification
│   │   ├── virtual_tryon.py    # IDM-VTON, CATVTon, FASHN wrappers
│   │   └── video_generator.py  # Kling v2.1 Standard/Pro wrapper
│   └── utils/
│       └── image_utils.py      # upload, download, list, validate
├── docs/
│   ├── tryon_tasks.md          # Try-on task template (App 1 input)
│   ├── product_video_tasks.md  # Product video task template (App 2 input)
│   ├── image_catalog.md        # Image metadata (descriptions)
│   ├── video_tasks.md          # Legacy video task template
│   ├── resources.md            # Reference links
│   └── dcp_requirement.md      # DCP requirement doc
├── images/
│   ├── product/                # 8 flat-lay garment images (1.jpg–8.jpg)
│   └── studio/                 # 8 model images (front/back/side/complex ×2)
├── output/                     # Generated images & videos (git-ignored)
├── requirements.txt
└── .env                        # FAL_KEY (git-ignored)
```

## Tech Stack

- Python 3.10+
- `fal-client` — fal.ai inference SDK
- `Pillow` — image validation
- `requests` — HTTP downloads
- `python-dotenv` — `.env` loading

## Benchmarks

### Virtual Try-On

64 个试穿任务（8 商品 × 8 模特，`docs/tryon_tasks.md`），每个任务分别使用 3 个试穿模型生成效果图，共 192 张。

| 模型 | 最小时间 | 最大时间 | 平均时间 |
|------|---------|---------|---------|
| CATVTon | 10.1s | 1026.1s* | 13.4s† |
| FASHN v1.5 | 13.1s | 32.5s | 17.0s |
| IDM-VTON | 19.5s | 136.1s | 75.5s (~1min 16s) |

> *CATVTon 冷启动异常值（1 次）；†排除异常值后的平均。
> 测试时间：2026-04-08，通过 fal.ai API 调用，网络环境可能影响实际耗时。

### Product Video Generation

8 个商品图任务（`docs/product_video_tasks.md`），每个任务使用全部 6 个视频模型生成约 10–15s 的商品展示视频，共 48 个视频。

| 模型 | 最小时间 | 最大时间 | 平均时间 |
|------|---------|---------|---------|
| Kling v2.5 Turbo Pro | 85.1s | 128.8s | 105.6s (~1min 46s) |
| Veo 3.1 | 119.5s | 155.1s | 137.5s (~2min 18s) |
| Kling v3 Pro | 165.8s | 287.3s | 217.0s (~3min 37s) |
| PixVerse V6 | 256.0s | 270.7s | 261.3s (~4min 21s) |
| Sora 2 | 267.0s | 318.3s | 291.6s (~4min 52s) |
| Wan 2.7 | 475.2s | 1155.6s | 803.9s (~13min 24s) |

> 测试时间：2026-04-08，通过 fal.ai API 调用，网络环境可能影响实际耗时。

## References

- [fal.ai Documentation](https://fal.ai/docs/documentation)
- [IDM-VTON](https://fal.ai/models/fal-ai/idm-vton)
- [CATVTon](https://fal.ai/models/fal-ai/cat-vton)
- [FASHN v1.5](https://fal.ai/models/fal-ai/fashn/tryon/v1.5)
- [Kling v3 Pro](https://fal.ai/models/fal-ai/kling-video/v3/pro/image-to-video)
- [Kling v2.5 Turbo Pro](https://fal.ai/models/fal-ai/kling-video/v2.5-turbo/pro/image-to-video)
- [Sora 2](https://fal.ai/models/fal-ai/sora-2/image-to-video)
- [Veo 3.1](https://fal.ai/models/fal-ai/veo3.1/image-to-video)
- [PixVerse V6](https://fal.ai/models/fal-ai/pixverse/v6/image-to-video)
- [Wan 2.7](https://fal.ai/models/fal-ai/wan/v2.7/image-to-video)
- [Full Requirement Doc (SDoc)](https://sdoc.sheingroup.net/docs/3312575783405105152)
