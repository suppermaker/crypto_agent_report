# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of liboqs-python, explaining its architecture, core components, and role within the Open Quantum Safe ecosystem. It covers the library's main classes, modules, and capabilities for post-quantum cryptography operations.

For installation procedures and setup instructions, see [Getting Started](#2). For detailed API documentation, see [Core API Reference](#3). For practical usage examples, see [Examples and Tutorials](#4).

## What is liboqs-python

liboqs-python is a Python 3 wrapper library that provides Python bindings for the [liboqs](https://github.com/open-quantum-safe/liboqs/) C library. It enables Python applications to use quantum-resistant cryptographic algorithms for key encapsulation, digital signatures, and random number generation.

The library is part of the **Open Quantum Safe (OQS) project**, which focuses on developing and prototyping quantum-resistant cryptography. liboqs-python serves as the primary Python interface to post-quantum cryptographic algorithms standardized by NIST and other candidate algorithms.

**Core Purpose**: Enable Python developers to integrate post-quantum cryptographic primitives into their applications without requiring direct C library integration.

Sources: [README.md:9-15](), [README.md:167-176]()

## System Architecture

The following diagram illustrates the overall architecture and how Python applications interact with the underlying cryptographic implementations:

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Python Application Layer"
        APP["Python Applications"]
    end
    
    subgraph "liboqs-python Package"
        INIT["oqs/__init__.py<br/>Public API Interface"]
        OQS_PY["oqs/oqs.py<br/>Core Wrapper Module"]
        RAND_PY["oqs/rand.py<br/>RNG Functions"]
    end
    
    subgraph "Main API Classes"
        KEM_CLASS["KeyEncapsulation<br/>Key Exchange Operations"]
        SIG_CLASS["Signature<br/>Digital Signature Operations"] 
        STFL_CLASS["StatefulSignature<br/>Stateful Signature Operations"]
    end
    
    subgraph "Discovery Functions"
        KEM_DISC["get_enabled_kem_mechanisms()"]
        SIG_DISC["get_enabled_sig_mechanisms()"]
        STFL_DISC["get_enabled_stateful_sig_mechanisms()"]
    end
    
    subgraph "liboqs C Library"
        LIBOQS["liboqs Shared Library<br/>Native Cryptographic Implementations"]
    end
    
    APP --> INIT
    INIT --> OQS_PY
    INIT --> RAND_PY
    
    OQS_PY --> KEM_CLASS
    OQS_PY --> SIG_CLASS  
    OQS_PY --> STFL_CLASS
    OQS_PY --> KEM_DISC
    OQS_PY --> SIG_DISC
    OQS_PY --> STFL_DISC
    
    KEM_CLASS --> LIBOQS
    SIG_CLASS --> LIBOQS
    STFL_CLASS --> LIBOQS
    RAND_PY --> LIBOQS
```

This architecture shows the clean separation between the Python wrapper layer and the native C implementation, with well-defined API classes for different cryptographic primitives.

Sources: [README.md:24-30](), [README.md:167-176]()

## Core Components and Modules

### Primary Modules and Classes

```mermaid
graph LR
    subgraph "Core Module Structure"
        OQS_MODULE["oqs/oqs.py"]
        RAND_MODULE["oqs/rand.py"]
        INIT_MODULE["oqs/__init__.py"]
    end
    
    subgraph "Cryptographic Classes"
        KEM["KeyEncapsulation<br/>• generate_keypair()<br/>• generate_keypair_seed()<br/>• encap_secret()<br/>• decap_secret()"]
        SIG["Signature<br/>• generate_keypair()<br/>• sign()<br/>• verify()"]
        STFL["StatefulSignature<br/>• generate_keypair()<br/>• sign()<br/>• verify()<br/>• sigs_remaining()"]
    end
    
    subgraph "Utility Functions"
        RNG_FUNCS["randombytes_*()<br/>Random Number Generation"]
        DISCOVERY["get_enabled_*_mechanisms()<br/>Algorithm Discovery"]
        SUPPORT["get_supported_*_mechanisms()<br/>Algorithm Support Query"]
    end
    
    OQS_MODULE --> KEM
    OQS_MODULE --> SIG
    OQS_MODULE --> STFL
    OQS_MODULE --> DISCOVERY
    OQS_MODULE --> SUPPORT
    
    RAND_MODULE --> RNG_FUNCS
    
    INIT_MODULE --> OQS_MODULE
    INIT_MODULE --> RAND_MODULE
```

The module structure provides a clear separation of concerns:
- **`oqs.py`**: Contains the main cryptographic classes and algorithm discovery functions
- **`rand.py`**: Provides random number generation capabilities with algorithm switching
- **`__init__.py`**: Exposes the public API and handles module imports

Sources: [README.md:24-30](), [README.md:167-176]()

## Relationship to liboqs C Library

liboqs-python acts as a Python binding layer that interfaces directly with the liboqs C library. The relationship includes automatic dependency management and runtime library detection.

### Dependency Management Flow

```mermaid
graph TD
    subgraph "Installation Process"
        INSTALL_START["pip install liboqs-python"]
        DETECT["Runtime Library Detection"]
        CHECK_LIBOQS{"liboqs Available?"}
        AUTO_INSTALL["Automatic liboqs Installation<br/>• Git clone liboqs<br/>• CMake configure<br/>• Build shared library"]
        USE_EXISTING["Use Existing liboqs"]
        WRAPPER_READY["liboqs-python Ready"]
    end
    
    subgraph "Runtime Operations"
        PYTHON_CALL["Python Function Call"]
        NATIVE_BRIDGE["oqs.native()<br/>C Library Interface"]
        C_FUNCTION["liboqs C Functions<br/>OQS_KEM_*, OQS_SIG_*, etc."]
        RESULT["Return to Python"]
    end
    
    INSTALL_START --> DETECT
    DETECT --> CHECK_LIBOQS
    CHECK_LIBOQS -->|"No"| AUTO_INSTALL
    CHECK_LIBOQS -->|"Yes"| USE_EXISTING
    AUTO_INSTALL --> WRAPPER_READY
    USE_EXISTING --> WRAPPER_READY
    
    WRAPPER_READY --> PYTHON_CALL
    PYTHON_CALL --> NATIVE_BRIDGE
    NATIVE_BRIDGE --> C_FUNCTION
    C_FUNCTION --> RESULT
```

The automatic installation feature eliminates the complexity of manual liboqs setup while maintaining the performance benefits of the optimized C implementations.

Sources: [README.md:95-104](), [README.md:48-93]()

## Key Capabilities

liboqs-python provides three primary cryptographic capabilities, each corresponding to different post-quantum security requirements:

| Capability | Primary Class | Key Methods | Use Cases |
|------------|---------------|-------------|-----------|
| **Key Encapsulation** | `KeyEncapsulation` | `generate_keypair()`, `encap_secret()`, `decap_secret()` | Secure key exchange, hybrid encryption |
| **Digital Signatures** | `Signature` | `generate_keypair()`, `sign()`, `verify()` | Message authentication, non-repudiation |
| **Stateful Signatures** | `StatefulSignature` | `generate_keypair()`, `sign()`, `verify()`, `sigs_remaining()` | High-security signatures with usage limits |
| **Random Generation** | Module functions | `randombytes_*()` | Cryptographic randomness, key generation |

### Algorithm Discovery and Support

The library provides runtime algorithm discovery through several key functions:

- **`get_enabled_kem_mechanisms()`**: Lists available KEM algorithms
- **`get_enabled_sig_mechanisms()`**: Lists available signature algorithms  
- **`get_enabled_stateful_sig_mechanisms()`**: Lists available stateful signature algorithms
- **`get_supported_*_mechanisms()`**: Queries broader algorithm support

This discovery mechanism allows applications to adapt to different liboqs builds and platform capabilities.

Sources: [README.md:167-176]()

## Platform Support and Testing

liboqs-python supports multiple platforms with comprehensive testing:

- **Supported Platforms**: Linux, macOS, Windows
- **Testing Framework**: Continuous integration via GitHub Actions
- **Python Versions**: Python 3.x (specific version requirements managed via project configuration)
- **Deployment Options**: pip installation, Docker containers, manual builds

The library includes example implementations for each major capability:
- **`examples/kem.py`**: Key encapsulation demonstration
- **`examples/sig.py`**: Digital signature demonstration  
- **`examples/stfl_sig.py`**: Stateful signature demonstration
- **`examples/rand.py`**: Random number generation demonstration

Sources: [README.md:18-20](), [README.md:26-29](), [README.md:194-225]()

## Development Context

liboqs-python is designed for **prototyping and evaluation** of post-quantum cryptographic algorithms. It follows the NIST Post-Quantum Cryptography standardization project outcomes and supports both standardized algorithms (like ML-KEM, ML-DSA) and research candidates.

**Security Considerations**: The library is provided for research and prototyping purposes. For production deployments, the project strongly recommends hybrid cryptography approaches that combine post-quantum algorithms with traditional cryptographic methods.

**Project Governance**: Led by the University of Waterloo as part of the broader Open Quantum Safe initiative, with contributions from academia and industry partners including Microsoft Research, Amazon Web Services, and others.

Sources: [README.md:229-248](), [README.md:265-296]()