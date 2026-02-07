from pathlib import Path
import asyncio
import zipfile
from typing import List, Tuple

from .logging import logger, configure_logger

def output(out_put) :
    if out_put :
        configure_logger(force = True, console_output = True)

def extract_leaf_files_from_jar(
    folder_name: str,
    jar_path: Path,
    output_dir: Path,
) -> Tuple[int, int]:
    """
    从JAR文件中提取指定文件夹下的所有叶子文件到输出目录。

    Args:
        folder_name: JAR内要提取的文件夹路径（例如 'assets' 或 'META-INF'）
        jar_path: JAR文件路径
        output_dir: 输出目录路径

    Returns:
        (成功提取的文件数, 总发现的文件数)
    """
    if not jar_path.exists():
        logger.error(f"JAR文件不存在 - {jar_path}")
        return (0, 0)

    if not jar_path.is_file():
        logger.error(f"路径不是文件 - {jar_path}")
        return (0, 0)

    # 验证folder_name
    if not folder_name or folder_name.strip() == "":
        logger.error("文件夹名不能为空")
        return (0, 0)

    # 规范化folder_name：去除开头的斜杠，确保以斜杠结尾
    folder_name = folder_name.lstrip("/")
    if not folder_name.endswith("/"):
        folder_name = folder_name + "/"

    output_dir.mkdir(parents=True, exist_ok=True)

    total_files = 0
    extracted_files = 0

    try:
        with zipfile.ZipFile(jar_path, "r") as jar:
            for member in jar.namelist():
                # 检查是否在目标文件夹下
                if not member.startswith(folder_name):
                    continue

                # 跳过目录条目
                if member.endswith("/"):
                    continue

                total_files += 1

                # 获取文件名（扁平化）
                filename = Path(member).name
                if not filename:  # 空文件名，跳过
                    continue

                target_path = output_dir / filename

                # 跳过已存在的文件
                if target_path.exists():
                    logger.info(f"跳过已存在文件: {filename}")
                    continue

                # 提取文件内容
                try:
                    data = jar.read(member)
                    target_path.write_bytes(data)
                    extracted_files += 1
                    logger.info(f"提取成功: {filename}")
                except Exception as e:
                    logger.error(f"提取失败 {filename}: {e}")

    except zipfile.BadZipFile:
        logger.error(f"无效的ZIP/JAR文件 - {jar_path}")
        return (0, total_files)
    except Exception as e:
        logger.error(f"处理JAR文件时出错 {jar_path}: {e}")
        return (extracted_files, total_files)

    logger.info(f"完成: 成功提取 {extracted_files}/{total_files} 个文件到 {output_dir}")
    return (extracted_files, total_files)


async def extract_from_multiple_jars(
    folder_name: str,
    jar_paths: List[Path],
    output_dir: Path,
    max_concurrent: int = 4,
) -> List[Tuple[int, int]]:
    """
    并发处理多个JAR文件，提取指定文件夹下的所有叶子文件到输出目录。

    Args:
        folder_name: JAR内要提取的文件夹路径（例如 'assets' 或 'META-INF'）
        jar_paths: JAR文件路径列表
        output_dir: 输出目录路径（所有JAR文件提取到同一目录）
        max_concurrent: 最大并发处理数，默认4

    Returns:
        每个JAR文件的提取结果列表，格式为 [(成功数, 总数), ...]
        顺序与输入的jar_paths一致
    """
    if not jar_paths:
        logger.warning("未提供JAR文件路径")
        return []

    # 验证folder_name
    if not folder_name or folder_name.strip() == "":
        logger.error("文件夹名不能为空")
        return [(0, 0) for _ in jar_paths]

    output_dir.mkdir(parents=True, exist_ok=True)

    semaphore = asyncio.Semaphore(max_concurrent)
    results = []

    async def process_jar(jar_path: Path) -> Tuple[int, int]:
        """并发处理单个JAR文件的包装函数"""
        async with semaphore:
            try:
                # 使用to_thread避免阻塞事件循环
                result = await asyncio.to_thread(
                    extract_leaf_files_from_jar,
                    folder_name,
                    jar_path,
                    output_dir,
                )
                return result
            except Exception as e:
                logger.error(f"处理JAR文件时发生异常 {jar_path}: {e}")
                return (0, 0)

    logger.info(f"开始处理 {len(jar_paths)} 个JAR文件，最大并发数: {max_concurrent}")
    tasks = [process_jar(jar_path) for jar_path in jar_paths]
    results = await asyncio.gather(*tasks)

    # 汇总统计
    total_success = sum(success for success, _ in results)
    total_files = sum(total for _, total in results)
    logger.info(f"所有JAR处理完成: 总计成功 {total_success}/{total_files} 个文件")

    return results
