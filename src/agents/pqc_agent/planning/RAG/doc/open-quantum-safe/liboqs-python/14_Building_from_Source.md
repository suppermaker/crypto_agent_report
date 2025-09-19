# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive instructions for building liboqs-python from source code, including managing the liboqs C library dependency and configuring the build environment. This covers manual compilation, dependency resolution, and build system configuration.

For containerized deployment options, see [Docker Usage](#6.2). For automated build and testing workflows, see [CI/CD and Automation](#6.3).

## Overview

Building liboqs-python from source involves two primary components: the liboqs C library dependency and the Python wrapper itself. The build process supports both manual dependency management and automatic liboqs installation.

### Build Process Architecture

```mermaid
graph TD
    subgraph "Source Preparation"
        CLONE_LIBOQS["git clone liboqs"]
        CLONE_PYTHON["git clone liboqs-python"]
    end
    
    subgraph "Dependency Build"
        CMAKE_CONFIG["cmake configure"]
        CMAKE_BUILD["cmake build"]
        CMAKE_INSTALL["cmake install"]
    end
    
    subgraph "Environment Setup"
        VENV["python venv"]
        LIB_PATH["Set LD_LIBRARY_PATH"]
        OQS_PATH["Set OQS_INSTALL_PATH"]
    end
    
    subgraph "Python Installation"
        PIP_INSTALL["pip install ."]
        WRAPPER_BUILD["Build Python bindings"]
        VERIFY["Import oqs test"]
    end
    
    subgraph "Alternative: Auto Install"
        AUTO_DETECT["Detect liboqs absence"]
        AUTO_BUILD["Automatic liboqs build"]
    end
    
    CLONE_LIBOQS --> CMAKE_CONFIG
    CMAKE_CONFIG --> CMAKE_BUILD
    CMAKE_BUILD --> CMAKE_INSTALL
    CMAKE_INSTALL --> LIB_PATH
    
    CLONE_PYTHON --> VENV
    VENV --> LIB_PATH
    LIB_PATH --> PIP_INSTALL
    OQS_PATH --> PIP_INSTALL
    
    PIP_INSTALL --> WRAPPER_BUILD
    WRAPPER_BUILD --> VERIFY
    
    PIP_INSTALL --> AUTO_DETECT
    AUTO_DETECT --> AUTO_BUILD
    AUTO_BUILD --> WRAPPER_BUILD
```

Sources: [README.md:48-136]()

## Prerequisites

The following components must be installed before building liboqs-python:

| Component | Purpose | Platform Notes |
|-----------|---------|----------------|
| [liboqs](https://github.com/open-quantum-safe/liboqs) | Core cryptographic library | Can be auto-installed |
| [git](https://git-scm.com/) | Source code management | Required for cloning repositories |
| [CMake](https://cmake.org/) | Build system for liboqs | Version 3.5+ recommended |
| C compiler | Compiling liboqs | gcc, clang, or MSVC |
| [Python 3](https://www.python.org/) | Runtime environment | Version 3.9+ required |

### Build System Configuration

The project uses `pyproject.toml` for build configuration:

```mermaid
graph LR
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml"]
        HATCH["hatchling backend"]
        UV["uv package manager"]
    end
    
    subgraph "Package Structure"
        OQS_PKG["oqs/ package"]
        WHEEL["wheel target"]
    end
    
    subgraph "Dependencies"
        RUNTIME["tomli (Python < 3.11)"]
        DEV["dev dependencies"]
        LINT["lint dependencies"]
    end
    
    PYPROJECT --> HATCH
    PYPROJECT --> UV
    HATCH --> WHEEL
    UV --> OQS_PKG
    
    PYPROJECT --> RUNTIME
    PYPROJECT --> DEV
    PYPROJECT --> LINT
```

Sources: [pyproject.toml:1-34](), [pyproject.toml:36-37]()

## Building liboqs Dependency

### Manual liboqs Installation

Clone and build the liboqs C library with shared library support:

```shell
git clone --depth=1 https://github.com/open-quantum-safe/liboqs
cmake -S liboqs -B liboqs/build -DBUILD_SHARED_LIBS=ON
cmake --build liboqs/build --parallel 8
cmake --build liboqs/build --target install
```

### Platform-Specific Configuration

#### UNIX-like Systems (Linux, macOS)

Set library path environment variable:

```shell
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/usr/local/lib
```

On macOS, use `DYLD_LIBRARY_PATH` instead:

```shell
export DYLD_LIBRARY_PATH=$DYLD_LIBRARY_PATH:/usr/local/lib
```

#### Windows Systems

Configure CMake with symbol export and set system PATH:

```shell
cmake -S liboqs -B liboqs/build -DCMAKE_WINDOWS_EXPORT_ALL_SYMBOLS=TRUE -DBUILD_SHARED_LIBS=ON
set PATH=%PATH%;C:\Program Files (x86)\liboqs\bin
```

### Custom Installation Paths

Override default installation directory using CMake:

```shell
cmake -S liboqs -B liboqs/build -DCMAKE_INSTALL_PREFIX="/path/to/liboqs" -DBUILD_SHARED_LIBS=ON
```

Or set environment variable for runtime detection:

```shell
export OQS_INSTALL_PATH=/path/to/liboqs
```

Sources: [README.md:48-93]()

## Python Environment Setup

### Virtual Environment Creation

Create and activate an isolated Python environment:

```shell
python3 -m venv venv
. venv/bin/activate  # Linux/macOS
# venv\Scripts\activate.bat  # Windows
python3 -m ensurepip --upgrade
```

### Dependency Resolution Flow

```mermaid
graph TD
    subgraph "Dependency Detection"
        CHECK_LIBOQS["Check liboqs availability"]
        RUNTIME_LOAD["oqs.oqs.py module load"]
        NATIVE_CHECK["oqs.native() call"]
    end
    
    subgraph "Resolution Strategies"
        MANUAL_PATH["Manual OQS_INSTALL_PATH"]
        SYS_INSTALL["System installation"]
        AUTO_INSTALL["Automatic installation"]
    end
    
    subgraph "Auto Installation Process"
        DOWNLOAD["Download liboqs source"]
        CONFIGURE["Configure with CMake"]
        BUILD["Build shared library"]
        CLEANUP["Remove source directory"]
    end
    
    RUNTIME_LOAD --> CHECK_LIBOQS
    CHECK_LIBOQS --> MANUAL_PATH
    CHECK_LIBOQS --> SYS_INSTALL
    CHECK_LIBOQS --> AUTO_INSTALL
    
    AUTO_INSTALL --> DOWNLOAD
    DOWNLOAD --> CONFIGURE
    CONFIGURE --> BUILD
    BUILD --> CLEANUP
    
    NATIVE_CHECK --> CHECK_LIBOQS
```

Sources: [README.md:95-104](), [README.md:106-126]()

## Building liboqs-python

### Source Code Installation

Clone the repository and install in development mode:

```shell
git clone --depth=1 https://github.com/open-quantum-safe/liboqs-python
cd liboqs-python
pip install .
```

### Build System Components

The build process involves several key files and configurations:

| Component | File | Purpose |
|-----------|------|---------|
| Build backend | `pyproject.toml` | Hatchling-based build configuration |
| Package definition | `pyproject.toml` | Python package metadata and dependencies |
| Core module | `oqs/oqs.py` | Main Python wrapper for liboqs C library |
| Random module | `oqs/rand.py` | RNG wrapper for `<oqs/rand.h>` |
| Package init | `oqs/__init__.py` | Public API interface |

### Package Structure During Build

```mermaid
graph LR
    subgraph "Source Structure"
        SRC_OQS["oqs/"]
        SRC_EXAMPLES["examples/"]
        SRC_TESTS["tests/"]
        SRC_CONFIG["pyproject.toml"]
    end
    
    subgraph "Build Process"
        HATCH["hatchling"]
        WHEEL_BUILD["wheel build"]
        PKG_INSTALL["package install"]
    end
    
    subgraph "Installation Target"
        SITE_PKG["site-packages/oqs/"]
        ENTRY_POINT["import oqs"]
    end
    
    SRC_OQS --> HATCH
    SRC_CONFIG --> HATCH
    HATCH --> WHEEL_BUILD
    WHEEL_BUILD --> PKG_INSTALL
    PKG_INSTALL --> SITE_PKG
    SITE_PKG --> ENTRY_POINT
```

Sources: [pyproject.toml:32-37](), [README.md:128-136]()

## Automatic Dependency Installation

### Runtime Detection and Installation

When liboqs is not detected, liboqs-python performs automatic installation:

1. **Detection Phase**: The `oqs.oqs` module checks for liboqs availability at import time
2. **Download Phase**: Sources are downloaded from the official repository
3. **Build Phase**: CMake configuration and compilation with shared library support
4. **Installation Phase**: Library installation to system or user location
5. **Cleanup Phase**: Source directory removal after successful installation

This process occurs once per environment and is transparent to the user.

### Automatic Installation Flow

```mermaid
graph TD
    subgraph "Import Trigger"
        IMPORT["import oqs"]
        LOAD_MODULE["oqs/__init__.py"]
        LOAD_WRAPPER["oqs/oqs.py"]
    end
    
    subgraph "Detection Logic"
        CHECK_ENV["Check OQS_INSTALL_PATH"]
        CHECK_SYS["Check system paths"]
        CHECK_NATIVE["Test oqs.native() call"]
    end
    
    subgraph "Auto Build Process"
        GIT_CLONE["git clone liboqs"]
        CMAKE_SHARED["cmake -DBUILD_SHARED_LIBS=ON"]
        MAKE_PARALLEL["cmake --build --parallel"]
        INSTALL_LIB["cmake --target install"]
        REMOVE_SRC["rm -rf liboqs/"]
    end
    
    subgraph "Validation"
        RETRY_LOAD["Retry native binding"]
        SUCCESS["Module ready"]
        FAIL["MechanismNotSupportedError"]
    end
    
    IMPORT --> LOAD_MODULE
    LOAD_MODULE --> LOAD_WRAPPER
    LOAD_WRAPPER --> CHECK_ENV
    CHECK_ENV --> CHECK_SYS
    CHECK_SYS --> CHECK_NATIVE
    
    CHECK_NATIVE -->|Failed| GIT_CLONE
    GIT_CLONE --> CMAKE_SHARED
    CMAKE_SHARED --> MAKE_PARALLEL
    MAKE_PARALLEL --> INSTALL_LIB
    INSTALL_LIB --> REMOVE_SRC
    REMOVE_SRC --> RETRY_LOAD
    
    CHECK_NATIVE -->|Success| SUCCESS
    RETRY_LOAD -->|Success| SUCCESS
    RETRY_LOAD -->|Failed| FAIL
```

Sources: [README.md:95-104]()

## Verification and Testing

### Basic Import Test

Verify successful installation by importing the module:

```python
import oqs
print(oqs.get_enabled_kem_mechanisms())
print(oqs.get_enabled_sig_mechanisms())
```

### Running Examples

Execute provided example scripts to validate functionality:

```shell
python3 examples/kem.py
python3 examples/sig.py
python3 examples/stfl_sig.py
python3 examples/rand.py
```

### Unit Test Execution

Run the complete test suite using nose2:

```shell
nose2 --verbose
```

Sources: [README.md:138-155]()

## Environment Configuration

### Python Path Configuration

Ensure the project is in the Python path for development:

**UNIX-like systems:**
```shell
export PYTHONPATH=$PYTHONPATH:/path/to/liboqs-python
```

**Windows systems:**
```shell
set PYTHONPATH=%PYTHONPATH%;C:\path\to\liboqs-python
```

### Library Path Requirements

The built liboqs shared library must be accessible to the Python process:

- **Linux**: `LD_LIBRARY_PATH` environment variable
- **macOS**: `DYLD_LIBRARY_PATH` environment variable  
- **Windows**: `PATH` environment variable must include library directory

Sources: [README.md:178-190](), [README.md:62-78]()