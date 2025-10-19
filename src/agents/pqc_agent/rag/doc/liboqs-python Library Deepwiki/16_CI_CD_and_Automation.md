# CI/CD and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python_detailed.yml](.github/workflows/python_detailed.yml)
- [.github/workflows/python_simplified.yml](.github/workflows/python_simplified.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [examples/__init__.py](examples/__init__.py)

</details>



This document covers the continuous integration, continuous deployment, and automation infrastructure for liboqs-python. It explains the GitHub Actions workflows, code quality tools, and automated testing processes that ensure reliability across multiple platforms and Python environments.

For information about building the project locally, see [Building from Source](#6.1). For Docker-based development workflows, see [Docker Usage](#6.2).

## Overview

The liboqs-python project uses a multi-layered automation approach with GitHub Actions for CI/CD, pre-commit hooks for code quality, and Make targets for local development. The automation system supports cross-platform testing on Ubuntu, macOS, and Windows, with both simplified and comprehensive testing strategies.

```mermaid
graph TB
    subgraph "Developer Workflow"
        DEV["Developer"]
        COMMIT["git commit"]
        PUSH["git push"]
        PR["Pull Request"]
    end
    
    subgraph "Code Quality Gates"
        PRECOMMIT["pre-commit-config.yaml<br/>Code Quality Hooks"]
        RUFF["ruff<br/>Linter & Formatter"]
        ISORT["isort<br/>Import Sorting"]
        MYPY["mypy<br/>Type Checking"]
    end
    
    subgraph "CI/CD Workflows"
        SIMPLIFIED["python_simplified.yml<br/>Fast Testing"]
        DETAILED["python_detailed.yml<br/>Full liboqs Build"]
        MATRIX["Multi-Platform Matrix<br/>ubuntu-latest, macos-latest, windows-latest"]
    end
    
    subgraph "Test Execution"
        EXAMPLES["examples/*.py<br/>Integration Tests"]
        UNITTESTS["nose2<br/>Unit Test Runner"]
        UV["uv<br/>Package Manager"]
    end
    
    DEV --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT --> RUFF
    PRECOMMIT --> ISORT
    PUSH --> SIMPLIFIED
    PUSH --> DETAILED
    PR --> SIMPLIFIED
    PR --> DETAILED
    
    SIMPLIFIED --> MATRIX
    DETAILED --> MATRIX
    MATRIX --> UV
    UV --> EXAMPLES
    UV --> UNITTESTS
    
    RUFF -.-> MYPY
```

Sources: [.github/workflows/python_simplified.yml:1-53](), [.github/workflows/python_detailed.yml:1-108](), [.pre-commit-config.yaml:1-39](), [Makefile:1-42]()

## GitHub Actions Workflows

The project maintains two distinct GitHub Actions workflows that provide different levels of testing coverage and execution speed.

### Simplified Workflow

The `python_simplified.yml` workflow provides fast feedback for development iterations by testing against pre-built liboqs binaries when available.

```mermaid
graph LR
    subgraph "Trigger Events"
        PUSH_ALL["push: branches **"]
        PR_ALL["pull_request: branches **"]
        DISPATCH["repository_dispatch: types **"]
    end
    
    subgraph "Execution Strategy"
        CONCURRENCY["concurrency group:<br/>test-python-simplified-$hash"]
        CANCEL["cancel-in-progress: true<br/>(for PRs)"]
    end
    
    subgraph "Build Matrix"
        UBUNTU["ubuntu-latest"]
        MACOS["macos-latest"] 
        WINDOWS["windows-latest"]
    end
    
    subgraph "Test Steps"
        UV_SETUP["astral-sh/setup-uv@v5<br/>uv python install 3.9"]
        SYNC["uv sync --extra dev"]
        RUN_EXAMPLES["uv run examples/<br/>kem.py, sig.py, rand.py, stfl_sig.py"]
        RUN_TESTS["uv run nose2 --verbose"]
    end
    
    PUSH_ALL --> CONCURRENCY
    PR_ALL --> CONCURRENCY
    DISPATCH --> CONCURRENCY
    CONCURRENCY --> UBUNTU
    CONCURRENCY --> MACOS
    CONCURRENCY --> WINDOWS
    
    UBUNTU --> UV_SETUP
    MACOS --> UV_SETUP
    WINDOWS --> UV_SETUP
    UV_SETUP --> SYNC
    SYNC --> RUN_EXAMPLES
    RUN_EXAMPLES --> RUN_TESTS
```

Sources: [.github/workflows/python_simplified.yml:3-10](), [.github/workflows/python_simplified.yml:14-16](), [.github/workflows/python_simplified.yml:21-24](), [.github/workflows/python_simplified.yml:39-52]()

### Detailed Workflow  

The `python_detailed.yml` workflow provides comprehensive testing by building liboqs from source with all algorithm support enabled.

```mermaid
graph TD
    subgraph "Environment Configuration"
        ENV_BUILD["BUILD_TYPE: Debug"]
        ENV_LD["LD_LIBRARY_PATH: /usr/local/lib"]
        ENV_WIN["WIN_LIBOQS_INSTALL_PATH: C:\\liboqs"]
        ENV_VERSION["VERSION: 0.14.0"]
    end
    
    subgraph "Platform-Specific Steps"
        POSIX_BUILD["Install liboqs POSIX<br/>git clone --branch $VERSION<br/>cmake with OQS_ENABLE_SIG_STFL_*"]
        WIN_BUILD["Install liboqs Windows<br/>cmake with Windows paths<br/>CMAKE_INSTALL_PREFIX"]
    end
    
    subgraph "liboqs Build Configuration"
        CMAKE_CONFIG["CMAKE_BUILD_TYPE: Debug<br/>BUILD_SHARED_LIBS: ON<br/>OQS_BUILD_ONLY_LIB: ON"]
        STFL_ENABLE["OQS_ENABLE_SIG_STFL_LMS: ON<br/>OQS_ENABLE_SIG_STFL_XMSS: ON<br/>OQS_HAZARDOUS_EXPERIMENTAL_*: ON"]
    end
    
    subgraph "Test Execution"
        POSIX_TEST["Run examples POSIX<br/>Run unit tests POSIX"]
        WIN_TEST["Run examples Windows<br/>set PATH=%PATH%;$WIN_PATH\\bin"]
    end
    
    ENV_BUILD --> CMAKE_CONFIG
    ENV_VERSION --> POSIX_BUILD
    ENV_VERSION --> WIN_BUILD
    CMAKE_CONFIG --> STFL_ENABLE
    STFL_ENABLE --> POSIX_BUILD
    STFL_ENABLE --> WIN_BUILD
    POSIX_BUILD --> POSIX_TEST
    WIN_BUILD --> WIN_TEST
```

Sources: [.github/workflows/python_detailed.yml:14-18](), [.github/workflows/python_detailed.yml:47-56](), [.github/workflows/python_detailed.yml:77-84](), [.github/workflows/python_detailed.yml:51-54]()

## Code Quality Automation

### Pre-commit Hooks

The project uses pre-commit hooks to enforce code quality standards before commits are finalized.

| Hook | Purpose | Configuration |
|------|---------|---------------|
| `trailing-whitespace` | Remove trailing whitespace | Basic cleanup |
| `check-case-conflict` | Prevent case conflicts | Cross-platform compatibility |
| `check-merge-conflict` | Detect merge conflict markers | Git safety |
| `debug-statements` | Find debug statements | Code cleanliness |
| `end-of-file-fixer` | Ensure newline at EOF | File formatting |
| `mixed-line-ending` | Standardize line endings | `--fix crlf` for Python/YAML/TOML |
| `detect-private-key` | Security check | Prevent key leaks |
| `ruff` | Python linting | `--fix` with `files: "oqs"` |
| `ruff-format` | Python formatting | Applied to `"oqs"` directory |
| `isort` | Import sorting | Applied to `"oqs"` directory |

Sources: [.pre-commit-config.yaml:3-21](), [.pre-commit-config.yaml:23-38]()

### Local Development Tools

The `Makefile` provides targets for local development automation:

```mermaid
graph LR
    subgraph "Makefile Targets"
        LINT["make lint<br/>ruff check --diff"]
        FORMAT["make format<br/>ruff check --fix<br/>ruff format<br/>isort"]
        MYPY["make mypy<br/>mypy --config-file"]
        OUTDATED["make outdated<br/>uv tree --outdated"]
        SYNC["make sync<br/>uv sync --extra dev --extra lint"]
    end
    
    subgraph "Directory Scope"
        SRC["src-dir = oqs"]
        TESTS["tests-dir = tests"] 
        EXAMPLES["examples-dir = examples"]
    end
    
    subgraph "Tool Configuration"
        PYPROJECT["pyproject.toml<br/>Configuration Source"]
        UV["uv<br/>Package Manager"]
    end
    
    SRC --> LINT
    TESTS --> LINT
    EXAMPLES --> LINT
    SRC --> FORMAT
    TESTS --> FORMAT
    EXAMPLES --> FORMAT
    SRC --> MYPY
    
    PYPROJECT --> LINT
    PYPROJECT --> FORMAT
    PYPROJECT --> MYPY
    UV --> SYNC
    UV --> OUTDATED
```

Sources: [Makefile:10-12](), [Makefile:14-17](), [Makefile:19-28](), [Makefile:30-33](), [Makefile:39-41]()

## Workflow Execution Details

### Dependency Management

Both workflows use `uv` for fast, reliable Python dependency management:

```mermaid
graph TB
    subgraph "UV Setup"
        UV_ACTION["astral-sh/setup-uv@v5"]
        UV_VERSION["version: latest"]
        UV_CACHE["enable-cache: true<br/>cache-dependency-glob: **/pyproject.toml"]
    end
    
    subgraph "Python Environment"
        PY_VERSION["uv python install 3.9"]
        SYNC_DEV["uv sync --extra dev"]
    end
    
    subgraph "Package Extras"
        DEV_EXTRA["dev extras:<br/>nose2, pyasn1, etc."]
        LINT_EXTRA["lint extras:<br/>ruff, isort, mypy"]
    end
    
    UV_ACTION --> UV_VERSION
    UV_VERSION --> UV_CACHE
    UV_CACHE --> PY_VERSION
    PY_VERSION --> SYNC_DEV
    SYNC_DEV --> DEV_EXTRA
    SYNC_DEV -.-> LINT_EXTRA
```

Sources: [.github/workflows/python_simplified.yml:29-34](), [.github/workflows/python_simplified.yml:36-37](), [.github/workflows/python_simplified.yml:41](), [.github/workflows/python_simplified.yml:50-51]()

### Test Execution Strategy

The workflows execute both example scripts and unit tests to validate functionality:

| Test Type | Command | Purpose |
|-----------|---------|---------|
| KEM Example | `uv run examples/kem.py` | Key encapsulation validation |
| Signature Example | `uv run examples/sig.py` | Digital signature validation |
| Random Example | `uv run examples/rand.py` | RNG functionality validation |
| Stateful Signature Example | `uv run examples/stfl_sig.py` | Stateful signature validation |
| Serialization Test | `uv run oqs/serialize.py` | Object serialization validation |
| Unit Tests | `uv run nose2 --verbose` | Comprehensive test suite |

Sources: [.github/workflows/python_simplified.yml:42-46](), [.github/workflows/python_simplified.yml:52]()

### Platform-Specific Configurations

#### Windows Specifics

Windows builds require special PATH configuration and different shell commands:

```mermaid
graph LR
    subgraph "Windows Configuration"
        WIN_PATH["WIN_LIBOQS_INSTALL_PATH<br/>C:\\liboqs"]
        SET_PATH["set PATH=%PATH%;$WIN_PATH\\bin"]
        CMD_SHELL["shell: cmd"]
    end
    
    subgraph "Windows Build"
        WIN_CMAKE["cmake -S liboqs -B liboqs\\build<br/>-DCMAKE_INSTALL_PREFIX=$WIN_PATH"]
        WIN_BUILD["cmake --build liboqs\\build --parallel 4<br/>cmake --build --target install"]
    end
    
    subgraph "Windows Tests"
        WIN_EXAMPLES["uv run examples/*.py<br/>with echo. for newlines"]
        WIN_TESTS["uv run nose2 --verbose<br/>with PATH set"]
    end
    
    WIN_PATH --> SET_PATH
    CMD_SHELL --> WIN_CMAKE
    WIN_CMAKE --> WIN_BUILD
    SET_PATH --> WIN_EXAMPLES
    SET_PATH --> WIN_TESTS
```

Sources: [.github/workflows/python_detailed.yml:17](), [.github/workflows/python_detailed.yml:79-84](), [.github/workflows/python_detailed.yml:86-98](), [.github/workflows/python_detailed.yml:100-107]()

#### POSIX Systems (Ubuntu/macOS)

POSIX systems use standard library paths and shell commands:

```mermaid
graph LR
    subgraph "POSIX Configuration"
        LD_PATH["LD_LIBRARY_PATH: /usr/local/lib"]
        SUDO["sudo cmake --build --target install"]
    end
    
    subgraph "POSIX Build"
        POSIX_CMAKE["cmake -S liboqs -B liboqs/build<br/>-DCMAKE_BUILD_TYPE=Debug"]
        POSIX_BUILD["cmake --build liboqs/build --parallel 4"]
    end
    
    subgraph "POSIX Tests"
        POSIX_EXAMPLES["uv run examples/*.py<br/>with echo for separation"]
        POSIX_TESTS["uv run nose2 --verbose"]
    end
    
    LD_PATH --> POSIX_BUILD
    POSIX_CMAKE --> POSIX_BUILD
    POSIX_BUILD --> SUDO
    SUDO --> POSIX_EXAMPLES
    POSIX_EXAMPLES --> POSIX_TESTS
```

Sources: [.github/workflows/python_detailed.yml:16](), [.github/workflows/python_detailed.yml:47-56](), [.github/workflows/python_detailed.yml:58-75]()

## Concurrency and Performance

Both workflows implement concurrency controls to optimize CI resource usage:

| Workflow | Concurrency Group | Cancel Policy |
|----------|-------------------|---------------|
| Simplified | `test-python-simplified-${{ hash }}` | Cancel in-progress for PRs |
| Detailed | `test-python-detailed-${{ hash }}` | Cancel in-progress for PRs |

The hash includes either `github.head_ref` for pull requests or `github.sha` for pushes, ensuring that new commits cancel outdated workflow runs while preserving parallel execution for different branches.

Sources: [.github/workflows/python_simplified.yml:14-16](), [.github/workflows/python_detailed.yml:20-22]()