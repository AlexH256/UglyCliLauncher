from pathlib import Path
import asyncio
import zipfile
from typing import List, Tuple

from .logging import logger


def _validate_jar_and_folder(jar_path: Path, folder_name: str) -> str:
	"""
	验证JAR文件和文件夹名称

	Args:
	    jar_path: JAR文件路径
	    folder_name: 文件夹名称

	Returns:
	    规范化后的文件夹名称（以斜杠结尾）

	Raises:
	    FileNotFoundError: JAR文件不存在
	    ValueError: 文件夹名无效或JAR路径不是文件
	"""
	if not jar_path.exists():
		raise FileNotFoundError(f'JAR文件不存在 - {jar_path}')
	if not jar_path.is_file():
		raise ValueError(f'路径不是文件 - {jar_path}')

	if not folder_name or folder_name.strip() == '':
		raise ValueError('文件夹名不能为空')

	# 规范化folder_name：去除开头的斜杠，确保以斜杠结尾
	folder_name = folder_name.lstrip('/')
	if not folder_name.endswith('/'):
		folder_name = folder_name + '/'

	return folder_name


def _normalize_folder_name(folder_name: str) -> str:
	"""
	规范化文件夹名称

	Args:
	    folder_name: 原始文件夹名称

	Returns:
	    规范化后的文件夹名称（以斜杠结尾）

	Raises:
	    ValueError: 文件夹名无效
	"""
	if not folder_name or folder_name.strip() == '':
		raise ValueError('文件夹名不能为空')

	# 规范化folder_name：去除开头的斜杠，确保以斜杠结尾
	folder_name = folder_name.lstrip('/')
	if not folder_name.endswith('/'):
		folder_name = folder_name + '/'

	return folder_name


def _should_extract_member(member: str, folder_name: str) -> bool:
	"""
	判断是否应该提取ZIP成员

	Args:
	    member: ZIP成员路径
	    folder_name: 目标文件夹名称（以斜杠结尾）

	Returns:
	    是否应该提取该成员
	"""
	return member.startswith(folder_name) and not member.endswith('/')


def _extract_member(
	jar: zipfile.ZipFile, member: str, target_path: Path
) -> bool:
	"""
	提取单个ZIP成员到目标路径

	Args:
	    jar: ZipFile对象
	    member: ZIP成员路径
	    target_path: 目标文件路径

	Returns:
	    是否成功提取
	"""
	try:
		data = jar.read(member)
		target_path.write_bytes(data)
		return True
	except Exception as e:
		logger.error(f'提取失败 {member}: {e}')
		return False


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
	try:
		folder_name = _validate_jar_and_folder(jar_path, folder_name)
	except (FileNotFoundError, ValueError) as e:
		logger.error(str(e))
		return (0, 0)

	output_dir.mkdir(parents=True, exist_ok=True)

	total_files = 0
	extracted_files = 0

	try:
		with zipfile.ZipFile(jar_path, 'r') as jar:
			for member in jar.namelist():
				if not _should_extract_member(member, folder_name):
					continue

				total_files += 1
				filename = Path(member).name
				if not filename:  # 空文件名，跳过
					continue

				target_path = output_dir / filename
				if target_path.exists():
					logger.info(f'跳过已存在文件: {filename}')
					continue

				if _extract_member(jar, member, target_path):
					extracted_files += 1
					logger.info(f'提取成功: {filename}')

	except zipfile.BadZipFile:
		logger.error(f'无效的ZIP/JAR文件 - {jar_path}')
		return (0, total_files)
	except Exception as e:
		logger.error(f'处理JAR文件时出错 {jar_path}: {e}')
		return (extracted_files, total_files)

	logger.info(
		f'完成: 成功提取 {extracted_files}/{total_files} 个文件到 {output_dir}'
	)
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
		logger.warning('未提供JAR文件路径')
		return []

	try:
		folder_name = _normalize_folder_name(folder_name)
	except ValueError as e:
		logger.error(str(e))
		return [(0, 0) for _ in jar_paths]

	output_dir.mkdir(parents=True, exist_ok=True)

	semaphore = asyncio.Semaphore(max_concurrent)

	async def process_jar(jar_path: Path) -> Tuple[int, int]:
		"""并发处理单个JAR文件的包装函数"""
		async with semaphore:
			try:
				result = await asyncio.to_thread(
					extract_leaf_files_from_jar,
					folder_name,
					jar_path,
					output_dir,
				)
				return result
			except Exception as e:
				logger.error(f'处理JAR文件时发生异常 {jar_path}: {e}')
				return (0, 0)

	logger.info(
		f'开始处理 {len(jar_paths)} 个JAR文件，最大并发数: {max_concurrent}'
	)
	tasks = [process_jar(jar_path) for jar_path in jar_paths]
	results = await asyncio.gather(*tasks)

	# 汇总统计
	total_success = sum(success for success, _ in results)
	total_files = sum(total for _, total in results)
	logger.info(
		f'所有JAR处理完成: 总计成功 {total_success}/{total_files} 个文件'
	)

	return results
