# Video Generation Tasks

> 视频生成任务模版。填写下方表格后运行 `python src/run_video_tasks.py` 即可批量生成。
>
> **工作流程**（每行任务）：
> 1. 用 3 个试穿模型（IDM-VTON、CATVTon、FASHN v1.5）分别生成试穿图
> 2. 从每张试穿图生成对应的走秀视频
> 3. 一行任务 → 最多产出 3 张试穿图 + 3 个视频
>
> **使用方式**：
> - 编辑下方 Tasks 表格，添加/修改行即可
> - 运行：`python src/run_video_tasks.py`
> - 指定单行：`python src/run_video_tasks.py --task 1`（只跑第 1 行）
> - 跳过试穿直接生视频：`python src/run_video_tasks.py --video-only`（需要 output/ 下已有试穿图）
> - 输出目录：`output/`

---

## Tasks

| task_id | garment_image | model_image | garment_description | cloth_type | category | video_prompt | video_duration |
|---------|---------------|-------------|---------------------|-----------|----------|-------------|----------------|
| 1 | images/product/1.jpg | images/studio/front_1.jpg | a white high-waisted pleated mini skirt | lower | bottoms | A fashion model walking confidently on a runway, the white pleated skirt swaying naturally with each step, professional studio lighting, smooth tracking shot | 5 |
| 2 | images/product/5.jpg | images/studio/front_2.jpg | an olive green short-sleeve collared wrap blouse with tie waist | upper | tops | A fashion model posing elegantly in a sunlit resort setting, turning slowly to showcase the wrap blouse details, warm natural lighting, gentle breeze | 5 |

---

## Field Reference

| 字段 | 必填 | 说明 |
|------|------|------|
| `task_id` | Yes | 任务编号，用于命名输出文件和指定单行运行 |
| `garment_image` | Yes | 商品图路径（相对于项目根目录） |
| `model_image` | Yes | 模特图路径（相对于项目根目录） |
| `garment_description` | Yes | 商品英文描述，用于 IDM-VTON（越准确效果越好） |
| `cloth_type` | Yes | 服装类型，用于 CATVTon：`upper` / `lower` / `overall` / `inner` / `outer` |
| `category` | Yes | 服装分类，用于 FASHN：`tops` / `bottoms` / `one-pieces` / `auto` |
| `video_prompt` | Yes | 视频动效英文描述（建议包含场景、动作、光线、镜头运动） |
| `video_duration` | Yes | 视频时长秒数：`5` 或 `10` |

## Output Naming

```
output/
├── task1_idm.jpg           # 任务1 IDM-VTON 试穿图
├── task1_catvton.jpg       # 任务1 CATVTon 试穿图
├── task1_fashn.jpg         # 任务1 FASHN 试穿图
├── task1_idm.mp4           # 任务1 IDM-VTON 视频
├── task1_catvton.mp4       # 任务1 CATVTon 视频
├── task1_fashn.mp4         # 任务1 FASHN 视频
├── task2_idm.jpg           # 任务2 ...
└── ...
```

## Tips

- `video_prompt` 建议结构：主体动作 + 场景环境 + 光线描述 + 镜头运动
- 同一商品换不同模特图：复制一行，只改 `model_image`、`task_id`
- 同一模特换不同商品：复制一行，只改 `garment_image`、描述字段、`task_id`
- 想只跑某个模型？用 `--models idm,fashn` 参数过滤
