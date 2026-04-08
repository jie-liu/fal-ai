# Product Video Tasks

> 商品图 + 文字描述 → 视频。填写下方表格后运行 `python src/run_product_video.py` 即可批量生成。
>
> **工作流程**（每行任务）：
> 1. 将商品图上传到 fal.ai
> 2. 用所有视频模型（或指定模型）分别生成视频
> 3. 一行任务 → 最多产出 7 个视频（每个模型一个）
>
> **使用方式**：
> - 运行所有任务所有模型：`python src/run_product_video.py`
> - 指定模型：`python src/run_product_video.py --model kling25,sora2`
> - 指定单行：`python src/run_product_video.py --task 1`
> - 输出目录：`output/`

---

## Tasks

| task_id | product_image | prompt | duration |
|---------|---------------|--------|----------|
| 1 | images/product/1.jpg | 一件白色高腰百褶短裙在T台上展示，镜头缓慢环绕拍摄，展现裙摆细节和面料质感，专业摄影灯光 | 5 |
| 2 | images/product/5.jpg | An olive green wrap blouse displayed on a fashion runway, camera slowly panning to showcase the fabric drape and tie-waist detail, warm studio lighting | 5 |

---

## Field Reference

| 字段 | 必填 | 说明 |
|------|------|------|
| `task_id` | Yes | 任务编号，用于命名输出文件和指定单行运行 |
| `product_image` | Yes | 商品图路径（相对于项目根目录） |
| `prompt` | Yes | 视频描述（中英文均可），建议包含展示方式、镜头运动、光线 |
| `duration` | Yes | 视频时长秒数（不同模型支持不同时长，脚本会自动适配） |

## Available Models

| 短名 | 模型 | 费用 |
|------|------|------|
| `kling3` | Kling v3 Pro | $0.112/s |
| `kling25` | Kling v2.5 Turbo Pro | $0.07/s |
| `pro` | Kling v2.1 Pro | ~$0.056/s |
| `sora2` | Sora 2 | $0.10/s |
| `veo31` | Veo 3.1 | $0.20/s |
| `pixverse` | PixVerse V6 | $0.025-$0.115/s |
| `wan27` | Wan 2.7 | $0.10/s |

## Output Naming

```
output/
├── pvideo_task1_kling3.mp4
├── pvideo_task1_kling25.mp4
├── pvideo_task1_pro.mp4
├── pvideo_task1_sora2.mp4
├── pvideo_task1_veo31.mp4
├── pvideo_task1_pixverse.mp4
├── pvideo_task1_wan27.mp4
├── pvideo_task2_kling3.mp4
└── ...
```
