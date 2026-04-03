# DCP Requirement: fal.ai Virtual Try-On (SHEIN) — Summary

**Date:** 2026-04-03 | **Owner:** AI Explore Team | **Status:** Draft

---

## Background & Goal

SHEIN currently relies on costly studio photoshoots for every product × model combination. This project validates fal.ai's hosted AI APIs to automatically generate virtual try-on images and runway videos from flat product images + studio model photos, reducing production cost and turnaround time.

## Input Data

| Type | Source | Count | Format |
|------|--------|-------|--------|
| Product (garment) | `images/product/` | 8 | JPEG flat-lay, SHEIN watermark |
| Model (human) | `images/studio/` | 8 | JPEG studio-lit (front/back/side/complex ×2) |

**Pipeline:** 1 model image + 1 product image → VTON image → (optional) runway video

## Models Used

| Model | ID | Key Inputs | Output |
|-------|----|-----------|--------|
| IDM-VTON | `fal-ai/idm-vton` | human_image_url, garment_image_url, description | 1024×1024 image |
| CATVTon | `fal-ai/cat-vton` | human_image_url, garment_image_url, cloth_type | portrait image |
| Kling v2.1 | `fal-ai/kling-video/v2.1/standard/image-to-video` | image_url, prompt, duration | MP4 (5 s / 10 s) |

## MVP Scope

- [ ] Implement Python SDK wrappers for all 3 models (`src/api/`)
- [ ] CLI supporting `single` / `batch` / `video` / `full` modes (`src/main.py`)
- [ ] Batch run 64 combinations (8 models × 8 products) via IDM-VTON and CATVTon
- [ ] Generate ≥ 8 Kling runway videos from VTON output images
- [ ] Quality review: visual score, latency, error rate

**Out of scope:** model training, lower-body garments, automated quality scoring, production deployment

## Acceptance Criteria

| Dimension | Standard |
|-----------|---------|
| Batch success | ≥ 90% of 64 IDM-VTON calls succeed |
| Image quality | ≥ 70% of results rated "acceptable" in manual review |
| Latency | IDM-VTON single call ≤ 60 s; Kling 5 s video ≤ 120 s |
| Code | No hard-coded API keys; all modules importable |

## Timeline

| Day | Deliverable |
|-----|------------|
| Day 1 | Core SDK wrappers + single try-on end-to-end |
| Day 2 | Batch pipeline (64 combos) + video generation (≥ 8 clips) |
| Day 3 | Quality review, latency summary, team demo |

**Total: 3 days** | **Tech stack:** Python 3.10+, fal-client SDK, FAL_KEY env var

---

**Full requirement document:** https://sdoc.sheingroup.net/docs/3312575783405105152
