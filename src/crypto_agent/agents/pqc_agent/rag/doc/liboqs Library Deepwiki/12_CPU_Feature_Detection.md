# CPU Feature Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.CMake/alg_support.cmake](.CMake/alg_support.cmake)
- [.CMake/compiler_opts.cmake](.CMake/compiler_opts.cmake)
- [.CMake/detect_gcc_clang_intrinsics.c](.CMake/detect_gcc_clang_intrinsics.c)
- [.CMake/gcc_clang_intrinsics.cmake](.CMake/gcc_clang_intrinsics.cmake)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONFIGURE.md](CONFIGURE.md)
- [scripts/copy_from_upstream/.CMake/alg_support.cmake/add_enable_by_alg.fragment](scripts/copy_from_upstream/.CMake/alg_support.cmake/add_enable_by_alg.fragment)
- [scripts/copy_from_upstream/src/sig/family/CMakeLists.txt](scripts/copy_from_upstream/src/sig/family/CMakeLists.txt)
- [src/common/CMakeLists.txt](src/common/CMakeLists.txt)
- [src/common/common.c](src/common/common.c)
- [src/common/common.h](src/common/common.h)
- [src/common/ossl_functions.h](src/common/ossl_functions.h)
- [src/common/ossl_helpers.c](src/common/ossl_helpers.c)
- [src/common/ossl_helpers.h](src/common/ossl_helpers.h)
- [src/common/sha3/xkcp_sha3.c](src/common/sha3/xkcp_sha3.c)
- [src/common/sha3/xkcp_sha3x4.c](src/common/sha3/xkcp_sha3x4.c)
- [src/oqsconfig.h.cmake](src/oqsconfig.h.cmake)
- [tests/system_info.c](tests/system_info.c)
- [tests/test_sha3.c](tests/test_sha3.c)

</details>



This document describes how liboqs detects and utilizes CPU-specific features to enable optimal algorithm implementations. The CPU feature detection system allows liboqs to choose the most efficient implementation based on the capabilities of the processor on which it's running, providing both performance benefits and flexibility across diverse hardware.

For information about other common utilities, see [Common Utilities](#2.5).

## Architecture Overview

The CPU feature detection subsystem is a key component of liboqs that enables runtime optimization by identifying available CPU extensions and features. The system uses a lazy initialization approach, caching the detection results to avoid repeated expensive feature checks.

```mermaid
flowchart TD
    subgraph "CPU Feature Detection System"
        A["OQS_init()"] -->|"Initializes"| B["cpu_ext_data[]"]
        C["OQS_CPU_has_extension()"] -->|"Queries"| B
        B -->|"Populates on first access"| D["set_available_cpu_extensions()"]
        D -->|"Architecture-specific detection"| E["x86_64 Detection"]
        D -->|"Architecture-specific detection"| F["ARM64 Detection"]
        D -->|"Architecture-specific detection"| G["ARM32 Detection"]
        D -->|"Architecture-specific detection"| H["Other Architectures"]
    end
    
    subgraph "Algorithm Implementations"
        I["Optimized Implementations"] -->|"Checks for"| C
        I -->|"Falls back to"| J["Reference Implementation"]
    end
```

Sources: [src/common/common.c:34-40](). [src/common/common.c:219-235](). [src/common/common.c:237-241]()

## Feature Detection Mechanism

The CPU feature detection system works by:

1. Maintaining a cache of detected features to avoid repeated expensive checks
2. Using architecture-specific methods to identify available CPU extensions
3. Providing a unified API for algorithm implementations to query feature availability
4. Supporting thread-safe initialization in multi-threaded environments

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "OQS_CPU_has_extension()"
    participant Cache as "cpu_ext_data[] Array"
    participant Detect as "set_available_cpu_extensions()"
    participant HW as "CPU Hardware"

    App->>API: Query for extension
    API->>Cache: Check if initialized (OQS_CPU_EXT_INIT)
    
    alt Not initialized
        Cache->>Detect: Initialize detection
        Detect->>HW: Query CPU features
        HW-->>Detect: Return capabilities
        Detect-->>Cache: Store results
    end
    
    Cache-->>API: Return feature status
    API-->>App: Return availability (0/1)
```

Sources: [src/common/common.c:34-40](). [src/common/common.c:219-235]()

## Supported CPU Extensions

The system can detect and utilize various CPU extensions depending on the architecture:

### x86/x86_64 Extensions

| Extension | Description | Use Cases in liboqs |
|-----------|-------------|---------------------|
| ADX | Multi-Precision Add-Carry Instruction Extensions | Optimizing bignum arithmetic |
| AES | Advanced Encryption Standard Instructions | AES operations in symmetric crypto |
| AVX | Advanced Vector Extensions | Vector operations for performance |
| AVX2 | Advanced Vector Extensions 2 | Enhanced vector operations |
| AVX512 | AVX-512 Instructions | Wide vector operations |
| BMI1 | Bit Manipulation Instruction Set 1 | Bit manipulation optimization |
| BMI2 | Bit Manipulation Instruction Set 2 | Enhanced bit operations |
| PCLMULQDQ | Carry-less Multiplication | GF(2^128) multiplication for AES-GCM |
| VPCLMULQDQ | Vector PCLMULQDQ | Vectorized carryless multiplication |
| POPCNT | Population Count | Hamming weight calculations |
| SSE-SSE3 | Streaming SIMD Extensions | Legacy SIMD operations |

### ARM Extensions

| Extension | Description | Use Cases in liboqs |
|-----------|-------------|---------------------|
| ARM_AES | ARM AES Instructions | AES operations optimization |
| ARM_SHA2 | ARM SHA2 Instructions | SHA2 hash function acceleration |
| ARM_SHA3 | ARM SHA3 Instructions | SHA3 hash function acceleration |
| ARM_NEON | NEON SIMD Instructions | Vector operations for performance |

Sources: [src/common/common.h:128-150](). [src/common/common.c:42-198]()

## Implementation Details

### Detection Methods by Architecture

#### x86/x86_64 Detection

On x86/x86_64 platforms, the system uses the `CPUID` instruction to query processor capabilities:

```mermaid
flowchart LR
    A["set_available_cpu_extensions()"] --> B["Execute CPUID instruction"]
    B --> C["Query Leaf 1 (Basic Features)"]
    B --> D["Query Leaf 7 (Extended Features)"]
    C --> E["Check for AES, SSE, etc."]
    D --> F["Check for AVX2, BMI, etc."]
    G["xgetbv_eax()"] --> H["Check OS support for XMM/YMM/ZMM state"]
```

The detection also verifies that the operating system supports saving/restoring the extended register states (XMM/YMM/ZMM) before enabling vector extensions like AVX/AVX2/AVX512. This is done by checking if both XSAVE and OSXSAVE bits are set, and then using the `xgetbv` instruction to check which register states the OS supports.

Sources: [src/common/common.c:42-90]()

#### ARM64 Detection

On ARM64 platforms, the method for detecting CPU features varies by operating system:

- **Linux**: Uses `getauxval(AT_HWCAP)` to query hardware capabilities
- **macOS**: Uses `sysctlbyname` to query system information
- **FreeBSD**: Uses `elf_aux_info` to retrieve hardware capabilities
- **Windows**: Uses `IsProcessorFeaturePresent` Win32 API

```mermaid
flowchart TD
    A["ARM64 Detection"] --> B{"Which OS?"}
    B -->|"macOS"| C["sysctlbyname()"]
    B -->|"FreeBSD"| D["elf_aux_info()"]
    B -->|"Windows"| E["IsProcessorFeaturePresent()"]
    B -->|"Linux"| F["getauxval(AT_HWCAP)"]
    
    C --> G["Check hw.optional features"]
    D --> H["Check HWCAP flags"]
    E --> I["Check PF_* feature flags"]
    F --> J["Check HWCAP_* flags"]
```

Sources: [src/common/common.c:96-180]()

#### ARM32 Detection

For 32-bit ARM platforms, the system uses `getauxval(AT_HWCAP)` and `getauxval(AT_HWCAP2)` to detect available extensions.

Sources: [src/common/common.c:181-198]()

### Feature Caching System

To avoid the overhead of repeated detection, results are cached in a static array:

```c
static unsigned int cpu_ext_data[OQS_CPU_EXT_COUNT] = {0};
```

The array is indexed using the `OQS_CPU_EXT` enum values, with the first entry (`OQS_CPU_EXT_INIT`) acting as a flag to indicate whether detection has been performed.

Sources: [src/common/common.c:36]()

### Thread Safety

In multi-threaded environments, the detection is protected by a pthread once control to ensure thread-safe initialization:

```c
#if defined(OQS_USE_PTHREADS)
static pthread_once_t once_control = PTHREAD_ONCE_INIT;
#endif
```

This ensures that the CPU feature detection is performed exactly once in a thread-safe manner, even if multiple threads call `OQS_CPU_has_extension()` simultaneously.

Sources: [src/common/common.c:37-39](). [src/common/common.c:221-223]()

## API Usage

### Main API Function

The primary function for checking CPU extension availability is:

```c
OQS_API int OQS_CPU_has_extension(OQS_CPU_EXT ext);
```

This function returns:
- `1` if the specified extension is available
- `0` otherwise

The implementation ensures that the CPU feature detection is performed only once, with the results cached for subsequent calls:

```c
OQS_API int OQS_CPU_has_extension(OQS_CPU_EXT ext) {
#if defined(OQS_DIST_BUILD)
#if defined(OQS_USE_PTHREADS)
    pthread_once(&once_control, &set_available_cpu_extensions);
#else
    if (0 == cpu_ext_data[OQS_CPU_EXT_INIT]) {
        set_available_cpu_extensions();
    }
#endif
    if (0 < ext && ext < OQS_CPU_EXT_COUNT) {
        return (int)cpu_ext_data[ext];
    }
#else
    (void)ext;
#endif
    return 0;
}
```

Sources: [src/common/common.h:157](). [src/common/common.c:219-235]()

### Extension Enumeration

Extensions are identified using the `OQS_CPU_EXT` enum:

```c
typedef enum {
    OQS_CPU_EXT_INIT, /* Must be first */
    /* Start extension list */
    OQS_CPU_EXT_ADX,
    OQS_CPU_EXT_AES,
    OQS_CPU_EXT_AVX,
    OQS_CPU_EXT_AVX2,
    OQS_CPU_EXT_AVX512,
    OQS_CPU_EXT_BMI1,
    OQS_CPU_EXT_BMI2,
    OQS_CPU_EXT_PCLMULQDQ,
    OQS_CPU_EXT_VPCLMULQDQ,
    OQS_CPU_EXT_POPCNT,
    OQS_CPU_EXT_SSE,
    OQS_CPU_EXT_SSE2,
    OQS_CPU_EXT_SSE3,
    OQS_CPU_EXT_ARM_AES,
    OQS_CPU_EXT_ARM_SHA2,
    OQS_CPU_EXT_ARM_SHA3,
    OQS_CPU_EXT_ARM_NEON,
    /* End extension list */
    OQS_CPU_EXT_COUNT, /* Must be last */
} OQS_CPU_EXT;
```

Sources: [src/common/common.h:128-150]()

### Initialization

While explicit initialization is not required (the system initializes on first use), you can pre-initialize the detection system using:

```c
OQS_API void OQS_init(void);
```

This can be useful to front-load the detection cost at a convenient time rather than during the first feature check:

```c
OQS_API void OQS_init(void) {
#if defined(OQS_DIST_BUILD)
    OQS_CPU_has_extension(OQS_CPU_EXT_INIT);
#endif
}
```

Sources: [src/common/common.h:163](). [src/common/common.c:237-241]()

## Integration with Algorithm Implementations

The CPU feature detection system enables algorithm implementations to select the most efficient code path at runtime based on available CPU features.

```mermaid
flowchart TD
    subgraph "Algorithm Implementation"
        A["Algorithm Entry Point"] --> B{"Distribution Build?"}
        B -->|"Yes"| C{"CPU Feature Check"}
        B -->|"No"| D{"Compile-time Feature Selection"}
        
        C -->|"AVX2 Available"| E["AVX2 Optimized Path"]
        C -->|"NEON Available"| F["NEON Optimized Path"]
        C -->|"No Extensions"| G["Reference/Generic Path"]
        
        D -->|"OQS_USE_AVX2_INSTRUCTIONS"| E
        D -->|"OQS_USE_ARM_NEON_INSTRUCTIONS"| F
        D -->|"No Extensions Defined"| G
    end
    
    subgraph "CPU Feature Detection"
        H["OQS_CPU_has_extension()"] --> I["cpu_ext_data[] Cache"]
        I -->|"If not initialized"| J["set_available_cpu_extensions()"]
    end
    
    C -->|"Query"| H
```

### Common Usage Pattern

A typical pattern used in liboqs for selecting the appropriate implementation based on CPU features:

```c
#if defined(OQS_DIST_BUILD)
    if (OQS_CPU_has_extension(OQS_CPU_EXT_AVX2)) {
        // Use AVX2 optimized implementation
    } else if (OQS_CPU_has_extension(OQS_CPU_EXT_ARM_NEON)) {
        // Use ARM NEON optimized implementation
    } else {
        // Fall back to reference implementation
    }
#elif defined(OQS_USE_AVX2_INSTRUCTIONS)
    // Always use AVX2 implementation (compile-time decision)
#elif defined(OQS_USE_ARM_NEON_INSTRUCTIONS)
    // Always use ARM NEON implementation (compile-time decision)
#else
    // Always use reference implementation
#endif
```

This pattern appears in various parts of the codebase, including the SHA3 implementation:

```c
static void Keccak_Dispatch(void) {
#if defined(OQS_DIST_X86_64_BUILD)
#if defined(OQS_ENABLE_SHA3_xkcp_low_avx2)
#if defined(OQS_USE_SHA3_AVX512VL)
    if (OQS_CPU_has_extension(OQS_CPU_EXT_AVX512)) {
        extern const struct OQS_SHA3_callbacks sha3_avx512vl_callbacks;
        sha3_default_callbacks = sha3_avx512vl_callbacks;
    }
#endif
    if (OQS_CPU_has_extension(OQS_CPU_EXT_AVX2)) {
        Keccak_Initialize_ptr = &KeccakP1600_Initialize_avx2;
        // ... other function pointers ...
    } else {
        Keccak_Initialize_ptr = &KeccakP1600_Initialize_plain64;
        // ... other function pointers ...
    }
#else // Windows
    Keccak_Initialize_ptr = &KeccakP1600_Initialize_plain64;
    // ... other function pointers ...
#endif
#else
    Keccak_Initialize_ptr = &KeccakP1600_Initialize;
    // ... other function pointers ...
#endif
}
```

Sources: [src/common/sha3/xkcp_sha3.c:41-84](). [src/common/sha3/xkcp_sha3x4.c:34-74](). [tests/system_info.c:49-76]()

## Build System Integration

The CPU feature detection system interacts with the build system in several ways:

1. **Distribution Build Mode**: When `OQS_DIST_BUILD` is defined, CPU features are detected at runtime
2. **Compile-Time Selection**: Without `OQS_DIST_BUILD`, specific implementations are selected at compile time
3. **Feature-Specific Flags**: Flags like `OQS_USE_AES_INSTRUCTIONS` or `OQS_USE_ARM_NEON_INSTRUCTIONS` enable specific implementations

### Compile Flags vs. Runtime Detection

The build system provides two approaches for CPU extensions:

| Approach | Description | Use Case |
|----------|-------------|----------|
| Runtime Detection | Use `OQS_DIST_BUILD` to detect features at runtime | General distribution where target CPUs vary |
| Compile-Time Selection | Use feature-specific flags like `OQS_USE_AVX2_INSTRUCTIONS` | Known target environment or platform-specific build |

```mermaid
flowchart TD
    A["CMake Configuration"] --> B{"OQS_DIST_BUILD?"}
    B -->|"Yes"| C["Runtime CPU Feature Detection"]
    B -->|"No"| D{"OQS_OPT_TARGET?"}
    
    D -->|"auto"| E["Native CPU Optimization"]
    D -->|"generic"| F["Generic Build"]
    D -->|"specific"| G["Target-specific Optimization"]
    
    C --> H["Include all implementations"]
    C --> I["Select at runtime via OQS_CPU_has_extension()"]
    
    E --> J["Set -march=native or -mcpu=native"]
    F --> K["Set minimal architecture flags"]
    G --> L["Set -march=target or -mcpu=target"]
    
    E --> M["Detect available CPU features"]
    M --> N["Set OQS_USE_*_INSTRUCTIONS flags"]
```

Sources: [.CMake/compiler_opts.cmake:39-91](). [.CMake/gcc_clang_intrinsics.cmake:1-27]()

### Architecture-Specific Optimization Flags

The build system automatically applies the appropriate compiler flags for optimized code:

```cmake
# Example for AES optimizations
if (OQS_DIST_X86_64_BUILD OR OQS_USE_AES_INSTRUCTIONS)
   set(AES_IMPL ${AES_IMPL} aes/aes128_ni.c)
   set(AES_IMPL ${AES_IMPL} aes/aes256_ni.c)
   set_source_files_properties(aes/aes128_ni.c PROPERTIES COMPILE_FLAGS "-maes -mssse3")
   set_source_files_properties(aes/aes256_ni.c PROPERTIES COMPILE_FLAGS "-maes -mssse3")
elseif (OQS_DIST_ARM64_V8_BUILD)
   set(AES_IMPL ${AES_IMPL} aes/aes128_armv8.c)
   set(AES_IMPL ${AES_IMPL} aes/aes256_armv8.c)
   set_source_files_properties(aes/aes128_armv8.c PROPERTIES COMPILE_FLAGS "-mcpu=cortex-a53+crypto")
   set_source_files_properties(aes/aes256_armv8.c PROPERTIES COMPILE_FLAGS "-mcpu=cortex-a53+crypto")
elseif (OQS_USE_ARM_AES_INSTRUCTIONS)
   set(AES_IMPL ${AES_IMPL} aes/aes128_armv8.c)
   set(AES_IMPL ${AES_IMPL} aes/aes256_armv8.c)
   if ((CMAKE_SYSTEM_NAME MATCHES "Darwin") AND (${CMAKE_C_COMPILER_ID} STREQUAL "GNU"))
     set_source_files_properties(aes/aes128_armv8.c PROPERTIES COMPILE_FLAGS -march=armv8-a+crypto)
     set_source_files_properties(aes/aes256_armv8.c PROPERTIES COMPILE_FLAGS -march=armv8-a+crypto)
   endif()
endif()
```

The build system also automatically detects available CPU features when not in distribution build mode:

```cmake
try_run(RUN_RESULT COMPILE_RESULT
        "${CMAKE_BINARY_DIR}" "${PROJECT_SOURCE_DIR}/.CMake/detect_gcc_clang_intrinsics.c"
        COMPILE_DEFINITIONS ${OQS_OPT_FLAG}
        COMPILE_OUTPUT_VARIABLE COMPILE_OUTPUT
        RUN_OUTPUT_VARIABLE RUN_OUTPUT)
        
foreach(CPU_EXTENSION ${RUN_OUTPUT})
     if (NOT DEFINED OQS_USE_${CPU_EXTENSION}_INSTRUCTIONS)
          set(OQS_USE_${CPU_EXTENSION}_INSTRUCTIONS ON)
     endif()
endforeach()
```

Sources: [src/common/CMakeLists.txt:19-43](). [.CMake/gcc_clang_intrinsics.cmake:1-27](). [.CMake/detect_gcc_clang_intrinsics.c:1-67]()

## Practical Examples

### Example 1: SHA3 Implementation Selection

The SHA3 implementation demonstrates how CPU feature detection is used to select the optimal implementation:

```mermaid
flowchart TD
    A["Keccak_Dispatch()"] --> B{"OQS_DIST_X86_64_BUILD defined?"}
    B -->|"Yes"| C{"OQS_ENABLE_SHA3_xkcp_low_avx2 defined?"}
    C -->|"Yes"| D{"OQS_USE_SHA3_AVX512VL defined?"}
    D -->|"Yes"| E{"Has AVX512 capability?"}
    E -->|"Yes"| F["Use AVX512VL Implementation"]
    E -->|"No"| G{"Has AVX2 capability?"}
    D -->|"No"| G
    G -->|"Yes"| H["Use AVX2 Implementation"]
    G -->|"No"| I["Use Plain64 Implementation"]
    C -->|"No"| I
    B -->|"No"| J["Use Default Implementation"]
```

The SHA3 implementation uses a function pointer approach to select the appropriate implementation at runtime:

```c
static KeccakInitFn *Keccak_Initialize_ptr = NULL;
static KeccakAddByteFn *Keccak_AddByte_ptr = NULL;
// ... other function pointers ...

static void Keccak_Dispatch(void) {
    // Select appropriate implementation based on CPU features
    // and assign to function pointers
}

static void keccak_inc_reset(uint64_t *s) {
    // Initialize Keccak state using selected implementation
    (*Keccak_Initialize_ptr)(s);
    s[25] = 0;
}
```

Sources: [src/common/sha3/xkcp_sha3.c:34-84](). [src/common/sha3/xkcp_sha3x4.c:28-74]()

### Example 2: System Information Display

The system information utility demonstrates how to query and display all active CPU extensions:

```c
static void print_cpu_extensions(void) {
#if defined(OQS_DIST_BUILD)
    printf("CPU exts active: ");
    if (OQS_CPU_has_extension(OQS_CPU_EXT_ADX)) {
        printf(" ADX");
    }
    if (OQS_CPU_has_extension(OQS_CPU_EXT_AES)) {
        printf(" AES");
    }
    if (OQS_CPU_has_extension(OQS_CPU_EXT_AVX)) {
        printf(" AVX");
    }
    // ... other extensions ...
#else
    printf("CPU exts compile-time: ");
#ifdef OQS_USE_ADX_INSTRUCTIONS
    printf(" ADX");
#endif
#ifdef OQS_USE_AES_INSTRUCTIONS
    printf(" AES");
#endif
    // ... other extensions ...
#endif
}
```

This function is used in the system information display to show which CPU extensions are active, either detected at runtime or enabled at compile time.

Sources: [tests/system_info.c:96-201]()

## Summary

The CPU feature detection system in liboqs provides a flexible mechanism for optimizing cryptographic algorithm performance across diverse hardware platforms. By detecting available CPU extensions at runtime, liboqs can transparently choose the most efficient implementation for the current execution environment, balancing performance, portability, and maintainability.

The design allows for both distribution builds with runtime detection and platform-specific builds with compile-time optimizations, supporting the library's use across all its supported platforms from tier 1 through tier 3.