# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [examples/__init__.py](examples/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the configuration files and settings that control how liboqs-python is built, packaged, and developed. It explains the project metadata, dependency management, build system setup, and development tool configurations.

For information about building the project from source, see [Building from Source](#6.1). For CI/CD and automation workflows, see [CI/CD and Automation](#6.3).

## Configuration Architecture

The project uses a modern Python packaging configuration approach with `pyproject.toml` as the central configuration file, supplemented by additional tool-specific configuration files.

```mermaid
graph TB
    subgraph "Primary Configuration"
        PYPROJECT["pyproject.toml<br/>Central Configuration"]
    end
    
    subgraph "Tool-Specific Configuration"
        PRECOMMIT[".pre-commit-config.yaml<br/>Code Quality Hooks"]
        MAKEFILE["Makefile<br/>Development Commands"]
    end
    
    subgraph "Configuration Sections in pyproject.toml"
        PROJECT["[project]<br/>Package Metadata"]
        BUILD["[build-system]<br/>Build Backend"]
        HATCH["[tool.hatch.*]<br/>Package Structure"]
        RUFF["[tool.ruff.*]<br/>Linting & Formatting"]
        ISORT["[tool.isort]<br/>Import Sorting"]
        MYPY["[tool.mypy]<br/>Type Checking"]
        UV["[tool.uv]<br/>Package Manager"]
    end
    
    subgraph "Development Tools"
        RUFF_TOOL["ruff<br/>Linter & Formatter"]
        ISORT_TOOL["isort<br/>Import Sorter"]
        MYPY_TOOL["mypy<br/>Type Checker"]
        PRECOMMIT_TOOL["pre-commit<br/>Git Hooks"]
        UV_TOOL["uv<br/>Package Manager"]
    end
    
    PYPROJECT --> PROJECT
    PYPROJECT --> BUILD
    PYPROJECT --> HATCH
    PYPROJECT --> RUFF
    PYPROJECT --> ISORT
    PYPROJECT --> MYPY
    PYPROJECT --> UV
    
    RUFF --> RUFF_TOOL
    ISORT --> ISORT_TOOL
    MYPY --> MYPY_TOOL
    PRECOMMIT --> PRECOMMIT_TOOL
    UV --> UV_TOOL
    
    MAKEFILE --> RUFF_TOOL
    MAKEFILE --> ISORT_TOOL
    MAKEFILE --> MYPY_TOOL
    MAKEFILE --> UV_TOOL
```

Sources: [pyproject.toml:1-133](), [.pre-commit-config.yaml:1-39](), [Makefile:1-42]()

## Project Metadata and Dependencies

The core project configuration is defined in the `[project]` section of `pyproject.toml`, establishing the package identity and requirements.

### Basic Project Information

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `name` | `"liboqs-python"` | Package name for PyPI |
| `version` | `"0.14.0"` | Current release version |
| `requires-python` | `">=3.9"` | Minimum Python version |
| `description` | Post-quantum cryptography bindings | Package summary |
| `readme` | `"README.md"` | Long description source |
| `license` | `{ file = "LICENSE.txt" }` | License specification |

### Dependency Management

The project uses a minimal dependency approach with conditional requirements:

```mermaid
graph LR
    subgraph "Runtime Dependencies"
        TOMLI["tomli>=2<br/>(Python < 3.11 only)"]
    end
    
    subgraph "Development Dependencies"
        DEV["dev extra"]
        LINT["lint extra"]
    end
    
    subgraph "Dev Tools"
        ISORT_DEP["isort==5.13.2"]
        PRECOMMIT_DEP["pre-commit==4.1.0"]
        RUFF_DEP["ruff==0.9.4"]
        NOSE2["nose2==0.15.1"]
        PYASN1["pyasn1 packages"]
    end
    
    subgraph "Lint Tools"
        MYPY_DEP["mypy==1.14.1"]
        TYPES["types-pytz==2024.2.0.20241221"]
    end
    
    DEV --> ISORT_DEP
    DEV --> PRECOMMIT_DEP
    DEV --> RUFF_DEP
    DEV --> NOSE2
    DEV --> PYASN1
    
    LINT --> MYPY_DEP
    LINT --> TYPES
```

Sources: [pyproject.toml:11-13](), [pyproject.toml:18-30]()

## Build System Configuration

The project uses the modern `hatchling` build backend with specific package structure configuration.

### Build Backend Setup

The build system is configured to use `hatchling` as the PEP 517 build backend:

- **Build Backend**: `hatchling.build` [pyproject.toml:32-34]()
- **Package Location**: `["oqs"]` directory [pyproject.toml:36-37]()
- **Build Requirements**: `["hatchling"]` [pyproject.toml:33]()

### Package Structure

The `[tool.hatch.build.targets.wheel]` section specifies that only the `oqs` directory should be included in the wheel package, excluding examples, tests, and other development files.

Sources: [pyproject.toml:32-37]()

## Development Tools Configuration

The project employs a comprehensive toolchain for code quality, with configurations centralized in `pyproject.toml`.

### Ruff Configuration

Ruff serves as both linter and formatter with extensive rule selection:

| Setting | Value | Purpose |
|---------|-------|---------|
| `src` | `["oqs"]` | Source directories to analyze |
| `target-version` | `"py39"` | Minimum Python version target |
| `line-length` | `99` | Maximum line length |
| `select` | `["ALL"]` | Enable all available rules |
| `ignore` | 30+ rules | Disable specific rules for project needs |

### Import Sorting with isort

The `[tool.isort]` configuration manages import organization:

- **Python Version**: `39` for compatibility features
- **Source Paths**: `["oqs"]` directory focus
- **Line Length**: `99` characters to match ruff
- **Multi-line Output**: `3` (vertical hanging indent)
- **Section Order**: `FUTURE`, `STDLIB`, `THIRDPARTY`, `FIRSTPARTY`, `LOCALFOLDER`

### Type Checking with mypy

The `[tool.mypy]` section enforces strict type checking:

- **Target Version**: Python 3.9
- **Packages**: `["oqs"]` for analysis
- **Strict Checks**: Enabled for untyped definitions, incomplete definitions
- **Import Following**: Normal mode with stub support
- **Error Reporting**: Detailed with absolute paths and error codes

Sources: [pyproject.toml:43-132]()

## Pre-commit Hook Configuration

The `.pre-commit-config.yaml` file defines automated code quality checks that run before commits.

```mermaid
graph TD
    subgraph "Pre-commit Hooks Pipeline"
        BASIC["Pre-commit Basic Hooks"]
        RUFF_HOOK["Ruff Hooks"]
        ISORT_HOOK["isort Hook"]
    end
    
    subgraph "Basic Quality Checks"
        WHITESPACE["trailing-whitespace"]
        CONFLICTS["check-merge-conflict"]
        YAML_CHECK["check-yaml"]
        TOML_CHECK["check-toml"]
        JSON_CHECK["check-json"]
        PRIVATE_KEY["detect-private-key"]
    end
    
    subgraph "Code Formatting"
        RUFF_LINT["ruff --fix"]
        RUFF_FORMAT["ruff-format"]
        ISORT_FORMAT["isort (python)"]
    end
    
    BASIC --> WHITESPACE
    BASIC --> CONFLICTS
    BASIC --> YAML_CHECK
    BASIC --> TOML_CHECK
    BASIC --> JSON_CHECK
    BASIC --> PRIVATE_KEY
    
    RUFF_HOOK --> RUFF_LINT
    RUFF_HOOK --> RUFF_FORMAT
    ISORT_HOOK --> ISORT_FORMAT
```

All formatting tools are configured to operate specifically on the `oqs` directory, maintaining focus on the core package code.

Sources: [.pre-commit-config.yaml:1-39]()

## Development Workflow Commands

The `Makefile` provides standardized commands for common development tasks using the `uv` package manager.

### Available Make Targets

| Target | Command | Purpose |
|--------|---------|---------|
| `lint` | `uv run ruff check --diff` | Check code without fixing |
| `format` | `uv run ruff check --fix` + `ruff format` + `isort` | Apply all formatting |
| `mypy` | `uv run mypy --config-file pyproject.toml` | Run type checking |
| `outdated` | `uv tree --outdated --universal` | Check for outdated dependencies |
| `sync` | `uv sync --extra dev --extra lint` | Install all dependencies |

### Tool Integration

The Makefile references the same configuration files and applies tools to the same source directories:
- **Source Directory**: `oqs` [Makefile:10]()
- **Test Directory**: `tests` [Makefile:11]()
- **Examples Directory**: `examples` [Makefile:12]()
- **Configuration File**: `pyproject.toml` for all tools [Makefile:17,22,25,28,33]()

Sources: [Makefile:1-42]()

## Configuration Dependencies

The project configuration creates a cohesive development environment where all tools share consistent settings and operate on the same source code structure.

```mermaid
graph TB
    subgraph "Shared Configuration Values"
        LINE_LENGTH["line-length: 99"]
        PYTHON_VERSION["Python >= 3.9"]
        SOURCE_DIR["Source: oqs/"]
        CONFIG_FILE["Config: pyproject.toml"]
    end
    
    subgraph "Tool Consistency"
        RUFF_CONSISTENCY["ruff: 99 chars, py39, oqs/"]
        ISORT_CONSISTENCY["isort: 99 chars, py39, oqs/"]
        MYPY_CONSISTENCY["mypy: py39, oqs/"]
        PRECOMMIT_CONSISTENCY["pre-commit: oqs/ files"]
    end
    
    LINE_LENGTH --> RUFF_CONSISTENCY
    LINE_LENGTH --> ISORT_CONSISTENCY
    PYTHON_VERSION --> RUFF_CONSISTENCY
    PYTHON_VERSION --> ISORT_CONSISTENCY
    PYTHON_VERSION --> MYPY_CONSISTENCY
    SOURCE_DIR --> RUFF_CONSISTENCY
    SOURCE_DIR --> ISORT_CONSISTENCY
    SOURCE_DIR --> MYPY_CONSISTENCY
    SOURCE_DIR --> PRECOMMIT_CONSISTENCY
```

This unified approach ensures that all development tools work harmoniously and maintain consistent code style across the project.

Sources: [pyproject.toml:58-60](), [pyproject.toml:44-46](), [pyproject.toml:99-101](), [.pre-commit-config.yaml:28,31,38]()