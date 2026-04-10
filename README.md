# fal.ai Virtual Try-On Evaluation

Validate fal.ai's AI-powered virtual try-on APIs for SHEIN product imagery. Two independent applications:

1. **Virtual Try-On** — product image + model image → try-on image
2. **Product Video** — product image + text prompt → video

**DCP**: [USAI-39](https://dcp.sheincorp.cn/jira/browse/USAI-39)
**GitLab**: [us-ai-ce/fal-ai](https://gitlab.sheincorp.cn/us-ai-ce/fal-ai)

## Table of Contents

- [Quick Start](#quick-start)
- [Available Models](#available-models)
- [Applications](#applications)
- [Project Structure](#project-structure)
- [Benchmarks](#benchmarks)
- [References](#references)

## Quick Start

**Requirements**: Python 3.10+, `fal-client`, `Pillow`, `requests`, `python-dotenv` (see `requirements.txt`)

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

<details>
<summary><strong>Legacy Scripts</strong> (early-stage demos, kept for reference)</summary>

**`demo.py`** — Quick multi-model demo

```bash
python src/demo.py [--models idm,catvton,fashn] [--video-model standard|pro] [--no-video]
```

**`run_video_tasks.py`** — Try-on + video pipeline

```bash
python src/run_video_tasks.py [--task ID] [--models idm,catvton,fashn] [--video-model standard|pro] [--video-only]
```

**`main.py`** — Core CLI

```bash
python src/main.py single --model front_1.jpg --product 1.jpg [--strategy idm|catvton|fashn]
python src/main.py batch [--strategy idm|catvton|fashn]
python src/main.py video --image output/front_1_x_1.jpg [--video-model standard|pro]
python src/main.py full [--strategy idm|catvton|fashn] [--video-model standard|pro]
```

</details>

## Available Models

### Try-On Models — product image + model image → try-on image

| Short Name | Model ID | Description | Key Input | Output | Cost |
|-----------|----------|-------------|-----------|--------|------|
| `idm` | `fal-ai/idm-vton` | IDM-VTON — classic virtual try-on | `description` (garment text) | 1024×1024 JPG + mask | $0.000575/call |
| `catvton` | `fal-ai/cat-vton` | CATVTon — cloth-type aware try-on | `cloth_type` (upper/lower/overall) | 768x1024 JPG | $0.00111/call |
| `fashn` | `fal-ai/fashn/tryon/v1.5` | FASHN v1.5 — high-precision try-on | `category` (tops/bottoms/one-pieces) | 576×864 PNG | $0.075/call |
| `imageapps` | `fal-ai/image-apps-v2/virtual-try-on` | Image Apps V2 — 4K virtual try-on | person + clothing images | 4K (3:4) JPG | $0.04/call |

### Product Video Models — product image + text prompt → video

| Short Name | Model ID | Description | Max Resolution | Duration | Cost |
|-----------|----------|-------------|---------------|----------|------|
| `kling3` | `fal-ai/kling-video/v3/pro/image-to-video` | Kling Video 3.0 Pro — latest, supports audio | N/A (由输入图片决定) | 5/10s | $0.112/s ($0.168/s with audio) |
| `kling25` | `fal-ai/kling-video/v2.5-turbo/pro/image-to-video` | Kling Video 2.5 Turbo Pro — high fluidity | N/A (由输入图片决定) | 5/10s | $0.07/s |
| `sora2` | `fal-ai/sora-2/image-to-video/pro` | Sora 2 Pro — longest duration | 1080p | 4/8/12/16/20s | $0.30/s for 720p, $0.50/s for 1080p |
| `veo31` | `fal-ai/veo3.1/image-to-video` | Veo 3.1 — highest quality | 4K | 4/6/8s | $0.20/s for 720p/1080p, $0.40/s for 4k, audio additional $0.20/s |
| `pixverse` | `fal-ai/pixverse/v6/image-to-video` | PixVerse V6 — budget-friendly | 1080p | 1-15s | $0.025-$0.115/s |
| `wan27` | `fal-ai/wan/v2.7/image-to-video` | Wan 2.7 — flexible duration | 1080p | 2-15s | $0.10/s |
| `seedance2` | `bytedance/seedance-2.0/image-to-video` | Seedance 2.0 (ByteDance) — native audio, camera control | 720p | 4-15s | $0.3024/s |

## Applications

### Virtual Try-On (`run_tryon.py`)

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

### Product Video (`run_product_video.py`)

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
| `--model` | all (7 models) | Comma-separated video models |
| `--task` | all | Run only the specified task_id |

**Output**: `output/pvideo_task{id}_{model}.mp4`

## Project Structure

```
docs/tryon_tasks.md ──parse──→ run_tryon.py
                                 └─→ idm / catvton / fashn  → tryon_taskN_*.jpg

docs/product_video_tasks.md ──parse──→ run_product_video.py
                                        └─→ kling3 / kling25 / sora2 / veo31
                                             / pixverse / wan27 / seedance2  → pvideo_taskN_*.mp4

config.py  ──registry──→ TRYON_MODELS          {"idm", "catvton", "fashn", "imageapps"}
                          PRODUCT_VIDEO_MODELS  {"kling3", "kling25", "sora2", "veo31", "pixverse", "wan27", "seedance2"}
```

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
│   ├── resources.md            # Reference links
│   └── dcp_requirement.md      # DCP requirement doc
├── images/
│   ├── product/                # 8 flat-lay garment images (1.jpg–8.jpg)
│   └── studio/                 # 8 model images (front/back/side/complex ×2)
├── output/                     # Generated images & videos (git-ignored)
├── requirements.txt
└── .env                        # FAL_KEY (git-ignored)
```

## Benchmarks

### Virtual Try-On

64 个试穿任务（8 商品 × 8 模特，`docs/tryon_tasks.md`），每个任务分别使用试穿模型生成效果图。

| 模型 | Resolution | 最小运行时间 | 最大运行时间 | 平均运行时间 | 预估单价/图 |
|------|-----------|------------|------------|------------|------------|
| CATVTon | 768×1024 | 10.1s | 1026.1s* | 13.4s† | $0.00111 |
| FASHN v1.5 | 576×864 | 13.1s | 32.5s | 17.0s | $0.075 |
| IDM-VTON | 1024×1024 | 19.5s | 136.1s | 75.5s (~1min 16s) | $0.000575 |
| Image Apps V2 | 4K (3:4) | 28.1s | 63.3s | 38.9s | $0.04 |

> *CATVTon 冷启动异常值（1 次）；†排除异常值后的平均。
> Image Apps V2: 61/64 成功，3 个因内容审核拦截。
> 测试时间：2026-04-08 / 2026-04-09，通过 fal.ai API 调用，网络环境可能影响实际耗时。

### Product Video Generation

8 个商品图任务（`docs/product_video_tasks.md`），每个任务请求 15s 视频，各模型根据自身限制生成实际时长的视频。

| 模型 | Resolution | 视频时长 | 最小运行时间 | 最大运行时间 | 平均运行时间 | 预估单价/视频 |
|------|-----------|---------|------------|------------|------------|--------------|
| Kling Video 2.5 Turbo Pro | N/A | 10s | 85.1s | 128.8s | 105.6s (~1min 46s) | $0.70 |
| Kling Video 3.0 Pro | N/A | 10s | 165.8s | 287.3s | 217.0s (~3min 37s) | $1.68 |
| PixVerse V6 | 1080p | 15s | 256.0s | 270.7s | 261.3s (~4min 21s) | $1.35 |
| Veo 3.1 | 1080p | 8s | 119.5s | 155.1s | 137.5s (~2min 18s) | $3.20 |
| Veo 3.1 | 4k | 8s | 354.0s | 583.4s | 406.3s (~6min 46s) | $4.80 |
| Sora 2 | 720p | 16s | 267.0s | 318.3s | 291.6s (~4min 52s) | $1.60 |
| Sora 2 Pro | 1080p | 16s | 727.0s | 2724.3s | 1111.0s (~18min 31s) | $8.00 |
| Wan 2.7 | 720p | 15s | 475.2s | 1155.6s | 803.9s (~13min 24s) | $1.50 |
| Wan 2.7 | 1080p | 15s | 1204.9s | 3884.0s | 2128.9s (~35min 29s) | $2.25 |
| Seedance 2.0 | 720p | 15s | 148.3s | 216.8s | 182.5s (~3min 3s) | $4.54 |

> Sora 2 720p 使用 standard 端点（$0.10/s）；1080p 使用 Pro 端点（$0.50/s）。
> 测试时间：2026-04-08 / 2026-04-09，通过 fal.ai API 调用，网络环境可能影响实际耗时。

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
