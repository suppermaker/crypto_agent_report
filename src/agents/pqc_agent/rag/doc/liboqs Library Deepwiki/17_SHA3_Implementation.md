# SHA3 Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code-coverage.yml](.github/workflows/code-coverage.yml)
- [.github/workflows/commit-to-main.yml](.github/workflows/commit-to-main.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/weekly.yml](.github/workflows/weekly.yml)
- [CI.md](CI.md)
- [src/common/pqclean_shims/fips202.h](src/common/pqclean_shims/fips202.h)
- [src/common/sha3/ossl_sha3.c](src/common/sha3/ossl_sha3.c)
- [src/common/sha3/ossl_sha3x4.c](src/common/sha3/ossl_sha3x4.c)
- [src/sig/dilithium/sig_dilithium.h](src/sig/dilithium/sig_dilithium.h)

</details>



## Overview

This document describes the SHA3 cryptographic hash function implementations in the liboqs library. These implementations provide critical cryptographic primitives that many post-quantum cryptographic algorithms depend on for operations such as key derivation, randomization, and commitment schemes. The SHA3 implementation is part of the broader cryptographic primitives subsystem described in [Cryptographic Primitives](#2.6).

Sources: [src/common/sha3/ossl_sha3.c:1-10](), [src/common/pqclean_shims/fips202.h:1-10]()

## Architecture

The SHA3 implementation in liboqs provides a flexible and modular approach to cryptographic hash functions. It offers multiple implementation strategies for optimal performance across different platforms and integration requirements.

```mermaid
flowchart TD
    A["SHA3 Implementation"] --> B["OpenSSL Implementation"]
    A --> C["Native Implementation"]
    
    B --> D["Single Input Implementation"]
    B --> E["Vectorized (x4) Implementation"]
    
    C --> F["Reference Implementation"]
    C --> G["Optimized Implementation"]
    
    H["Cryptographic Algorithms"] --> A
    I["Test Framework"] --> A
    
    subgraph "API Functions"
        J["SHA3-256/384/512"]
        K["SHAKE-128/256"]
        L["Incremental Interfaces"]
    end
    
    A --> J
    A --> K
    A --> L
```

Sources: [src/common/sha3/ossl_sha3.c:10-38](), [src/common/sha3/ossl_sha3x4.c:5-16]()

## Implementation Variants

The liboqs library provides two main implementation variants for SHA3 functions:

1. **OpenSSL-based implementation**: When the library is built with OpenSSL support (`OQS_USE_SHA3_OPENSSL` defined), the implementation uses OpenSSL's SHA3 functions through a wrapper interface.
   
2. **Native implementation**: A portable C implementation for systems without OpenSSL or when OpenSSL integration is not desired.

Each variant provides both single-input and vectorized (x4) implementations to support different performance requirements.

```mermaid
flowchart TD
    subgraph "Implementation Selection"
        A["SHA3 Implementation"]
        A -->|"OQS_USE_SHA3_OPENSSL defined"| B["OpenSSL Implementation"]
        A -->|"OQS_USE_SHA3_OPENSSL not defined"| C["Native Implementation"]
    end
    
    subgraph "OpenSSL Implementation"
        B --> D["Single Input"]
        B --> E["Vectorized (x4)"]
        D --> F["OpenSSL EVP API"]
    end
    
    subgraph "Native Implementation"
        C --> G["Reference Code"]
        C --> H["Optimized Code"]
    end
    
    I["Callback Structure"] --> J["Runtime Selection"]
    J --> A
```

The implementation choice is made at compile time through CMake options, with the OpenSSL-based implementation being used when OpenSSL is available and enabled.

Sources: [src/common/sha3/ossl_sha3.c:10-33](), [src/common/sha3/ossl_sha3x4.c:5-16]()

## OpenSSL Integration

When using the OpenSSL implementation (`OQS_USE_SHA3_OPENSSL` defined), liboqs uses OpenSSL's EVP API to access the SHA3 functionality. This provides several benefits:

1. Leveraging optimized and well-tested SHA3 implementations
2. Potential hardware acceleration on supported platforms
3. FIPS-certified implementation when using a FIPS-compliant OpenSSL

The OpenSSL implementation uses helper functions to abstract the OpenSSL API:

- `do_hash()` - For standard hash functions (SHA3-256/384/512)
- `do_xof()` - For extendable output functions (SHAKE-128/256)

```mermaid
flowchart TD
    subgraph "OpenSSL Integration"
        A["liboqs SHA3 API"] --> B["OpenSSL Wrapper Layer"]
        B --> C["OpenSSL EVP API"]
        
        D["liboqs SHA3 Callback Structure"] -.-> A
        
        E["OQS_SHA3_shake128/256"] --> F["do_xof()"]
        G["OQS_SHA3_sha3_256/384/512"] --> H["do_hash()"]
        
        F --> I["EVP_DigestInit_ex"]
        F --> J["EVP_DigestUpdate"]
        F --> K["EVP_DigestFinalXOF"]
        
        H --> I
        H --> J
        H --> L["EVP_DigestFinal_ex"]
    end
```

Sources: [src/common/sha3/ossl_sha3.c:17-33](), [src/common/sha3/ossl_sha3.c:140-145](), [src/common/sha3/ossl_sha3.c:234-236]()

## Core SHA3 Functions

The SHA3 implementation provides the following core functions:

| Function | Description | Output Size (bytes) |
|----------|-------------|---------------------|
| SHA3-256 | SHA3 hash with 256-bit output | 32 |
| SHA3-384 | SHA3 hash with 384-bit output | 48 |
| SHA3-512 | SHA3 hash with 512-bit output | 64 |
| SHAKE-128 | Extendable output function with 128-bit security | Variable |
| SHAKE-256 | Extendable output function with 256-bit security | Variable |

Each function is available in both standard and incremental interfaces:

1. **Standard interface**: Processes the entire input at once
   - Example: `OQS_SHA3_shake256(output, outlen, input, inplen)`

2. **Incremental interface**: Allows processing input in chunks through init-absorb-finalize pattern
   - `OQS_SHA3_shake256_inc_init`
   - `OQS_SHA3_shake256_inc_absorb`
   - `OQS_SHA3_shake256_inc_finalize`
   - `OQS_SHA3_shake256_inc_squeeze` (for SHAKE functions)

Sources: [src/common/sha3/ossl_sha3.c:36-347](), [src/common/pqclean_shims/fips202.h:8-67]()

## Vectorized Implementation

To improve performance for algorithms that need to process multiple inputs in parallel, liboqs provides vectorized SHA3 implementations that can process four inputs simultaneously (x4 implementation).

```mermaid
flowchart TD
    subgraph "Vectorized SHA3 Implementation (x4)"
        A["SHA3_shake128_x4"] --> B["Process 4 inputs simultaneously"]
        C["SHA3_shake256_x4"] --> B
        
        D["Incremental API"] --> E["4 separate contexts"]
        E --> F["Synchronized operations"]
        
        G["x4 Context Structure"] --> H["4 separate EVP_MD_CTX objects"]
        G --> I["Shared state tracking"]
    end
    
    subgraph "Usage Example"
        J["ML-KEM/Kyber"] --> K["Process multiple polynomials"]
        K --> A
        K --> C
    end
```

The vectorized implementation in OpenSSL mode essentially maintains four separate context objects and processes them in parallel using the same operations. The API maintains a similar structure to the single-input version but accepts four inputs and outputs.

Sources: [src/common/sha3/ossl_sha3x4.c:17-23](), [src/common/sha3/ossl_sha3x4.c:139-145]()

## Callback Structure

The SHA3 implementation uses a callback structure to abstract the implementation details. This allows the library to switch between different implementations (OpenSSL, native, optimized) without changing the API. The callback structure `OQS_SHA3_callbacks` contains function pointers for all SHA3 operations.

```mermaid
flowchart TD
    subgraph "SHA3 Callback System"
        A["OQS_SHA3_callbacks structure"] --> B["Implementation-specific functions"]
        
        A --> C["SHA3-256/384/512 functions"]
        A --> D["SHAKE-128/256 functions"]
        A --> E["Incremental API functions"]
        
        F["OpenSSL Implementation"] --> G["sha3_default_callbacks"]
        H["Native Implementation"] --> I["native_sha3_default_callbacks"]
        
        G --> A
        I --> A
    end
    
    J["liboqs Public API"] --> A
    K["Post-Quantum Algorithms"] --> J
```

The callback structure is initialized with implementation-specific functions at library initialization time, and all SHA3 operations use this structure to call the actual implementation.

Sources: [src/common/sha3/ossl_sha3.c:307-347](), [src/common/sha3/ossl_sha3x4.c:259-278]()

## SHAKE-128 and SHAKE-256 Implementation

SHAKE-128 and SHAKE-256 are extendable output functions (XOFs) from the SHA3 family that allow variable-length output. These are particularly important for post-quantum cryptography where algorithms often need arbitrary-length pseudorandom bytes derived from a seed.

The implementation provides both single-operation and incremental interfaces:

### Single-operation interface:

```c
void OQS_SHA3_shake128(uint8_t *output, size_t outlen, const uint8_t *input, size_t inplen);
void OQS_SHA3_shake256(uint8_t *output, size_t outlen, const uint8_t *input, size_t inplen);
```

### Incremental interface:

```c
void OQS_SHA3_shake128_inc_init(OQS_SHA3_shake128_inc_ctx *state);
void OQS_SHA3_shake128_inc_absorb(OQS_SHA3_shake128_inc_ctx *state, const uint8_t *input, size_t inplen);
void OQS_SHA3_shake128_inc_finalize(OQS_SHA3_shake128_inc_ctx *state);
void OQS_SHA3_shake128_inc_squeeze(uint8_t *output, size_t outlen, OQS_SHA3_shake128_inc_ctx *state);
```

One notable implementation detail is the workaround for older OpenSSL versions (before 3.3.0) that don't support multiple squeeze operations from a single context. The implementation uses context cloning and temporary buffers to work around this limitation.

Sources: [src/common/sha3/ossl_sha3.c:140-305](), [src/common/pqclean_shims/fips202.h:38-67]()

## Integration with Post-Quantum Algorithms

The SHA3 implementation is used extensively by post-quantum cryptographic algorithms in liboqs. For example:

1. **ML-KEM (Kyber)** uses SHAKE-128 and SHAKE-256 for pseudorandom generation and key derivation
2. **ML-DSA (Dilithium)** uses SHAKE-128, SHAKE-256, and SHA3-256 for various operations
3. **SPHINCS+** uses SHA3-256 for hash-based signatures

The SHAKE functions are particularly important because they provide arbitrary-length output, which is frequently needed in these algorithms.

For performance-critical algorithms, the vectorized (x4) implementations are used to process multiple inputs in parallel, significantly improving performance.

Sources: [src/sig/dilithium/sig_dilithium.h:1-47]()

## Performance Considerations

The SHA3 implementation in liboqs is designed with performance in mind:

1. **OpenSSL integration**: When available, uses OpenSSL's optimized implementation, which may include hardware acceleration
2. **Vectorized implementation**: Processes four inputs in parallel for improved throughput
3. **Incremental API**: Allows processing large inputs in chunks to manage memory usage

For OpenSSL versions 3.3.0 and newer, the implementation takes advantage of the `EVP_DigestSqueeze` function for more efficient SHAKE operations with multiple outputs. For older versions, a compatibility layer is implemented.

```mermaid
flowchart TD
    subgraph "OpenSSL Version Handling"
        A["SHA3_shake128/256_inc_squeeze"] --> B{"OpenSSL >= 3.3.0?"}
        B -->|"Yes"| C["Use EVP_DigestSqueeze"]
        B -->|"No"| D["Use compatibility layer"]
        
        D --> E["Clone context"]
        E --> F["Generate full output"]
        F --> G["Extract needed portion"]
    end
    
    subgraph "Performance Optimizations"
        H["Vectorized (x4) Implementation"] --> I["4x throughput for parallel operations"]
        J["OpenSSL Hardware Acceleration"] --> K["Platform-specific optimizations"]
        L["Incremental API"] --> M["Memory-efficient processing"]
    end
```

Sources: [src/common/sha3/ossl_sha3.c:189-209](), [src/common/sha3/ossl_sha3.c:263-284](), [src/common/sha3/ossl_sha3x4.c:184-224]()

## PQClean Shims

To facilitate the integration of algorithms from PQClean (a repository of clean reference implementations of post-quantum cryptography), liboqs provides shim functions that map PQClean's FIPS202 (SHA3) function names to the liboqs SHA3 API. This allows PQClean code to be used with minimal modifications.

```mermaid
flowchart TD
    subgraph "PQClean Integration"
        A["PQClean Algorithm Code"] --> B["fips202.h Shims"]
        B --> C["liboqs SHA3 API"]
        
        D["shake128/256"] -.-> E["OQS_SHA3_shake128/256"]
        F["sha3_256/384/512"] -.-> G["OQS_SHA3_sha3_256/384/512"]
        
        H["Incremental API Names"] -.-> I["liboqs Incremental API"]
    end
    
    J["Post-Quantum Algorithms"] --> A
    C --> K["Implementation Variants"]
```

This approach allows liboqs to use optimized SHA3 implementations while maintaining compatibility with reference implementations from PQClean.

Sources: [src/common/pqclean_shims/fips202.h:1-69]()

## Summary

The SHA3 implementation in liboqs provides a comprehensive, flexible, and performance-oriented solution for SHA3 cryptographic primitives. It supports multiple implementation strategies, offers both standard and incremental interfaces, and includes vectorized versions for improved performance. The implementation is designed to work efficiently across different platforms and can leverage OpenSSL when available.

The SHA3 functions serve as critical building blocks for many post-quantum cryptographic algorithms implemented in liboqs, providing essential cryptographic primitives with the security properties required for these advanced cryptographic systems.