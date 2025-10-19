# Project Goals and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/basic.yml](.github/workflows/basic.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS](CONTRIBUTORS)
- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [SECURITY.md](SECURITY.md)
- [cpp/sig_linking_test.cpp](cpp/sig_linking_test.cpp)
- [docs/.Doxyfile](docs/.Doxyfile)
- [docs/FUZZING.md](docs/FUZZING.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [scripts/doxyfy.py](scripts/doxyfy.py)
- [scripts/format_code.sh](scripts/format_code.sh)
- [scripts/run_doxygen.sh](scripts/run_doxygen.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/common/rand/rand.c](src/common/rand/rand.c)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/fuzz_test_sig.c](tests/fuzz_test_sig.c)
- [tests/run_astyle.sh](tests/run_astyle.sh)
- [tests/test_leaks.py](tests/test_leaks.py)

</details>



This document provides an overview of the Open Quantum Safe (OQS) liboqs library's goals, purpose, and organizational structure. It explains the project's mission and the high-level organization of the codebase. For information about specific algorithms implemented in liboqs, see [Supported Algorithms](#1.2).

## Project Mission and Goals

The liboqs library is an open-source C library for quantum-resistant cryptographic algorithms, serving as the core component of the Open Quantum Safe (OQS) project. As stated in [README.md:8-10](), liboqs provides:

1. A collection of open-source implementations of quantum-safe key encapsulation mechanism (KEM) and digital signature algorithms
2. A common API for these algorithms
3. A test harness and benchmarking routines

The broader Open Quantum Safe project, of which liboqs is a part, has the mission to develop and prototype quantum-resistant cryptography to facilitate testing and deployment in real-world contexts. As described in [README.md:35-37](), the OQS project is supported by the Post-Quantum Cryptography Alliance as part of the Linux Foundation.

### Core Project Objectives

```mermaid
graph TD
    subgraph "Open Quantum Safe Mission"
        A["Develop and prototype quantum-resistant cryptography"]
        B["Integrate post-quantum cryptography into applications"]
        C["Facilitate real-world testing and experimentation"]
        D["Support cryptographic standardization efforts"]
    end
    
    subgraph "liboqs Objectives"
        E["Implement post-quantum algorithms"]
        F["Provide standard API for quantum-safe crypto"]
        G["Offer performance optimization"]
        H["Enable testing and benchmarking"]
        I["Support multiple platforms"]
    end
    
    A --> E
    B --> F
    C --> G
    C --> H
    D --> E
    D --> F
```

Sources: [README.md:8-37](), [RELEASE.md:1-10]()

## Repository Structure and Organization

The liboqs codebase is organized into several key directories, each serving a specific purpose in the project:

```mermaid
graph TD
    subgraph "Repository Root"
        A["liboqs"] --> B["src/"]
        A --> C["tests/"]
        A --> D["docs/"]
        A --> E["scripts/"]
        A --> F[".CMake/"]
        A --> G[".github/"]
    end
    
    subgraph "Source Code Organization"
        B --> H["src/common/"]
        B --> I["src/kem/"]
        B --> J["src/sig/"]
        B --> K["src/sig_stfl/"]
        
        H --> H1["common/aes/"]
        H --> H2["common/rand/"]
        H --> H3["common/sha2/"]
        H --> H4["common/sha3/"]
        
        I --> I1["kem/ml_kem/"]
        I --> I2["kem/bike/"]
        I --> I3["kem/kyber/"]
        I --> I4["kem/frodokem/"]
        I --> I5["kem/hqc/"]
        I --> I6["kem/ntruprime/"]
        I --> I7["kem/classic_mceliece/"]
        
        J --> J1["sig/ml_dsa/"]
        J --> J2["sig/falcon/"]
        J --> J3["sig/sphincs/"]
        J --> J4["sig/dilithium/"]
        J --> J5["sig/mayo/"]
        J --> J6["sig/cross/"]
        J --> J7["sig/uov/"]
        
        K --> K1["sig_stfl/xmss/"]
        K --> K2["sig_stfl/lms/"]
    end
    
    subgraph "Test Organization"
        C --> C1["Unit Tests"]
        C --> C2["Benchmarks"]
        C --> C3["Example Code"]
        C --> C4["KAT Tests"]
    end
```

Sources: [src/CMakeLists.txt](), [tests/CMakeLists.txt]()

The repository structure follows a modular design where code is organized by functionality:

| Directory | Purpose |
|-----------|---------|
| `src/` | Core library source code including the main API and algorithm implementations |
| `tests/` | Test suite, benchmarking tools, and example applications |
| `docs/` | Documentation including algorithm information and API descriptions |
| `scripts/` | Build and maintenance scripts |
| `.CMake/` | CMake build system configuration |
| `.github/` | GitHub workflows for continuous integration |

Sources: [README.md:142-165](), [CMakeLists.txt:3-42]()

## Core Library Architecture

The architecture of liboqs revolves around three main types of post-quantum cryptographic primitives:

1. **Key Encapsulation Mechanisms (KEMs)**: Used for key establishment
2. **Digital Signature Algorithms (SIGs)**: Used for authentication
3. **Stateful Signature Algorithms (SIG_STFL)**: Special form of signatures that maintain state

```mermaid
graph TD
    subgraph "Core API Components"
        OQS["src/oqs.h (Main Header)"] --> KEM["src/kem/kem.h+kem.c"]
        OQS --> SIG["src/sig/sig.h+sig.c"]
        OQS --> SIGSTFL["src/sig_stfl/sig_stfl.h+sig_stfl.c"]
        OQS --> COMMON["src/common/common.h+common.c"]
    end
    
    subgraph "Algorithm Registry"
        KEM_REG["OQS_KEM_algs[]"] --- KEM_ID["OQS_KEM_alg_identifier()"]
        SIG_REG["OQS_SIG_algs[]"] --- SIG_ID["OQS_SIG_alg_identifier()"]
        SIGSTFL_REG["OQS_SIG_STFL_algs[]"] --- SIGSTFL_ID["OQS_SIG_STFL_alg_identifier()"]
    end
    
    subgraph "Object Structure"
        KEM_OBJ["OQS_KEM struct"] --- KEM_API["keypair(), encaps(), decaps()"]
        SIG_OBJ["OQS_SIG struct"] --- SIG_API["keypair(), sign(), verify()"]
        SIGSTFL_OBJ["OQS_SIG_STFL struct"] --- SIGSTFL_API["keypair(), sign(), verify()"]
    end
    
    KEM --> KEM_REG
    KEM --> KEM_OBJ
    SIG --> SIG_REG
    SIG --> SIG_OBJ
    SIGSTFL --> SIGSTFL_REG
    SIGSTFL --> SIGSTFL_OBJ
```

Sources: [src/kem/kem.h](), [src/sig/sig.h](), [src/sig_stfl/sig_stfl.h]()

### KEM, SIG, and SIG_STFL API Structure

The three core APIs follow a consistent pattern, providing a unified interface to diverse cryptographic algorithms:

| API | Main Operations | Purpose |
|-----|----------------|---------|
| `OQS_KEM` | `keypair()`, `encaps()`, `decaps()` | Quantum-resistant key encapsulation |
| `OQS_SIG` | `keypair()`, `sign()`, `verify()` | Quantum-resistant digital signatures |
| `OQS_SIG_STFL` | `keypair()`, `sign()`, `verify()` | Stateful signature schemes |

Each API is structured around an algorithm object (`OQS_KEM`, `OQS_SIG`, or `OQS_SIG_STFL`) that contains function pointers to the algorithm-specific implementations and algorithm parameters such as key sizes and security levels.

Sources: [tests/example_kem.c](), [tests/example_sig.c](), [tests/example_sig_stfl.c]()

## Implementation Strategy

The liboqs library employs a sophisticated implementation strategy to balance portability, performance, and security:

```mermaid
graph TD
    subgraph "Implementation Approach"
        A["Algorithm Implementation"] --> B["Reference Implementation (Clean C)"]
        A --> C["Optimized Implementations"]
        C --> C1["x86_64 AVX2"]
        C --> C2["x86_64 SSE2/SSSE3"]
        C --> C3["ARM NEON"]
        C --> C4["NVIDIA GPU (cuPQC)"]
        A --> D["CPU Feature Detection"]
        A --> E["Runtime Selection"]
    end
    
    subgraph "Algorithm Sources"
        F["PQClean"] --> B
        G["NIST Submissions"] --> B
        H["Formal Verification"] --> I["libjade"]
        I --> C1
    end
    
    D --> E
    E --> B
    E --> C1
    E --> C2
    E --> C3
    E --> C4
```

Sources: [CMakeLists.txt:68-142](), [.CMake/compiler_opts.cmake:39-90]()

### Multiple Implementation Sources

Algorithms in liboqs come from various sources:

1. **Clean reference implementations**: Primarily from PQClean or original NIST submissions
2. **Optimized implementations**: Platform-specific optimizations for better performance
3. **Formally verified code**: Some implementations from libjade are formally verified

The build system can select which implementations to include based on the target platform and configuration options.

Sources: [RELEASE.md:42-55]()

### Runtime CPU Feature Detection

For optimal performance, liboqs includes runtime CPU feature detection to select the best available implementation for the current hardware:

```mermaid
graph LR
    subgraph "Runtime Selection System"
        A["OQS_CPU_Init()"] --> B["Detect CPU Features"]
        B --> C["Set CPU Flags"]
        C --> D["Algorithm Selection Logic"]
        D --> E["Best Available Implementation"]
    end
    
    subgraph "Implementation Variants"
        F["Generic C Implementation"]
        G["AVX2 Implementation"]
        H["ARM NEON Implementation"]
    end
    
    D --> F
    D --> G
    D --> H
```

Source: [src/common/common.c]()

## Build System

The liboqs build system is based on CMake and provides extensive configuration options to customize the library for different use cases:

```mermaid
graph TD
    subgraph "CMake Configuration"
        A["CMakeLists.txt"] --> B[".CMake/compiler_opts.cmake"]
        A --> C[".CMake/alg_support.cmake"]
    end
    
    subgraph "Build Options"
        D["OQS_DIST_BUILD (line 23)"] 
        E["OQS_MINIMAL_BUILD (line 25)"]
        F["OQS_USE_OPENSSL (line 183)"]
        G["BUILD_SHARED_LIBS (line 143)"]
        H["OQS_USE_CUPQC (line 30)"]
    end
    
    subgraph "Algorithm Enable Flags"
        I["OQS_ENABLE_KEM_*"]
        J["OQS_ENABLE_SIG_*"]
        K["OQS_ENABLE_SIG_STFL_*"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    C --> I
    C --> J
    C --> K
```

Sources: [CMakeLists.txt:23-30](), [CONFIGURE.md]()

### Key Build System Features

The CMake-based build system offers several important features:

1. **Selective algorithm inclusion**: Control which algorithms are included in the build
2. **Distribution-friendly builds**: Optimized code for multiple CPU microarchitectures
3. **External library integration**: Optional use of OpenSSL for cryptographic primitives
4. **Platform-specific optimizations**: Target specific CPU architectures for better performance
5. **Shared or static library building**: Flexible deployment options

Sources: [README.md:135-141](), [CMakeLists.txt:23-30](), [.CMake/compiler_opts.cmake]()

## Platform Support

The liboqs library supports multiple platforms with different levels of guarantee as documented in [PLATFORMS.md:1-67]():

| Support Tier | Description | Example Platforms |
|--------------|-------------|-------------------|
| **Tier 1** | Guaranteed to work | x86_64/Linux, x86_64/macOS, ARM64/Linux, ARM64/macOS |
| **Tier 2** | Guaranteed to build | Windows, Android, iOS, Zephyr RTOS |
| **Tier 3** | May or may not work | Various other platforms like RISC-V, PowerPC, s390x |

The implementation of platform support is handled through conditional compilation and platform-specific code in [CMakeLists.txt:68-142]() and [.CMake/compiler_opts.cmake]().

## Integration with Other Projects

As part of the broader Open Quantum Safe ecosystem, liboqs is designed to integrate with various applications and systems:

```mermaid
graph TD
    subgraph "liboqs Core Library"
        A["OQS Core API"]
    end
    
    subgraph "Protocol Integrations"
        B["OpenSSL via oqs-provider"]
        C["OQS-BoringSSL"]
        D["OQS-OpenSSH"]
    end
    
    subgraph "Language Bindings"
        E["liboqs-python"]
        F["liboqs-java"]
        G["liboqs-cpp"]
        H["liboqs-go"]
        I["liboqs-rust"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
```

Sources: [README.md:11-25](), [RELEASE.md:11-25]()

These integrations enable liboqs to be used in various applications and scenarios, fulfilling the project's mission to facilitate testing and deployment of quantum-resistant cryptography in real-world contexts.

## Testing and Quality Assurance

The liboqs project includes a comprehensive testing framework to ensure correctness, performance, and security across different platforms and configurations:

```mermaid
graph TD
    subgraph "Testing Framework Components"
        A["Core Test Tools"] --> A1["test_kem.c"]
        A --> A2["test_sig.c"]
        A --> A3["test_sig_stfl.c"]
        
        B["Performance Benchmarks"] --> B1["speed_kem.c"]
        B --> B2["speed_sig.c"]
        B --> B3["speed_sig_stfl.c"]
        
        C["Memory Tests"] --> C1["test_kem_mem.c"]
        C --> C2["test_sig_mem.c"]
        
        D["Known Answer Tests"] --> D1["kat_kem.c"]
        D --> D2["kat_sig.c"]
        D --> D3["kat_sig_stfl.c"]
        
        E["Security Tests"] --> E1["test_constant_time"]
        E --> E2["test_leaks.py"]
        
        F["Example Code"] --> F1["example_kem.c"]
        F --> F2["example_sig.c"]
        F --> F3["example_sig_stfl.c"]
    end
    
    subgraph "CI/CD Integration"
        G["GitHub Actions"]
        G --> G1[".github/workflows/basic.yml"]
        G --> G2[".github/workflows/linux.yml"]
        G --> G3[".github/workflows/macos.yml"]
        G --> G4[".github/workflows/windows.yml"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G
```

Sources: [tests/CMakeLists.txt:1-240](), [.github/workflows/basic.yml]()

### Continuous Integration

The project uses GitHub Actions for continuous integration, with workflows defined in the `.github/workflows/` directory. These workflows ensure the library builds and passes tests on various platforms, compiler configurations, and build options.

Sources: [.github/workflows/basic.yml](), [CONTRIBUTING.md:45-74]()

## Summary

The liboqs library is a comprehensive C implementation of post-quantum cryptographic algorithms, designed with these key characteristics:

1. **Modular architecture**: Clear separation between API, algorithm implementations, and common utilities
2. **Flexible build system**: Extensive configuration options for different use cases
3. **Multiple algorithm support**: Implementation of various quantum-resistant KEMs and signature schemes
4. **Performance optimizations**: Platform-specific implementations for better performance
5. **Extensive testing**: Comprehensive test suite to ensure correctness and security
6. **Integration capabilities**: Design for integration with applications and protocols

These characteristics support the Open Quantum Safe project's mission to develop, test, and deploy quantum-resistant cryptography in real-world contexts.

Sources: [README.md:8-37](), [RELEASE.md:1-37]()