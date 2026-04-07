# Image Catalog — Virtual Try-On Assets

> 本文件记录所有用于虚拟试穿的图片素材信息。
> 代码运行时会自动读取此文件中的描述字段（`description`、`cloth_type`、`category`）。
> 你可以随时编辑描述以提高试穿效果的准确性。

---

## Product Images (`images/product/`)

商品平铺图，灰色背景，带 SHEIN 水印，统一尺寸 900×1198 px。

| filename | cloth_type | category | description |
|----------|-----------|----------|-------------|
| 1.jpg | lower | bottoms | a white high-waisted pleated mini skirt |
| 2.jpg | lower | bottoms | grey high-waisted elastic biker shorts |
| 3.jpg | lower | bottoms | army green multi-pocket cargo pants with canvas belt |
| 4.jpg | lower | bottoms | a light blue high-waisted A-line midi skirt with back zipper |
| 5.jpg | upper | tops | an olive green short-sleeve collared wrap blouse with tie waist |
| 6.jpg | upper | tops | a beige floral embroidered smocked bustier crop top with wide straps |
| 7.jpg | upper | tops | a black-grey color-block diamond-pattern knit pullover sweater |
| 8.jpg | overall | one-pieces | a black ribbed ruched spaghetti-strap bodycon mini dress |

---

## Studio Images (`images/studio/`)

模特棚拍图，多种角度与场景，统一尺寸 1340×1785 px。

| filename | pose | scene | description |
|----------|------|-------|-------------|
| front_1.jpg | front | indoor studio, grey concrete wall | Asian female model, purple satin crop top, light wash wide-leg jeans, white heels, hair in ponytail |
| front_2.jpg | front | outdoor white wall, resort style | Female model, colorful tropical print halter mini dress, straw sun hat, bracelets |
| back_1.jpg | back | outdoor garden with greenery | Female model seen from back, hot pink bandeau top and matching high-waisted shorts, long ponytail |
| back_2.jpg | back | outdoor field with flowers and sky | Female model seen from back, sage green oversized t-shirt, dark pants, hair in bun with polka-dot scrunchie |
| side_1.jpg | side | studio with spotlight, white backdrop | Asian female model in side profile, black lace-up bodysuit, hot pink sequin mini skirt, black strappy heels |
| side_2.jpg | side | indoor room with plant and furniture | Female model in side profile, royal blue deep V-neck high-slit maxi dress, white heels |
| complex_1.jpg | back/three-quarter | night scene, doorway with warm lighting | Female model, white strapless sequin mermaid gown, hair in updo, looking over shoulder |
| complex_2.jpg | back/three-quarter | studio, white backdrop with shadow | Female model, black smocked puff-sleeve crop top and black tiered ruffle mini skirt set, gold hoop earrings |

---

## Notes

- **cloth_type**: 用于 CATVTon 模型参数（`upper` / `lower` / `overall` / `inner` / `outer`）
- **category**: 用于 FASHN v1.5 模型参数（`tops` / `bottoms` / `one-pieces` / `auto`）
- **description**: 用于 IDM-VTON 模型的文字描述参数（英文，描述商品外观特征）
- Studio 图片的 **pose** 和 **scene** 字段为参考信息，不直接用于 API 调用
- 修改描述后无需改动代码，重新运行即可生效
