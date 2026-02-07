import requests
import aiohttp
from aiohttp import ClientTimeout
import asyncio
import time
import shutil
from typing import List, Tuple, Optional
import hashlib
from tqdm import tqdm
from pathlib import Path

try:
    from ..storage.reader import cache_dir as default_cache_dir
except ImportError:
    default_cache_dir = Path.home() / ".cache" / "ucl"


def download_file(
    file_path: Path,
    url: str,
    cache_dir: Optional[Path] = None,
    max_retries: int = 3,
    timeout: float = 30,
    show_progress: bool = True,
) -> bool:
    """
    同步下载单个文件

    Args:
        file_path: 目标文件路径
        url: 下载URL
        cache_dir: 缓存目录，默认为 configer.cache_dir
        max_retries: 最大重试次数
        timeout: 超时时间（秒）
        show_progress: 是否显示进度条

    Returns:
        下载是否成功
    """
    if cache_dir is None:
        cache_dir = default_cache_dir

    cache_dir.mkdir(parents=True, exist_ok=True)

    # 生成缓存文件路径（使用文件名的hash或随机名称）
    cache_name = (
        hashlib.md5(f"{url}{str(file_path)}".encode()).hexdigest()
        + Path(file_path).suffix
    )
    cache_file = cache_dir / cache_name

    # 下载到缓存文件
    for attempt in range(max_retries):
        try:
            response = requests.get(url, stream=True, timeout=timeout)
            response.raise_for_status()

            total_size = None
            content_length = response.headers.get("content-length")
            if content_length and content_length.isdigit():
                total_size = int(content_length)

            with open(cache_file, "wb") as f:
                if show_progress:
                    with tqdm(
                        total=total_size,
                        unit="B",
                        unit_scale=True,
                        unit_divisor=1024,
                        desc=file_path.name,
                        leave=False,
                    ) as pbar:
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk:
                                f.write(chunk)
                                pbar.update(len(chunk))
                else:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)

            # 下载成功，移动到目标位置
            file_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(cache_file, file_path)
            return True

        except requests.exceptions.RequestException:
            if attempt < max_retries - 1:
                time.sleep(2**attempt)
            else:
                # 清理可能已部分下载的缓存文件
                if cache_file.exists():
                    cache_file.unlink()
                return False

    return False


async def download_files(
    file_url_pairs: List[Tuple[Path, str]],
    cache_dir: Optional[Path] = None,
    max_connections: int = 16,
    timeout: float = 30,
    max_retries: int = 3,
    show_progress: bool = True,
) -> List[bool]:
    """
    异步并发下载多个文件

    Args:
        file_url_pairs: 目标文件路径和URL的列表
        cache_dir: 缓存目录，默认为 configer.cache_dir
        max_connections: 最大并发连接数
        timeout: 超时时间（秒）
        max_retries: 每个文件的最大重试次数
        show_progress: 是否显示进度条

    Returns:
        每个文件的下载结果（True/False）列表
    """
    if cache_dir is None:
        cache_dir = default_cache_dir

    cache_dir.mkdir(parents=True, exist_ok=True)

    # 生成缓存文件映射

    cache_mapping = {}
    for file_path, url in file_url_pairs:
        cache_name = (
            hashlib.md5(f"{url}{str(file_path)}".encode()).hexdigest()
            + Path(file_path).suffix
        )
        cache_file = cache_dir / cache_name
        cache_mapping[cache_file] = file_path

    connector = aiohttp.TCPConnector(limit=max_connections)
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = []
        for (file_path, url), cache_file in zip(file_url_pairs, cache_mapping.keys()):
            task = asyncio.create_task(
                _download_single_async(
                    cache_file,
                    url,
                    session,
                    max_retries,
                    timeout,
                    show_progress,
                    desc=file_path.name,
                )
            )
            tasks.append((task, cache_file))

        # 等待所有下载完成
        results = []
        for task, cache_file in tasks:
            success = await task
            results.append(success)

        # 所有文件下载完成后，统一移动到目标位置
        for (file_path, _), success, cache_file in zip(
            file_url_pairs, results, cache_mapping.keys()
        ):
            if success:
                file_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(cache_file, file_path)
            else:
                # 清理失败的缓存文件
                if cache_file.exists():
                    cache_file.unlink()

        return results


async def _download_single_async(
    cache_file: Path,
    url: str,
    session: aiohttp.ClientSession,
    max_retries: int,
    timeout: float,
    show_progress: bool = True,
    desc: Optional[str] = None,
) -> bool:
    """
    异步下载单个文件到缓存位置

    Args:
        cache_file: 缓存文件路径
        url: 下载URL
        session: aiohttp会话
        max_retries: 最大重试次数
        timeout: 超时时间（秒）
        show_progress: 是否显示进度条
        desc: 进度条描述文本

    Returns:
        下载是否成功
    """
    for attempt in range(max_retries):
        try:
            async with session.get(
                url, timeout=ClientTimeout(total=timeout)
            ) as response:
                if response.status == 200:
                    total_size = None
                    content_length = response.headers.get("content-length")
                    if content_length and content_length.isdigit():
                        total_size = int(content_length)

                    with open(cache_file, "wb") as f:
                        if show_progress:
                            desc_text = desc if desc else cache_file.name
                            with tqdm(
                                total=total_size,
                                unit="B",
                                unit_scale=True,
                                unit_divisor=1024,
                                desc=desc_text,
                                leave=False,
                            ) as pbar:
                                async for chunk in response.content.iter_chunked(8192):
                                    f.write(chunk)
                                    pbar.update(len(chunk))
                        else:
                            async for chunk in response.content.iter_chunked(8192):
                                f.write(chunk)
                    return True
                else:
                    raise aiohttp.ClientError(f"HTTP {response.status}")
        except (aiohttp.ClientError, asyncio.TimeoutError):
            if attempt < max_retries - 1:
                await asyncio.sleep(2**attempt)
            else:
                return False

    return False
