# Virtual Try-On Tasks

> 商品图 + 模特图 → 虚拟试穿效果图。填写下方表格后运行 `python src/run_tryon.py` 即可批量生成。
>
> **工作流程**（每行任务）：
> 1. 用 3 个试穿模型（IDM-VTON、CATVTon、FASHN v1.5）分别生成试穿图
> 2. 一行任务 → 最多产出 3 张试穿效果图
>
> **使用方式**：
> - 运行所有任务所有模型：`python src/run_tryon.py`
> - 指定模型：`python src/run_tryon.py --model idm,fashn`
> - 指定单行：`python src/run_tryon.py --task 1`
> - 输出目录：`output/`

---

## Tasks

| task_id | product_image | model_image | garment_description | cloth_type | category |
|---------|---------------|-------------|---------------------|-----------|----------|
| 1 | images/product/1.jpg | images/studio/front_1.jpg | a white high-waisted pleated mini skirt | lower | bottoms |
| 2 | images/product/5.jpg | images/studio/front_2.jpg | an olive green short-sleeve collared wrap blouse with tie waist | upper | tops |

---

## Field Reference

| 字段 | 必填 | 说明 |
|------|------|------|
| `task_id` | Yes | 任务编号，用于命名输出文件和指定单行运行 |
| `product_image` | Yes | 商品图路径（相对于项目根目录） |
| `model_image` | Yes | 模特图路径（相对于项目根目录） |
| `garment_description` | Yes | 商品英文描述，用于 IDM-VTON（越准确效果越好） |
| `cloth_type` | Yes | 服装类型，用于 CATVTon：`upper` / `lower` / `overall` / `inner` / `outer` |
| `category` | Yes | 服装分类，用于 FASHN：`tops` / `bottoms` / `one-pieces` / `auto` |

## Available Models

| 短名 | 模型 | 费用 | 特色 |
|------|------|------|------|
| `idm` | IDM-VTON | $0 | 需文字描述，输出 1024×1024 + mask |
| `catvton` | CATVTon | $0 | 按服装类型分类，输出 portrait 4:3 |
| `fashn` | FASHN v1.5 | $0.075/次 | 质量最高，支持 flat-lay 识别 |

## Output Naming

```
output/
├── tryon_task1_idm.jpg
├── tryon_task1_catvton.jpg
├── tryon_task1_fashn.jpg
├── tryon_task2_idm.jpg
├── tryon_task2_catvton.jpg
└── tryon_task2_fashn.jpg
```
