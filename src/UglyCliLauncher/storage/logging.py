import sys
import os
from pathlib import Path
from typing import Optional, Dict, Any
from loguru import logger

from .reader import read_config

_initialized = False
_console_handler_id: Optional[int] = None
_file_handler_id: Optional[int] = None


def _get_logging_config() -> Dict[str, Any]:
    '''
    获取日志配置，优先级：环境变量 > 配置文件 > 默认值

    Returns:
        配置字典
    '''
    config = {
        'console_output': False,  # 默认禁用控制台输出，减少噪音
        'console_level': 'INFO',
        'console_format': '<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>',
        'console_colorize': True,
        'file_level': 'DEBUG',
        'file_format': '{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}',
        'rotation': '10 MB',
        'retention': '30 days',
        'compression': 'zip',
        'encoding': 'utf-8',
    }

    # 读取配置文件
    try:
        conf = read_config()
        if conf.has_section('logging'):
            # 控制台输出配置
            if conf.has_option('logging', 'console_output'):
                config['console_output'] = conf.getboolean('logging', 'console_output')
            if conf.has_option('logging', 'console_level'):
                config['console_level'] = conf.get('logging', 'console_level')
            if conf.has_option('logging', 'console_format'):
                config['console_format'] = conf.get('logging', 'console_format')
            if conf.has_option('logging', 'console_colorize'):
                config['console_colorize'] = conf.getboolean(
                    'logging', 'console_colorize'
                )

            # 文件输出配置
            if conf.has_option('logging', 'file_level'):
                config['file_level'] = conf.get('logging', 'file_level')
            if conf.has_option('logging', 'file_format'):
                config['file_format'] = conf.get('logging', 'file_format')
            if conf.has_option('logging', 'rotation'):
                config['rotation'] = conf.get('logging', 'rotation')
            if conf.has_option('logging', 'retention'):
                config['retention'] = conf.get('logging', 'retention')
            if conf.has_option('logging', 'compression'):
                config['compression'] = conf.get('logging', 'compression')
            if conf.has_option('logging', 'encoding'):
                config['encoding'] = conf.get('logging', 'encoding')
    except Exception:
        pass

    # 环境变量覆盖（最高优先级）
    env_console = os.environ.get('UCL_LOG_CONSOLE')
    if env_console is not None:
        config['console_output'] = env_console.lower() in ('true', '1', 'yes', 'on')

    env_console_level = os.environ.get('UCL_LOG_LEVEL_CONSOLE')
    if env_console_level is not None:
        config['console_level'] = env_console_level

    env_file_level = os.environ.get('UCL_LOG_LEVEL_FILE')
    if env_file_level is not None:
        config['file_level'] = env_file_level

    # 确保关键配置项不为空
    if not config['console_level']:
        config['console_level'] = 'INFO'
    if not config['file_level']:
        config['file_level'] = 'DEBUG'
    if not config['console_format']:
        config['console_format'] = (
            '<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>'
        )
    if not config['file_format']:
        config['file_format'] = (
            '{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}'
        )

    return config


def _get_log_path() -> Path:
    '''
    获取日志文件存储路径

    Returns:
        日志目录路径
    '''
    try:
        config = read_config()
        log_path_str = config.get('path', 'logging', fallback=None)
        if log_path_str:
            return Path(log_path_str)
    except Exception:
        pass

    # 默认日志路径：用户缓存目录下的ucl/logs
    from .reader import cache_dir

    return cache_dir / 'logs'


def configure_logger(
    console_output: Optional[bool] = None, force: bool = False, **kwargs
):
    '''
    配置loguru日志记录器

    支持动态更新控制台输出，无需重新初始化整个日志系统。
    配置优先级：函数参数 > 环境变量 > 配置文件 > 默认值

    Args:
        console_output: 是否输出到控制台，None表示使用配置/环境变量/默认值
        force: 如果为True，强制重新配置日志系统（包括文件处理器）
        **kwargs: 其他配置参数，用于覆盖默认值
            console_level: 控制台日志级别
            console_format: 控制台日志格式
            console_colorize: 控制台是否着色
            file_level: 文件日志级别
            file_format: 文件日志格式
            rotation: 文件轮转大小
            retention: 文件保留时间
            compression: 压缩方式
            encoding: 文件编码
    '''
    global _initialized, _console_handler_id, _file_handler_id

    # 获取配置
    config = _get_logging_config()

    # 函数参数覆盖配置
    if console_output is not None:
        config['console_output'] = console_output

    for key, value in kwargs.items():
        if key in config:
            config[key] = value

    # 如果是强制重新配置或未初始化，则重新设置文件处理器
    if force or not _initialized:
        # 获取日志路径
        log_path = _get_log_path()
        log_path.mkdir(parents=True, exist_ok=True)
        log_file = log_path / 'ucl.log'

        # 移除所有现有处理器
        logger.remove()
        _console_handler_id = None
        _file_handler_id = None

        # 添加文件处理器
        _file_handler_id = logger.add(
            log_file,
            format=config['file_format'],
            level=config['file_level'],
            rotation=config['rotation'],
            retention=config['retention'],
            compression=config['compression'],
            encoding=config['encoding'],
        )

        _initialized = True
        logger.info(f'日志系统已初始化，日志文件: {log_file}')
    elif _file_handler_id is None:
        # 如果文件处理器不存在但已初始化，需要重新添加
        log_path = _get_log_path()
        log_path.mkdir(parents=True, exist_ok=True)
        log_file = log_path / 'ucl.log'

        _file_handler_id = logger.add(
            log_file,
            format=config['file_format'],
            level=config['file_level'],
            rotation=config['rotation'],
            retention=config['retention'],
            compression=config['compression'],
            encoding=config['encoding'],
        )
        logger.info(f'文件日志处理器已添加，日志文件: {log_file}')

    # 动态管理控制台处理器
    if config['console_output']:
        if _console_handler_id is None:
            # 添加控制台处理器
            _console_handler_id = logger.add(
                sys.stderr,
                format=config['console_format'],
                level=config['console_level'],
                colorize=config['console_colorize'],
            )
            logger.debug(f'控制台日志已启用 (级别: {config['console_level']})')
    else:
        if _console_handler_id is not None:
            # 移除控制台处理器
            logger.remove(_console_handler_id)
            _console_handler_id = None
            logger.debug('控制台日志已禁用')


# 自动配置日志系统
configure_logger()

__all__ = ['logger', 'configure_logger']
