# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides step-by-step instructions for installing liboqs-python and verifying your setup. It covers the three main installation approaches, basic usage verification, and points you to the next steps for learning the API.

For comprehensive API documentation, see [Core API Reference](#3). For practical usage examples, see [Examples and Tutorials](#4). For advanced development setup, see [Development and Deployment](#6).

## Installation Approaches Overview

liboqs-python offers three primary installation methods, each with different complexity and use cases:

### Installation Flow Diagram

```mermaid
flowchart TD
    START["Getting Started"] --> CHOOSE{"Choose Installation Method"}
    
    CHOOSE --> QUICK["Quick Start<br/>(Automatic liboqs)"]
    CHOOSE --> MANUAL["Manual Installation<br/>(Build liboqs yourself)"]
    CHOOSE --> DOCKER["Docker<br/>(Containerized)"]
    
    QUICK --> CLONE_QUICK["git clone liboqs-python"]
    CLONE_QUICK --> PIP_INSTALL["pip install ."]
    PIP_INSTALL --> AUTO_DETECT{"liboqs detected?"}
    AUTO_DETECT -->|No| AUTO_BUILD["Automatic liboqs build<br/>cmake, compile, install"]
    AUTO_DETECT -->|Yes| READY_QUICK["Ready to use"]
    AUTO_BUILD --> READY_QUICK
    
    MANUAL --> PREREQ["Install prerequisites<br/>git, cmake, compiler"]
    PREREQ --> BUILD_LIBOQS["git clone liboqs<br/>cmake build & install"]
    BUILD_LIBOQS --> SET_PATHS["Set LD_LIBRARY_PATH<br/>or equivalent"]
    SET_PATHS --> CLONE_MANUAL["git clone liboqs-python"]
    CLONE_MANUAL --> PIP_MANUAL["pip install ."]
    PIP_MANUAL --> READY_MANUAL["Ready to use"]
    
    DOCKER --> DOCKER_BUILD["docker build -t oqs-python ."]
    DOCKER_BUILD --> READY_DOCKER["Ready to use"]
    
    READY_QUICK --> VERIFY["Verify Installation"]
    READY_MANUAL --> VERIFY
    READY_DOCKER --> VERIFY
    
    VERIFY --> RUN_EXAMPLES["python examples/kem.py<br/>python examples/sig.py"]
    RUN_EXAMPLES --> SUCCESS["Installation Complete"]
```

Sources: [README.md:46-156](), [README.md:194-226]()

## Quick Start (Recommended)

The quickest way to get started is using automatic liboqs installation. This approach downloads and builds liboqs automatically when first needed.

### Prerequisites

- Python 3.9 or later
- Git
- C compiler (gcc, clang, or MSVC)
- CMake

### Installation Steps

1. **Set up a Python virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate.bat
python3 -m ensurepip --upgrade
```

2. **Clone and install liboqs-python:**
```bash
git clone --depth=1 https://github.com/open-quantum-safe/liboqs-python
cd liboqs-python
pip install .
```

3. **Verify installation:**
```bash
python examples/kem.py
python examples/sig.py
```

On first import, liboqs-python will automatically detect if liboqs is available. If not, it will download, configure, and install liboqs as a shared library.

Sources: [README.md:95-105](), [README.md:106-136](), [README.md:138-147]()

## Manual Installation

For more control over the liboqs build or when automatic installation fails, you can manually build and install liboqs first.

### Build and Install liboqs

```bash
git clone --depth=1 https://github.com/open-quantum-safe/liboqs
cmake -S liboqs -B liboqs/build -DBUILD_SHARED_LIBS=ON
cmake --build liboqs/build --parallel 8
cmake --build liboqs/build --target install  # May require sudo
```

### Set Library Paths

**Linux/macOS:**
```bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/usr/local/lib
# On macOS, use DYLD_LIBRARY_PATH instead
```

**Windows:**
```cmd
set PATH=%PATH%;C:\Program Files (x86)\liboqs\bin
```

For custom installation paths, use the `OQS_INSTALL_PATH` environment variable:
```bash
export OQS_INSTALL_PATH=/path/to/liboqs
```

### Install liboqs-python

```bash
git clone --depth=1 https://github.com/open-quantum-safe/liboqs-python
cd liboqs-python
pip install .
```

Sources: [README.md:48-94](), [README.md:128-136]()

## Docker Installation

Docker provides an isolated environment with all dependencies pre-configured.

### Basic Docker Usage

```bash
# Build the Docker image
docker build -t oqs-python .

# Run key encapsulation example
docker run -it oqs-python sh -c ". venv/bin/activate && python liboqs-python/examples/kem.py"

# Run unit tests
docker run -it oqs-python sh -c ". venv/bin/activate && nose2 --verbose"
```

### Development Environment

For interactive development:
```bash
docker run --rm -it --workdir=/app -v ${PWD}:/app oqs-python /bin/bash
```

Sources: [README.md:194-226]()

## First Usage and Validation

Once installed, verify your setup works correctly by testing the core functionality:

### Core API Test Flow

```mermaid
flowchart LR
    IMPORT["import oqs"] --> DISCOVER["get_enabled_*_mechanisms()"]
    DISCOVER --> CREATE_KEM["KeyEncapsulation('ML-KEM-512')"]
    DISCOVER --> CREATE_SIG["Signature('ML-DSA-44')"]
    
    CREATE_KEM --> KEM_OPS["generate_keypair()<br/>encap_secret()<br/>decap_secret()"]
    CREATE_SIG --> SIG_OPS["generate_keypair()<br/>sign()<br/>verify()"]
    
    KEM_OPS --> SUCCESS["Validation Complete"]
    SIG_OPS --> SUCCESS
```

### Basic Usage Test

Create a simple test file to verify your installation:

```python
import oqs

# Test algorithm discovery
print("Available KEM mechanisms:", oqs.get_enabled_kem_mechanisms()[:5])
print("Available signature mechanisms:", oqs.get_enabled_sig_mechanisms()[:5])

# Test key encapsulation
kem = oqs.KeyEncapsulation('ML-KEM-512')
public_key, secret_key = kem.generate_keypair()
print(f"Generated KEM keypair: public_key length = {len(public_key)}")

# Test signature
sig = oqs.Signature('ML-DSA-44')
public_key, secret_key = sig.generate_keypair()
message = b"Test message"
signature = sig.sign(message, secret_key)
is_valid = sig.verify(message, signature, public_key)
print(f"Signature verification: {is_valid}")
```

### Run Example Programs

The repository includes comprehensive examples demonstrating each major feature:

| Example File | Purpose | Key Classes Used |
|--------------|---------|------------------|
| `examples/kem.py` | Key encapsulation mechanisms | `KeyEncapsulation` |
| `examples/sig.py` | Digital signatures | `Signature` |
| `examples/stfl_sig.py` | Stateful signatures | `StatefulSignature` |
| `examples/rand.py` | Random number generation | `randombytes_*` functions |

Run each example to verify different components:
```bash
python examples/kem.py
python examples/sig.py
python examples/stfl_sig.py
python examples/rand.py
```

### Run Unit Tests

Execute the full test suite to ensure everything is working:
```bash
nose2 --verbose
```

Sources: [README.md:159-176](), [README.md:149-155](), [README.md:22-30]()

## Project Structure Overview

After installation, understanding the key files helps navigate the codebase:

```mermaid
graph TD
    ROOT["liboqs-python/"] --> OQS_PKG["oqs/"]
    ROOT --> EXAMPLES["examples/"]
    ROOT --> TESTS["tests/"]
    ROOT --> CONFIG["pyproject.toml"]
    
    OQS_PKG --> OQS_PY["oqs.py<br/>(Core wrapper)"]
    OQS_PKG --> RAND_PY["rand.py<br/>(RNG functions)"]
    OQS_PKG --> INIT_PY["__init__.py<br/>(Public API)"]
    
    EXAMPLES --> KEM_EX["kem.py"]
    EXAMPLES --> SIG_EX["sig.py"]
    EXAMPLES --> STFL_EX["stfl_sig.py"]
    EXAMPLES --> RAND_EX["rand.py"]
    
    TESTS --> TEST_FILES["test_*.py"]
```

Key components:
- **`oqs/oqs.py`**: Main wrapper containing `KeyEncapsulation`, `Signature`, and `StatefulSignature` classes
- **`oqs/rand.py`**: Random number generation functions
- **`examples/`**: Working examples for each cryptographic primitive
- **`tests/`**: Comprehensive unit test suite

Sources: [README.md:22-30](), [pyproject.toml:36-37]()

## Next Steps

After successful installation and validation:

1. **Learn the Core API**: Start with [Core API Reference](#3) to understand the main classes and their methods
2. **Follow Examples**: Work through [Examples and Tutorials](#4) for practical usage patterns
3. **Development Setup**: If contributing, see [Development and Deployment](#6) for advanced setup

### Environment Configuration

For standalone applications, ensure liboqs-python is in your `PYTHONPATH`:

**Linux/macOS:**
```bash
export PYTHONPATH=$PYTHONPATH:/path/to/liboqs-python
```

**Windows:**
```cmd
set PYTHONPATH=%PYTHONPATH%;C:\path\to\liboqs-python
```

### Import Pattern

In your applications, import liboqs-python with:
```python
import oqs
```

This provides access to all main classes: `oqs.KeyEncapsulation`, `oqs.Signature`, `oqs.StatefulSignature`, and discovery functions like `oqs.get_enabled_kem_mechanisms()`.

Sources: [README.md:159-190](), [README.md:161-176]()