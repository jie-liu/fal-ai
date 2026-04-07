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
          ┌─────────────────────┐
          │  IDM-VTON / CATVTon │  → try-on image (JPG)
          └──────────┬──────────┘
                     │  (optional)
                     ▼
          ┌─────────────────────┐
          │  Kling v2.1 Video   │  → runway video (MP4)
          └─────────────────────┘
```

## Models

| Model | ID | Use Case |
|-------|----|----------|
| IDM-VTON | `fal-ai/idm-vton` | Image try-on with garment text description |
| CATVTon | `fal-ai/cat-vton` | Image try-on with explicit cloth-type control |
| Kling v2.1 | `fal-ai/kling-video/v2.1/standard/image-to-video` | VTON image → runway video |

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env in project root (NOT committed)
echo "FAL_KEY=your_fal_api_key" > .env

# 3. Single image try-on
python src/main.py single --model front_1.jpg --product 1.jpg

# 4. Batch try-on (8 models × 8 products = 64 combinations)
python src/main.py batch --strategy idm

# 5. Generate video from a try-on result
python src/main.py video --image output/front_1_x_1.jpg

# 6. Full pipeline (batch try-on + video generation)
python src/main.py full
```

## CLI Reference

### `single` — Single image try-on

```bash
python src/main.py single --model <studio_file> --product <product_file> [options]
```

| Flag | Default | Description |
|------|---------|-------------|
| `--model` | *(required)* | Model image filename in `images/studio/` |
| `--product` | *(required)* | Product image filename in `images/product/` |
| `--strategy` | `idm` | VTON model: `idm` or `catvton` |
| `--cloth-type` | `upper` | Cloth type for CATVTon |
| `--description` | auto | Garment description for IDM-VTON (overrides config) |

### `batch` — Batch try-on (all combinations)

```bash
python src/main.py batch [--strategy idm|catvton] [--cloth-type upper]
```

Runs all 64 (8×8) model×product combinations. Failures are logged and skipped.

### `video` — Generate runway video

```bash
python src/main.py video --image <path_or_url> [--duration 5|10] [--prompt "..."]
```

### `full` — Full pipeline

```bash
python src/main.py full [--strategy idm] [--duration 5]
```

Runs batch try-on, then generates videos for all successful results.

## Project Structure

```
fal-ai/
├── src/
│   ├── config.py               # Global config: paths, model IDs, defaults, product descriptions
│   ├── main.py                 # CLI entry-point (single / batch / video / full)
│   ├── api/
│   │   ├── fal_client.py       # Auth verification helper
│   │   ├── virtual_tryon.py    # IDM-VTON & CATVTon wrappers + batch_tryon()
│   │   └── video_generator.py  # Kling v2.1 wrapper + batch_generate_video()
│   └── utils/
│       └── image_utils.py      # upload_image(), download_image(), list_images()
├── images/
│   ├── product/                # 8 flat-lay garment images (1.jpg–8.jpg)
│   └── studio/                 # 8 model images (front/back/side/complex ×2)
├── output/                     # Generated images & videos (git-ignored)
├── docs/                       # Requirement docs, resources
├── requirements.txt
└── .env                        # FAL_KEY (git-ignored, create manually)
```

## Input Data

- **Product images** (`images/product/`): 8 JPEG flat-lay garment shots (1.jpg–8.jpg), with SHEIN watermark
- **Studio images** (`images/studio/`): 8 JPEG model photos — `front_1`, `front_2`, `back_1`, `back_2`, `side_1`, `side_2`, `complex_1`, `complex_2`

## Tech Stack

- Python 3.10+
- `fal-client` — fal.ai inference SDK
- `Pillow` — image validation
- `requests` — HTTP downloads
- `python-dotenv` — `.env` loading

## Acceptance Criteria

| Dimension | Criterion |
|-----------|-----------|
| Functional | `python src/main.py single` completes without error and produces a valid JPG |
| Batch coverage | All 64 IDM-VTON combinations execute; success rate ≥ 90% |
| Image quality | ≥ 70% of generated images rated "acceptable" in manual review |
| Video generation | At least 8 Kling videos generated successfully |
| Latency | Single IDM-VTON ≤ 60s; single Kling 5s video ≤ 120s |
| Code quality | All `src/` modules importable; no hard-coded API keys |

## References

- [fal.ai Documentation](https://fal.ai/docs/documentation)
- [IDM-VTON Model](https://fal.ai/models/fal-ai/idm-vton)
- [CATVTon Model](https://fal.ai/models/fal-ai/cat-vton)
- [Kling v2.1 Image-to-Video](https://fal.ai/models/fal-ai/kling-video/v2.1/standard/image-to-video)
- [Full Requirement Doc (SDoc)](https://sdoc.sheingroup.net/docs/3312575783405105152)
