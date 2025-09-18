# Common Utilities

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
- [src/common/common.c](src/common/common.c)
- [src/common/common.h](src/common/common.h)
- [src/common/ossl_functions.h](src/common/ossl_functions.h)
- [src/common/ossl_helpers.c](src/common/ossl_helpers.c)
- [src/common/ossl_helpers.h](src/common/ossl_helpers.h)
- [src/common/sha2/sha2_ossl.c](src/common/sha2/sha2_ossl.c)

</details>



The Common Utilities module in liboqs provides essential functionality used throughout the library, including memory management, CPU feature detection, and cryptographic primitives. This page documents the core utility functions that form the foundation of liboqs operations.

For information about specific cryptographic primitives like AES, SHA2, and SHA3, see [Cryptographic Primitives](#2.6).

## Overview

The Common Utilities module provides several key capabilities:

1. Memory management functions for secure and insecure memory operations
2. CPU feature detection for optimized implementations
3. Library initialization and cleanup
4. Constant-time comparison operations
5. OpenSSL integration helpers (when built with OpenSSL support)

```mermaid
flowchart TD
    subgraph "Common Utilities"
        A["Memory Management"] --> A1["Secure Memory"]
        A --> A2["Aligned Memory"]
        A --> A3["Standard Memory"]
        
        B["CPU Feature Detection"] --> B1["Architecture Detection"]
        B --> B2["Instruction Set Extensions"]
        
        C["Library Lifecycle"] --> C1["Initialization"]
        C --> C2["Cleanup"]
        
        D["Security Operations"] --> D1["Constant-time Comparison"]
        D --> D2["Memory Cleansing"]
        
        E["OpenSSL Integration"] --> E1["Cryptographic Primitives"]
        E --> E2["Thread Management"]
    end
```

Sources: [src/common/common.h:1-286](), [src/common/common.c:1-443]()

## Memory Management

The memory management utilities provide functions for allocating, freeing, and cleansing memory with different security guarantees.

### Secure Memory Operations

Secure memory operations ensure that sensitive data is properly handled:

```mermaid
flowchart LR
    A["OQS_MEM_cleanse"] --> B["Zero out memory"]
    C["OQS_MEM_secure_free"] --> D["Cleanse then free"]
    E["OQS_MEM_secure_bcmp"] --> F["Constant-time comparison"]
```

- `OQS_MEM_cleanse`: Zeros out memory in a way that prevents compiler optimization from removing the operation
- `OQS_MEM_secure_free`: Zeros out memory before freeing it
- `OQS_MEM_secure_bcmp`: Performs constant-time memory comparison to prevent timing attacks

Sources: [src/common/common.h:214-248](), [src/common/common.c:259-299]()

### Memory Allocation Functions

The library provides a unified interface for memory operations:

| Function | Purpose | Security Level |
|----------|---------|----------------|
| `OQS_MEM_malloc` | Allocate memory | Standard |
| `OQS_MEM_calloc` | Allocate and zero memory | Standard |
| `OQS_MEM_strdup` | Duplicate a string | Standard |
| `OQS_MEM_insecure_free` | Free memory | Standard |
| `OQS_MEM_secure_free` | Zero and free memory | Secure |
| `OQS_MEM_aligned_alloc` | Allocate aligned memory | Standard |
| `OQS_MEM_aligned_free` | Free aligned memory | Standard |
| `OQS_MEM_aligned_secure_free` | Zero and free aligned memory | Secure |

When built with OpenSSL support, these functions use OpenSSL's memory management functions; otherwise, they use the standard C library functions.

```mermaid
flowchart TD
    A["Memory Allocation Request"] --> B{"OQS_USE_OPENSSL defined?"}
    B -->|Yes| C["Use OpenSSL memory functions"]
    B -->|No| D["Use standard C library functions"]
    C --> E["Return memory pointer"]
    D --> E
```

Sources: [src/common/common.h:184-280](), [src/common/common.c:294-442]()

## CPU Feature Detection

The library includes a CPU feature detection system that identifies available CPU extensions at runtime, enabling optimized implementations to be selected.

### Supported CPU Extensions

```mermaid
classDiagram
    class OQS_CPU_EXT {
        <<enumeration>>
        OQS_CPU_EXT_INIT
        OQS_CPU_EXT_ADX
        OQS_CPU_EXT_AES
        OQS_CPU_EXT_AVX
        OQS_CPU_EXT_AVX2
        OQS_CPU_EXT_AVX512
        OQS_CPU_EXT_BMI1
        OQS_CPU_EXT_BMI2
        OQS_CPU_EXT_PCLMULQDQ
        OQS_CPU_EXT_VPCLMULQDQ
        OQS_CPU_EXT_POPCNT
        OQS_CPU_EXT_SSE
        OQS_CPU_EXT_SSE2
        OQS_CPU_EXT_SSE3
        OQS_CPU_EXT_ARM_AES
        OQS_CPU_EXT_ARM_SHA2
        OQS_CPU_EXT_ARM_SHA3
        OQS_CPU_EXT_ARM_NEON
        OQS_CPU_EXT_COUNT
    }
```

The CPU feature detection is implemented differently for each supported architecture:

- x86_64: Uses CPUID instruction to detect features like AES, AVX, AVX2, etc.
- ARM64: Uses platform-specific methods (getauxval on Linux, sysctlbyname on macOS, etc.)
- Other architectures: Limited feature detection

Sources: [src/common/common.h:125-150](), [src/common/common.c:34-217]()

### Detection Process

```mermaid
flowchart TD
    A["OQS_CPU_has_extension"] --> B{"Already initialized?"}
    B -->|No| C["set_available_cpu_extensions"]
    B -->|Yes| D["Return cached result"]
    C --> E{"Which architecture?"}
    E -->|x86_64| F["Detect using CPUID"]
    E -->|ARM64| G["Detect using platform API"]
    E -->|Other| H["Limited detection"]
    F --> I["Store results in cpu_ext_data"]
    G --> I
    H --> I
    I --> D
```

The detection is performed once at initialization and the results are cached for future queries.

Sources: [src/common/common.c:42-235]()

## Library Lifecycle Management

The library provides functions for initialization and cleanup:

- `OQS_init`: Initializes the library, including CPU feature detection
- `OQS_destroy`: Cleans up resources used by the library
- `OQS_thread_stop`: Stops OpenSSL threads (when built with OpenSSL support)
- `OQS_version`: Returns the library version string

```mermaid
sequenceDiagram
    participant App as Application
    participant OQS as liboqs
    participant CPU as CPU Detection
    participant OpenSSL as OpenSSL (optional)
    
    App->>OQS: OQS_init()
    OQS->>CPU: OQS_CPU_has_extension(OQS_CPU_EXT_INIT)
    CPU-->>OQS: CPU features detected
    
    Note over App,OQS: Application uses liboqs
    
    App->>OQS: OQS_thread_stop()
    alt OQS_USE_OPENSSL defined
        OQS->>OpenSSL: OPENSSL_thread_stop()
    end
    
    App->>OQS: OQS_destroy()
    alt OQS_USE_OPENSSL defined
        OQS->>OpenSSL: Clean up OpenSSL objects
    end
```

Sources: [src/common/common.h:162-181](), [src/common/common.c:237-257]()

## OpenSSL Integration

When built with OpenSSL support, liboqs provides integration with OpenSSL for cryptographic operations.

### OpenSSL Helpers

The OpenSSL helpers provide access to OpenSSL cryptographic primitives:

```mermaid
flowchart TD
    A["oqs_ossl_helpers.h"] --> B["Hash Functions"]
    A --> C["Cipher Functions"]
    A --> D["Memory Functions"]
    
    B --> B1["oqs_sha256/384/512"]
    B --> B2["oqs_sha3_256/384/512"]
    B --> B3["oqs_shake128/256"]
    
    C --> C1["oqs_aes_128_ecb/ctr"]
    C --> C2["oqs_aes_256_ecb/ctr"]
    
    D --> D1["oqs_ossl_destroy"]
    D --> D2["oqs_thread_stop"]
```

The OpenSSL helpers handle differences between OpenSSL versions and provide a consistent interface for the rest of the library.

Sources: [src/common/ossl_helpers.h:1-66](), [src/common/ossl_helpers.c:1-391](), [src/common/ossl_functions.h:1-68]()

### OpenSSL Object Management

For OpenSSL 3.0 and later, the library manages OpenSSL objects to improve performance:

```mermaid
flowchart TD
    A["OQS_init"] --> B["fetch_ossl_objects"]
    B --> C["Cache SHA2/SHA3/SHAKE objects"]
    B --> D["Cache AES objects"]
    
    E["OQS_destroy"] --> F["free_ossl_objects"]
    F --> G["Free cached objects"]
```

This caching improves performance by avoiding repeated object fetching.

Sources: [src/common/ossl_helpers.c:11-97]()

## Error Handling

The library defines an `OQS_STATUS` enumeration for error reporting:

```mermaid
classDiagram
    class OQS_STATUS {
        <<enumeration>>
        OQS_ERROR = -1
        OQS_SUCCESS = 0
        OQS_EXTERNAL_LIB_ERROR_OPENSSL = 50
    }
```

Additionally, several macros are provided for error handling:

- `OQS_EXIT_IF_NULLPTR`: Terminates the program if a pointer is NULL
- `OQS_OPENSSL_GUARD`: Checks OpenSSL return values and terminates on error
- `SIZE_T_TO_INT_OR_EXIT`: Safely converts size_t to int with bounds checking

Sources: [src/common/common.h:26-81](), [src/common/common.h:116-123]()

## Implementation Details

### Memory Cleansing Implementation

The `OQS_MEM_cleanse` function uses different implementations depending on the platform:

```mermaid
flowchart TD
    A["OQS_MEM_cleanse"] --> B{"Which implementation?"}
    B -->|OpenSSL| C["OPENSSL_cleanse"]
    B -->|Windows| D["SecureZeroMemory"]
    B -->|explicit_bzero| E["explicit_bzero"]
    B -->|explicit_memset| F["explicit_memset"]
    B -->|memset_s| G["memset_s"]
    B -->|Fallback| H["Volatile memset"]
```

The implementation is chosen based on platform availability to ensure that memory is properly cleansed.

Sources: [src/common/common.c:271-292]()

### Aligned Memory Allocation

The `OQS_MEM_aligned_alloc` function provides aligned memory allocation with different implementations:

```mermaid
flowchart TD
    A["OQS_MEM_aligned_alloc"] --> B{"Which implementation?"}
    B -->|OpenSSL| C["CRYPTO_malloc with alignment"]
    B -->|aligned_alloc| D["aligned_alloc"]
    B -->|posix_memalign| E["posix_memalign"]
    B -->|memalign| F["memalign"]
    B -->|MinGW| G["__mingw_aligned_malloc"]
    B -->|MSVC| H["_aligned_malloc"]
    B -->|Fallback| I["Custom implementation"]
```

The custom fallback implementation allocates extra space to achieve alignment and stores the offset for later freeing.

Sources: [src/common/common.c:309-390]()

## Conclusion

The Common Utilities module provides essential functionality used throughout the liboqs library. It handles memory management, CPU feature detection, library lifecycle, and integration with external libraries like OpenSSL. These utilities form the foundation upon which the rest of the library is built, ensuring secure and efficient implementation of post-quantum cryptographic algorithms.