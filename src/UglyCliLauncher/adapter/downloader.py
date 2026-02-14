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
	from ..storage.logging import logger
except ImportError:
	default_cache_dir = Path.home() / '.cache' / 'ucl'
	logger = None


def _log_debug(msg: str) -> None:
	"""安全的调试日志记录"""
	if logger:
		logger.debug(msg)


def _log_info(msg: str) -> None:
	"""安全的信息日志记录"""
	if logger:
		logger.info(msg)


def _log_warning(msg: str) -> None:
	"""安全的警告日志记录"""
	if logger:
		logger.warning(msg)


def _log_error(msg: str) -> None:
	"""安全的错误日志记录"""
	if logger:
		logger.error(msg)


def _generate_cache_name(url: str, file_path: Path) -> str:
	"""
	生成缓存文件名

	Args:
	    url: 下载URL
	    file_path: 目标文件路径

	Returns:
	    缓存文件名（包含后缀）
	"""
	file_hash = hashlib.md5(
		f'{url}{str(file_path)}'.encode()
	).hexdigest()
	return f'{file_hash}{file_path.suffix}'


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
	cache_name = _generate_cache_name(url, file_path)
	cache_file = cache_dir / cache_name

	_log_info(f'开始下载文件: {file_path.name} (URL: {url})')
	_log_debug(f'缓存文件: {cache_file}')

	for attempt in range(max_retries):
		try:
			_log_debug(f'尝试 {attempt + 1}/{max_retries}')
			response = requests.get(url, stream=True, timeout=timeout)
			response.raise_for_status()

			total_size = None
			content_length = response.headers.get('content-length')
			if content_length and content_length.isdigit():
				total_size = int(content_length)
				_log_debug(f'文件大小: {total_size} 字节')

			with open(cache_file, 'wb') as f:
				if show_progress:
					with tqdm(
						total=total_size,
						unit='B',
						unit_scale=True,
						unit_divisor=1024,
						desc=file_path.name,
						leave=False,
					) as pbar:
						for chunk in response.iter_content(
							chunk_size=8192
						):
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
			_log_info(f'文件下载成功: {file_path}')
			_log_debug(f'文件已从缓存移动: {cache_file} -> {file_path}')
			return True

		except requests.exceptions.RequestException as e:
			_log_warning(
				f'下载失败 (尝试 {attempt + 1}/{max_retries}): {e}'
			)
			if attempt < max_retries - 1:
				retry_delay = 2**attempt
				_log_debug(f'等待 {retry_delay} 秒后重试')
				time.sleep(retry_delay)
			else:
				_log_error(
					f'所有重试失败: {file_path.name} (URL: {url})'
				)
				# 清理可能已部分下载的缓存文件
				if cache_file.exists():
					try:
						cache_file.unlink()
						_log_debug(f'清理缓存文件: {cache_file}')
					except OSError as cleanup_error:
						_log_warning(
							f'清理缓存文件失败: {cleanup_error}'
						)
				return False

	_log_error(f'下载失败，超出重试次数: {file_path.name}')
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
	_log_info(f'开始批量下载 {len(file_url_pairs)} 个文件')
	_log_debug(f'缓存目录: {cache_dir}, 最大连接数: {max_connections}')

	# 生成缓存文件映射
	cache_mapping = {}
	for file_path, url in file_url_pairs:
		cache_name = _generate_cache_name(url, file_path)
		cache_file = cache_dir / cache_name
		cache_mapping[cache_file] = file_path
		_log_debug(f'文件映射: {file_path} -> {cache_file}')

	connector = aiohttp.TCPConnector(limit=max_connections)
	async with aiohttp.ClientSession(connector=connector) as session:
		tasks = []
		for (file_path, url), cache_file in zip(
			file_url_pairs, cache_mapping.keys()
		):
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
		success_count = 0
		fail_count = 0
		for (file_path, _), success, cache_file in zip(
			file_url_pairs, results, cache_mapping.keys()
		):
			if success:
				file_path.parent.mkdir(parents=True, exist_ok=True)
				shutil.move(cache_file, file_path)
				_log_debug(f'移动成功: {cache_file} -> {file_path}')
				success_count += 1
			else:
				_log_warning(f'下载失败: {file_path.name}')
				# 清理失败的缓存文件
				if cache_file.exists():
					try:
						cache_file.unlink()
						_log_debug(f'清理缓存文件: {cache_file}')
					except OSError as e:
						_log_warning(f'清理缓存文件失败: {e}')
				fail_count += 1

		_log_info(
			f'批量下载完成: 成功 {success_count}/{len(file_url_pairs)}, '
			f'失败 {fail_count}'
		)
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
			_log_debug(
				f'异步下载尝试 {attempt + 1}/{max_retries}: {cache_file.name}'
			)
			async with session.get(
				url, timeout=ClientTimeout(total=timeout)
			) as response:
				if response.status == 200:
					total_size = None
					content_length = response.headers.get(
						'content-length'
					)
					if content_length and content_length.isdigit():
						total_size = int(content_length)
						_log_debug(f'文件大小: {total_size} 字节')

					with open(cache_file, 'wb') as f:
						if show_progress:
							desc_text = (
								desc if desc else cache_file.name
							)
							with tqdm(
								total=total_size,
								unit='B',
								unit_scale=True,
								unit_divisor=1024,
								desc=desc_text,
								leave=False,
							) as pbar:
								async for (
									chunk
								) in response.content.iter_chunked(
									8192
								):
									f.write(chunk)
									pbar.update(len(chunk))
						else:
							async for (
								chunk
							) in response.content.iter_chunked(8192):
								f.write(chunk)
					_log_debug(f'异步下载成功: {cache_file.name}')
					return True
				else:
					error_msg = (
						f'HTTP {response.status} {response.reason}'
					)
					_log_warning(
						f'HTTP错误 (尝试 {attempt + 1}/{max_retries}): '
						f'{error_msg}'
					)
					raise aiohttp.ClientError(error_msg)
		except (aiohttp.ClientError, asyncio.TimeoutError) as e:
			_log_warning(
				f'异步下载失败 (尝试 {attempt + 1}/{max_retries}): {e}'
			)
			if attempt < max_retries - 1:
				retry_delay = 2**attempt
				_log_debug(f'等待 {retry_delay} 秒后重试')
				await asyncio.sleep(retry_delay)
			else:
				_log_error(f'所有异步重试失败: {cache_file.name}')
				return False

	_log_error(f'异步下载失败，超出重试次数: {cache_file.name}')
	return False
