# UglyCliLauncher

一个命令行 Minecraft 启动器。

## 特性

- 命令行界面，易于脚本化
- 异步下载，支持并发
- 可配置的日志系统
- 版本管理
- 资源文件管理

## 快速开始

### 安装

```bash
# 从源码安装
git clone <repository-url>
cd UglyCliLauncher
pip install .
```

### 配置

1. 复制示例配置文件：
   ```bash
   mkdir -p ~/.config/ucl
   cp docs/config.example.ini ~/.config/ucl/config.ini
   ```

2. 编辑配置文件，设置游戏根目录：
   ```ini
   [path]
   root = /path/to/your/minecraft
   ```

### 使用

```bash
# 查看帮助
python -m UglyCliLauncher --help

# 同步版本列表
python -m UglyCliLauncher version sync

# 启用详细日志
python -m UglyCliLauncher --more version sync
```

## 文档

详细使用说明请查看 [docs/](docs/) 目录：

- [日志系统文档](docs/logging.md) - 完整的日志配置指南
- [配置示例](docs/config.example.ini) - 配置文件示例

## 开发

### 运行测试

```bash
pytest tests/
```

### 代码检查

```bash
ruff check src/
```

## 许可证

[待添加]

## 贡献

欢迎提交 Issue 和 Pull Request。