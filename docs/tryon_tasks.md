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
| 2 | images/product/1.jpg | images/studio/front_2.jpg | a white high-waisted pleated mini skirt | lower | bottoms |
| 3 | images/product/1.jpg | images/studio/back_1.jpg | a white high-waisted pleated mini skirt | lower | bottoms |
| 4 | images/product/1.jpg | images/studio/back_2.jpg | a white high-waisted pleated mini skirt | lower | bottoms |
| 5 | images/product/1.jpg | images/studio/side_1.jpg | a white high-waisted pleated mini skirt | lower | bottoms |
| 6 | images/product/1.jpg | images/studio/side_2.jpg | a white high-waisted pleated mini skirt | lower | bottoms |
| 7 | images/product/1.jpg | images/studio/complex_1.jpg | a white high-waisted pleated mini skirt | lower | bottoms |
| 8 | images/product/1.jpg | images/studio/complex_2.jpg | a white high-waisted pleated mini skirt | lower | bottoms |
| 9 | images/product/2.jpg | images/studio/front_1.jpg | grey high-waisted elastic biker shorts | lower | bottoms |
| 10 | images/product/2.jpg | images/studio/front_2.jpg | grey high-waisted elastic biker shorts | lower | bottoms |
| 11 | images/product/2.jpg | images/studio/back_1.jpg | grey high-waisted elastic biker shorts | lower | bottoms |
| 12 | images/product/2.jpg | images/studio/back_2.jpg | grey high-waisted elastic biker shorts | lower | bottoms |
| 13 | images/product/2.jpg | images/studio/side_1.jpg | grey high-waisted elastic biker shorts | lower | bottoms |
| 14 | images/product/2.jpg | images/studio/side_2.jpg | grey high-waisted elastic biker shorts | lower | bottoms |
| 15 | images/product/2.jpg | images/studio/complex_1.jpg | grey high-waisted elastic biker shorts | lower | bottoms |
| 16 | images/product/2.jpg | images/studio/complex_2.jpg | grey high-waisted elastic biker shorts | lower | bottoms |
| 17 | images/product/3.jpg | images/studio/front_1.jpg | army green multi-pocket cargo pants with canvas belt | lower | bottoms |
| 18 | images/product/3.jpg | images/studio/front_2.jpg | army green multi-pocket cargo pants with canvas belt | lower | bottoms |
| 19 | images/product/3.jpg | images/studio/back_1.jpg | army green multi-pocket cargo pants with canvas belt | lower | bottoms |
| 20 | images/product/3.jpg | images/studio/back_2.jpg | army green multi-pocket cargo pants with canvas belt | lower | bottoms |
| 21 | images/product/3.jpg | images/studio/side_1.jpg | army green multi-pocket cargo pants with canvas belt | lower | bottoms |
| 22 | images/product/3.jpg | images/studio/side_2.jpg | army green multi-pocket cargo pants with canvas belt | lower | bottoms |
| 23 | images/product/3.jpg | images/studio/complex_1.jpg | army green multi-pocket cargo pants with canvas belt | lower | bottoms |
| 24 | images/product/3.jpg | images/studio/complex_2.jpg | army green multi-pocket cargo pants with canvas belt | lower | bottoms |
| 25 | images/product/4.jpg | images/studio/front_1.jpg | a light blue high-waisted A-line midi skirt with back zipper | lower | bottoms |
| 26 | images/product/4.jpg | images/studio/front_2.jpg | a light blue high-waisted A-line midi skirt with back zipper | lower | bottoms |
| 27 | images/product/4.jpg | images/studio/back_1.jpg | a light blue high-waisted A-line midi skirt with back zipper | lower | bottoms |
| 28 | images/product/4.jpg | images/studio/back_2.jpg | a light blue high-waisted A-line midi skirt with back zipper | lower | bottoms |
| 29 | images/product/4.jpg | images/studio/side_1.jpg | a light blue high-waisted A-line midi skirt with back zipper | lower | bottoms |
| 30 | images/product/4.jpg | images/studio/side_2.jpg | a light blue high-waisted A-line midi skirt with back zipper | lower | bottoms |
| 31 | images/product/4.jpg | images/studio/complex_1.jpg | a light blue high-waisted A-line midi skirt with back zipper | lower | bottoms |
| 32 | images/product/4.jpg | images/studio/complex_2.jpg | a light blue high-waisted A-line midi skirt with back zipper | lower | bottoms |
| 33 | images/product/5.jpg | images/studio/front_1.jpg | an olive green short-sleeve collared wrap blouse with tie waist | upper | tops |
| 34 | images/product/5.jpg | images/studio/front_2.jpg | an olive green short-sleeve collared wrap blouse with tie waist | upper | tops |
| 35 | images/product/5.jpg | images/studio/back_1.jpg | an olive green short-sleeve collared wrap blouse with tie waist | upper | tops |
| 36 | images/product/5.jpg | images/studio/back_2.jpg | an olive green short-sleeve collared wrap blouse with tie waist | upper | tops |
| 37 | images/product/5.jpg | images/studio/side_1.jpg | an olive green short-sleeve collared wrap blouse with tie waist | upper | tops |
| 38 | images/product/5.jpg | images/studio/side_2.jpg | an olive green short-sleeve collared wrap blouse with tie waist | upper | tops |
| 39 | images/product/5.jpg | images/studio/complex_1.jpg | an olive green short-sleeve collared wrap blouse with tie waist | upper | tops |
| 40 | images/product/5.jpg | images/studio/complex_2.jpg | an olive green short-sleeve collared wrap blouse with tie waist | upper | tops |
| 41 | images/product/6.jpg | images/studio/front_1.jpg | a beige floral embroidered smocked bustier crop top with wide straps | upper | tops |
| 42 | images/product/6.jpg | images/studio/front_2.jpg | a beige floral embroidered smocked bustier crop top with wide straps | upper | tops |
| 43 | images/product/6.jpg | images/studio/back_1.jpg | a beige floral embroidered smocked bustier crop top with wide straps | upper | tops |
| 44 | images/product/6.jpg | images/studio/back_2.jpg | a beige floral embroidered smocked bustier crop top with wide straps | upper | tops |
| 45 | images/product/6.jpg | images/studio/side_1.jpg | a beige floral embroidered smocked bustier crop top with wide straps | upper | tops |
| 46 | images/product/6.jpg | images/studio/side_2.jpg | a beige floral embroidered smocked bustier crop top with wide straps | upper | tops |
| 47 | images/product/6.jpg | images/studio/complex_1.jpg | a beige floral embroidered smocked bustier crop top with wide straps | upper | tops |
| 48 | images/product/6.jpg | images/studio/complex_2.jpg | a beige floral embroidered smocked bustier crop top with wide straps | upper | tops |
| 49 | images/product/7.jpg | images/studio/front_1.jpg | a black-grey color-block diamond-pattern knit pullover sweater | upper | tops |
| 50 | images/product/7.jpg | images/studio/front_2.jpg | a black-grey color-block diamond-pattern knit pullover sweater | upper | tops |
| 51 | images/product/7.jpg | images/studio/back_1.jpg | a black-grey color-block diamond-pattern knit pullover sweater | upper | tops |
| 52 | images/product/7.jpg | images/studio/back_2.jpg | a black-grey color-block diamond-pattern knit pullover sweater | upper | tops |
| 53 | images/product/7.jpg | images/studio/side_1.jpg | a black-grey color-block diamond-pattern knit pullover sweater | upper | tops |
| 54 | images/product/7.jpg | images/studio/side_2.jpg | a black-grey color-block diamond-pattern knit pullover sweater | upper | tops |
| 55 | images/product/7.jpg | images/studio/complex_1.jpg | a black-grey color-block diamond-pattern knit pullover sweater | upper | tops |
| 56 | images/product/7.jpg | images/studio/complex_2.jpg | a black-grey color-block diamond-pattern knit pullover sweater | upper | tops |
| 57 | images/product/8.jpg | images/studio/front_1.jpg | a black ribbed ruched spaghetti-strap bodycon mini dress | overall | one-pieces |
| 58 | images/product/8.jpg | images/studio/front_2.jpg | a black ribbed ruched spaghetti-strap bodycon mini dress | overall | one-pieces |
| 59 | images/product/8.jpg | images/studio/back_1.jpg | a black ribbed ruched spaghetti-strap bodycon mini dress | overall | one-pieces |
| 60 | images/product/8.jpg | images/studio/back_2.jpg | a black ribbed ruched spaghetti-strap bodycon mini dress | overall | one-pieces |
| 61 | images/product/8.jpg | images/studio/side_1.jpg | a black ribbed ruched spaghetti-strap bodycon mini dress | overall | one-pieces |
| 62 | images/product/8.jpg | images/studio/side_2.jpg | a black ribbed ruched spaghetti-strap bodycon mini dress | overall | one-pieces |
| 63 | images/product/8.jpg | images/studio/complex_1.jpg | a black ribbed ruched spaghetti-strap bodycon mini dress | overall | one-pieces |
| 64 | images/product/8.jpg | images/studio/complex_2.jpg | a black ribbed ruched spaghetti-strap bodycon mini dress | overall | one-pieces |

---

## Field Reference

| 字段 | 必填 | 说明 |
|------|------|------|
| `task_id` | Yes | 任务编号，用于命名输出文件和指定单行运行 |
| `product_image` | Yes | 商品图路径（相对于项目根目录） |
| `model_image` | Yes | 模特图路径（相对于项目根目录） |
| `garment_description` | Yes | 商品描述（英文），用于 IDM-VTON（越准确效果越好） |
| `cloth_type` | Yes | 服装类型，用于 CATVTon：`upper` / `lower` / `overall` / `inner` / `outer` |
| `category` | Yes | 服装分类，用于 FASHN：`tops` / `bottoms` / `one-pieces` / `auto` |

## Available Models

| 短名 | 模型 | 最大输出分辨率 | 特色 |
|------|------|---------------|------|
| `idm` | IDM-VTON | 1024×1024（固定） | 需文字描述，输出正方形 + mask |
| `catvton` | CATVTon | 自定义（最高 14142px） | 按服装类型分类，支持自定义尺寸 |
| `fashn` | FASHN v1.5 | 576×864（固定） | 质量最高，flat-lay 优化，PNG 无损 |

## Output Naming

```
output/
├── tryon_task1_idm.jpg
├── tryon_task1_catvton.jpg
├── tryon_task1_fashn.jpg
├── ...
├── tryon_task64_idm.jpg
├── tryon_task64_catvton.jpg
└── tryon_task64_fashn.jpg
```
