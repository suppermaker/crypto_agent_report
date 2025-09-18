# Docker Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile-simple](docker/Dockerfile-simple)
- [docker/README.md](docker/README.md)
- [examples/stfl_sig.py](examples/stfl_sig.py)

</details>



This document covers the Docker containerization approach for liboqs-python, including the available pre-built images, building custom images, and using containers for development and deployment. Docker provides an isolated environment with all necessary dependencies for running liboqs-python applications without complex local setup.

For information about building liboqs-python from source outside of containers, see [Building from Source](#6.1). For CI/CD pipeline details, see [CI/CD and Automation](#6.3).

## Available Docker Images

The liboqs-python project provides multiple Docker image configurations optimized for different use cases. Each image includes the liboqs C library and liboqs-python wrapper with varying levels of functionality and optimization.

### Image Types and Build Targets

```mermaid
graph TB
    subgraph "Production Images"
        FULL["docker/Dockerfile<br/>Full Featured Image"]
        SIMPLE_DOCKER["docker/Dockerfile-simple<br/>Minimal Alpine Image"]
    end
    
    subgraph "Development Images"
        UBUNTU["Dockerfile<br/>Ubuntu Development Image"]
    end
    
    subgraph "Base Components"
        LIBOQS["liboqs C Library<br/>-DOQS_DIST_BUILD=ON<br/>-DOQS_ENABLE_SIG_STFL_*=ON"]
        OPENSSL["OQS-OpenSSL<br/>Post-Quantum TLS Support"]
        PYTHON["Python 3.10.16<br/>Alpine 3.20 Base"]
    end
    
    subgraph "Container Features"
        MINITEST["minitest.py<br/>Interop Testing"]
        NONROOT["Non-root User 'oqs'<br/>Security Hardening"]
        VENV["Python Virtual Environment<br/>Isolated Dependencies"]
    end
    
    FULL --> LIBOQS
    FULL --> OPENSSL
    FULL --> PYTHON
    FULL --> MINITEST
    FULL --> NONROOT
    
    SIMPLE_DOCKER --> LIBOQS
    SIMPLE_DOCKER --> PYTHON
    SIMPLE_DOCKER --> NONROOT
    
    UBUNTU --> LIBOQS
    UBUNTU --> PYTHON
    UBUNTU --> VENV
    UBUNTU --> NONROOT
    
    style FULL fill:#f9f9f9
    style UBUNTU fill:#f9f9f9
    style SIMPLE_DOCKER fill:#f9f9f9
```

**Sources:** [docker/Dockerfile:1-70](), [Dockerfile:1-34](), [docker/Dockerfile-simple:1-52]()

### Full-Featured Production Image

The main production image ([docker/Dockerfile]()) uses a multi-stage Alpine-based build optimized for size and security:

| Feature | Configuration |
|---------|---------------|
| Base Image | `alpine:3.20` |
| Python Version | `3.10.16` |
| liboqs Build | `DOQS_DIST_BUILD=ON`, `DOQS_USE_OPENSSL=OFF` |
| Stateful Signatures | LMS and XMSS enabled |
| OpenSSL Integration | OQS-OpenSSL included |
| Default Command | `python3 minitest.py` |

The build process includes specific optimization flags defined in [docker/Dockerfile:4-6]():

```
-DOQS_DIST_BUILD=ON -DBUILD_SHARED_LIBS=ON -DOQS_USE_OPENSSL=OFF
-DOQS_ENABLE_SIG_STFL_LMS=ON -DOQS_ENABLE_SIG_STFL_XMSS=ON
-DOQS_HAZARDOUS_EXPERIMENTAL_ENABLE_SIG_STFL_KEY_SIG_GEN=ON
```

### Development Image

The Ubuntu-based development image ([Dockerfile]()) provides a more familiar environment for developers:

- Uses `ubuntu:latest` as base
- Creates Python virtual environment via `python3 -m venv venv`
- Includes build tools and development dependencies
- Sets `PYTHONPATH` and `LD_LIBRARY_PATH` for easy development

**Sources:** [docker/Dockerfile:47-69](), [Dockerfile:19-34](), [docker/README.md:1-24]()

## Quick Start Usage

### Running the Pre-built Image

The simplest way to use liboqs-python is through the official Docker Hub image:

```bash
# Run interactive test suite
docker run -it openquantumsafe/python

# Get shell access for development
docker run -it openquantumsafe/python sh
```

The default command executes [docker/minitest.py]() which tests quantum-safe algorithms against the interop server at `https://test.openquantumsafe.org`.

### Container Environment

When the container starts, the following environment is configured:

| Variable | Value | Purpose |
|----------|-------|---------|
| `PYTHONPATH` | `/opt/liboqs-python` | Python module discovery |
| `LD_LIBRARY_PATH` | `/usr/local/` | Shared library location |
| `OQS_INSTALL_PATH` | `/usr/local/` | liboqs installation path |

The container runs as non-root user `oqs` (UID 1000) in directory `/home/oqs` for security.

**Sources:** [docker/Dockerfile:53-69](), [docker/README.md:13-18]()

## Multi-Stage Build Process

The production Docker images use multi-stage builds to minimize final image size while maintaining full build capabilities during construction.

### Build Stage Architecture

```mermaid
graph LR
    subgraph "Stage 1: Builder (intermediate)"
        ALPINE_BUILD["alpine:3.20<br/>Build Tools"]
        GIT_CLONE["Git Clone<br/>liboqs + liboqs-python"]
        CMAKE_BUILD["CMake Build<br/>liboqs with Ninja"]
        OPENSSL_BUILD["OpenSSL Build<br/>OQS Integration"]
    end
    
    subgraph "Stage 2: Runtime (final)"
        PYTHON_ALPINE["python:3.10.16-alpine3.20<br/>Runtime Base"]
        COPY_BINARIES["COPY --from=intermediate<br/>/usr/local /usr/local"]
        COPY_SOURCE["COPY --from=intermediate<br/>/opt/liboqs-python"]
        PIP_INSTALL["pip install .<br/>liboqs-python"]
    end
    
    subgraph "Build Tools (Discarded)"
        BUILD_BASE["build-base"]
        CMAKE["cmake ninja"]
        AUTOMAKE["automake autoconf"]
    end
    
    ALPINE_BUILD --> GIT_CLONE
    GIT_CLONE --> CMAKE_BUILD
    CMAKE_BUILD --> OPENSSL_BUILD
    
    BUILD_BASE -.-> CMAKE_BUILD
    CMAKE -.-> CMAKE_BUILD  
    AUTOMAKE -.-> OPENSSL_BUILD
    
    OPENSSL_BUILD --> COPY_BINARIES
    OPENSSL_BUILD --> COPY_SOURCE
    PYTHON_ALPINE --> COPY_BINARIES
    COPY_BINARIES --> PIP_INSTALL
    COPY_SOURCE --> PIP_INSTALL
    
    style ALPINE_BUILD fill:#f9f9f9
    style PYTHON_ALPINE fill:#f9f9f9
    style BUILD_BASE fill:#ffeeee
    style CMAKE fill:#ffeeee
    style AUTOMAKE fill:#ffeeee
```

### Build Configuration Parameters

The build process accepts several arguments for customization:

| Argument | Default | Purpose |
|----------|---------|---------|
| `LIBOQS_BUILD_DEFINES` | See [docker/Dockerfile:4-6]() | CMake build flags |
| `MAKE_DEFINES` | `"-j 2"` | Parallel build configuration |
| `PYTHON_VERSION` | `3.10.16` | Python runtime version |
| `ALPINE_VERSION` | `3.20` | Alpine Linux version |

**Sources:** [docker/Dockerfile:1-46](), [docker/Dockerfile-simple:1-30]()

## Development Environment Setup

### Local Development Container

For development work, mount your local source code into the container:

```bash
# Mount current directory for development
docker run -it -v $(pwd):/workspace openquantumsafe/python sh

# Run specific example
docker run -v $(pwd):/workspace openquantumsafe/python python3 /workspace/examples/stfl_sig.py
```

### Building Custom Images

To build your own image with specific configurations:

```bash
# Build full-featured image
docker build -f docker/Dockerfile -t my-liboqs-python .

# Build with custom liboqs options
docker build -f docker/Dockerfile \
  --build-arg LIBOQS_BUILD_DEFINES="-DOQS_DIST_BUILD=ON -DOQS_USE_OPENSSL=ON" \
  -t my-liboqs-python-openssl .

# Build Ubuntu development image
docker build -f Dockerfile -t my-liboqs-dev .
```

### Development Workflow Integration

```mermaid
graph TD
    subgraph "Development Cycle"
        CODE["Local Code Changes<br/>examples/, tests/, oqs/"]
        MOUNT["Volume Mount<br/>-v $(pwd):/workspace"]
        TEST["Container Testing<br/>python3 minitest.py"]
        DEBUG["Interactive Debug<br/>docker run -it ... sh"]
    end
    
    subgraph "Container Environment"
        LIBOQS_LIB["liboqs Shared Library<br/>/usr/local/lib"]
        PYTHON_ENV["Python Environment<br/>PYTHONPATH=/opt/liboqs-python"]
        OQS_MODULES["oqs.KeyEncapsulation<br/>oqs.Signature<br/>oqs.StatefulSignature"]
    end
    
    subgraph "Testing Framework"
        MINITEST["minitest.py<br/>Interop Server Tests"]
        UNIT_TESTS["tests/test_*.py<br/>Local Unit Tests"]
        EXAMPLES["examples/*.py<br/>Usage Examples"]
    end
    
    CODE --> MOUNT
    MOUNT --> TEST
    TEST --> DEBUG
    DEBUG --> CODE
    
    MOUNT --> PYTHON_ENV
    PYTHON_ENV --> OQS_MODULES
    OQS_MODULES --> MINITEST
    OQS_MODULES --> UNIT_TESTS
    OQS_MODULES --> EXAMPLES
    
    LIBOQS_LIB --> OQS_MODULES
    
    style CODE fill:#f9f9f9
    style PYTHON_ENV fill:#f9f9f9
    style MINITEST fill:#f9f9f9
```

**Sources:** [docker/Dockerfile:63-69](), [examples/stfl_sig.py:1-45](), [Dockerfile:25-33]()

## Container Security and User Management

All production containers implement security best practices by running as non-privileged users:

### User Configuration

The containers create and use a dedicated `oqs` user account:

- **Alpine images**: `addgroup -g 1000 -S oqs && adduser --uid 1000 -S oqs -G oqs`
- **Ubuntu images**: `useradd -m -c "Open Quantum Safe" oqs`

This prevents potential privilege escalation and follows container security guidelines.

### File System Layout

| Path | Purpose | Ownership |
|------|---------|-----------|
| `/opt/liboqs-python` | Source code and modules | root:root |
| `/usr/local/lib` | liboqs shared libraries | root:root |
| `/home/oqs` | User workspace | oqs:oqs |
| `/home/oqs/minitest.py` | Test script | oqs:oqs |

**Sources:** [docker/Dockerfile:59-62](), [Dockerfile:20-22](), [docker/Dockerfile-simple:47-49]()