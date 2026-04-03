"""
图像工具模块

提供试穿流程中所需的图像辅助功能：
- 上传本地图片至 fal.ai 临时存储，返回公网 URL
- 下载远程图片至本地
- 图片格式校验与预处理（尺寸、格式转换）
- 批量读取 product/ 和 studio/ 目录下的图片列表
"""

from pathlib import Path

import fal_client
import requests
from PIL import Image


def upload_image(local_path: Path) -> str:
    """将本地图片上传到 fal storage，返回公网可访问 URL。"""
    return fal_client.upload_file(str(local_path))


def download_image(url: str, save_path: Path) -> Path:
    """将远程 URL 图片下载保存到本地。"""
    save_path.parent.mkdir(parents=True, exist_ok=True)
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    save_path.write_bytes(resp.content)
    return save_path


def download_video(url: str, save_path: Path) -> Path:
    """将远程视频 URL 下载保存到本地（流式下载）。"""
    save_path.parent.mkdir(parents=True, exist_ok=True)
    resp = requests.get(url, stream=True, timeout=120)
    resp.raise_for_status()
    with open(save_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)
    return save_path


def list_images(
    directory: Path, extensions: tuple = (".jpg", ".jpeg", ".png")
) -> list[Path]:
    """列举目录下所有图片文件，按文件名排序。"""
    return sorted(
        p for p in directory.iterdir() if p.suffix.lower() in extensions
    )


def validate_image(path: Path) -> bool:
    """校验图片是否可读、格式是否支持。"""
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except Exception:
        return False
