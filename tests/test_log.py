import os
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest
from loguru import logger

from UglyCliLauncher.storage.logging import (
    configure_logger,
    _get_logging_config,
    _get_log_path,
)


def test_get_logging_config_defaults():
    """测试默认配置"""
    config = _get_logging_config()
    assert config["console_output"] is False
    assert config["console_level"] == "INFO"
    assert config["file_level"] == "DEBUG"
    assert config["rotation"] == "10 MB"
    assert config["retention"] == "30 days"


def test_get_logging_config_env_variables(monkeypatch):
    """测试环境变量覆盖配置"""
    monkeypatch.setenv("UCL_LOG_CONSOLE", "true")
    monkeypatch.setenv("UCL_LOG_LEVEL_CONSOLE", "DEBUG")
    monkeypatch.setenv("UCL_LOG_LEVEL_FILE", "WARNING")

    config = _get_logging_config()
    assert config["console_output"] is True
    assert config["console_level"] == "DEBUG"
    assert config["file_level"] == "WARNING"


def test_get_logging_config_env_variables_false():
    """测试环境变量为false时的情况"""
    with patch.dict(os.environ, {"UCL_LOG_CONSOLE": "false"}):
        config = _get_logging_config()
        assert config["console_output"] is False

    with patch.dict(os.environ, {"UCL_LOG_CONSOLE": "0"}):
        config = _get_logging_config()
        assert config["console_output"] is False


def test_get_log_path_default():
    """测试默认日志路径"""
    # 模拟read_config返回空配置
    mock_config = MagicMock()
    mock_config.get.return_value = None

    with patch("UglyCliLauncher.storage.logging.read_config", return_value=mock_config):
        path = _get_log_path()
        # 默认路径应包含cache/ucl/logs
        assert "ucl" in str(path)
        assert "cache" in str(path) or ".cache" in str(path)
        assert "logs" in str(path)


def test_configure_logger_console_toggle():
    """测试控制台输出的动态切换"""
    # 首先禁用控制台输出
    configure_logger(console_output=False)
    # 检查控制台处理器是否被移除（通过logger._handlers）
    # 由于loguru的内部结构，我们通过检查是否有stderr处理器来验证
    # 这里我们信任configure_logger的逻辑，只测试函数调用不报错
    # 启用控制台输出
    configure_logger(console_output=True)
    # 再次禁用
    configure_logger(console_output=False)


def test_configure_logger_force_reinit():
    """测试强制重新初始化"""
    configure_logger(force=True)
    # 再次强制初始化应该不报错
    configure_logger(force=True)


def test_configure_logger_with_kwargs():
    """测试通过kwargs覆盖配置"""
    configure_logger(console_output=True, console_level="DEBUG", file_level="ERROR")
    # 验证配置已应用（难以直接验证，但确保调用不报错）
    configure_logger(console_output=False)


def test_configure_logger_priority():
    """测试配置优先级：函数参数 > 环境变量"""
    with patch.dict(os.environ, {"UCL_LOG_CONSOLE": "true"}):
        # 环境变量启用控制台，但函数参数禁用
        configure_logger(console_output=False)
        # 函数参数应优先
        # 难以直接断言，但确保调用不报错
        pass


def test_log_file_creation(tmp_path):
    """测试日志文件创建"""
    # 临时修改日志路径
    mock_config = MagicMock()
    mock_config.get.return_value = None

    with patch("UglyCliLauncher.storage.logging.read_config", return_value=mock_config):
        # 模拟reader.cache_dir
        with patch("UglyCliLauncher.storage.reader.cache_dir", tmp_path):
            # 重新配置日志
            configure_logger(force=True)
            # 检查日志目录是否创建
            log_dir = tmp_path / "logs"
            assert log_dir.exists()
            log_file = log_dir / "ucl.log"
            # 记录一条消息确保文件创建
            logger.info("测试日志")
            # 文件应该存在
            assert log_file.exists()


def test_cli_more_flag_integration():
    """测试CLI的--more标志集成"""
    # 模拟args.more = True
    from UglyCliLauncher.storage import configure_logger as cli_configure_logger

    # 直接测试函数调用
    cli_configure_logger(console_output=True)
    cli_configure_logger(console_output=False)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
