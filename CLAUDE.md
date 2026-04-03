# fal — 虚拟试穿（Virtual Try-On）探索项目

## 项目概述

使用 [fal.ai](https://fal.ai) 提供的 AI API，实现 SHEIN 商品的虚拟试穿能力验证。
输入商品平铺图 + 模特棚拍图，输出上身效果图（图像）或走秀展示视频（视频）。

## 目录结构规范

```
fal/
├── docs/               所有文档类文件（.md / .docx / .pdf），不放代码
│   ├── resources.md        参考链接、API Key 等资源索引
│   ├── dcp_requirement.md  DCP 需求文档
│   └── dcp_requirement.docx  Word 版本
├── src/                源代码
│   ├── config.py           全局配置（路径、模型ID、默认参数）
│   ├── main.py             CLI 入口
│   ├── api/                fal API 封装
│   └── utils/              工具函数
├── images/             图片素材（只读，不修改）
│   ├── product/            商品平铺图（8张，JPG，带SHEIN水印）
│   └── studio/             模特棚拍图（8张，front/back/side/complex 各2张）
├── output/             运行输出（效果图、视频），已加入 .gitignore
└── requirements.txt    Python 依赖
```

**原则：所有文档类输出统一放 `docs/`，不散落在根目录。**

## 技术栈

- 语言：Python 3.10+
- 核心 SDK：`fal-client`
- 图像试穿模型：`fal-ai/idm-vton`（推荐）、`fal-ai/cat-vton`
- 视频生成模型：`fal-ai/kling-video/v2.1/standard/image-to-video`

## 环境配置

```bash
# 安装依赖
pip install -r requirements.txt

# 配置 API Key（项目根目录新建 .env，不提交）
echo "FAL_KEY=<your_fal_api_key>" > .env

# 单张图像试穿
python src/main.py single --model front_1.jpg --product 1.jpg --cloth-type upper

# 批量试穿（64 种组合）
python src/main.py batch --strategy idm

# 视频生成
python src/main.py video --image output/front_1_x_1.jpg

# 全流程
python src/main.py full
```

## 开发规范

- `output/` 目录已加入 .gitignore，不提交生成结果
- 代码改动不触及 `docs/` 下的文档
- API Key 只通过环境变量注入，不硬编码

## 关键文档

- DCP 需求文档：[`docs/dcp_requirement.md`](docs/dcp_requirement.md)
- 资源链接索引：[`docs/resources.md`](docs/resources.md)
- fal.ai 虚拟试穿能力摘要（SDoc）：https://sdoc.sheingroup.net/docs/3312512792005453824
