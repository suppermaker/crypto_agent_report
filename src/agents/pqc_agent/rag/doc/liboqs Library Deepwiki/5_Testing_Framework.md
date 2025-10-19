## Testing Framework

liboqs includes a comprehensive testing framework to ensure correctness, performance, and security of the implementations.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        TESTS["Test Suite"] --> CORRECTNESS["Correctness Tests<br>test_kem.c<br>test_sig.c<br>test_sig_stfl.c"]
        TESTS --> PERFORMANCE["Performance Tests<br>speed_kem.c<br>speed_sig.c<br>speed_sig_stfl.c"]
        TESTS --> MEMORY["Memory Tests<br>test_kem_mem.c<br>test_sig_mem.c"]
        TESTS --> KAT["Known Answer Tests<br>kat_kem.c<br>kat_sig.c<br>kat_sig_stfl.c"]
        TESTS --> PRIMITIVES["Primitive Tests<br>test_aes.c<br>test_hash.c<br>test_sha3.c"]
        TESTS --> EXAMPLES["Example Programs<br>example_kem.c<br>example_sig.c<br>example_sig_stfl.c"]
        
        CORRECTNESS --> PYTHON["Python Test Runner<br>run_tests target"]
        KAT --> PYTHON
        
        PYTHON --> CONSTANT_TIME["Constant-Time Testing<br>valgrind-based"]
        PYTHON --> CODE_QUALITY["Code Quality Checks<br>style, namespace"]
        
        PERFORMANCE --> BENCHMARKS["Benchmarking<br>ds_benchmark.h"]
        
        FUZZ["Fuzzing Tests<br>(with Clang)"] --> FUZZ_KEM["fuzz_test_kem.c"]
        FUZZ --> FUZZ_SIG["fuzz_test_sig.c"]
    end
```

Sources: [tests/CMakeLists.txt:1-247](tests/CMakeLists.txt:1-247), [CMakeLists.txt:289-312](CMakeLists.txt:289-312)
# Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTORS](CONTRIBUTORS)
- [RELEASE.md](RELEASE.md)
- [SECURITY.md](SECURITY.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/common/common.c](src/common/common.c)
- [src/common/common.h](src/common/common.h)
- [src/common/ossl_functions.h](src/common/ossl_functions.h)
- [src/common/ossl_helpers.c](src/common/ossl_helpers.c)
- [src/common/ossl_helpers.h](src/common/ossl_helpers.h)
- [src/common/rand/rand.c](src/common/rand/rand.c)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This page describes the overall architecture of the liboqs library, explaining its main components, how they interact, and the design principles behind them. For specific details about the API usage, see [Core API](#2.1), and for building and configuration options, see [Building and Configuring](#3).

## High-Level Library Structure

liboqs is designed as a C library providing implementations of post-quantum cryptographic algorithms. It follows a modular architecture with clear separation between the public API, algorithm implementations, and common utilities.

```mermaid
graph TD
    subgraph "Public API Layer"
        API["OQS API"] --> KEM_API["KEM API<br>(Key Encapsulation)"]
        API --> SIG_API["SIG API<br>(Digital Signatures)"]
        API --> SIG_STFL_API["SIG_STFL API<br>(Stateful Signatures)"]
        API --> COMMON_API["Common Utilities API"]
    end
    
    subgraph "Algorithm Implementations"
        KEM_API --> KEM_IMPL["KEM Implementations"]
        SIG_API --> SIG_IMPL["Signature Implementations"]
        SIG_STFL_API --> SIG_STFL_IMPL["Stateful Signature Implementations"]
        
        KEM_IMPL --> KEM_ALGS["- ML-KEM (Kyber)<br>- BIKE<br>- Classic McEliece<br>- FrodoKEM<br>- HQC<br>- NTRU Prime"]
        SIG_IMPL --> SIG_ALGS["- ML-DSA (Dilithium)<br>- Falcon<br>- SPHINCS+<br>- MAYO<br>- CROSS<br>- SNOVA<br>- UOV"]
        SIG_STFL_IMPL --> SIG_STFL_ALGS["- XMSS<br>- LMS"]
    end
    
    subgraph "Common Utilities"
        COMMON_API --> MEM["Memory Management"]
        COMMON_API --> CPU["CPU Feature Detection"]
        COMMON_API --> RNG["Random Number Generation"]
        COMMON_API --> CRYPTO["Cryptographic Primitives"]
        
        CRYPTO --> AES["AES"]
        CRYPTO --> SHA2["SHA-2"]
        CRYPTO --> SHA3["SHA-3/SHAKE"]
    end
    
    subgraph "External Dependencies (Optional)"
        OPENSSL["OpenSSL"] -.-> AES
        OPENSSL -.-> SHA2
        OPENSSL -.-> SHA3
        OPENSSL -.-> RNG
        CUPQC["cuPQC (NVIDIA)"] -.-> KEM_IMPL
        LIBJADE["libjade"] -.-> KEM_IMPL
    end
```

Sources: [src/CMakeLists.txt:6-81](src/CMakeLists.txt:6-81), [CMakeLists.txt:20-142](CMakeLists.txt:20-142), [RELEASE.md:52-60](RELEASE.md:52-60)

## Object Model

The library is built around three main object types that encapsulate the cryptographic algorithms and provide a uniform interface.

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

Sources: [CMakeLists.txt:210-219](CMakeLists.txt:210-219), [src/kem/kem.h](src/kem/kem.h), [src/sig/sig.h](src/sig/sig.h), [src/sig_stfl/sig_stfl.h](src/sig_stfl/sig_stfl.h)

## Algorithm Implementation Strategy

liboqs uses a multi-layered implementation strategy to provide both portable reference implementations and optimized implementations for specific platforms. The library intelligently selects the most appropriate implementation at runtime based on available CPU features.

```mermaid
flowchart TD
    subgraph "Algorithm Implementation Strategy"
        ALG_API["Algorithm API"] --> ALG_REG["Algorithm Registry"]
        ALG_REG --> RUNTIME_SELECTION["Runtime Implementation Selection"]
        
        RUNTIME_SELECTION --> CPU_DETECT["CPU Feature Detection"]
        CPU_DETECT --> IMPL_CHOICE["Implementation Choice"]
        
        IMPL_CHOICE --> REF_IMPL["Reference/Clean<br>Implementation"]
        IMPL_CHOICE --> OPT_IMPL["Optimized<br>Implementations"]
        
        OPT_IMPL --> AVX2["AVX2<br>Implementation"]
        OPT_IMPL --> NEON["ARM NEON<br>Implementation"]
        OPT_IMPL --> GPGPU["cuPQC/CUDA<br>Implementation"]
        OPT_IMPL --> VERIFIED["libjade<br>Formally Verified"]
    end
    
    USER["Application"] --> ALG_API
```

Sources: [src/common/common.c:35-217](src/common/common.c:35-217), [.CMake/compiler_opts.cmake:1-100](/.CMake/compiler_opts.cmake:1-100)

## Memory Management

liboqs provides a unified memory management interface that handles platform-specific details and ensures secure memory operations for cryptographic material.

```mermaid
flowchart TD
    subgraph "Memory Management API"
        malloc["OQS_MEM_malloc()"] --> IMPL["Implementation<br>Selection"]
        calloc["OQS_MEM_calloc()"] --> IMPL
        strdup["OQS_MEM_strdup()"] --> IMPL
        free["OQS_MEM_insecure_free()"] --> IMPL
        
        secure_free["OQS_MEM_secure_free()"] --> CLEANSE["OQS_MEM_cleanse()"]
        CLEANSE --> free
        
        aligned_alloc["OQS_MEM_aligned_alloc()"] --> PLATFORM["Platform-specific<br>Implementation"]
        aligned_free["OQS_MEM_aligned_free()"] --> PLATFORM
        aligned_secure_free["OQS_MEM_aligned_secure_free()"] --> CLEANSE
        CLEANSE --> aligned_free
        
        IMPL --> BACKEND["Backend Selection"]
        BACKEND --> STD["Standard C<br>Library"]
        BACKEND --> OPENSSL["OpenSSL<br>CRYPTO_malloc()"]
    end
```

Sources: [src/common/common.h:185-280](src/common/common.h:185-280), [src/common/common.c:259-442](src/common/common.c:259-442)

## Build System Architecture

The library uses CMake for its build system, providing extensive configurability for different platforms, algorithm selections, and optimization levels.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        CMAKE["CMake"] --> ALG_SELECTION["Algorithm Selection"]
        CMAKE --> PLATFORM["Platform Detection<br>and Optimization"]
        CMAKE --> EXT_LIBS["External Library<br>Integration"]
        CMAKE --> BUILD_OPTS["Build Options"]
        
        ALG_SELECTION --> ENABLED["OQS_ENABLE_KEM_*<br>OQS_ENABLE_SIG_*<br>OQS_ENABLE_SIG_STFL_*"]
        ALG_SELECTION --> MINIMAL["OQS_MINIMAL_BUILD<br>Only build listed algorithms"]
        
        PLATFORM --> ARCH["Architecture Detection"]
        PLATFORM --> OPT["Optimization Settings<br>OQS_OPT_TARGET"]
        PLATFORM --> DIST["Distribution Build<br>OQS_DIST_BUILD"]
        
        ARCH --> ARCH_X86["x86_64"]
        ARCH --> ARCH_ARM["ARM64/ARM32"]
        ARCH --> ARCH_PPC["PowerPC"]
        ARCH --> ARCH_S390["s390x"]
        ARCH --> ARCH_LOONGARCH["LoongArch64"]
        ARCH --> ARCH_OTHER["Other (e.g., RISC-V)"]
        
        EXT_LIBS --> OPENSSL["OpenSSL<br>OQS_USE_OPENSSL"]
        EXT_LIBS --> CUPQC["cuPQC (NVIDIA)<br>OQS_USE_CUPQC"]
        EXT_LIBS --> LIBJADE["libjade<br>OQS_LIBJADE_BUILD"]
        
        BUILD_OPTS --> LIB_ONLY["OQS_BUILD_ONLY_LIB<br>Skip tests and examples"]
        BUILD_OPTS --> EMBEDDED["OQS_EMBEDDED_BUILD<br>For constrained environments"]
        BUILD_OPTS --> STRICT["OQS_STRICT_WARNINGS<br>Enable all compiler warnings"]
    end
    
    subgraph "Build Outputs"
        CMAKE --> LIB["liboqs Library<br>.a/.so/.dll"]
        CMAKE --> TESTS["Test Programs"]
        CMAKE --> EXAMPLES["Example Programs"]
        CMAKE --> DOCS["Documentation<br>(Doxygen)"]
        CMAKE --> PKG_CONFIG["Package Config Files<br>liboqs.pc<br>liboqsConfig.cmake"]
    end
```

Sources: [CMakeLists.txt:20-334](CMakeLists.txt:20-334), [.CMake/alg_support.cmake](/.CMake/alg_support.cmake), [src/CMakeLists.txt:149-203](src/CMakeLists.txt:149-203)

## Runtime CPU Feature Detection System

liboqs implements a sophisticated runtime detection system for CPU features, allowing it to choose the most efficient implementation available for the host CPU.

```mermaid
flowchart TD
    subgraph "CPU Feature Detection"
        INIT["OQS_init()"] --> DETECT["CPU Feature<br>Detection"]
        DETECT --> CPU_EXT["Detected CPU<br>Extensions"]
        
        CPU_EXT --> X86["x86_64 Extensions<br>- AVX/AVX2/AVX512<br>- AES-NI<br>- PCLMULQDQ/VPCLMULQDQ<br>- BMI1/BMI2<br>- ADX<br>- SSE/SSE2/SSE3"]
        
        CPU_EXT --> ARM["ARM Extensions<br>- NEON<br>- AES<br>- SHA2<br>- SHA3"]
        
        CPU_EXT --> OTHER["Other Architectures<br>- PowerPC<br>- s390x<br>- RISC-V<br>- LoongArch64"]
        
        HAS_EXT["OQS_CPU_has_extension()"] --> CPU_EXT
        
        subgraph "Optimized Implementation Selection"
            ALG_INIT["Algorithm Initialization"] --> HAS_EXT
            ALG_INIT --> SELECT["Select Implementation<br>Based on Available<br>CPU Features"]
            SELECT --> IMPL["Use Most<br>Optimized Available<br>Implementation"]
        end
    end
```

Sources: [src/common/common.c:34-241](src/common/common.c:34-241), [src/common/common.h:125-150](src/common/common.h:125-150), [CMakeLists.txt:68-142](CMakeLists.txt:68-142)

## Algorithm Registry System

The library's algorithm registry system allows applications to discover and instantiate available algorithms by name, handling the complexity of algorithm enablement and instantiation.

```mermaid
flowchart TD
    subgraph "Algorithm Registry"
        ALG_ID["Algorithm Identifiers<br>(e.g., ML-KEM-512)"] --> ALG_COUNT["OQS_KEM_alg_count()<br>OQS_SIG_alg_count()<br>OQS_SIG_STFL_alg_count()"]
        
        ALG_ID --> ALG_IDENTIFIER["OQS_KEM_alg_identifier()<br>OQS_SIG_alg_identifier()<br>OQS_SIG_STFL_alg_identifier()"]
        
        ALG_ID --> ALG_ENABLED["OQS_KEM_alg_is_enabled()<br>OQS_SIG_alg_is_enabled()<br>OQS_SIG_STFL_alg_is_enabled()"]
        
        ALG_ID --> ALG_NEW["OQS_KEM_new()<br>OQS_SIG_new()<br>OQS_SIG_STFL_new()"]
        
        ALG_NEW --> IMPL["Algorithm Implementation<br>Instantiation"]
        
        IMPL --> OBJ["Algorithm Object<br>(OQS_KEM, OQS_SIG, OQS_SIG_STFL)"]
        
        OBJ --> ALG_FREE["OQS_KEM_free()<br>OQS_SIG_free()<br>OQS_SIG_STFL_free()"]
        
        APP["Application"] --> ALG_ID
        APP --> OBJ
        APP --> ALG_FREE
    end
```

Sources: [src/kem/kem.c](src/kem/kem.c), [src/sig/sig.c](src/sig/sig.c), [src/sig_stfl/sig_stfl.c](src/sig_stfl/sig_stfl.c)

## Integration with External Libraries

liboqs can be configured to use external libraries for certain operations, providing flexibility and performance benefits.

| External Library | Purpose | Integration Points | Configuration Option |
|-----------------|---------|---------------------|----------------------|
| **OpenSSL** | Cryptographic primitives | AES, SHA-2, SHA-3, RNG | `OQS_USE_OPENSSL` |
| **cuPQC (NVIDIA)** | GPU-accelerated cryptography | ML-KEM implementations | `OQS_USE_CUPQC` |
| **libjade** | Formally verified implementations | ML-KEM implementations | `OQS_LIBJADE_BUILD` |

The OpenSSL integration is particularly extensive, with helper functions in `src/common/ossl_helpers.c` that provide a consistent interface to OpenSSL functionality. When enabled, liboqs can use OpenSSL for:

1. Cryptographic operations (AES, SHA2, SHA3)
2. Random number generation
3. Memory management functions
4. Thread management

The library can also be configured to dynamically load OpenSSL at runtime using the `OQS_DLOPEN_OPENSSL` option.

Sources: [CMakeLists.txt:183-209](CMakeLists.txt:183-209), [src/common/ossl_helpers.c:1-390](src/common/ossl_helpers.c:1-390), [src/common/rand/rand.c:32-128](src/common/rand/rand.c:32-128)

## Security Considerations

The library includes specific features to enhance security, particularly for handling sensitive cryptographic material.

```mermaid
flowchart TD
    subgraph "Security Features"
        MEM_SEC["Memory Security"] --> CLEANSE["OQS_MEM_cleanse()<br>Secure Memory Wiping"]
        MEM_SEC --> SECURE_FREE["OQS_MEM_secure_free()<br>Secure Memory Deallocation"]
        MEM_SEC --> ALIGNED_SECURE_FREE["OQS_MEM_aligned_secure_free()<br>Secure Aligned Memory Deallocation"]
        MEM_SEC --> CONSTANT["Constant-Time Operations<br>OQS_MEM_secure_bcmp()"]
        
        RNG["Random Number<br>Generation"] --> PLATFORM_RNG["Platform RNG<br>(e.g., /dev/urandom)"]
        RNG --> OPENSSL_RNG["OpenSSL RNG<br>(when enabled)"]
        RNG --> CUSTOM_RNG["Custom RNG<br>OQS_randombytes_custom_algorithm()"]
        
        CT["Constant-Time<br>Testing"] --> CT_BRANCHES["Branch<br>Testing"]
        CT --> CT_MEMORY["Memory Access<br>Testing"]
        
        THREAT_MODEL["Threat Model"] --> IN_SCOPE["In Scope:<br>- Timing-based side channels<br>- Secret-dependent branches<br>- Secret-dependent memory access"]
        THREAT_MODEL --> OUT_SCOPE["Out of Scope:<br>- Physical side channels<br>- CPU/hardware flaws<br>- Fault injection"]
    end
```

Sources: [src/common/common.h:214-280](src/common/common.h:214-280), [src/common/rand/rand.c:48-54](src/common/rand/rand.c:48-54), [SECURITY.md:19-32](SECURITY.md:19-32)

## Library Entry Points and API Flow

This diagram shows the typical flow of API calls when using liboqs, demonstrating how applications interact with the library.

```mermaid
sequenceDiagram
    participant App as Application
    participant API as liboqs API
    participant Alg as Algorithm Implementation
    participant Util as Common Utilities
    
    Note over App,Util: Library Initialization
    App->>API: OQS_init()
    API->>Util: CPU feature detection
    
    Note over App,Util: KEM Usage Example
    App->>API: OQS_KEM_new("ML-KEM-768")
    API->>Alg: Select and instantiate algorithm
    Alg-->>App: Return OQS_KEM object
    
    App->>API: OQS_KEM_keypair(kem, pk, sk)
    API->>Alg: Execute algorithm's keypair function
    Alg->>Util: Use RNG, CPU-optimized functions
    Util-->>Alg: Return results
    Alg-->>App: Return status
    
    App->>API: OQS_KEM_encaps(kem, ct, ss, pk)
    API->>Alg: Execute algorithm's encaps function
    Alg->>Util: Use RNG, CPU-optimized functions
    Util-->>Alg: Return results
    Alg-->>App: Return status
    
    App->>API: OQS_KEM_decaps(kem, ss, ct, sk)
    API->>Alg: Execute algorithm's decaps function
    Alg->>Util: Use CPU-optimized functions
    Util-->>Alg: Return results
    Alg-->>App: Return status
    
    App->>API: OQS_KEM_free(kem)
    API->>Util: Free memory
    
    Note over App,Util: Thread Cleanup (Optional)
    App->>API: OQS_thread_stop()
    API->>Util: Clean up thread resources
    
    Note over App,Util: Library Cleanup
    App->>API: OQS_destroy()
    API->>Util: Clean up global resources
```

Sources: [src/common/common.h:157-176](src/common/common.h:157-176), [src/kem/kem.h](src/kem/kem.h), [src/sig/sig.h](src/sig/sig.h)

## Algorithm Implementation Structure

Each supported algorithm in liboqs follows a consistent directory and file structure pattern, as shown below:

| Component | Directory Structure | Key Files | Purpose |
|-----------|---------------------|-----------|---------|
| **KEM Algorithms** | `src/kem/<algorithm_name>/` | `kem_<algorithm_name>.h`, `<algorithm_name>.c` | Algorithm-specific implementation |
| **Signature Algorithms** | `src/sig/<algorithm_name>/` | `sig_<algorithm_name>.h`, `<algorithm_name>.c` | Algorithm-specific implementation |
| **Stateful Signature Algorithms** | `src/sig_stfl/<algorithm_name>/` | `sig_stfl_<algorithm_name>.h`, `<algorithm_name>.c` | Algorithm-specific implementation |
| **Common Utilities** | `src/common/` | `common.h`, `common.c` | Shared utility functions |
| **Cryptographic Primitives** | `src/common/{aes,sha2,sha3}/` | Implementation files | Core cryptographic primitives |

For each algorithm, multiple implementation variants may exist (clean C, AVX2-optimized, ARM-optimized, etc.). The library selects the appropriate implementation based on CPU features and build configuration.

Sources: [src/CMakeLists.txt:6-81](src/CMakeLists.txt:6-81), [RELEASE.md:57-77](RELEASE.md:57-77)