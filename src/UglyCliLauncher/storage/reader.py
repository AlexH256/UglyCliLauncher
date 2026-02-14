from pathlib import Path
import configparser
import platformdirs
import json
from typing import Any, Optional

config_dir = Path(platformdirs.user_config_dir('ucl'))
cache_dir = Path(platformdirs.user_cache_dir('ucl'))
home = Path.home()


def read_config() -> configparser.ConfigParser:
	"""
	读取配置文件，如果文件不存在则返回空的 ConfigParser

	Returns:
	    configparser.ConfigParser 对象
	"""
	conf_path = config_dir / 'config.ini'
	conf = configparser.ConfigParser()
	if conf_path.exists() and conf_path.is_file():
		conf.read(conf_path)
	return conf


def read_json(file_path: Path) -> Any:
	"""
	读取 JSON 文件

	Args:
	    file_path: JSON 文件路径

	Returns:
	    解析后的 JSON 数据

	Raises:
	    FileNotFoundError: 文件不存在
	    json.JSONDecodeError: JSON 格式错误
	"""
	try:
		with open(file_path, 'r', encoding='utf-8') as f:
			return json.load(f)
	except FileNotFoundError:
		raise FileNotFoundError(f'JSON 文件不存在: {file_path}')
	except json.JSONDecodeError as e:
		raise json.JSONDecodeError(
			f'JSON 解析失败 {file_path}: {e.msg}', e.doc, e.pos
		)


def write_json(
	file_path: Path, data: Any, indent: Optional[int] = 2
) -> None:
	"""
	将数据写入 JSON 文件

	Args:
	    file_path: JSON 文件路径
	    data: 要写入的数据
	    indent: 缩进空格数，None 表示不缩进

	Raises:
	    TypeError: 数据无法序列化为 JSON
	    OSError: 文件写入失败
	"""
	try:
		with open(file_path, 'w', encoding='utf-8') as f:
			json.dump(data, f, indent=indent, ensure_ascii=False)
	except TypeError as e:
		raise TypeError(f'数据无法序列化为 JSON: {e}')
	except OSError as e:
		raise OSError(f'写入 JSON 文件失败 {file_path}: {e}')
