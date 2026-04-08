# fal.ai Virtual Try-On Evaluation

Validate fal.ai's AI-powered virtual try-on APIs for SHEIN product imagery. Generates try-on images and runway videos from flat product photos + studio model photos.

**DCP**: [USAI-39](https://dcp.sheincorp.cn/jira/browse/USAI-39)
**GitLab**: [us-ai-ce/fal-ai](https://gitlab.sheincorp.cn/us-ai-ce/fal-ai)

## Available Models

### Try-On Models (Image Generation)

| Short Name | Model ID | Description | Key Input | Output | Cost |
|-----------|----------|-------------|-----------|--------|------|
| `idm` | `fal-ai/idm-vton` | IDM-VTON — classic virtual try-on | `description` (garment text) | 1024×1024 JPG + mask | ~$0/call |
| `catvton` | `fal-ai/cat-vton` | CATVTon — cloth-type aware try-on | `cloth_type` (upper/lower/overall) | portrait 4:3 JPG | ~$0/call |
| `fashn` | `fal-ai/fashn/tryon/v1.5` | FASHN v1.5 — high-precision try-on | `category` (tops/bottoms/one-pieces) | 576×864 PNG | $0.075/call |

### Video Models (Video Generation)

| Short Name | Model ID | Description | Duration | Cost |
|-----------|----------|-------------|----------|------|
| `standard` | `fal-ai/kling-video/v2.1/standard/image-to-video` | Kling v2.1 Standard — cost-efficient | 5s / 10s | $0.28/5s |
| `pro` | `fal-ai/kling-video/v2.1/pro/image-to-video` | Kling v2.1 Pro — higher quality | 5s / 10s | ~$0.56/5s |

All model short names can be used directly in `--models` and `--video-model` CLI flags.

## Pipeline

```
images/product/ (garment)     images/studio/ (model)
        │                            │
        └────────────┬───────────────┘
                     │  upload via fal_client
                     ▼
    ┌────────────────────────────────────┐
    │  idm / catvton / fashn             │  → try-on image (JPG/PNG)
    └────────────────┬───────────────────┘
                     │
                     ▼
    ┌────────────────────────────────────┐
    │  standard / pro (Kling v2.1)       │  → runway video (MP4)
    └────────────────────────────────────┘
```

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env in project root (NOT committed)
echo "FAL_KEY=your_fal_api_key" > .env

# 3. Quick demo — all 3 try-on models + video
python src/demo.py

# 4. Demo with specific models only
python src/demo.py --models idm,fashn --video-model standard

# 5. Template-driven batch — edit docs/video_tasks.md then run
python src/run_video_tasks.py
```

## CLI Reference

### `demo.py` — Quick Multi-Model Demo

```bash
python src/demo.py [--models idm,catvton,fashn] [--video-model standard|pro] [--no-video]
```

| Flag | Default | Description |
|------|---------|-------------|
| `--models` | all (`idm,catvton,fashn`) | Comma-separated try-on models to run |
| `--video-model` | `pro` | Video model tier: `standard` or `pro` |
| `--no-video` | off | Skip video generation, only do try-on |

### `run_video_tasks.py` — Template-Driven Batch

```bash
python src/run_video_tasks.py [--task ID] [--models idm,catvton,fashn] [--video-model standard|pro] [--video-only]
```

| Flag | Default | Description |
|------|---------|-------------|
| `--task` | all | Run only the specified task_id |
| `--models` | all (`idm,catvton,fashn`) | Comma-separated try-on models |
| `--video-model` | `pro` | Video model tier: `standard` or `pro` |
| `--video-only` | off | Skip try-on, generate videos from existing images |

### `main.py` — Core CLI

```bash
# Single try-on (specify one model)
python src/main.py single --model front_1.jpg --product 1.jpg [--strategy idm|catvton|fashn]

# Batch try-on (8×8 = 64 combinations, one model at a time)
python src/main.py batch [--strategy idm|catvton|fashn]

# Video from try-on image
python src/main.py video --image output/front_1_x_1.jpg [--video-model standard|pro] [--duration 5|10]

# Full pipeline (batch try-on + video)
python src/main.py full [--strategy idm|catvton|fashn] [--video-model standard|pro] [--duration 5]
```

## Template-Driven Workflow

Two markdown files drive code execution — **edit the template, run the script, get results**.

### Image Catalog (`docs/image_catalog.md`)

Stores metadata for all input images. Code reads `description`, `cloth_type`, `category` at runtime.

```markdown
## Product Images
| filename | cloth_type | category | description |
|----------|-----------|----------|-------------|
| 1.jpg    | lower     | bottoms  | a white high-waisted pleated mini skirt |

## Studio Images
| filename      | pose  | scene          | description |
|---------------|-------|----------------|-------------|
| front_1.jpg   | front | indoor studio  | Asian female model, purple crop top... |
```

### Video Tasks (`docs/video_tasks.md`)

Define end-to-end tasks: garment + model → try-on (×N models) → video (×N videos).

```markdown
## Tasks
| task_id | garment_image | model_image | garment_description | cloth_type | category | video_prompt | video_duration |
|---------|---------------|-------------|---------------------|-----------|----------|-------------|----------------|
| 1 | images/product/1.jpg | images/studio/front_1.jpg | a white pleated skirt | lower | bottoms | A model walking... | 5 |
```

**Output naming:**

```
output/
├── task1_idm.jpg       task1_idm.mp4
├── task1_catvton.jpg   task1_catvton.mp4
├── task1_fashn.jpg     task1_fashn.mp4
└── ...
```

### Architecture: Template → Code Flow

```
docs/image_catalog.md ──parse──→ config.py
                                   ├─→ PRODUCT_DESCRIPTIONS   (idm)
                                   ├─→ PRODUCT_CLOTH_TYPES    (catvton)
                                   └─→ PRODUCT_CATEGORIES     (fashn)

docs/video_tasks.md ──parse──→ run_video_tasks.py
                                   ├─→ idm / catvton / fashn  → taskN_*.jpg
                                   └─→ standard / pro         → taskN_*.mp4

config.py  ──registry──→ TRYON_MODELS   {"idm", "catvton", "fashn"}
                         VIDEO_MODELS   {"standard", "pro"}
```

## Project Structure

```
fal-ai/
├── src/
│   ├── config.py               # Config, model registry, catalog parser
│   ├── main.py                 # CLI (single / batch / video / full)
│   ├── demo.py                 # Quick multi-model demo
│   ├── run_video_tasks.py      # Template-driven batch runner
│   ├── api/
│   │   ├── fal_client.py       # Auth verification
│   │   ├── virtual_tryon.py    # IDM-VTON, CATVTon, FASHN wrappers
│   │   └── video_generator.py  # Kling v2.1 Standard/Pro wrapper
│   └── utils/
│       └── image_utils.py      # upload, download, list, validate
├── docs/
│   ├── image_catalog.md        # Image metadata (editable descriptions)
│   ├── video_tasks.md          # Video generation task template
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

## References

- [fal.ai Documentation](https://fal.ai/docs/documentation)
- [IDM-VTON](https://fal.ai/models/fal-ai/idm-vton)
- [CATVTon](https://fal.ai/models/fal-ai/cat-vton)
- [FASHN v1.5](https://fal.ai/models/fal-ai/fashn/tryon/v1.5)
- [Kling v2.1 Standard](https://fal.ai/models/fal-ai/kling-video/v2.1/standard/image-to-video)
- [Kling v2.1 Pro](https://fal.ai/models/fal-ai/kling-video/v2.1/pro/image-to-video)
- [Full Requirement Doc (SDoc)](https://sdoc.sheingroup.net/docs/3312575783405105152)
