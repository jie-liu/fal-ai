# fal.ai Virtual Try-On Evaluation

Validate fal.ai's AI-powered virtual try-on APIs for SHEIN product imagery. Generates try-on images and runway videos from flat product photos + studio model photos.

**DCP**: [USAI-39](https://dcp.sheincorp.cn/jira/browse/USAI-39)
**GitLab**: [us-ai-ce/fal-ai](https://gitlab.sheincorp.cn/us-ai-ce/fal-ai)

## Pipeline

```
images/product/ (garment)     images/studio/ (model)
        │                            │
        └────────────┬───────────────┘
                     │  upload via fal_client
                     ▼
    ┌────────────────────────────────────┐
    │  IDM-VTON / CATVTon / FASHN v1.5  │  → try-on image (JPG)
    └────────────────┬───────────────────┘
                     │  Kling v2.1 Pro
                     ▼
    ┌────────────────────────────────────┐
    │  Kling v2.1 Image-to-Video        │  → runway video (MP4)
    └────────────────────────────────────┘
```

## Models

| Model | ID | Use Case |
|-------|----|----------|
| IDM-VTON | `fal-ai/idm-vton` | Image try-on — needs garment text description |
| CATVTon | `fal-ai/cat-vton` | Image try-on — explicit cloth-type control |
| FASHN v1.5 | `fal-ai/fashn/tryon/v1.5` | Image try-on — high precision, 576×864 output |
| Kling v2.1 Pro | `fal-ai/kling-video/v2.1/pro/image-to-video` | Try-on image → runway video |

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env in project root (NOT committed)
echo "FAL_KEY=your_fal_api_key" > .env

# 3. Quick demo: 1 image × 3 models + video
python src/demo.py

# 4. Template-driven batch: edit docs/video_tasks.md then run
python src/run_video_tasks.py
```

## Template-Driven Workflow

The project supports two markdown templates that drive code execution — **edit the template, run the script, get results**.

### Image Catalog (`docs/image_catalog.md`)

Stores metadata for all input images. Code reads `description`, `cloth_type`, `category` at runtime.

```markdown
## Product Images
| filename | cloth_type | category | description |
|----------|-----------|----------|-------------|
| 1.jpg    | lower     | bottoms  | a white high-waisted pleated mini skirt |
| ...      | ...       | ...      | ... |

## Studio Images
| filename      | pose  | scene                    | description |
|---------------|-------|--------------------------|-------------|
| front_1.jpg   | front | indoor studio, grey wall  | Asian female model, purple crop top... |
```

Used by `src/main.py`, `src/demo.py`, and `src/run_video_tasks.py`. Edit descriptions to improve try-on accuracy.

### Video Tasks (`docs/video_tasks.md`)

Define end-to-end tasks: garment + model → try-on (×3 models) → video (×3 videos).

```markdown
## Tasks
| task_id | garment_image | model_image | garment_description | cloth_type | category | video_prompt | video_duration |
|---------|---------------|-------------|---------------------|-----------|----------|-------------|----------------|
| 1 | images/product/1.jpg | images/studio/front_1.jpg | a white pleated skirt | lower | bottoms | A model walking on a runway... | 5 |
| 2 | images/product/5.jpg | images/studio/front_2.jpg | an olive wrap blouse | upper | tops | A model posing in sunlight... | 5 |
```

**Run:**

```bash
# Run all tasks (each task → 3 try-on images + 3 videos)
python src/run_video_tasks.py

# Run a single task
python src/run_video_tasks.py --task 1

# Only specific models
python src/run_video_tasks.py --models idm,fashn

# Skip try-on, regenerate videos from existing images
python src/run_video_tasks.py --video-only
```

**Output naming:**

```
output/
├── task1_idm.jpg       task1_idm.mp4
├── task1_catvton.jpg   task1_catvton.mp4
├── task1_fashn.jpg     task1_fashn.mp4
├── task2_idm.jpg       task2_idm.mp4
└── ...
```

### Architecture: Template → Code Flow

```
docs/image_catalog.md ──parse──→ config.py
                                   │
                                   ├─→ PRODUCT_DESCRIPTIONS  (IDM-VTON)
                                   ├─→ PRODUCT_CLOTH_TYPES   (CATVTon)
                                   └─→ PRODUCT_CATEGORIES    (FASHN)

docs/video_tasks.md ──parse──→ run_video_tasks.py
                                   │
                                   ├─→ tryon_with_idm()      → taskN_idm.jpg
                                   ├─→ tryon_with_catvton()   → taskN_catvton.jpg
                                   ├─→ tryon_with_fashn()     → taskN_fashn.jpg
                                   └─→ Kling v2.1 Pro         → taskN_*.mp4
```

## CLI Reference

### `main.py` — Core CLI

```bash
# Single try-on
python src/main.py single --model front_1.jpg --product 1.jpg [--strategy idm|catvton]

# Batch try-on (8×8 = 64 combinations)
python src/main.py batch [--strategy idm|catvton]

# Video from try-on image
python src/main.py video --image output/front_1_x_1.jpg [--duration 5|10]

# Full pipeline (batch + video)
python src/main.py full [--strategy idm] [--duration 5]
```

### `demo.py` — Quick 3-Model Demo

```bash
python src/demo.py    # front_1.jpg × 1.jpg → IDM + CATVTon + FASHN + Kling Pro video
```

### `run_video_tasks.py` — Template-Driven Batch

```bash
python src/run_video_tasks.py [--task ID] [--models idm,catvton,fashn] [--video-only]
```

## Project Structure

```
fal-ai/
├── src/
│   ├── config.py               # Config + catalog parser (reads image_catalog.md)
│   ├── main.py                 # CLI entry-point (single / batch / video / full)
│   ├── demo.py                 # Quick demo: 3 models + video
│   ├── run_video_tasks.py      # Template-driven batch (reads video_tasks.md)
│   ├── api/
│   │   ├── fal_client.py       # Auth verification helper
│   │   ├── virtual_tryon.py    # IDM-VTON, CATVTon, FASHN wrappers + batch_tryon()
│   │   └── video_generator.py  # Kling v2.1 wrapper + batch_generate_video()
│   └── utils/
│       └── image_utils.py      # upload_image(), download_image(), list_images()
├── docs/
│   ├── image_catalog.md        # Image metadata template (descriptions, cloth types)
│   ├── video_tasks.md          # Video generation task template
│   ├── resources.md            # Reference links
│   └── dcp_requirement.md      # DCP requirement doc
├── images/
│   ├── product/                # 8 flat-lay garment images (1.jpg–8.jpg)
│   └── studio/                 # 8 model images (front/back/side/complex ×2)
├── output/                     # Generated images & videos (git-ignored)
├── requirements.txt
└── .env                        # FAL_KEY (git-ignored, create manually)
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
- [Kling v2.1 Pro](https://fal.ai/models/fal-ai/kling-video/v2.1/pro/image-to-video)
- [Full Requirement Doc (SDoc)](https://sdoc.sheingroup.net/docs/3312575783405105152)
