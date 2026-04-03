"""
fal.ai 鉴权辅助模块

只做一件事：在程序启动时校验 FAL_KEY 已设置。
所有 API 模块直接调用 fal_client SDK，不经过此模块。
"""

import os


def ensure_auth() -> None:
    """校验 FAL_KEY 已通过环境变量设置，否则抛出 RuntimeError。"""
    if not os.environ.get("FAL_KEY"):
        raise RuntimeError(
            "FAL_KEY is not set. Create a .env file in the project root:\n"
            "  echo 'FAL_KEY=your_key_here' > .env"
        )
