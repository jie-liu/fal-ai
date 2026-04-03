# DCP Requirement Document: fal.ai Virtual Try-On (SHEIN)

---

## 1. Background & Objectives

### 1.1 Background

SHEIN's current product display relies on pre-shot studio photos. Producing try-on images for every product × model combination is both costly and time-consuming. A single seasonal launch may require hundreds of photoshoot configurations.

Recent advances in AI-based virtual try-on (VTON) make it feasible to generate realistic garment-on-model images — and even catwalk-style videos — automatically from flat product images and studio model photos. This exploration validates whether fal.ai's hosted VTON APIs meet SHEIN's quality and workflow requirements.

### 1.2 Objectives

- Validate two image try-on models (IDM-VTON, CATVTon) on SHEIN's actual product and model image assets.
- Validate the Kling v2.1 image-to-video model for generating short runway-style videos from VTON output images.
- Produce a quality assessment covering visual realism, garment fidelity, and generation speed.
- Deliver a functional Python codebase (CLI + SDK wrappers) as the engineering baseline for future productionisation.

**Output artifacts:** try-on images (JPG/PNG) and optional runway videos (MP4).

---

## 2. Input Data

### 2.1 Product Images (Garment)

| Attribute | Details |
|-----------|---------|
| Source path | `images/product/` |
| Count | 8 images (1.jpg – 8.jpg) |
| Format | JPEG, with SHEIN watermark |
| Content | Flat-lay / hanging product shots — upper-body garments |
| Notes | Watermark may affect garment boundary detection; to be assessed |

### 2.2 Model Images (Human)

| Attribute | Details |
|-----------|---------|
| Source path | `images/studio/` |
| Count | 8 images |
| Format | JPEG, studio-lit |
| Pose categories | front (×2), back (×2), side (×2), complex (×2) |
| Notes | "complex" poses (angled, seated, etc.) are harder for VTON models; included to test robustness |

**Studio image naming:** `front_1.jpg`, `front_2.jpg`, `back_1.jpg`, `back_2.jpg`, `side_1.jpg`, `side_2.jpg`, `complex_1.jpg`, `complex_2.jpg`

### 2.3 Typical Input Combinations

| Scenario | Input | Expected Output |
|----------|-------|----------------|
| Single try-on (image) | 1 front-pose model image + 1 product image | 1 VTON image |
| Batch try-on (image) | 8 model images × 8 product images | 64 VTON images |
| Video generation | 1 VTON output image + text prompt | 1 MP4 video (5 s or 10 s) |
| Full pipeline | 8 × 8 batch VTON → video for each output | 64 images + up to 64 videos |

---

## 3. Technical Approach

### 3.1 APIs / Models

#### 3.1.1 IDM-VTON — `fal-ai/idm-vton`

| Field | Details |
|-------|---------|
| Model ID | `fal-ai/idm-vton` |
| Use case | High-quality image try-on with garment text description |
| **Required inputs** | `human_image_url`, `garment_image_url`, `description` |
| Optional inputs | `num_inference_steps` (default: 30), `seed` (default: 42) |
| Outputs | `image` (try-on result, 1024 × 1024), `mask` (segmentation mask) |
| Infrastructure | GPU-A6000, keep-alive 60 s, max 5 concurrent requests |
| Pricing | $0 per compute second (research tier) |
| Strength | Strong garment texture fidelity; text description guides fit rendering |

#### 3.1.2 CATVTon — `fal-ai/cat-vton`

| Field | Details |
|-------|---------|
| Model ID | `fal-ai/cat-vton` |
| Use case | Image try-on with explicit clothing-type control |
| **Required inputs** | `human_image_url`, `garment_image_url`, `cloth_type` |
| Cloth types | `upper`, `lower`, `overall`, `inner`, `outer` |
| Optional inputs | `image_size` (default: `portrait_4_3`), `num_inference_steps` (default: 30), `guidance_scale` (default: 2.5), `seed` |
| Outputs | `image` (try-on result) |
| Infrastructure | GPU-A100 |
| Pricing | $0 per compute second (research tier) |
| Strength | Explicit cloth-type parameter makes results more predictable for fashion categories |

#### 3.1.3 Kling v2.1 Standard — `fal-ai/kling-video/v2.1/standard/image-to-video`

| Field | Details |
|-------|---------|
| Model ID | `fal-ai/kling-video/v2.1/standard/image-to-video` |
| Use case | Convert a VTON image into a runway-style video clip |
| **Required inputs** | `image_url`, `prompt` |
| Optional inputs | `duration` ("5" / "10" s), `aspect_ratio` (e.g., "9:16"), `negative_prompt`, `cfg_scale` (default: 0.5), `special_fx` (hug / kiss / heart_gesture / squish / expansion) |
| Outputs | `video.url` (MP4), `video.file_name`, `video.file_size` |
| Input formats | JPG, JPEG, PNG, WEBP, GIF, AVIF |
| Pricing | $0.28 for 5 s / $0.50 for 10 s |
| Strength | Realistic human motion; native portrait aspect-ratio support |

### 3.2 End-to-End Pipeline

```
images/product/         images/studio/
     │                       │
     └──────────┬────────────┘
                │  upload via fal_client.upload_file()
                ▼
     ┌──────────────────────┐
     │  Virtual Try-On API  │
     │  IDM-VTON or CATVTon │
     └──────────┬───────────┘
                │  image URL returned
                ▼
     ┌──────────────────────┐
     │  output/             │ ← save try-on image (JPG)
     └──────────┬───────────┘
                │  (optional) pass to video stage
                ▼
     ┌──────────────────────┐
     │  Kling v2.1 API      │ image_url + prompt → MP4
     └──────────┬───────────┘
                │
                ▼
     ┌──────────────────────┐
     │  output/             │ ← save video (MP4)
     └──────────────────────┘
```

### 3.3 Tech Stack

| Layer | Choice |
|-------|--------|
| Language | Python 3.10+ |
| Core SDK | `fal-client >= 0.10.0` |
| Image processing | `Pillow >= 10.0.0` |
| HTTP requests | `requests >= 2.31.0` |
| Config / secrets | `python-dotenv >= 1.0.0` |
| Auth | `FAL_KEY` environment variable → `Authorization: Key $FAL_KEY` |
| Inference method | `fal_client.subscribe()` (queue-backed, auto-retry) |

### 3.4 Code Structure

```
fal/
├── src/
│   ├── config.py               # Global config: paths, model IDs, default params
│   ├── main.py                 # CLI entry-point (single / batch / video / full) — stub, TODO
│   ├── api/
│   │   ├── fal_client.py       # Base SDK wrapper: run(), subscribe(), get_result()
│   │   ├── virtual_tryon.py    # IDM-VTON & CATVTon wrappers + batch_tryon()
│   │   └── video_generator.py  # Kling v2.1 wrapper + batch_generate_video()
│   └── utils/
│       └── image_utils.py      # upload_image(), download_image(), list_images()
├── images/
│   ├── product/                # 8 flat-lay garment images (1.jpg–8.jpg)
│   └── studio/                 # 8 model images (front/back/side/complex ×2)
├── output/                     # Generated images & videos (git-ignored)
├── docs/                       # All documentation files
│   ├── resources.md            # Reference links & API key index
│   ├── dcp_requirement.md      # This document
│   └── dcp_requirement.docx    # Word version
└── requirements.txt
```

### 3.5 Environment Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create .env in project root (do NOT commit)
echo "FAL_KEY=<your_fal_api_key>" > .env

# 3. Run examples
# Single image try-on
python src/main.py single --model front_1.jpg --product 1.jpg --cloth-type upper

# Batch try-on (64 combinations, IDM-VTON)
python src/main.py batch --strategy idm

# Video generation from an existing VTON image
python src/main.py video --image output/front_1_x_1.jpg

# Full pipeline (batch VTON + video for each)
python src/main.py full
```

---

## 4. MVP Scope

### 4.1 In Scope

- [ ] `src/api/fal_client.py` — Implement base fal SDK wrapper (subscribe, run, get_result)
- [ ] `src/api/virtual_tryon.py` — Implement `tryon_with_idm()`, `tryon_with_catvton()`, `batch_tryon()`
- [ ] `src/api/video_generator.py` — Implement `generate_video()`, `batch_generate_video()`
- [ ] `src/utils/image_utils.py` — Implement image upload, download, local-path listing
- [ ] `src/main.py` — Implement CLI: `single`, `batch`, `video`, `full` subcommands
- [ ] Batch run all 64 product × model combinations via IDM-VTON
- [ ] Batch run all 64 combinations via CATVTon (with `cloth_type=upper`)
- [ ] Generate Kling v2.1 videos for a representative subset of VTON results (≥ 8 clips)
- [ ] Collect quality assessment: visual scores, generation latency, API error rate

### 4.2 Out of Scope

- Training or fine-tuning any model
- Productionising into SHEIN's internal serving infrastructure
- Multi-garment try-on (2+ garments in one image)
- Full-body or lower-body garments in this MVP (upper-body focus only)
- Automated quality scoring (manual review for MVP)

---

## 5. Acceptance Criteria

| Dimension | Criterion |
|-----------|-----------|
| Functional | `python src/main.py single` completes without error and produces a valid JPG |
| Batch coverage | All 64 IDM-VTON combinations execute; success rate ≥ 90% |
| Image quality | ≥ 70% of generated images rated "acceptable" or above in manual review |
| Video generation | At least 8 Kling videos generated successfully from VTON output images |
| Latency | Single IDM-VTON call completes within 60 s; single Kling 5 s video within 120 s |
| Code quality | All `src/` modules importable; no hard-coded API keys |
| Documentation | `docs/dcp_requirement.md` complete; `CLAUDE.md` present in project root |

---

## 6. Milestones

| Phase | Deliverables | Estimate |
|-------|-------------|---------|
| **Day 1 — Core implementation** | Implement `fal_client.py`, `virtual_tryon.py`, `image_utils.py`; single try-on working end-to-end | 1 day |
| **Day 2 — Batch pipeline & video** | Implement `video_generator.py`, `main.py` CLI; run all 64 batch combinations; generate ≥ 8 videos | 1 day |
| **Day 3 — Evaluation & wrap-up** | Manual quality review; latency & error-rate summary; update docs; team demo | 1 day |

**Total estimated duration: 3 days**

---

## 7. References

- [fal.ai Documentation](https://fal.ai/docs/documentation)
- [fal.ai Inference Methods](https://fal.ai/docs/documentation/model-apis/inference)
- [IDM-VTON Model Page](https://fal.ai/models/fal-ai/idm-vton)
- [CATVTon Model Page](https://fal.ai/models/fal-ai/cat-vton)
- [Kling v2.1 Standard Image-to-Video](https://fal.ai/models/fal-ai/kling-video/v2.1/standard/image-to-video)
- [fal.ai Tweet — Use Cases](https://x.com/fal/status/2026360720665763856?s=20)
- [fal.ai Virtual Try-On Capability Summary (SDoc)](https://sdoc.sheingroup.net/docs/3312512792005453824)
- [Project Resources Index](./resources.md)
- [This document on SDoc (Full)](https://sdoc.sheingroup.net/docs/3312575783405105152)
- [Summary Version on SDoc](https://sdoc.sheingroup.net/docs/3312589117147865088)
