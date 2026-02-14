# UglyCliLauncher 日志系统使用文档

## 概述

UglyCliLauncher 的日志系统基于 [loguru](https://github.com/Delgan/loguru) 构建，提供了灵活且易用的日志管理功能。系统支持多级配置、动态控制台开关、文件轮转等特性。

## 核心特性

- **多级配置优先级**：函数参数 > 环境变量 > 配置文件 > 默认值
- **动态控制台切换**：运行时启用/禁用控制台输出，无需重新初始化
- **环境变量支持**：无需修改代码即可调整日志行为
- **配置文件支持**：支持 `config.ini` 自定义所有日志参数
- **文件轮转**：自动按大小和时间轮转日志文件
- **向后兼容**：现有代码无需修改，所有 `logger.info()` 等调用保持原样

## 快速开始

### 基本使用

默认情况下，日志系统仅输出到文件，控制台输出被禁用以减少噪音：

```bash
# 仅文件日志（默认）
python -m UglyCliLauncher version sync
```

启用控制台输出：

```bash
# 启用控制台日志
python -m UglyCliLauncher --more version sync
```

### 环境变量控制

```bash
# 通过环境变量启用控制台
UCL_LOG_CONSOLE=true python -m UglyCliLauncher version sync

# 调整日志级别
UCL_LOG_LEVEL_CONSOLE=DEBUG UCL_LOG_LEVEL_FILE=WARNING python -m UglyCliLauncher version sync
```

## 配置详解

### 配置优先级

日志系统按照以下优先级应用配置（从高到低）：

1. **函数参数**：`configure_logger()` 的直接参数
2. **环境变量**：`UCL_LOG_*` 系列环境变量
3. **配置文件**：`config.ini` 中的 `[logging]` 部分
4. **默认值**：内置的默认配置

### 环境变量

| 环境变量 | 说明 | 示例值 | 默认值 |
|---------|------|--------|--------|
| `UCL_LOG_CONSOLE` | 是否启用控制台输出 | `true`, `false`, `1`, `0`, `yes`, `no`, `on`, `off` | `false` |
| `UCL_LOG_LEVEL_CONSOLE` | 控制台日志级别 | `DEBUG`, `INFO`, `WARNING`, `ERROR` | `INFO` |
| `UCL_LOG_LEVEL_FILE` | 文件日志级别 | `DEBUG`, `INFO`, `WARNING`, `ERROR` | `DEBUG` |

### 配置文件

在 `~/.config/ucl/config.ini` 中可以添加 `[logging]` 部分：

```ini
[logging]
# 控制台配置
console_output = true
console_level = DEBUG
console_format = <green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>
console_colorize = true

# 文件配置
file_level = DEBUG
file_format = {time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}
rotation = 10 MB
retention = 30 days
compression = zip
encoding = utf-8

# 日志文件路径（可选，在 [path] 部分）
[path]
logging = /custom/path/to/logs
```

### 默认配置

```python
{
    "console_output": False,      # 默认禁用控制台
    "console_level": "INFO",      # 控制台日志级别
    "console_format": "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    "console_colorize": True,     # 控制台着色
    "file_level": "DEBUG",        # 文件日志级别
    "file_format": "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    "rotation": "10 MB",          # 文件轮转大小
    "retention": "30 days",       # 日志保留时间
    "compression": "zip",         # 压缩格式
    "encoding": "utf-8",          # 文件编码
}
```

## 程序化使用

### 导入日志模块

```python
from UglyCliLauncher.storage import logger, configure_logger
```

### 基本日志记录

```python
logger.debug("调试信息")
logger.info("常规信息")
logger.warning("警告信息")
logger.error("错误信息")
logger.success("成功信息")
```

### 动态配置日志

```python
# 启用控制台输出
configure_logger(console_output=True)

# 调整日志级别
configure_logger(console_level="DEBUG", file_level="INFO")

# 强制重新初始化（不常用）
configure_logger(force=True)

# 完全自定义配置
configure_logger(
    console_output=True,
    console_level="DEBUG",
    console_format="<yellow>{time}</yellow> | <level>{level}</level> | {message}",
    file_level="ERROR",
    rotation="100 MB",
    retention="7 days",
)
```

### 在模块中使用

任何模块只需导入 `logger` 即可使用：

```python
# 在任何 Python 文件中
from UglyCliLauncher.storage import logger

def my_function():
    logger.info("函数开始执行")
    try:
        # 业务逻辑
        logger.debug("处理数据...")
    except Exception as e:
        logger.error(f"发生错误: {e}")
        raise
    logger.success("函数执行完成")
```

## 日志文件管理

### 文件位置

- **默认路径**：`~/.cache/ucl/logs/ucl.log`
- **自定义路径**：在 `config.ini` 的 `[path]` 部分设置 `logging` 选项

### 文件轮转策略

- **按大小轮转**：当日志文件达到 `rotation` 大小时（默认 10MB）
- **保留策略**：只保留最近 `retention` 时间内的日志（默认 30天）
- **压缩存储**：轮转后的日志文件使用 ZIP 压缩

### 查看日志文件

```bash
# 查看最新日志
tail -f ~/.cache/ucl/logs/ucl.log

# 查看轮转的日志文件
ls -la ~/.cache/ucl/logs/
```

## 高级用法

### 自定义日志格式

loguru 支持丰富的格式化选项：

```python
# 自定义格式示例
custom_format = "{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {module}:{function}:{line} | {message}"

configure_logger(
    console_format=f"<bold>{custom_format}</bold>",
    file_format=custom_format,
)
```

### 条件日志记录

```python
# 根据条件记录日志
if some_condition:
    logger.debug(f"详细数据: {data}")

# 使用 loguru 的过滤功能
logger.add(
    sink="special.log",
    filter=lambda record: "important" in record["message"],
    level="INFO",
)
```

### 异常记录

```python
try:
    risky_operation()
except Exception as e:
    logger.exception("操作失败")  # 自动记录异常堆栈
    # 或者
    logger.error(f"操作失败: {e}")
```

## CLI 集成

### `--more` 标志

`--more` 标志是控制台日志的主要开关：

```bash
# 基础命令结构
python -m UglyCliLauncher [--more] <command> [subcommand]

# 示例
python -m UglyCliLauncher --more version sync
python -m UglyCliLauncher --more version list
```

### 与其他选项配合

```bash
# 可以与其他参数一起使用
python -m UglyCliLauncher --more --other-option command subcommand
```

## 故障排除

### 常见问题

#### Q: 控制台没有输出
A: 检查是否满足以下条件之一：
- 使用了 `--more` 标志
- 设置了 `UCL_LOG_CONSOLE=true` 环境变量
- 配置文件中 `console_output = true`

#### Q: 日志文件没有创建
A: 检查：
- 是否有写入 `~/.cache/ucl/logs/` 目录的权限
- 磁盘空间是否充足

#### Q: 日志级别不生效
A: 确认配置优先级：
1. `configure_logger()` 函数参数
2. 环境变量
3. 配置文件
4. 默认值

### 调试模式

要启用详细调试信息，设置环境变量：

```bash
UCL_LOG_CONSOLE=true UCL_LOG_LEVEL_CONSOLE=DEBUG python -m UglyCliLauncher --more version sync
```

## 最佳实践

1. **生产环境**：禁用控制台输出，仅使用文件日志
2. **开发环境**：启用控制台输出，使用 `DEBUG` 级别
3. **错误处理**：使用 `logger.exception()` 记录异常堆栈
4. **敏感信息**：避免在日志中记录密码、密钥等敏感信息
5. **日志级别**：
   - `DEBUG`: 详细调试信息
   - `INFO`: 常规运行信息
   - `WARNING`: 警告信息，不影响运行
   - `ERROR`: 错误信息，需要关注

## API 参考

### `configure_logger()`

```python
def configure_logger(
    console_output: Optional[bool] = None,
    force: bool = False,
    **kwargs
) -> None:
    """
    配置日志记录器
    
    参数:
        console_output: 是否输出到控制台，None 表示使用配置/环境变量/默认值
        force: 如果为 True，强制重新配置日志系统（包括文件处理器）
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
    """
```

### `logger` 对象

`logger` 是 loguru 的 Logger 实例，支持所有标准方法：
- `logger.debug()`, `logger.info()`, `logger.warning()`, `logger.error()`
- `logger.success()`, `logger.critical()`, `logger.exception()`
- `logger.add()`, `logger.remove()`, `logger.bind()`, `logger.patch()`

详细 API 请参考 [loguru 文档](https://loguru.readthedocs.io/)。

## 版本历史

- **v0.1.0**: 初始版本，基本日志功能
- **v0.1.1**: 重构日志系统，支持动态配置、环境变量、配置文件

---

**注意**: 本文档适用于 UglyCliLauncher 版本 v0.1.1 及以上。