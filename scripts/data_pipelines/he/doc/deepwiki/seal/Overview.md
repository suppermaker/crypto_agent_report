# Overview

> **Relevant source files**
> * [.gitignore](https://github.com/pfsongzw/SEAL/blob/c9c807c3/.gitignore)
> * [CHANGES.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md)
> * [CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt)
> * [README.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md)
> * [native/bench/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/CMakeLists.txt)
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)

## Purpose and Scope

This document provides a high-level introduction to Microsoft SEAL, its capabilities, and its architecture. It explains what homomorphic encryption is, which encryption schemes are supported, and how the major components of the library fit together. For detailed installation instructions, see [Getting Started](/pfsongzw/SEAL/2-getting-started). For in-depth explanations of encryption parameters and noise management, see [Core Concepts](/pfsongzw/SEAL/3-core-concepts). For API documentation, see [API Reference](/pfsongzw/SEAL/4-api-reference).

## What is Microsoft SEAL?

Microsoft SEAL is an open-source homomorphic encryption library written in modern C++ (C++17 by default). It enables computations to be performed directly on encrypted data without requiring decryption first. The library is developed by the Cryptography and Privacy Research Group at Microsoft and is released under the MIT license.

**Version**: 4.1.2 (as specified in [CMakeLists.txt

26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L26-L26)

)

**Key Characteristics**:

* Public-key encryption schemes for encrypted computation
* Support for encrypted integer arithmetic (BFV, BGV) and approximate real/complex arithmetic (CKKS)
* Built on Ring Learning With Errors (RLWE) hardness assumption
* Cross-platform support (Windows, Linux, macOS, Android, iOS, WebAssembly)
* Optional acceleration via Intel HEXL library
* Comprehensive serialization with optional compression (ZLIB, Zstandard)

Sources: [README.md L1-L111](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L1-L111)

 [CMakeLists.txt L1-L26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L1-L26)

## What is Homomorphic Encryption?

Homomorphic encryption allows computation on encrypted data without decryption. The results remain encrypted and can only be decrypted by the secret key holder. This enables secure outsourced computation where the computing party never sees the plaintext data.

**Key Properties**:

* **Addition and Multiplication**: The core operations supported on encrypted data
* **Noise Budget**: Each ciphertext has a noise budget that is consumed by operations (especially multiplication). When noise budget reaches zero, decryption becomes incorrect.
* **Modulus Switching Chain**: A hierarchy of parameter sets used to manage noise and computational depth
* **Public Key Encryption**: Public key for encryption, secret key for decryption

**Limitations** (as noted in [README.md L82-L93](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L82-L93)

):

* Not all computations are feasible (no branching on encrypted data, no comparison/sorting in most cases)
* Substantial performance overhead compared to unencrypted computation
* Large ciphertext sizes (many times larger than plaintext)
* Not suitable for entire large databases, but for specific privacy-critical computations

Sources: [README.md L76-L95](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L76-L95)

 [native/examples/1_bfv_basics.cpp L13-L42](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L13-L42)

## Supported Encryption Schemes

Microsoft SEAL implements three homomorphic encryption schemes, each with different trade-offs:

| Scheme | Data Type | Arithmetic | Use Cases | Implementation Class |
| --- | --- | --- | --- | --- |
| **BFV** | Integers modulo plaintext modulus | Exact modular arithmetic | Encrypted database queries, secure voting, private set operations | `scheme_type::bfv` |
| **BGV** | Integers modulo plaintext modulus | Exact modular arithmetic with correction factors | Similar to BFV with different noise management | `scheme_type::bgv` |
| **CKKS** | Real or complex numbers (approximate) | Approximate arithmetic with rescaling | Machine learning on encrypted data, encrypted signal processing, distance calculations | `scheme_type::ckks` |

### Scheme Selection Guide

```mermaid
flowchart TD

Start["Choose Encryption Scheme"]
NeedExact["Need exactinteger results?"]
UseReal["Working withreal/complex numbers?"]
BFV_BGV["Use BFV or BGV"]
CKKS["Use CKKS"]
BFV["BFV: Traditional choice"]
CKKSNote["Supports approximatefloating-point arithmetic"]

    Start --> NeedExact
    NeedExact --> BFV
    NeedExact --> UseReal
    UseReal --> CKKS
    UseReal --> BFV
    BFV --> BGV
    CKKS --> CKKSNote
```

**When to Use Each Scheme**:

* **BFV/BGV**: When you need exact integer results, such as counting, aggregation, or boolean operations. Choose BGV when working with NTT-friendly operations (since version 4.1.0, BGV keeps ciphertexts in NTT form for better multiplication performance).
* **CKKS**: When working with real-valued data and can tolerate small approximation errors, such as machine learning inference, statistical analysis, or encrypted signal processing.

Sources: [README.md L106-L111](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L106-L111)

 [native/examples/1_bfv_basics.cpp

43](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L43)

 [native/examples/4_bgv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/4_bgv_basics.cpp)

 [native/examples/5_ckks_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/5_ckks_basics.cpp)

 [CHANGES.md L29-L32](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md#L29-L32)

## High-Level Architecture

The Microsoft SEAL library is organized into several architectural layers, from high-level user-facing APIs down to low-level arithmetic primitives.

### Layer 1: Core Workflow Components

This diagram shows the primary classes users interact with to perform homomorphic encryption operations:

```mermaid
flowchart TD

subgraph Homomorphic_Operations ["Homomorphic Operations"]
end

subgraph Data_Encoding ["Data Encoding"]
end

subgraph Encryption__Decryption ["Encryption & Decryption"]
end

subgraph Key_Generation ["Key Generation"]
end

subgraph Parameter_Management ["Parameter Management"]
end

EP["EncryptionParameters(scheme, poly_modulus_degree,coeff_modulus, plain_modulus)"]
SEALCTX["SEALContext(validates parameters,builds modulus chain)"]
KG["KeyGenerator(generates all keys)"]
SK["SecretKey"]
PK["PublicKey"]
RLK["RelinKeys(reduce ciphertext size)"]
GLK["GaloisKeys(rotations)"]
ENC["Encryptor(asymmetric/symmetric)"]
DEC["Decryptor(noise budget tracking)"]
BE["BatchEncoder(BFV/BGV: N slots)"]
CE["CKKSEncoder(CKKS: N/2 slots)"]
PT["Plaintext"]
EVAL["Evaluator(add, multiply, relinearize,rotate, mod_switch, rescale)"]
CT["Ciphertext"]

    EP --> SEALCTX
    SEALCTX --> KG
    SEALCTX --> ENC
    SEALCTX --> DEC
    SEALCTX --> EVAL
    SEALCTX --> BE
    SEALCTX --> CE
    KG --> SK
    KG --> PK
    KG --> RLK
    KG --> GLK
    PK --> ENC
    SK --> DEC
    SK --> KG
    BE --> PT
    CE --> PT
    PT --> ENC
    ENC --> CT
    CT --> EVAL
    CT --> DEC
    DEC --> PT
    PT --> BE
    PT --> CE
    RLK --> EVAL
    GLK --> EVAL
```

**Typical Workflow**:

1. Configure `EncryptionParameters` with scheme type and parameters
2. Create `SEALContext` to validate parameters and build modulus switching chain
3. Generate keys using `KeyGenerator` (secret, public, relinearization, Galois)
4. Encode data into `Plaintext` using `BatchEncoder` or `CKKSEncoder`
5. Encrypt `Plaintext` to `Ciphertext` using `Encryptor`
6. Perform homomorphic operations using `Evaluator`
7. Decrypt `Ciphertext` back to `Plaintext` using `Decryptor`
8. Decode `Plaintext` back to native data types

Sources: [native/examples/1_bfv_basics.cpp L43-L187](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L187)

 [native/examples/examples.h L1-L232](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h#L1-L232)

### Layer 2: Cryptographic Components Mapped to Code

This diagram maps high-level cryptographic concepts to their concrete implementations in the codebase:

```mermaid
flowchart TD

subgraph nativesrcsealutil_LowLevel ["native/src/seal/util/ (Low-Level)"]
end

subgraph nativesrcseal_Data_Structures ["native/src/seal/ (Data Structures)"]
end

subgraph nativesrcseal ["native/src/seal/"]
end

PARAMS["encparams.hEncryptionParameters"]
CTX["context.hSEALContextSEALContext::ContextData"]
KEYGEN["keygenerator.hKeyGenerator"]
ENCRYPTOR["encryptor.hEncryptor"]
DECRYPTOR["decryptor.hDecryptor"]
EVALUATOR["evaluator.hEvaluator"]
BATCHENC["batchencoder.hBatchEncoder"]
CKKSENC["ckksencoder.hCKKSEncoder"]
CIPHER["ciphertext.hCiphertext"]
PLAIN["plaintext.hPlaintext"]
SECKEY["secretkey.hSecretKey"]
PUBKEY["publickey.hPublicKey"]
RELINKEY["relinkeys.hRelinKeys"]
GALKEY["galoiskeys.hGaloisKeys"]
RNS["rnsbase.h, rnstool.hRNS arithmetic"]
NTT["ntt.hNumber Theoretic Transform"]
POLYARITH["polyarithsmallmod.hPolynomial operations"]
UINTARITH["uintarithsmallmod.hModular arithmetic"]
GALOIS["galois.hGaloisTool"]

    PARAMS --> CTX
    CTX --> KEYGEN
    CTX --> ENCRYPTOR
    CTX --> DECRYPTOR
    CTX --> EVALUATOR
    CTX --> BATCHENC
    CTX --> CKKSENC
    KEYGEN --> SECKEY
    KEYGEN --> PUBKEY
    KEYGEN --> RELINKEY
    KEYGEN --> GALKEY
    BATCHENC --> PLAIN
    CKKSENC --> PLAIN
    PLAIN --> ENCRYPTOR
    ENCRYPTOR --> CIPHER
    CIPHER --> EVALUATOR
    CIPHER --> DECRYPTOR
    DECRYPTOR --> PLAIN
    EVALUATOR --> RNS
    EVALUATOR --> NTT
    EVALUATOR --> POLYARITH
    EVALUATOR --> GALOIS
    POLYARITH --> UINTARITH
    NTT --> UINTARITH
    RNS --> UINTARITH
```

**Key Code Entities**:

* **Parameter Management**: `EncryptionParameters` ([native/src/seal/encparams.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encparams.h)

), `SEALContext` ([native/src/seal/context.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h)

)
* **Key Generation**: `KeyGenerator` ([native/src/seal/keygenerator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h)

), key types in [native/src/seal/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/)

's various key header files
* **Encryption/Decryption**: `Encryptor` ([native/src/seal/encryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h)

), `Decryptor` ([native/src/seal/decryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h)

)
* **Encoding**: `BatchEncoder` ([native/src/seal/batchencoder.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h)

), `CKKSEncoder` ([native/src/seal/ckksencoder.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckksencoder.h)

)
* **Evaluation**: `Evaluator` ([native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)

)
* **Data Objects**: `Plaintext` ([native/src/seal/plaintext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h)

), `Ciphertext` ([native/src/seal/ciphertext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h)

)
* **Low-Level Utilities**: RNS system ([native/src/seal/util/rnsbase.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rnsbase.h)

 [native/src/seal/util/rnstool.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rnstool.h)

), NTT ([native/src/seal/util/ntt.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h)

), polynomial arithmetic ([native/src/seal/util/polyarithsmallmod.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.h)

)

Sources: File structure analysis from [CMakeLists.txt L374-L375](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L374-L375)

 header files referenced throughout the codebase

## Build System and Project Structure

### CMake Build Configuration

Microsoft SEAL uses CMake as its build system. The top-level [CMakeLists.txt L1-L775](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L1-L775)

 configures the entire project.

**Project Components** (as defined in [CMakeLists.txt L6-L12](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L6-L12)

):

1. **SEAL C++ library** - Core library (static or shared)
2. **SEAL C export library** - C wrapper for language bindings
3. **SEAL C++ examples** - Educational examples in [native/examples/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/)
4. **SEAL C++ tests** - Unit tests in [native/tests/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/tests/)

**Key Build Options**:

| CMake Option | Default | Description |
| --- | --- | --- |
| `CMAKE_BUILD_TYPE` | Release | Build configuration (Release/Debug/RelWithDebInfo/MinSizeRel) |
| `SEAL_USE_CXX17` | ON | Use C++17 standard (recommended for performance) |
| `SEAL_USE_INTRIN` | ON | Use compiler intrinsics for optimization |
| `SEAL_USE_INTEL_HEXL` | OFF | Link with Intel HEXL for acceleration |
| `SEAL_USE_MSGSL` | ON | Use Microsoft Guidelines Support Library |
| `SEAL_USE_ZLIB` | ON | Enable ZLIB compression for serialization |
| `SEAL_USE_ZSTD` | ON | Enable Zstandard compression (faster than ZLIB) |
| `BUILD_SHARED_LIBS` | OFF | Build shared library instead of static (not supported on Windows) |
| `SEAL_BUILD_EXAMPLES` | OFF | Build examples in [native/examples/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/) |
| `SEAL_BUILD_TESTS` | OFF | Build unit tests |
| `SEAL_BUILD_BENCH` | OFF | Build performance benchmarks |

Sources: [CMakeLists.txt L14-L276](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L14-L276)

 [README.md L414-L433](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L414-L433)

### Project Directory Structure

```mermaid
flowchart TD

ROOT["Repository Root"]
CMAKE["CMakeLists.txt(main build configuration)"]
NATIVE["native/(C++ source code)"]
DOTNET["dotnet/(.NET bindings)"]
CMAKEDIR["cmake/(CMake modules)"]
ANDROID["android/(Android Studio project)"]
SRC["src/seal/(library source)"]
EXAMPLES["examples/(educational examples)"]
TESTS["tests/(unit tests)"]
BENCH["bench/(benchmarks)"]
UTIL["util/(low-level utilities)"]
HEADERS["*.h(public API headers)"]
IMPL["*.cpp(implementations)"]
EX1["1_bfv_basics.cpp"]
EX2["2_encoders.cpp"]
EX3["3_levels.cpp"]
EX4["4_bgv_basics.cpp"]
EX5["5_ckks_basics.cpp"]
EX6["6_rotation.cpp"]
EX7["7_serialization.cpp"]
EX8["8_performance.cpp"]

    ROOT --> CMAKE
    ROOT --> NATIVE
    ROOT --> DOTNET
    ROOT --> CMAKEDIR
    ROOT --> ANDROID
    NATIVE --> SRC
    NATIVE --> EXAMPLES
    NATIVE --> TESTS
    NATIVE --> BENCH
    SRC --> UTIL
    SRC --> HEADERS
    SRC --> IMPL
    EXAMPLES --> EX1
    EXAMPLES --> EX2
    EXAMPLES --> EX3
    EXAMPLES --> EX4
    EXAMPLES --> EX5
    EXAMPLES --> EX6
    EXAMPLES --> EX7
    EXAMPLES --> EX8
```

**Key Directories**:

* **[native/src/seal/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/)**: Core library implementation (header and source files)
* **[native/src/seal/util/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/)**: Low-level utilities (RNS, NTT, modular arithmetic, memory management)
* **[native/examples/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/)**: Educational examples demonstrating SEAL features ([native/examples/CMakeLists.txt L1-L44](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt#L1-L44)

)
* **[native/tests/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/tests/)**: Unit tests using GoogleTest framework
* **[native/bench/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/)**: Performance benchmarks using GoogleBenchmark ([native/bench/CMakeLists.txt L1-L74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/CMakeLists.txt#L1-L74)

)
* **[cmake/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/cmake/)**: CMake modules for dependency management and configuration
* **[dotnet/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/dotnet/)**: C#/.NET wrapper library (SEALNet)

Sources: [CMakeLists.txt L84-L709](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L84-L709)

 [native/examples/CMakeLists.txt L1-L44](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt#L1-L44)

 [native/bench/CMakeLists.txt L1-L74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/CMakeLists.txt#L1-L74)

## Dependencies and Optional Components

### Required Dependencies

* **C++17 compiler**: MSVC, GCC ≥ 6.0, Clang ≥ 5.0
* **CMake** ≥ 3.13

### Optional Dependencies

| Dependency | Version | Purpose | CMake Flag |
| --- | --- | --- | --- |
| Intel HEXL | 1.2.5 | Accelerates low-level kernels (NTT, polynomial operations) | `SEAL_USE_INTEL_HEXL` |
| Microsoft GSL | 4.0.0 | API extensions (`gsl::span` support) | `SEAL_USE_MSGSL` |
| ZLIB | 1.3.1 | Compressed serialization | `SEAL_USE_ZLIB` |
| Zstandard | 1.5.7 | Compressed serialization (20-30× faster than ZLIB) | `SEAL_USE_ZSTD` |
| GoogleTest | 1.12.1 | Unit testing framework | (automatic when `SEAL_BUILD_TESTS=ON`) |
| GoogleBenchmark | 1.7.1 | Performance benchmarking | (automatic when `SEAL_BUILD_BENCH=ON`) |

When `SEAL_BUILD_DEPS=ON` (default), CMake automatically downloads and builds missing dependencies using `FetchContent`. See [CMakeLists.txt L128-L231](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L128-L231)

Sources: [README.md L130-L140](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L130-L140)

 [CMakeLists.txt L128-L231](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L128-L231)

## Memory Management and Performance

Microsoft SEAL includes a sophisticated memory management system for high performance:

**Memory Pool System**:

* `MemoryManager` ([native/src/seal/memorymanager.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h)

): Manages memory pool allocation strategies
* `MemoryPoolHandle` ([native/src/seal/memorypool.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorypool.h)

): Handle to a memory pool (global, thread-local, or custom)
* Pool types: Global pool (default), thread-local pools, fixed-size pools

**Smart Pointer System**:

* `Pointer` ([native/src/seal/util/pointer.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h)

): Custom smart pointer optimized for SEAL's memory pools
* Used throughout the library to minimize allocation overhead

**Performance Optimization**:

* Barrett reduction for fast modular arithmetic
* NTT (Number Theoretic Transform) for fast polynomial multiplication
* RNS (Residue Number System) for efficient large integer operations
* Optional Intel HEXL for hardware-accelerated primitives (AVX512-IFMA52)

Memory allocation is tracked and can be queried via `MemoryManager::GetPool().alloc_byte_count()` (see [native/examples/examples.cpp L36-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L36-L38)

).

Sources: [native/examples/examples.cpp L31-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L31-L38)

 [README.md L141-L144](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L141-L144)

## Serialization and Compression

All SEAL objects (ciphertexts, keys, etc.) can be serialized for storage or transmission:

**Serialization Features**:

* `Serializable<T>` wrapper for size-optimized serialization
* `SEALHeader` structure contains version and metadata
* Automatic compression when ZLIB or Zstandard is enabled
* Zstandard provides 20-30× faster compression than ZLIB

**Supported Objects**:

* `Ciphertext`, `Plaintext`
* `SecretKey`, `PublicKey`, `RelinKeys`, `GaloisKeys`
* All use the same serialization interface

Compression is enabled by default when available. See [native/examples/7_serialization.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/7_serialization.cpp)

 for examples.

Sources: [README.md L151-L169](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L151-L169)

 [native/examples/7_serialization.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/7_serialization.cpp)

## Examples and Learning Path

The [native/examples/](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/)

 directory contains 8 progressive examples:

| Example | File | Topics Covered |
| --- | --- | --- |
| 1 | `1_bfv_basics.cpp` | BFV basics, encryption, noise budget, relinearization |
| 2 | `2_encoders.cpp` | BatchEncoder (BFV/BGV), CKKSEncoder (CKKS), SIMD batching |
| 3 | `3_levels.cpp` | Modulus switching chain, parameter chain traversal |
| 4 | `4_bgv_basics.cpp` | BGV scheme specifics, correction factors |
| 5 | `5_ckks_basics.cpp` | CKKS basics, rescaling, scale management |
| 6 | `6_rotation.cpp` | Galois keys, cyclic rotations, column rotations |
| 7 | `7_serialization.cpp` | Saving/loading objects, compression |
| 8 | `8_performance.cpp` | Benchmarking different operations and schemes |

**Learning Recommendation**: Study examples 1-6 in order before attempting to write production code. Examples 1-3 are essential for understanding noise management and modulus switching, which are critical for correct use of SEAL.

Example runner: [native/examples/examples.cpp L9-L105](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L9-L105)

Sources: [README.md L198-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L198-L224)

 [native/examples/examples.cpp L9-L105](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L9-L105)

 [native/examples/CMakeLists.txt L23-L34](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt#L23-L34)

## Version and Compatibility

**Current Version**: 4.1.2 ([CMakeLists.txt

26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L26-L26)

)

**Version History Highlights**:

* **4.1.x**: BGV scheme optimizations (ciphertexts in NTT form), increased `SEAL_COEFF_MOD_COUNT_MAX` to 256
* **4.0.0**: Added BGV scheme
* **3.7.x**: Intel HEXL support, improved performance
* **3.6.x**: Zstandard compression, iOS support, unified build system
* **3.5.x**: Major serialization improvements, `Serializable<T>` wrapper

**Backward Compatibility**: Microsoft SEAL 3.6+ can load objects serialized by version 3.4 and later, but cannot serialize in old formats. See [CHANGES.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md)

 for detailed version history.

Sources: [CMakeLists.txt

26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L26-L26)

 [CHANGES.md L1-L50](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md#L1-L50)

 [README.md L7-L19](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L7-L19)

## Related Documentation

For more detailed information, see:

* **Installation and Setup**: [Getting Started](/pfsongzw/SEAL/2-getting-started)
* **Encryption Parameters and Noise Budget**: [Core Concepts](/pfsongzw/SEAL/3-core-concepts)
* **Detailed API Documentation**: [API Reference](/pfsongzw/SEAL/4-api-reference)
* **RNS, NTT, and Low-Level Algorithms**: [Low-Level Implementation](/pfsongzw/SEAL/5-low-level-implementation)
* **Utilities (Memory, Random, Serialization)**: [Utilities and Infrastructure](/pfsongzw/SEAL/6-utilities-and-infrastructure)
* **Performance Tuning**: [Performance and Optimization](/pfsongzw/SEAL/7-performance-and-optimization)
* **Advanced Features**: [Advanced Topics](/pfsongzw/SEAL/8-advanced-topics)