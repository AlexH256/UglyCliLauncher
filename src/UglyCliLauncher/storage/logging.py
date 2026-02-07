import sys
from pathlib import Path
from loguru import logger

from .reader import read_config

_initialized = False


def configure_logger(force: bool = False, console_output: bool = True):
    """
    配置loguru日志记录器

    从配置文件中读取日志路径，设置文件日志和控制台日志。
    如果配置不存在，使用默认的日志路径。

    Args:
        force: 如果为True，强制重新配置日志系统，即使已经初始化过
        console_output: 如果为True，将日志输出到控制台；如果为False，仅输出到文件
    """
    global _initialized

    if _initialized and not force:
        logger.debug("日志系统已初始化，跳过配置")
        return

    try:
        config = read_config()
        # 尝试从配置获取日志路径
        log_path_str = config.get("path", "logging", fallback=None)
        if log_path_str:
            log_path = Path(log_path_str)
        else:
            # 默认日志路径：用户缓存目录下的ucl/logs
            from .reader import cache_dir

            log_path = cache_dir / "logs"
    except Exception:
        # 如果读取配置失败，使用默认路径
        from .reader import cache_dir

        log_path = cache_dir / "logs"

    # 确保日志目录存在
    log_path.mkdir(parents=True, exist_ok=True)

    # 日志文件路径
    log_file = log_path / "ucl.log"

    # 移除默认的处理程序（如果有）
    logger.remove()

    # 添加控制台输出（仅显示INFO及以上级别）
    if console_output:
        logger.add(
            sys.stderr,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level="INFO",
            colorize=True,
        )

    # 添加文件输出（记录所有级别）
    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG",
        rotation="10 MB",  # 日志文件大小达到10MB时轮转
        retention="30 days",  # 保留最近30天的日志
        compression="zip",  # 轮转后的日志文件使用zip压缩
        encoding="utf-8",
    )

    logger.info(f"日志系统已初始化，日志文件: {log_file}")
    _initialized = True


# 自动配置日志系统
configure_logger()

__all__ = ["logger", "configure_logger"]
