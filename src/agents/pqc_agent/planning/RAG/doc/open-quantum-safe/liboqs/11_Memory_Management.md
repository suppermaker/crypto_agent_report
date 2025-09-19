# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/common.c](src/common/common.c)
- [src/common/common.h](src/common/common.h)
- [src/common/ossl_functions.h](src/common/ossl_functions.h)
- [src/common/ossl_helpers.c](src/common/ossl_helpers.c)
- [src/common/ossl_helpers.h](src/common/ossl_helpers.h)

</details>



This page documents the memory management subsystem in liboqs, which provides a unified interface for memory operations with special consideration for secure handling of cryptographic material, constant-time operations, and platform-specific optimizations.

## Overview

The memory management subsystem in liboqs offers a set of functions for allocating, freeing, and manipulating memory in a secure and platform-independent way. It provides abstractions that handle different platform implementations and integrate with OpenSSL when configured.

```mermaid
flowchart TD
    subgraph "Memory Management API"
        A["OQS_MEM_* Functions"] --> B{"OQS_USE_OPENSSL?"}
        B -->|"Yes"| C["OpenSSL Memory Functions"]
        B -->|"No"| D["Platform-Specific Implementations"]
        
        D --> E["Basic Memory Operations"]
        D --> F["Secure Memory Operations"]
        D --> G["Aligned Memory Operations"]
    end
    
    subgraph "Application Code"
        H["Cryptographic Algorithm"] --> A
    end
```

Sources: [src/common/common.h:183-280](). [src/common/common.c:259-442]().

## Basic Memory Functions

The library provides standard memory allocation and deallocation functions that abstract away the underlying implementation details:

| Function | Description | Security Level |
|----------|-------------|----------------|
| `OQS_MEM_malloc` | Allocates memory of a given size | Standard |
| `OQS_MEM_calloc` | Allocates zero-initialized memory | Standard |
| `OQS_MEM_strdup` | Duplicates a string | Standard |
| `OQS_MEM_insecure_free` | Frees non-sensitive memory | Standard |

These functions use OpenSSL's memory management when `OQS_USE_OPENSSL` is defined, otherwise they use the standard C library functions.

```c
// Example usage
uint8_t *buffer = OQS_MEM_malloc(size);
// Use buffer...
OQS_MEM_insecure_free(buffer);
```

Sources: [src/common/common.h:195-211](). [src/common/common.c:419-442]().

## Secure Memory Operations

Cryptographic implementations need to handle sensitive data (like private keys) with special care. liboqs provides functions specifically designed for secure memory operations:

| Function | Description |
|----------|-------------|
| `OQS_MEM_secure_bcmp` | Constant-time memory comparison to prevent timing attacks |
| `OQS_MEM_cleanse` | Securely wipes memory containing sensitive data |
| `OQS_MEM_secure_free` | Wipes memory securely, then frees it |

The constant-time comparison is especially important for preventing timing attacks on sensitive operations.

```c
// Example usage for secure memory handling
uint8_t *secret_key = OQS_MEM_malloc(key_size);
// Use secret_key...
OQS_MEM_secure_free(secret_key, key_size);
```

Sources: [src/common/common.h:214-248](). [src/common/common.c:259-299]().

## Secure Memory Cleansing Implementation

The `OQS_MEM_cleanse` function uses different implementations depending on the platform and available functions:

```mermaid
flowchart TD
    A["OQS_MEM_cleanse"] --> B{"OQS_USE_OPENSSL?"}
    B -->|"Yes"| C["OPENSSL_cleanse"]
    B -->|"No"| D{"Platform Check"}
    
    D -->|"Windows"| E["SecureZeroMemory"]
    D -->|"Has explicit_bzero"| F["explicit_bzero"]
    D -->|"Has explicit_memset"| G["explicit_memset"]
    D -->|"Has memset_s"| H["memset_s"]
    D -->|"None of the above"| I["Volatile function pointer\ntrick to prevent\ncompiler optimization"]
```

This multi-layered approach ensures that sensitive data is properly wiped from memory regardless of the platform. The implementation prevents compiler optimizations that might remove what appears to be "unnecessary" memory operations, which is critical for security.

Sources: [src/common/common.c:271-292]().

## Aligned Memory Allocation

Modern cryptographic algorithms often use SIMD (Single Instruction, Multiple Data) operations that require memory to be aligned to specific boundaries. liboqs provides functions for aligned memory allocation:

| Function | Description |
|----------|-------------|
| `OQS_MEM_aligned_alloc` | Allocates memory with a specified alignment |
| `OQS_MEM_aligned_free` | Frees memory allocated with aligned_alloc |
| `OQS_MEM_aligned_secure_free` | Wipes and frees aligned memory |

The implementation of these functions varies by platform:

```mermaid
flowchart TD
    A["OQS_MEM_aligned_alloc"] --> B{"OQS_USE_OPENSSL?"}
    B -->|"Yes"| C["Custom OpenSSL\nimplementation"]
    B -->|"No"| D{"Platform Support Check"}
    
    D -->|"Has aligned_alloc"| E["Use aligned_alloc\n(C11)"]
    D -->|"Has posix_memalign"| F["Use posix_memalign\n(POSIX)"]
    D -->|"Has memalign"| G["Use memalign"]
    D -->|"MinGW"| H["Use __mingw_aligned_malloc"]
    D -->|"MSVC"| I["Use _aligned_malloc"]
    D -->|"None of the above"| J["Custom implementation\nwith offset tracking"]
```

The aligned memory functions are particularly important for optimized implementations of cryptographic algorithms using AVX2, NEON, and other SIMD instruction sets.

Sources: [src/common/common.h:262-280](). [src/common/common.c:309-417]().

## Example Usage Patterns

### Basic Usage

```c
// Allocate memory
uint8_t *data = OQS_MEM_malloc(data_size);
if (data == NULL) {
    // Handle allocation failure
}

// Use the memory...

// Free the memory when done
OQS_MEM_insecure_free(data);
```

### Secure Data Handling

```c
// Allocate memory for sensitive data
uint8_t *private_key = OQS_MEM_malloc(key_size);
if (private_key == NULL) {
    // Handle allocation failure
}

// Use the private key...

// Securely wipe and free the memory
OQS_MEM_secure_free(private_key, key_size);
```

### Working with Aligned Memory

```c
// Allocate aligned memory for optimized SIMD operations
uint8_t *aligned_buffer = OQS_MEM_aligned_alloc(32, buffer_size);
if (aligned_buffer == NULL) {
    // Handle allocation failure
}

// Use the aligned memory...

// Free the aligned memory
OQS_MEM_aligned_free(aligned_buffer);

// For sensitive aligned data
OQS_MEM_aligned_secure_free(aligned_buffer, buffer_size);
```

## Integration with Other Subsystems

The memory management subsystem is used throughout liboqs, particularly in:

1. **Cryptographic Algorithms**: All algorithms use the memory management functions to handle keys and internal state
2. **SHA3/Keccak Implementation**: Uses aligned memory allocation for optimized implementations
3. **Random Number Generation**: Requires secure memory operations
4. **Testing Framework**: Memory leak detection uses these functions

```mermaid
flowchart TD
    subgraph "Memory Management Functions"
        M1["OQS_MEM_malloc/calloc"]
        M2["OQS_MEM_secure_free"]
        M3["OQS_MEM_cleanse"]
        M4["OQS_MEM_secure_bcmp"]
        M5["OQS_MEM_aligned_alloc"]
    end
    
    subgraph "Core Cryptographic Functions"
        K["OQS_KEM_*\nKey Encapsulation"] --> M1
        K --> M2
        K --> M3
        S["OQS_SIG_*\nDigital Signatures"] --> M1
        S --> M2
        S --> M3
        S --> M4
        SS["OQS_SIG_STFL_*\nStateful Signatures"] --> M1
        SS --> M2
        SS --> M3
    end
    
    subgraph "Common Utilities"
        H["SHA2/SHA3\nImplementation"] --> M5
        H --> M3
        R["OQS_randombytes\nRandom Generation"] --> M3
    end
    
    subgraph "Testing Framework"
        T["test_mem.c\nMemory Tests"] --> M1
        T --> M2
        T --> M5
        F["fuzz_test_*.c\nFuzzing Tests"] --> M1
        F --> M2
    end
```

Sources: [src/common/common.c:259-442](). [src/kem/kem.c](). [src/sig/sig.c](). [src/sig_stfl/sig_stfl.c]().

## Best Practices

When working with the liboqs memory management subsystem, follow these guidelines:

1. **Use the appropriate function for the type of data**:
   - `OQS_MEM_secure_free` for sensitive cryptographic material
   - `OQS_MEM_insecure_free` for non-sensitive data

2. **Always check allocation results**:
   - All allocation functions can return NULL if allocation fails
   - Handle allocation failures gracefully

3. **Prevent memory leaks**:
   - Ensure all allocated memory is properly freed
   - Use the memory leak testing tools provided by liboqs

4. **Use constant-time operations for sensitive data**:
   - `OQS_MEM_secure_bcmp` for comparing sensitive data

5. **Use aligned memory for optimized code**:
   - `OQS_MEM_aligned_alloc` for data that will be processed with SIMD instructions
   - `OQS_MEM_aligned_secure_free` for sensitive aligned data

```mermaid
flowchart TD
    A["Memory Allocation"] --> B{"Is data sensitive?"}
    B -->|"Yes"| C{"Needs alignment?"}
    B -->|"No"| D{"Needs alignment?"}
    
    C -->|"Yes"| E["OQS_MEM_aligned_alloc\n+ OQS_MEM_aligned_secure_free"]
    C -->|"No"| F["OQS_MEM_malloc\n+ OQS_MEM_secure_free"]
    
    D -->|"Yes"| G["OQS_MEM_aligned_alloc\n+ OQS_MEM_aligned_free"]
    D -->|"No"| H["OQS_MEM_malloc\n+ OQS_MEM_insecure_free"]
    
    I["Memory Comparison"] --> J{"Is data sensitive?"}
    J -->|"Yes"| K["OQS_MEM_secure_bcmp"]
    J -->|"No"| L["memcmp"]
```

Sources: [src/common/common.h:183-280](). [src/common/common.c:259-442]().

## Platform Considerations

The memory management subsystem adapts to different platforms and configurations:

- **OpenSSL Integration**: When built with OpenSSL support (`OQS_USE_OPENSSL` defined), liboqs uses OpenSSL's memory management functions
- **Windows**: Uses Windows-specific functions like `SecureZeroMemory` and `_aligned_malloc`
- **POSIX Systems**: Uses POSIX functions like `posix_memalign`
- **C11 Support**: Uses C11 functions like `aligned_alloc` when available
- **Fallback Implementations**: Provides custom implementations for platforms that don't support specialized functions

This approach ensures consistent behavior across different platforms while taking advantage of platform-specific optimizations when available.

Sources: [src/common/common.c:271-291](). [src/common/common.c:309-412](). [src/common/CMakeLists.txt:115-153]().