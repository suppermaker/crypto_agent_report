# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTORS](CONTRIBUTORS)
- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [SECURITY.md](SECURITY.md)
- [docs/.Doxyfile](docs/.Doxyfile)
- [scripts/doxyfy.py](scripts/doxyfy.py)
- [scripts/run_doxygen.sh](scripts/run_doxygen.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/common/rand/rand.c](src/common/rand/rand.c)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



liboqs is an open source C library for quantum-safe cryptographic algorithms. It provides implementations of post-quantum cryptographic (PQC) algorithms that are believed to be secure against attacks by quantum computers. This page gives a high-level overview of the library's architecture, components, and purpose.

## Purpose and Scope

liboqs serves three main purposes:

1. Providing a collection of open source implementations of quantum-safe cryptographic algorithms, including key encapsulation mechanisms (KEMs) and digital signature schemes
2. Offering a common API for these algorithms to facilitate integration and testing
3. Including test harnesses and benchmarking tools for performance evaluation

liboqs is part of the **Open Quantum Safe (OQS)** project, which aims to develop and integrate quantum-resistant cryptography into applications and protocols to facilitate deployment and testing in real-world contexts. The OQS project is supported by the Post-Quantum Cryptography Alliance as part of the Linux Foundation.

For detailed building and configuration information, see [Building and Configuring](#3). For integration and usage instructions, see [Integration and Usage](#5).

Sources: [README.md:9-38](), [RELEASE.md:1-37]()

## Library Architecture

The following diagram shows the high-level architecture of liboqs:

```mermaid
graph TD
    subgraph "liboqs Core Components"
        A["OQS Core API"] --> B["Algorithm Registry"]
        A --> C["Cryptographic Implementations"]
        A --> D["Common Utilities"]
        
        C --> E["Key Encapsulation<br>Mechanisms (KEM)"]
        C --> F["Digital Signature<br>Algorithms (SIG)"]
        C --> G["Stateful Signature<br>Algorithms (SIG_STFL)"]
        
        D --> H["Memory Management<br>(OQS_MEM_*)"]
        D --> I["CPU Feature Detection<br>(OQS_CPU_*)"]
        D --> J["Random Number Generation<br>(OQS_randombytes)"]
        D --> K["Cryptographic Primitives"]
        
        K --> L["AES Implementation<br>(common/aes)"]
        K --> M["SHA2 Implementation<br>(common/sha2)"]
        K --> N["SHA3 Implementation<br>(common/sha3)"]
    end
```

The liboqs library is structured into three main components:
- **Core API**: Provides the public interfaces for algorithm operations through `kem.h`, `sig.h`, and `sig_stfl.h`
- **Cryptographic Implementations**: Contains the actual implementations of PQC algorithms organized by type
- **Common Utilities**: Offers shared functionality used across the codebase, including memory management, CPU feature detection, and cryptographic primitives

Sources: [src/CMakeLists.txt:6-92](), [CMakeLists.txt:209-219](), [README.md:30-34]()

### Core API Structure

The liboqs API is designed to offer a uniform interface for different types of post-quantum cryptographic operations through three main modules:

```mermaid
classDiagram
    class OQS_KEM {
        +char* method_name
        +char* alg_version
        +uint8_t claimed_nist_level
        +bool ind_cca
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_ciphertext
        +size_t length_shared_secret
        +OQS_STATUS (*keypair)(uint8_t*, uint8_t*)
        +OQS_STATUS (*encaps)(uint8_t*, uint8_t*, const uint8_t*)
        +OQS_STATUS (*decaps)(uint8_t*, const uint8_t*, const uint8_t*)
    }
    
    class OQS_SIG {
        +char* method_name
        +char* alg_version
        +uint8_t claimed_nist_level
        +bool euf_cma
        +bool suf_cma
        +bool sig_with_ctx_support
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_signature
        +OQS_STATUS (*keypair)(uint8_t*, uint8_t*)
        +OQS_STATUS (*sign)(uint8_t*, size_t*, const uint8_t*, size_t, const uint8_t*)
        +OQS_STATUS (*verify)(const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
    }
    
    class OQS_SIG_STFL {
        +char* method_name
        +char* alg_version
        +uint8_t claimed_nist_level
        +bool euf_cma
        +bool suf_cma
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_signature
        +OQS_STATUS (*keypair)(uint8_t*, OQS_SIG_STFL_SECRET_KEY*)
        +OQS_STATUS (*sign)(uint8_t*, size_t*, const uint8_t*, size_t, OQS_SIG_STFL_SECRET_KEY*)
        +OQS_STATUS (*verify)(const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
    }
```

This API is divided into three main categories:
- **KEM (Key Encapsulation Mechanisms)**: For establishing shared secrets
- **SIG (Digital Signature Algorithms)**: For signing and verifying messages
- **SIG_STFL (Stateful Signature Algorithms)**: For stateful signatures like hash-based schemes

Each algorithm type provides a consistent interface with algorithm-specific properties and function pointers to the actual implementation functions. The API is designed to be easy to use while providing all necessary information about the algorithm's properties and security characteristics.

Sources: [src/kem/kem.h](), [src/sig/sig.h](), [src/sig_stfl/sig_stfl.h]()

## Supported Algorithms

liboqs implements a wide range of quantum-resistant cryptographic algorithms, including those selected by NIST for standardization.

### Key Encapsulation Mechanisms (KEMs)

| Algorithm | Variants | Status |
|-----------|----------|--------|
| ML-KEM (Kyber) | ML-KEM-512, ML-KEM-768, ML-KEM-1024 | NIST standard (FIPS 203) |
| BIKE | BIKE-L1, BIKE-L3, BIKE-L5 | Ongoing evaluation |
| Classic McEliece | Various parameter sets | Ongoing evaluation |
| FrodoKEM | FrodoKEM-640-AES, FrodoKEM-640-SHAKE, FrodoKEM-976-AES, FrodoKEM-976-SHAKE, FrodoKEM-1344-AES, FrodoKEM-1344-SHAKE | Ongoing evaluation |
| HQC | HQC-128, HQC-192, HQC-256 | Ongoing evaluation |
| NTRU-Prime | sntrup761 | Interop testing |

### Digital Signature Schemes

| Algorithm | Variants | Status |
|-----------|----------|--------|
| ML-DSA (Dilithium) | ML-DSA-44, ML-DSA-65, ML-DSA-87 | NIST standard (FIPS 204) |
| Falcon | Falcon-512, Falcon-1024, Falcon-padded-512, Falcon-padded-1024 | Selected for standardization |
| SPHINCS+ | Multiple variants with SHA2 and SHAKE | Selected for standardization |
| SNOVA | SNOVA_24_5_4, SNOVA_25_8_3, and others | NIST Additional Signatures Round 2 |
| MAYO | MAYO-1, MAYO-2, MAYO-3, MAYO-5 | NIST Additional Signatures Round 2 |
| CROSS | Various parameter sets | NIST Additional Signatures Round 2 |
| UOV | Various parameter sets | NIST Additional Signatures Round 2 |

### Stateful Signature Schemes

| Algorithm | Variants | Status |
|-----------|----------|--------|
| XMSS | Multiple parameter sets including XMSS-SHA2_10_256, XMSS-SHAKE_10_256, etc. | Hash-based signature scheme |
| LMS | Multiple parameter sets including LMS_SHA256_H5_W1, LMS_SHA256_H10_W2, etc. | Hash-based signature scheme |

The only algorithms in liboqs that implement NIST standards are the ML-KEM (FIPS 203) and ML-DSA (FIPS 204) variants. Falcon and SPHINCS+ have also been selected for standardization, but the liboqs implementations currently track Round 3 submissions rather than NIST standards drafts.

Sources: [README.md:44-83](), [RELEASE.md:30-54]()

## Implementation Strategy

liboqs uses a modular approach to algorithm implementation, incorporating different optimization strategies for various platforms:

```mermaid
flowchart TD
    subgraph "Implementation Strategy"
        A["Algorithm"] --> B["Reference/Clean<br>Implementation"]
        A --> C["Optimized<br>Implementations"]
        
        C --> D["x86_64 Optimizations<br>(AVX2, AVX512, etc.)"]
        C --> E["ARM Optimizations<br>(NEON, etc.)"]
        C --> F["GPU Accelerated<br>(cuPQC)"]
        C --> G["Formally Verified<br>(libjade)"]
    end
    
    subgraph "Runtime Selection"
        H["OQS_CPU_has_extension()"] --> I["Best Available<br>Implementation"]
        J["OQS_DIST_BUILD"] --> I
        K["OQS_OPT_TARGET"] --> I
    end
```

Key implementation features:
- **Reference implementations**: Clean, portable C code for all supported algorithms
- **Architecture-specific optimizations**: AVX2/AVX512 for x86_64, NEON for ARM
- **Hardware acceleration**: CUDA-based GPU acceleration through cuPQC (optional)
- **Formal verification**: Verified implementations through libjade (optional)
- **Runtime feature detection**: Automatic selection of the most optimized implementation based on CPU capabilities
- **Distributable builds**: Support for building libraries that can run optimally on multiple CPU architectures

The `OQS_DIST_BUILD` option (enabled by default) builds a library with optimized code for several CPU microarchitectures and enables runtime CPU feature detection to select the best implementation. The `OQS_OPT_TARGET` option allows specifying a particular target microarchitecture for optimization.

Sources: [CMakeLists.txt:23-31](), [src/common/common.c](), [RELEASE.md:52-54]()

## Platform Support

liboqs implements a comprehensive architecture detection system and supports multiple platforms:

```mermaid
flowchart TD
    subgraph "Architecture Detection"
        A["CMake System Processor<br>Detection"] --> B["ARCH Variable"]
        B --> C1["ARCH_X86_64"]
        B --> C2["ARCH_ARM64v8"]
        B --> C3["ARCH_ARM32v7"]
        B --> C4["ARCH_PPC64LE"]
        B --> C5["ARCH_S390X"]
        B --> C6["ARCH_LOONGARCH64"]
        B --> C7["Other Architectures"]
    end
    
    subgraph "Platform Support Tiers"
        D1["Tier 1<br>Extensively Tested"] --> E1["Linux x86_64"]
        D1 --> E2["macOS x86_64/ARM64"]
        D1 --> E3["Windows x64"]
        
        D2["Tier 2<br>Less Extensively Tested"] --> F1["Linux ARM64"]
        D2 --> F2["Android"]
        D2 --> F3["iOS/tvOS"]
        D2 --> F4["Zephyr RTOS"]
        
        D3["Tier 3<br>Limited Testing"] --> G1["Other Platforms"]
    end
```

The architecture detection in the build system determines the appropriate optimizations and feature sets to enable. The `OQS_PERMIT_UNSUPPORTED_ARCHITECTURE` option can be used to build on architectures that are not officially supported, though this may result in suboptimal performance or security issues.

Sources: [CMakeLists.txt:68-142](), [.travis.yml:1-22]()

## Build System

liboqs uses CMake as its build system with extensive configuration options:

```mermaid
flowchart TD
    subgraph "CMake Build System"
        A["CMake Configuration"] --> B["Core Configuration"]
        A --> C["Algorithm Selection"]
        A --> D["Platform Optimization"]
        A --> E["External Library Integration"]
        
        B --> B1["OQS_DIST_BUILD<br>(Default: ON)"]
        B --> B2["OQS_BUILD_ONLY_LIB<br>(Default: OFF)"]
        B --> B3["OQS_MINIMAL_BUILD<br>(Default: Empty)"]
        B --> B4["BUILD_SHARED_LIBS<br>(Default: OFF)"]
        
        C --> C1["OQS_ENABLE_KEM_*"]
        C --> C2["OQS_ENABLE_SIG_*"]
        C --> C3["OQS_ENABLE_SIG_STFL_*"]
        C --> C4["OQS_ALGS_ENABLED"]
        
        D --> D1["OQS_OPT_TARGET<br>(Default: auto)"]
        D --> D2["OQS_STRICT_WARNINGS<br>(Default: OFF)"]
        
        E --> E1["OQS_USE_OPENSSL<br>(Default: ON if available)"]
        E --> E2["OQS_USE_CUPQC<br>(Default: OFF)"]
        E --> E3["OQS_LIBJADE_BUILD<br>(Default: OFF)"]
    end
```

Key build options include:
- **OQS_DIST_BUILD**: Build with optimized code for multiple CPU microarchitectures (ON by default)
- **OQS_BUILD_ONLY_LIB**: Build only the library without tests, documentation, etc. (OFF by default)
- **OQS_MINIMAL_BUILD**: Only build specifically listed algorithms (empty by default)
- **OQS_OPT_TARGET**: Specify target microarchitecture for optimization ("auto" by default)
- **OQS_USE_OPENSSL**: Use OpenSSL for cryptographic primitives (ON by default if available)
- **OQS_USE_CUPQC**: Use cuPQC for GPU-accelerated implementations (OFF by default)
- **OQS_LIBJADE_BUILD**: Enable formally verified implementations from libjade (OFF by default)
- **OQS_ALGS_ENABLED**: Select algorithms based on standardization status

The build system also supports cross-compilation for various platforms, including embedded environments through the `OQS_EMBEDDED_BUILD` option.

Sources: [CMakeLists.txt:21-50](), [README.md:109-143]()

## Testing Framework

liboqs provides a comprehensive testing infrastructure to ensure algorithm correctness and performance:

```mermaid
flowchart TD
    subgraph "Testing Framework"
        A["test_helpers.c"] --> B["Known Answer Tests<br>(KAT)"]
        A --> C["Correctness Tests"]
        A --> D["Memory Usage Tests"]
        A --> E["Performance Benchmarks"]
        A --> F["Constant-Time Tests"]
        A --> G["Vector Tests"]
        A --> H["Fuzzing Tests"]
        
        B --> B1["kat_kem.c"]
        B --> B2["kat_sig.c"]
        B --> B3["kat_sig_stfl.c"]
        
        C --> C1["test_kem.c"]
        C --> C2["test_sig.c"]
        C --> C3["test_sig_stfl.c"]
        
        D --> D1["test_kem_mem.c"]
        D --> D2["test_sig_mem.c"]
        
        E --> E1["speed_kem.c"]
        E --> E2["speed_sig.c"]
        E --> E3["speed_sig_stfl.c"]
        
        G --> G1["vectors_kem.c"]
        G --> G2["vectors_sig.c"]
        
        H --> H1["fuzz_test_kem.c"]
        H --> H2["fuzz_test_sig.c"]
    end
```

The testing framework includes:
- **KAT (Known Answer Tests)**: Verify algorithm implementations against standard test vectors
- **Correctness Tests**: Ensure correct operation of all algorithms
- **Memory Usage Tests**: Measure and verify memory consumption
- **Performance Benchmarks**: Evaluate algorithm speed
- **Constant-Time Testing**: Check for timing side-channel vulnerabilities
- **Example Applications**: Demonstrate proper API usage
- **Fuzzing Tests**: Find potential vulnerabilities through randomized inputs

The test suite can be run using the `ninja run_tests` command, which executes a comprehensive set of tests using Python's pytest framework. The OQS project also publishes benchmarking data on the OpenQuantumSafe.org website and code coverage data on Coveralls.io.

Sources: [tests/CMakeLists.txt:1-246](), [README.md:145-166](), [RELEASE.md:34-35]()

## Integration with Other Projects

liboqs serves as the foundation for several other Open Quantum Safe projects and integrations:

```mermaid
flowchart TD
    subgraph "liboqs Core"
        A["liboqs Library"]
    end
    
    subgraph "Protocol Integrations"
        B["oqs-provider<br>(OpenSSL 3 Provider)"]
        C["OQS-BoringSSL<br>(TLS 1.3)"]
        D["OQS-OpenSSH<br>(SSH v2)"]
    end
    
    subgraph "Language Bindings"
        E["liboqs-cpp<br>(C++)"]
        F["liboqs-go<br>(Go)"]
        G["liboqs-java<br>(Java)"]
        H["liboqs-python<br>(Python 3)"]
        I["liboqs-rust<br>(Rust)"]
    end
    
    subgraph "Application Demos"
        J["Apache"]
        K["Chromium"]
        L["curl"]
        M["haproxy"]
        N["nginx"]
        O["Wireshark"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> J
    B --> K
    B --> L
    B --> M
    B --> N
    B --> O
```

Integration types:
- **Protocol integrations**: Bring post-quantum cryptography to TLS 1.3, X.509, S/MIME, and SSH through:
  - **oqs-provider**: A standalone OpenSSL 3 provider enabling quantum-safe and hybrid cryptography
  - **OQS-BoringSSL**: Integration of liboqs into BoringSSL for TLS 1.3
  - **OQS-OpenSSH**: Integration of liboqs into OpenSSH for SSH v2
- **Language bindings**: Make liboqs accessible from various programming languages (C++, Go, Java, Python, Rust)
- **Application demonstrations**: Showcase post-quantum cryptography in real-world applications like Apache, Chromium, curl, haproxy, nginx, and Wireshark

These integrations allow developers to experiment with post-quantum cryptography in realistic deployment scenarios.

Sources: [README.md:36-37](), [RELEASE.md:11-26]()

## Security Considerations

liboqs implements research-grade post-quantum cryptographic algorithms which have varying levels of security analysis and maturity:

```mermaid
flowchart TD
    subgraph "Security Considerations"
        A["Algorithm Maturity"] --> A1["NIST Standards<br>(ML-KEM, ML-DSA)"]
        A --> A2["Selected for Standardization<br>(Falcon, SPHINCS+)"]
        A --> A3["Ongoing Evaluation<br>(BIKE, HQC, etc.)"]
        A --> A4["Experimental<br>(Other algorithms)"]
        
        B["Implementation Security"] --> B1["Constant-Time Testing"]
        B --> B2["Memory Management<br>(OQS_MEM_cleanse)"]
        B --> B3["Side-Channel Resistance"]
        
        C["Deployment Recommendations"] --> C1["Hybrid Cryptography"]
        C --> C2["Regular Updates"]
        C --> C3["Security Monitoring"]
    end
```

Important security considerations:
- **Algorithm status**: Only ML-KEM (FIPS 203) and ML-DSA (FIPS 204) are NIST standards; others are in various stages of evaluation
- **Security caveats**: Not all implementations have received the same level of scrutiny and audit
- **Hybrid cryptography**: Strongly recommended to use quantum-safe algorithms alongside traditional cryptography for maximum security
- **Constant-time code**: Some implementations aim to be resistant to timing side-channel attacks, but this is not guaranteed for all algorithms
- **Platform-specific considerations**: Different platforms may have different security properties
- **Limitations**: liboqs is primarily intended for research and prototyping, not for protecting sensitive data in production environments

The project maintains a security policy and vulnerability response process. Security issues can be reported according to the guidelines in SECURITY.md.

Sources: [README.md:84-106](), [SECURITY.md:1-36]()

## Project Governance

liboqs is maintained by the Open Quantum Safe project:

- **License**: MIT License (with some components under different licenses)
- **Contributors**: Academics, researchers, and companies including Amazon Web Services, Cisco, evolutionQ, IBM Research, Microsoft Research, SandboxAQ, and softwareQ
- **Releases**: Regular versioned releases with defined changes and improvements
- **Technical support**: Community-based support, not commercially supported

Sources: [README.md:192-232](), [CONTRIBUTORS:1-42](), [RELEASE.md:1-7]()