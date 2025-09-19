# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python_detailed.yml](.github/workflows/python_detailed.yml)
- [.github/workflows/python_simplified.yml](.github/workflows/python_simplified.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-simple](docker/Dockerfile-simple)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the development workflow, build system, and deployment options for liboqs-python. It provides an overview of the tools, processes, and infrastructure used to develop, test, build, and distribute the library.

For detailed instructions on building from source, see [Building from Source](#6.1). For Docker container usage and customization, see [Docker Usage](#6.2). For CI/CD pipeline details and automation, see [CI/CD and Automation](#6.3).

## Development Workflow Overview

The liboqs-python project uses modern Python development practices with automated testing, linting, and containerized deployment. The development process supports both users who want to use pre-built liboqs binaries and developers who need to build the entire stack from source.

### Development and Deployment Pipeline

```mermaid
graph TD
    subgraph "Development Environment"
        DEV_CODE["Source Code<br/>oqs/*.py"]
        DEV_CONFIG["pyproject.toml<br/>Project Configuration"]
        DEV_TOOLS["Development Tools<br/>uv, ruff, mypy, isort"]
    end
    
    subgraph "Testing Strategies"
        TEST_SIMPLE["Simplified Testing<br/>python_simplified.yml<br/>Uses pre-built liboqs"]
        TEST_DETAILED["Detailed Testing<br/>python_detailed.yml<br/>Builds liboqs from source"]
        TEST_DOCKER["Docker Testing<br/>minitest.py<br/>Container validation"]
    end
    
    subgraph "Build System"
        BUILD_HATCH["hatchling<br/>Build Backend"]
        BUILD_UV["uv<br/>Dependency Management"]
        BUILD_LIBOQS["liboqs C Library<br/>External Dependency"]
    end
    
    subgraph "Deployment Options"
        DEPLOY_PIP["pip install .<br/>Local Installation"]
        DEPLOY_DOCKER["Docker Images<br/>openquantumsafe/python"]
        DEPLOY_SOURCE["From Source<br/>Manual Build"]
    end
    
    DEV_CODE --> TEST_SIMPLE
    DEV_CODE --> TEST_DETAILED
    DEV_CONFIG --> DEV_TOOLS
    DEV_TOOLS --> TEST_SIMPLE
    
    TEST_SIMPLE --> BUILD_HATCH
    TEST_DETAILED --> BUILD_LIBOQS
    BUILD_LIBOQS --> BUILD_HATCH
    BUILD_UV --> BUILD_HATCH
    
    BUILD_HATCH --> DEPLOY_PIP
    BUILD_HATCH --> DEPLOY_DOCKER
    BUILD_LIBOQS --> DEPLOY_SOURCE
    
    DEPLOY_DOCKER --> TEST_DOCKER
```

Sources: [pyproject.toml:1-133](), [.github/workflows/python_simplified.yml:1-53](), [.github/workflows/python_detailed.yml:1-108](), [docker/Dockerfile:1-70]()

## Build System Architecture

The project uses a modern Python build system based on `hatchling` with `uv` for fast dependency management. The build process handles both the Python package and the underlying liboqs C library dependency.

### Build Tools and Configuration Mapping

```mermaid
graph TB
    subgraph "Project Configuration"
        PYPROJECT["pyproject.toml"]
        BUILD_SYS["[build-system]<br/>hatchling backend"]
        PROJECT_META["[project]<br/>name, version, dependencies"]
        TOOL_CONFIG["[tool.*]<br/>uv, ruff, mypy, isort"]
    end
    
    subgraph "Development Dependencies" 
        DEV_DEPS["[project.optional-dependencies.dev]<br/>isort, pre-commit, ruff, nose2"]
        LINT_DEPS["[project.optional-dependencies.lint]<br/>mypy, types-pytz"]
        UV_CONFIG["[tool.uv]<br/>package management"]
    end
    
    subgraph "Code Quality Tools"
        RUFF_TOOL["[tool.ruff]<br/>src, target-version, line-length"]
        MYPY_TOOL["[tool.mypy]<br/>python_version, packages"]
        ISORT_TOOL["[tool.isort]<br/>src_paths, line_length"]
        HATCH_BUILD["[tool.hatch.build.targets.wheel]<br/>packages = ['oqs']"]
    end
    
    subgraph "Runtime Environment"
        OQS_PACKAGE["oqs/ Package<br/>Python Bindings"]
        LIBOQS_LIB["liboqs C Library<br/>/usr/local/lib"]
        ENV_VARS["Environment Variables<br/>LD_LIBRARY_PATH, OQS_INSTALL_PATH"]
    end
    
    PYPROJECT --> BUILD_SYS
    PYPROJECT --> PROJECT_META
    PYPROJECT --> TOOL_CONFIG
    
    TOOL_CONFIG --> DEV_DEPS
    TOOL_CONFIG --> LINT_DEPS
    TOOL_CONFIG --> UV_CONFIG
    
    TOOL_CONFIG --> RUFF_TOOL
    TOOL_CONFIG --> MYPY_TOOL
    TOOL_CONFIG --> ISORT_TOOL
    BUILD_SYS --> HATCH_BUILD
    
    HATCH_BUILD --> OQS_PACKAGE
    OQS_PACKAGE --> LIBOQS_LIB
    LIBOQS_LIB --> ENV_VARS
```

Sources: [pyproject.toml:32-37](), [pyproject.toml:15-30](), [pyproject.toml:57-133]()

## Deployment Options

liboqs-python supports multiple deployment strategies to accommodate different use cases and environments:

| Deployment Method | Use Case | liboqs Dependency | Configuration |
|------------------|----------|-------------------|---------------|
| **pip install .** | Development, testing | Auto-installed or user-provided | [pyproject.toml:11-13]() |
| **Docker Images** | Production, CI/CD | Built into container | [docker/Dockerfile:34-36]() |
| **From Source** | Custom builds, research | Manual compilation | [.github/workflows/python_detailed.yml:50-56]() |

### Docker Build Architecture

The Docker deployment uses a multi-stage build process to create optimized production images:

```mermaid
graph LR
    subgraph "Build Stage (intermediate)"
        ALPINE_BUILD["alpine:3.20<br/>Build Environment"]
        BUILD_TOOLS["build-base, cmake, ninja, git<br/>Development Dependencies"]
        CLONE_REPOS["Git Clone<br/>liboqs + liboqs-python"]
        COMPILE_LIBOQS["cmake + ninja<br/>liboqs compilation"]
        COMPILE_OPENSSL["Optional OpenSSL<br/>OQS-enabled build"]
    end
    
    subgraph "Runtime Stage (final)"
        PYTHON_RUNTIME["python:3.10.16-alpine3.20<br/>Production Runtime"]
        COPY_BINARIES["COPY --from=intermediate<br/>/usr/local + /opt/liboqs-python"]
        INSTALL_PACKAGE["pip install .<br/>liboqs-python installation"]
        USER_SETUP["adduser oqs<br/>Non-root user"]
        MINITEST["minitest.py<br/>Validation script"]
    end
    
    ALPINE_BUILD --> BUILD_TOOLS
    BUILD_TOOLS --> CLONE_REPOS  
    CLONE_REPOS --> COMPILE_LIBOQS
    COMPILE_LIBOQS --> COMPILE_OPENSSL
    
    COMPILE_OPENSSL --> PYTHON_RUNTIME
    PYTHON_RUNTIME --> COPY_BINARIES
    COPY_BINARIES --> INSTALL_PACKAGE
    INSTALL_PACKAGE --> USER_SETUP
    USER_SETUP --> MINITEST
```

Sources: [docker/Dockerfile:15-47](), [docker/Dockerfile:47-70]()

## Development Tools and Environment

The project uses several modern Python development tools for code quality, testing, and dependency management:

### Tool Configuration Summary

| Tool | Purpose | Configuration Section | Key Settings |
|------|---------|----------------------|-------------|
| **uv** | Package management | `[tool.uv]` | Fast dependency resolution |
| **ruff** | Linting + formatting | `[tool.ruff]` | Line length 99, target Python 3.9 |
| **mypy** | Type checking | `[tool.mypy]` | Strict typing, packages: `["oqs"]` |
| **isort** | Import sorting | `[tool.isort]` | src_paths: `["oqs"]`, line length 99 |
| **nose2** | Test runner | `dev` dependencies | Unit test execution |
| **hatchling** | Build backend | `[build-system]` | Wheel generation |

### Environment Variables

The runtime environment requires specific library path configuration:

- **`LD_LIBRARY_PATH`**: Set to `/usr/local/lib` for liboqs library discovery
- **`OQS_INSTALL_PATH`**: liboqs installation directory (typically `/usr/local/`)
- **`PYTHONPATH`**: Python module path for development installations

Sources: [pyproject.toml:15-30](), [pyproject.toml:57-133](), [docker/Dockerfile:66-68]()

## CI/CD Pipeline Overview

The project implements a dual CI/CD strategy with simplified and detailed testing workflows that run across multiple platforms:

### CI/CD Workflow Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["Push to branches"]
        PR["Pull requests"] 
        DISPATCH["Repository dispatch"]
    end
    
    subgraph "Simplified Workflow (python_simplified.yml)"
        SIMPLE_MATRIX["Matrix: ubuntu, macos, windows"]
        SIMPLE_UV["uv python install 3.9<br/>uv sync --extra dev"]
        SIMPLE_EXAMPLES["uv run examples/*.py<br/>kem.py, sig.py, rand.py, stfl_sig.py"]
        SIMPLE_TESTS["uv run nose2 --verbose<br/>Unit tests only"]
    end
    
    subgraph "Detailed Workflow (python_detailed.yml)"
        DETAILED_MATRIX["Matrix: ubuntu, macos, windows"]
        DETAILED_LIBOQS["Build liboqs from source<br/>CMAKE_BUILD_TYPE=Debug"]
        DETAILED_CMAKE["cmake with OQS flags<br/>STFL_LMS, STFL_XMSS enabled"]
        DETAILED_EXAMPLES["Full example validation<br/>With custom liboqs build"]
        DETAILED_TESTS["Complete test suite<br/>nose2 with source build"]
    end
    
    PUSH --> SIMPLE_MATRIX
    PR --> SIMPLE_MATRIX
    DISPATCH --> SIMPLE_MATRIX
    
    PUSH --> DETAILED_MATRIX
    PR --> DETAILED_MATRIX
    DISPATCH --> DETAILED_MATRIX
    
    SIMPLE_MATRIX --> SIMPLE_UV
    SIMPLE_UV --> SIMPLE_EXAMPLES
    SIMPLE_EXAMPLES --> SIMPLE_TESTS
    
    DETAILED_MATRIX --> DETAILED_LIBOQS
    DETAILED_LIBOQS --> DETAILED_CMAKE
    DETAILED_CMAKE --> DETAILED_EXAMPLES
    DETAILED_EXAMPLES --> DETAILED_TESTS
```

The simplified workflow (`python_simplified.yml`) provides fast feedback by using pre-built liboqs binaries, while the detailed workflow (`python_detailed.yml`) ensures compatibility by building the complete stack from source.

Sources: [.github/workflows/python_simplified.yml:19-53](), [.github/workflows/python_detailed.yml:24-108]()