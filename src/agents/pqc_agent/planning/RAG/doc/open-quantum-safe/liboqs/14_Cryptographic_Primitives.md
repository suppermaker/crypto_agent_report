# Cryptographic Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/aes/aes.c](src/common/aes/aes.c)
- [src/common/aes/aes128_armv8.c](src/common/aes/aes128_armv8.c)
- [src/common/aes/aes128_ni.c](src/common/aes/aes128_ni.c)
- [src/common/aes/aes256_armv8.c](src/common/aes/aes256_armv8.c)
- [src/common/aes/aes256_ni.c](src/common/aes/aes256_ni.c)
- [src/common/aes/aes_c.c](src/common/aes/aes_c.c)
- [src/common/aes/aes_local.h](src/common/aes/aes_local.h)
- [src/common/aes/aes_ossl.c](src/common/aes/aes_ossl.c)
- [src/common/pqclean_shims/fips202.h](src/common/pqclean_shims/fips202.h)
- [src/common/pqclean_shims/sha2.h](src/common/pqclean_shims/sha2.h)
- [src/common/sha2/sha2_ossl.c](src/common/sha2/sha2_ossl.c)
- [src/sig/dilithium/sig_dilithium.h](src/sig/dilithium/sig_dilithium.h)
- [tests/test_hash.c](tests/test_hash.c)

</details>



The Cryptographic Primitives module in liboqs provides the fundamental building blocks for post-quantum cryptographic operations. This module implements essential cryptographic operations including symmetric encryption (AES), and cryptographic hash functions (SHA2 and SHA3), which serve as foundational components for the higher-level key encapsulation mechanisms (KEMs) and digital signature schemes.

This page provides an overview of the cryptographic primitives system. For detailed information about specific primitives, see the dedicated pages for [AES Implementation](#2.6.1), [SHA2 Implementation](#2.6.2), and [SHA3 Implementation](#2.6.3).

## Architecture Overview

The cryptographic primitives in liboqs follow a callback-based design pattern that allows for flexible implementation selection based on platform capabilities and build configurations.

Diagram: Cryptographic Primitives Architecture
```mermaid
flowchart TD
    subgraph "OQS_Cryptographic_Primitives"
        API["Public API Functions<br/>OQS_AES_*, OQS_SHA2_*, OQS_SHA3_*"] --> Callbacks["Implementation Callbacks<br/>OQS_AES_callbacks, OQS_SHA2_callbacks"]
        Callbacks --> DefaultImpl["Default Implementations<br/>aes_default_callbacks, sha2_default_callbacks"]
        
        DefaultImpl --> CSoftware["C Software Implementation<br/>aes_c.c, sha2_c.c, sha3_c.c"]
        DefaultImpl --> OpenSSL["OpenSSL-based Implementation<br/>aes_ossl.c, sha2_ossl.c"]
        
        Callbacks --> OptimizedImpl["Optimized Implementations"]
        OptimizedImpl --> AESNI["AES-NI (x86_64)<br/>aes128_ni.c, aes256_ni.c"]
        OptimizedImpl --> ARMCrypto["ARMv8 Crypto Extensions<br/>aes128_armv8.c, aes256_armv8.c"]
    end
    
    subgraph "Higher_Level_Algorithms"
        KEM["Key Encapsulation Mechanisms<br/>(OQS_KEM)"]
        SIG["Digital Signature Schemes<br/>(OQS_SIG)"]
        SIG_STFL["Stateful Signature Schemes<br/>(OQS_SIG_STFL)"]
    end
    
    API -.-> KEM
    API -.-> SIG
    API -.-> SIG_STFL
```

Sources: [src/common/aes/aes.c:12-16](), [src/common/aes/aes_local.h:55](), [src/common/sha2/sha2_ossl.c:156-176]()

The architecture provides several key features:

1. **Consistent Public API**: Applications interact with a stable API regardless of the underlying implementation.
2. **Runtime Implementation Selection**: The system can select or switch implementations at runtime through callback structures.
3. **Platform Optimizations**: Specialized implementations leverage hardware acceleration where available (AES-NI, ARMv8 crypto extensions).
4. **Fallback Mechanisms**: When optimized implementations aren't available, the system falls back to portable C implementations.

## Implementation Callback System

All cryptographic primitives in liboqs use a callback-based approach that enables runtime selection of the most appropriate implementation.

Diagram: Callback System Structure
```mermaid
classDiagram
    class OQS_API_Function {
        +Function signature
        +Calls implementation via callback
    }
    
    class OQS_AES_callbacks {
        +AES128_ECB_load_schedule()
        +AES128_ECB_enc()
        +AES128_ECB_enc_sch()
        +AES128_free_schedule()
        +AES128_CTR_inc_init()
        +AES128_CTR_inc_iv()
        +AES128_CTR_inc_ivu64()
        +AES128_CTR_inc_stream_iv()
        +AES256_ECB_load_schedule()
        +AES256_ECB_enc()
        +AES256_ECB_enc_sch()
        +AES256_free_schedule()
        +AES256_CTR_inc_init()
        +AES256_CTR_inc_iv()
        +AES256_CTR_inc_ivu64()
        +AES256_CTR_inc_stream_iv()
        +AES256_CTR_inc_stream_blks()
    }
    
    class OQS_SHA2_callbacks {
        +SHA2_sha256()
        +SHA2_sha256_inc_init()
        +SHA2_sha256_inc_ctx_clone()
        +SHA2_sha256_inc()
        +SHA2_sha256_inc_blocks()
        +SHA2_sha256_inc_finalize()
        +SHA2_sha256_inc_ctx_release()
        +SHA2_sha384()
        +SHA2_sha384_inc_init()
        +SHA2_sha384_inc_ctx_clone()
        +SHA2_sha384_inc_blocks()
        +SHA2_sha384_inc_finalize()
        +SHA2_sha384_inc_ctx_release()
        +SHA2_sha512()
        +SHA2_sha512_inc_init()
        +SHA2_sha512_inc_ctx_clone()
        +SHA2_sha512_inc_blocks()
        +SHA2_sha512_inc_finalize()
        +SHA2_sha512_inc_ctx_release()
    }
    
    class Implementation {
        +Platform-specific implementation
        +Generic C implementation
        +OpenSSL-based implementation
    }
    
    OQS_API_Function --> OQS_AES_callbacks : uses
    OQS_API_Function --> OQS_SHA2_callbacks : uses
    OQS_AES_callbacks --> Implementation : points to
    OQS_SHA2_callbacks --> Implementation : points to
```

Sources: [src/common/aes/aes.c:12-16](), [src/common/aes/aes_ossl.c:228-246](), [src/common/sha2/sha2_ossl.c:156-176]()

For example, the AES implementation uses a callback structure (`OQS_AES_callbacks`) that contains function pointers to the actual implementation functions. The default callbacks point to either C implementations or OpenSSL implementations (if enabled), but these can be overridden at runtime to use hardware-accelerated implementations:

```c
static struct OQS_AES_callbacks *callbacks = &aes_default_callbacks;

OQS_API void OQS_AES_set_callbacks(struct OQS_AES_callbacks *new_callbacks) {
    callbacks = new_callbacks;
}
```

This design allows for seamless switching between different implementations without changing the API.

## AES Implementation

The AES module provides implementations of AES-128 and AES-256 in Electronic Codebook (ECB) and Counter (CTR) modes.

### Key Features

- Multiple implementation variants optimized for different platforms:
  - Portable C implementation (based on BearSSL) in [src/common/aes/aes_c.c]()
  - x86_64 implementation using AES-NI instructions in [src/common/aes/aes128_ni.c]() and [src/common/aes/aes256_ni.c]()
  - ARMv8 implementation using crypto extensions in [src/common/aes/aes128_armv8.c]() and [src/common/aes/aes256_armv8.c]()
  - OpenSSL-based implementation in [src/common/aes/aes_ossl.c]() (when built with OpenSSL support)
- Support for both AES-128 and AES-256
- Support for ECB and CTR modes
- Incremental encryption API for streaming use cases

### AES Function Flow

Diagram: AES Implementation Structure
```mermaid
flowchart TD
    subgraph "OQS_AES_API_Functions"
        A1["OQS_AES128_ECB_load_schedule()"]
        A2["OQS_AES128_ECB_enc_sch()"]
        A3["OQS_AES128_ECB_enc()"]
        A4["OQS_AES128_CTR_inc_init()"]
        A5["OQS_AES128_CTR_inc_iv()"]
        A6["OQS_AES128_CTR_inc_stream_iv()"]
        A7["OQS_AES256_ECB_load_schedule()"]
        A8["OQS_AES256_ECB_enc_sch()"]
        A9["OQS_AES256_CTR_inc_stream_blks()"]
    end
    
    subgraph "OQS_AES_Callback_Structure"
        B["OQS_AES_callbacks struct"]
    end
    
    subgraph "OQS_AES_Implementations"
        C1["C Implementation<br/>oqs_aes128_load_schedule_c()<br/>oqs_aes128_ecb_enc_sch_c()<br/>oqs_aes256_ctr_enc_sch_c()"]
        C2["OpenSSL Implementation<br/>AES128_ECB_load_schedule()<br/>AES128_ECB_enc_sch()<br/>AES256_CTR_inc_stream_blks()"]
        C3["AES-NI Implementation<br/>oqs_aes128_load_schedule_ni()<br/>oqs_aes128_ecb_enc_sch_ni()<br/>oqs_aes256_ctr_enc_sch_ni()"]
        C4["ARMv8 Implementation<br/>oqs_aes128_load_schedule_no_bitslice()<br/>oqs_aes128_ecb_enc_sch_armv8()<br/>oqs_aes256_ctr_enc_sch_armv8()"]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    A5 --> B
    A6 --> B
    A7 --> B
    A8 --> B
    A9 --> B
    
    B --> C1
    B --> C2
    B --> C3
    B --> C4
```

Sources: [src/common/aes/aes.c:18-84](), [src/common/aes/aes_local.h:5-54](), [src/common/aes/aes_c.c:678-843]()

The AES API functions act as thin wrappers that call the appropriate implementation through the callback structure. For example, the `OQS_AES128_ECB_enc_sch()` function is implemented as:

```c
void OQS_AES128_ECB_enc_sch(const uint8_t *plaintext, const size_t plaintext_len, const void *schedule, uint8_t *ciphertext) {
    callbacks->AES128_ECB_enc_sch(plaintext, plaintext_len, schedule, ciphertext);
}
```

This design allows for easy switching between implementations and provides a clean separation between the API and the implementation details. The actual implementation is determined by which function the callback points to.

## SHA2 Implementation

The SHA2 module provides cryptographic hash functions for SHA-256, SHA-384, and SHA-512, with both single-shot and incremental APIs.

### Key Features

- Support for SHA-256, SHA-384, and SHA-512
- Single-shot hashing for simple use cases
- Incremental hashing API for streaming use cases
- Integration with OpenSSL when available through [src/common/sha2/sha2_ossl.c]()
- Context cloning for complex hash computations
- Callback-based implementation selection

### SHA2 API Structure

Diagram: SHA2 API and Context Structure
```mermaid
classDiagram
    class OQS_SHA2_Single_shot_API {
        +OQS_SHA2_sha256(uint8_t *output, const uint8_t *input, size_t inplen)
        +OQS_SHA2_sha384(uint8_t *output, const uint8_t *input, size_t inplen)
        +OQS_SHA2_sha512(uint8_t *output, const uint8_t *input, size_t inplen)
    }
    
    class OQS_SHA2_Incremental_API {
        +OQS_SHA2_sha256_inc_init(OQS_SHA2_sha256_ctx *state)
        +OQS_SHA2_sha256_inc(OQS_SHA2_sha256_ctx *state, const uint8_t *in, size_t len)
        +OQS_SHA2_sha256_inc_blocks(OQS_SHA2_sha256_ctx *state, const uint8_t *in, size_t inblocks)
        +OQS_SHA2_sha256_inc_finalize(uint8_t *out, OQS_SHA2_sha256_ctx *state, const uint8_t *in, size_t inlen)
        +OQS_SHA2_sha256_inc_ctx_clone(OQS_SHA2_sha256_ctx *dest, const OQS_SHA2_sha256_ctx *src)
        +OQS_SHA2_sha256_inc_ctx_release(OQS_SHA2_sha256_ctx *state)
        +Similar functions for sha384 and sha512
    }
    
    class OQS_SHA2_Context_Structures {
        +OQS_SHA2_sha256_ctx {void *ctx}
        +OQS_SHA2_sha384_ctx {void *ctx}
        +OQS_SHA2_sha512_ctx {void *ctx}
    }
    
    class OQS_SHA2_callbacks {
        +SHA2_sha256()
        +SHA2_sha256_inc_init()
        +SHA2_sha256_inc_ctx_clone()
        +SHA2_sha256_inc()
        +SHA2_sha256_inc_blocks()
        +SHA2_sha256_inc_finalize()
        +SHA2_sha256_inc_ctx_release()
        +Similar functions for sha384 and sha512
    }
    
    OQS_SHA2_Single_shot_API --> OQS_SHA2_callbacks : uses
    OQS_SHA2_Incremental_API --> OQS_SHA2_callbacks : uses
    OQS_SHA2_callbacks --> OQS_SHA2_Context_Structures : operates on
```

Sources: [src/common/sha2/sha2_ossl.c:27-246](), [src/common/pqclean_shims/sha2.h:8-31](), [tests/test_hash.c:265-277]()

The SHA2 module follows a similar callback-based design as the AES module, allowing for different implementations to be selected at runtime:

```c
extern struct OQS_SHA2_callbacks sha2_default_callbacks;

static void override_SHA2_sha256_inc_init(OQS_SHA2_sha256_ctx *state) {
    sha2_callback_called = true;
    sha2_default_callbacks.SHA2_sha256_inc_init(state);
}

// Example of setting callbacks
struct OQS_SHA2_callbacks sha2_callbacks = sha2_default_callbacks;
sha2_callbacks.SHA2_sha256_inc_init = override_SHA2_sha256_inc_init;
OQS_SHA2_set_callbacks(&sha2_callbacks);
```

The default implementation uses OpenSSL when available (controlled by the `OQS_USE_SHA2_OPENSSL` define), with a fallback to a C implementation.

## SHA3 Implementation

The SHA3 module provides cryptographic hash functions for SHA3-256, SHA3-384, SHA3-512, and SHAKE-128/256 extensible output functions.

### Key Features

- Support for SHA3-256, SHA3-384, and SHA3-512 hash functions
- Support for SHAKE-128 and SHAKE-256 extensible output functions
- Single-shot and incremental APIs
- Integration with FIPS 202 standard implementation
- PQClean compatibility shims for algorithm implementations

### SHA3 Components

Diagram: SHA3 API and FIPS202 Compatibility
```mermaid
flowchart TD
    subgraph "OQS_SHA3_API"
        A1["OQS_SHA3_sha3_256()"]
        A2["OQS_SHA3_sha3_384()"]
        A3["OQS_SHA3_sha3_512()"]
        A4["OQS_SHA3_shake128()"]
        A5["OQS_SHA3_shake256()"]
    end
    
    subgraph "OQS_SHA3_Incremental_API"
        B1["OQS_SHA3_sha3_256_inc_init()"]
        B2["OQS_SHA3_sha3_256_inc_absorb()"]
        B3["OQS_SHA3_sha3_256_inc_finalize()"]
        B4["OQS_SHA3_shake128_inc_init()"]
        B5["OQS_SHA3_shake128_inc_absorb()"]
        B6["OQS_SHA3_shake128_inc_finalize()"]
        B7["OQS_SHA3_shake128_inc_squeeze()"]
        B8["OQS_SHA3_shake128_inc_ctx_clone()"]
        B9["OQS_SHA3_shake128_inc_ctx_release()"]
    end
    
    subgraph "PQClean_FIPS202_Shims"
        C1["sha3_256() -> OQS_SHA3_sha3_256()"]
        C2["sha3_384() -> OQS_SHA3_sha3_384()"]
        C3["sha3_512() -> OQS_SHA3_sha3_512()"]
        C4["shake128() -> OQS_SHA3_shake128()"]
        C5["shake256() -> OQS_SHA3_shake256()"]
        C6["shake128_absorb_once() -> OQS_SHA3_shake128_absorb_once()"]
        C7["shake256_absorb_once() -> OQS_SHA3_shake256_absorb_once()"]
        C8["shake128_squeezeblocks() -> OQS_SHA3_shake128_inc_squeeze()"]
    end
    
    A1 --> C1
    A2 --> C2
    A3 --> C3
    A4 --> C4
    A5 --> C5
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    B4 --> C4
    B5 --> C4
    B6 --> C4
    B7 --> C8
```

Sources: [src/common/pqclean_shims/fips202.h:8-68](), [tests/test_hash.c:304-309]()

The SHA3 implementation includes both standard hash functions (SHA3-256, SHA3-384, SHA3-512) and extensible output functions (SHAKE-128, SHAKE-256). The PQClean shims in [src/common/pqclean_shims/fips202.h]() provide a compatibility layer with the FIPS 202 standard naming conventions:

```c
#define SHAKE128_RATE OQS_SHA3_SHAKE128_RATE
#define shake128 OQS_SHA3_shake128

#define SHAKE256_RATE OQS_SHA3_SHAKE256_RATE
#define shake256 OQS_SHA3_shake256

#define SHA3_256_RATE OQS_SHA3_SHA3_256_RATE
#define sha3_256 OQS_SHA3_sha3_256
#define sha3_256_inc_init OQS_SHA3_sha3_256_inc_init
#define sha3_256_inc_absorb OQS_SHA3_sha3_256_inc_absorb
#define sha3_256_inc_finalize OQS_SHA3_sha3_256_inc_finalize
```

This allows algorithm implementations from PQClean to use the familiar FIPS 202 function names while actually calling the liboqs SHA3 functions.

## Common Implementation Pattern

All cryptographic primitives in liboqs follow a common design pattern that enables flexibility, performance optimization, and portability.

Diagram: Cryptographic Primitives Execution Flow
```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "OQS_API_Layer"
    participant Callbacks as "OQS_*_callbacks"
    participant Platform as "Platform_Optimized_Implementation"
    participant OpenSSL as "OpenSSL_Implementation"
    participant Fallback as "Generic_C_Implementation"
    
    App->>API: Call OQS_AES_* or OQS_SHA*_* function
    API->>Callbacks: Dispatch via callback pointer
    
    alt CPU has AES-NI or ARMv8 crypto
        Callbacks->>Platform: Use hardware-accelerated version
        Platform->>Callbacks: Return result
    else OpenSSL available
        Callbacks->>OpenSSL: Use OpenSSL implementation
        OpenSSL->>Callbacks: Return result
    else No hardware acceleration
        Callbacks->>Fallback: Use generic C implementation
        Fallback->>Callbacks: Return result
    end
    
    Callbacks->>API: Return result
    API->>App: Return result to application
```

Sources: [src/common/aes/aes.c:12-16](), [src/common/aes/aes_ossl.c:228-246](), [src/common/sha2/sha2_ossl.c:156-176]()

This pattern enables liboqs to provide a consistent API while leveraging platform-specific optimizations where available. The implementation selection can happen at:

1. **Compile time**: Through CMake options like `OQS_USE_OPENSSL` that determine which implementations are included
2. **Runtime**: Through callback switching functions like `OQS_AES_set_callbacks()` and `OQS_SHA2_set_callbacks()`

For example, the AES implementation selection works as follows:

```c
// Default to C implementation
static struct OQS_AES_callbacks *callbacks = &aes_default_callbacks;

// API to switch implementations at runtime
OQS_API void OQS_AES_set_callbacks(struct OQS_AES_callbacks *new_callbacks) {
    callbacks = new_callbacks;
}

// API function that dispatches to the selected implementation
void OQS_AES128_ECB_enc(const uint8_t *plaintext, const size_t plaintext_len, 
                        const uint8_t *key, uint8_t *ciphertext) {
    callbacks->AES128_ECB_enc(plaintext, plaintext_len, key, ciphertext);
}
```

This design provides flexibility for different deployment scenarios, from high-performance servers to resource-constrained embedded devices.

## Usage in Post-Quantum Algorithms

The cryptographic primitives are essential building blocks for the post-quantum cryptographic algorithms implemented in liboqs. For example:

1. **ML-KEM (Kyber)** uses SHA3/SHAKE for key derivation and pseudorandom generation
2. **ML-DSA (Dilithium)** uses SHA-256 and AES-256 for various operations
3. **SPHINCS+** heavily relies on hash functions (SHA2 or SHA3/SHAKE) for its construction

This modular approach allows algorithm implementers to focus on the higher-level aspects of the cryptographic schemes while leveraging optimized implementations of the underlying primitives.

## Customization and Extension

Applications can customize the cryptographic primitives in liboqs in several ways:

1. **Implementation Selection**: Functions like `OQS_AES_set_callbacks()` allow switching implementations at runtime
2. **Custom Implementations**: Applications can provide their own implementations of the cryptographic primitives
3. **Build Configuration**: CMake options control which implementations are included in the build

This flexibility allows liboqs to adapt to different environments, from high-performance servers to resource-constrained embedded devices.

Sources: [src/common/aes/aes.c:14-16]()

## Summary

The Cryptographic Primitives module in liboqs provides essential building blocks for post-quantum cryptography:

| Primitive | Implementations | Key Features |
|-----------|----------------|--------------|
| AES | C, OpenSSL, AES-NI, ARMv8 | ECB and CTR modes, 128/256-bit keys |
| SHA2 | OpenSSL, C | SHA-256, SHA-384, SHA-512, incremental API |
| SHA3 | C | SHA3-256/384/512, SHAKE-128/256, incremental API |

The modular, callback-based design enables optimal performance across different platforms while maintaining a consistent API, making liboqs suitable for a wide range of applications, from high-performance servers to embedded devices.