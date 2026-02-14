# Agent Guide for UglyCliLauncher

This document provides guidelines for AI agents working on the UglyCliLauncher project.

## Build, Lint, and Test Commands

### Environment Setup
- Python 3.14+ required
- Package manager: UV
- Install dependencies: `uv sync`

### Linting and Formatting
- **Ruff formatting**: `ruff format src/`
- **Ruff linting**: `ruff check src/`
- **Check only changed files**: `ruff check --diff`
- **Format single file**: `ruff format path/to/file.py`
- Configuration: `pyproject.toml` [tool.ruff]
  - Line length: 72
  - Quote style: single quotes
  - Indent style: tabs
  - Target Python version: 3.14

### Testing
- **Run all tests**: `pytest tests/`
- **Run specific test file**: `pytest tests/test_file.py`
- **Run specific test function**: `pytest tests/test_file.py::test_function`
- **Run with verbose output**: `pytest -v`
- **Run with coverage**: `pytest --cov=src/UglyCliLauncher tests/`
- **Test discovery**: Tests are in `tests/` directory, use `pytest` naming conventions
- Note: Some tests have minimal assertions; ensure proper test coverage when adding new features

### Building and Installation
- **Build package**: `uv build`
- **Install locally**: `pip install .` or `uv pip install -e .`
- **Entry point**: `ucl` command after installation

### Development Workflow
1. Run tests before and after changes
2. Format code with `ruff format`
3. Check linting with `ruff check`
4. Commit changes

## Code Style Guidelines

### Imports
- **Standard library imports first**, then **third-party imports**, then **local imports**
- Use absolute imports for project modules: `from UglyCliLauncher.core.installer import sync`
- Relative imports within same package: `from .logging import logger`
- Import typing utilities as needed: `from typing import List, Tuple, Optional`
- Group imports with blank lines between groups
- Keep imports at top of file after module docstring

### Formatting
- **Indentation**: Tabs (configured in ruff)
- **Line length**: 72 characters (ruff enforces)
- **Quotes**: Single quotes for strings unless containing single quotes
- **Trailing commas**: Optional, not enforced
- **Whitespace**: Use spaces around operators and after commas
- **Function definitions**: One space after comma in parameters

### Type Annotations
- Use type hints where appropriate, especially for public APIs
- Return type annotations: `def func() -> str:`
- Argument annotations: `def func(arg: int) -> None:`
- For complex types, import from `typing`: `List[str]`, `Tuple[int, int]`, `Optional[Path]`
- Type hints are not required for private/internal functions but recommended

### Naming Conventions
- **Modules and packages**: snake_case (`ugly_cli_launcher`)
- **Classes**: PascalCase (`Version`, `Downloader`)
- **Functions and methods**: snake_case (`extract_leaf_files_from_jar`)
- **Variables and attributes**: snake_case (`root_path`, `config_dir`)
- **Constants**: UPPER_SNAKE_CASE (`CONFIG_DIR`, `CACHE_DIR`)
- **Private members**: Leading underscore (`_internal_method`)

### Error Handling
- Use `try/except` blocks for expected exceptions
- Log errors with appropriate log levels using `logger.error()` or `logger.exception()`
- Re-raise exceptions with `raise` when appropriate
- Provide meaningful error messages
- Use `KeyError` for missing dictionary keys, `FileNotFoundError` for missing files

### Logging
- Use `loguru` for all logging (import from `UglyCliLauncher.storage.logging`)
- Import logger: `from UglyCliLauncher.storage import logger` or `from .logging import logger`
- Log levels: `logger.debug()`, `logger.info()`, `logger.warning()`, `logger.error()`, `logger.exception()`
- Log messages should be in English, but Chinese is acceptable in docstrings
- Console output controlled by `--more` flag and `UCL_LOG_CONSOLE` environment variable

### Documentation
- **Module docstrings**: Optional, but recommended for public modules
- **Function docstrings**: Use triple-quoted strings with Chinese descriptions (existing convention)
- **Class docstrings**: Describe purpose and usage
- **Inline comments**: Use Chinese for complex logic explanations
- **Type hints** serve as documentation for arguments and return values

### Async Programming
- Use `asyncio` for asynchronous operations
- Async functions defined with `async def`
- Use `await` for async calls
- Entry points should use `asyncio.run(main())` pattern
- When writing async code, ensure proper cancellation and error handling

### Configuration
- Configuration is read via `UglyCliLauncher.storage.reader.read_config()`
- Returns `configparser.ConfigParser` object
- Config keys accessed via `config['section']['key']`
- Default config location: `~/.config/ucl/config.ini`
- Use `platformdirs` for platform-specific directories

### File Paths
- Use `pathlib.Path` for all file path operations
- Path objects should be constructed with `Path()` and `/` operator
- Use `resolve()` for absolute paths when needed
- Platform-independent path handling with `/` operator

### Testing Conventions
- Test files named `test_*.py` in `tests/` directory
- Use `pytest` fixtures where appropriate
- Use `unittest.mock` for mocking external dependencies
- Use `tmp_path` fixture for temporary files
- Test functions should have descriptive names and docstrings
- Assertions should be explicit with `assert` statements

## Project Structure

```
src/UglyCliLauncher/
├── __init__.py
├── __main__.py
├── cli.py
├── adapter/
│   ├── __init__.py
│   └── downloader.py
├── core/
│   ├── __init__.py
│   ├── installer.py
│   └── versionmgr.py
└── storage/
    ├── __init__.py
    ├── extractor.py
    ├── logging.py
    └── reader.py
tests/
├── __init__.py
├── test_extractor.py
├── test_extractor2.py
├── test_installer.py
├── test_log.py
├── test_read.py
└── test_versionmgr.py
docs/
├── README.md
├── logging.md
└── config.example.ini
```

## Special Notes

### Chinese Language Usage
- Docstrings and comments are often in Chinese
- Keep this convention for consistency
- Error messages and logs should be in English for broader compatibility
- Configuration documentation is in Chinese

### Third-Party Dependencies
- `aiohttp`: Async HTTP client
- `loguru`: Structured logging
- `pathlib`: Path manipulation
- `platformdirs`: Platform-specific directories
- `requests`: Synchronous HTTP client (fallback)
- `tqdm`: Progress bars
- `pytest`: Testing framework
- `ruff`: Linting and formatting

### Environment Variables
- `UCL_LOG_CONSOLE`: Enable console logging (true/false)
- `UCL_LOG_LEVEL_CONSOLE`: Console log level (DEBUG, INFO, etc.)
- `UCL_LOG_LEVEL_FILE`: File log level
- Used by logging system; see `docs/logging.md` for details

### OpenCode Configuration
- `opencode.json` configures `ruff format` via `uv run` for .py files
- Formatting triggered by OpenCode uses: `uv run ruff format $FILE`

### Cursor/Copilot Rules
No Cursor rules (`.cursorrules` or `.cursor/rules/`) or Copilot instructions (`.github/copilot-instructions.md`) found in this repository.

### Pre-commit Hooks
No pre-commit hooks configured. Consider adding ruff format/lint checks.

## Quick Reference

```bash
# Format code
ruff format src/

# Lint code
ruff check src/

# Run tests
pytest tests/

# Build package
uv build

# Install locally
pip install .
```

## Additional Resources
- `pyproject.toml`: Project configuration and dependencies
- `docs/README.md`: Project documentation index
- `docs/logging.md`: Comprehensive logging guide
- `config.example.ini`: Example configuration file

---
*Last updated: 2025-02-14*