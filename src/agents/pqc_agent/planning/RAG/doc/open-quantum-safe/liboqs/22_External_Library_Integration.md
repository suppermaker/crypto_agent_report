# External Library Integration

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



This page documents how liboqs integrates with external libraries to enhance its functionality, performance, and security properties. It covers the configuration options, build-time decisions, and runtime behavior for supported external libraries, with a primary focus on OpenSSL integration.

## Overview

liboqs can leverage several external libraries to provide optimized implementations or alternative backends for cryptographic operations:

```mermaid
flowchart TD
    subgraph "liboqs Core"
        A["Cryptographic Algorithms"]
        B["Common Utilities"]
        C["API Layer"]
    end

    subgraph "External Libraries"
        D["OpenSSL"]
        E["cuPQC (NVIDIA)"]
        F["libjade"]
    end

    B -->|"OQS_USE_OPENSSL=ON"| D
    A -->|"OQS_USE_CUPQC=ON"| E
    A -->|"OQS_LIBJADE_BUILD=ON"| F

    D -->|"AES, SHA2, SHA3"| B
    E -->|"ML-KEM acceleration"| A
    F -->|"Verified ML-KEM"| A
```

Sources: [CMakeLists.txt:23-30](), [src/common/common.c:30-32](), [src/common/rand/rand.c:21-31]()

## OpenSSL Integration

OpenSSL integration allows liboqs to use OpenSSL's well-tested implementations of common cryptographic primitives.

```mermaid
flowchart TD
    subgraph "liboqs with OpenSSL"
        A["OQS_USE_OPENSSL=ON"]
        B["OQS_USE_AES_OPENSSL"]
        C["OQS_USE_SHA2_OPENSSL"]
        D["OQS_USE_SHA3_OPENSSL"]
        E["OQS_DLOPEN_OPENSSL"]
        
        A --> B
        A --> C
        A --> D
        A --> E
    end

    subgraph "Implementation Selection"
        F["AES Operations"]
        G["SHA2 Operations"]
        H["SHA3 Operations"]
        
        B -->|"ON (default on x86-64)"| F
        C -->|"ON (default)"| G
        D -->|"OFF (default)"| H
    end

    subgraph "Linking Method"
        I["Dynamic Loading via dlopen()"]
        J["Static Linking at Build Time"]

        E -->|"ON"| I
        E -->|"OFF (default)"| J
    end
```

Sources: [CMakeLists.txt:183-208](), [src/CMakeLists.txt:101-109](), [src/common/ossl_helpers.c:1-110]()

### Configuration Options

OpenSSL integration is controlled by the following CMake options:

| Option | Default | Description |
|--------|---------|-------------|
| `OQS_USE_OPENSSL` | ON | Enable OpenSSL integration |
| `OQS_DLOPEN_OPENSSL` | OFF | Load OpenSSL dynamically via `dlopen()` |

When OpenSSL integration is enabled, liboqs will use OpenSSL for various cryptographic operations including AES, SHA2, SHA3, and memory management functions.

Sources: [CMakeLists.txt:183-207](), [src/common/common.c:302-442]()

### Implementation Details

When OpenSSL integration is enabled:

1. The build system searches for OpenSSL 1.1.1 or later
2. The library can be linked statically or loaded dynamically at runtime
3. Cryptographic operations are routed to OpenSSL implementations
4. Memory management functions use OpenSSL's secure memory handling

OpenSSL can be dynamically loaded using `dlopen()` when `OQS_DLOPEN_OPENSSL` is enabled. This is useful when integrating liboqs into other cryptographic libraries to avoid hard dependencies.

```mermaid
flowchart TD
    subgraph "liboqs API Functions"
        A["OQS_randombytes()"]
        B["OQS_MEM_cleanse()"]
        C["OQS_MEM_secure_free()"]
        D["OQS_MEM_malloc()"]
        E["OQS_MEM_calloc()"]
        F["OQS_MEM_strdup()"]
    end

    subgraph "OpenSSL Integration Layer"
        G["oqs_randombytes_openssl()"]
        H["OSSL_FUNC(OPENSSL_cleanse)"]
        I["OSSL_FUNC(CRYPTO_free)"]
        J["OSSL_FUNC(CRYPTO_malloc)"]
        K["OSSL_FUNC(CRYPTO_zalloc)"]
        L["OSSL_FUNC(CRYPTO_strdup)"]
    end

    subgraph "OpenSSL Loading Methods"
        M["Static Linking"]
        N["Dynamic Loading (dlopen)"]
        O["OpenSSL Library"]
    end

    A -->|"if OQS_USE_OPENSSL"| G
    B -->|"if OQS_USE_OPENSSL"| H
    C -->|"if OQS_USE_OPENSSL"| I
    D -->|"if OQS_USE_OPENSSL"| J
    E -->|"if OQS_USE_OPENSSL"| K
    F -->|"if OQS_USE_OPENSSL"| L

    M -->|"OQS_DLOPEN_OPENSSL=OFF"| O
    N -->|"OQS_DLOPEN_OPENSSL=ON"| O
    
    G --> O
    H --> O
    I --> O
    J --> O
    K --> O
    L --> O
```

Sources: [src/common/common.c:271-442](), [src/common/rand/rand.c:21-128](), [src/common/ossl_helpers.c:308-387]()

## Memory Management with OpenSSL

When OpenSSL integration is enabled, liboqs uses OpenSSL's memory management functions for improved security. This includes secure memory allocation, deallocation, and cleansing operations.

```mermaid
flowchart TD
    subgraph "Memory Management Functions"
        A["OQS_MEM_malloc()"]
        B["OQS_MEM_calloc()"]
        C["OQS_MEM_strdup()"]
        D["OQS_MEM_cleanse()"]
        E["OQS_MEM_secure_free()"]
        F["OQS_MEM_insecure_free()"]
        G["OQS_MEM_aligned_alloc()"]
        H["OQS_MEM_aligned_free()"]
    end

    subgraph "Implementation Selection"
        I["OpenSSL Implementation"]
        J["Standard C Implementation"]
        
        A --> I
        A --> J
        B --> I
        B --> J
        C --> I
        C --> J
        D --> I
        D --> J
        E --> I
        E --> J
        F --> I
        F --> J
        G --> I
        G --> J
        H --> I
        H --> J
    end

    K["OQS_USE_OPENSSL"] -->|"ON"| I
    K["OQS_USE_OPENSSL"] -->|"OFF"| J
```

Sources: [src/common/common.c:271-442](), [src/common/common.h:184-280]()

### Memory Management Functions

liboqs provides a comprehensive set of memory management functions that use OpenSSL's secure memory operations when available:

| Function | With OpenSSL | Without OpenSSL |
|----------|--------------|-----------------|
| `OQS_MEM_malloc` | `CRYPTO_malloc` | `malloc` |
| `OQS_MEM_calloc` | `CRYPTO_zalloc` | `calloc` |
| `OQS_MEM_strdup` | `CRYPTO_strdup` | `strdup` |
| `OQS_MEM_cleanse` | `OPENSSL_cleanse` | Platform-specific secure zeroing |
| `OQS_MEM_secure_free` | `CRYPTO_free` with cleansing | `free` with cleansing |
| `OQS_MEM_insecure_free` | `CRYPTO_free` | `free` |

Sources: [src/common/common.c:271-442](), [src/common/common.h:184-280]()

## Random Number Generation with OpenSSL

liboqs provides a flexible random number generation system that can use OpenSSL's RAND_bytes function when OpenSSL integration is enabled.

```mermaid
flowchart TD
    subgraph "Random Number Generation API"
        A["OQS_randombytes()"]
        B["OQS_randombytes_switch_algorithm()"]
        C["OQS_randombytes_custom_algorithm()"]
    end

    subgraph "Available RNG Implementations"
        D["OQS_randombytes_openssl()"]
        E["OQS_randombytes_system()"]
        F["Custom RNG Function"]
    end

    subgraph "System RNG Sources"
        G["Windows CryptGenRandom"]
        H["Linux /dev/urandom"]
        I["macOS arc4random_buf"]
        J["getentropy() if available"]
    end

    A --> K["oqs_randombytes_algorithm"]
    B --> K
    C --> K
    
    K -->|"OQS_USE_OPENSSL=ON (default)"| D
    K -->|"OQS_USE_OPENSSL=OFF"| E
    K -->|"Custom set"| F
    
    E -->|"Windows"| G
    E -->|"Linux"| H
    E -->|"macOS"| I
    E -->|"Modern Unix"| J
    
    D --> L["OpenSSL RAND_bytes()"]
```

Sources: [src/common/rand/rand.c:20-128](), [src/common/ossl_helpers.c:100-306]()

## OpenSSL Helper Functions

liboqs provides a set of helper functions to abstract OpenSSL operations and handle version differences. These functions are defined in `src/common/ossl_helpers.c` and declared in `src/common/ossl_helpers.h`.

```mermaid
flowchart TD
    subgraph "OpenSSL Helper Functions"
        A["oqs_sha256()"]
        B["oqs_sha384()"]
        C["oqs_sha512()"]
        D["oqs_sha3_256()"]
        E["oqs_sha3_384()"]
        F["oqs_sha3_512()"]
        G["oqs_shake128()"]
        H["oqs_shake256()"]
        I["oqs_aes_128_ecb()"]
        J["oqs_aes_128_ctr()"]
        K["oqs_aes_256_ecb()"]
        L["oqs_aes_256_ctr()"]
        M["oqs_ossl_destroy()"]
        N["oqs_thread_stop()"]
    end

    subgraph "OpenSSL Version Handling"
        O["OpenSSL 1.1.1 Direct Functions"]
        P["OpenSSL 3.0+ Object Fetching"]
    end

    subgraph "OpenSSL Loading Methods"
        Q["Static Linking"]
        R["Dynamic Loading (dlopen)"]
    end

    A --> S["OSSL_FUNC() Macro"]
    B --> S
    C --> S
    D --> S
    E --> S
    F --> S
    G --> S
    H --> S
    I --> S
    J --> S
    K --> S
    L --> S
    
    S -->|"OpenSSL 1.1.1"| O
    S -->|"OpenSSL 3.0+"| P
    S -->|"OQS_DLOPEN_OPENSSL=ON"| R
    S -->|"OQS_DLOPEN_OPENSSL=OFF"| Q
    
    T["OQS_destroy()"] --> M
    U["OQS_thread_stop()"] --> N
```

Sources: [src/common/ossl_helpers.c:1-390](), [src/common/ossl_helpers.h:1-66](), [src/common/common.c:243-256]()

### OpenSSL Version Compatibility

liboqs supports both OpenSSL 1.1.1 and OpenSSL 3.0+, with different implementation approaches:

1. For OpenSSL 1.1.1, direct function calls are used (e.g., `EVP_sha256()`)
2. For OpenSSL 3.0+, the provider-based approach is used with `EVP_MD_fetch()` and `EVP_CIPHER_fetch()`

The helper functions abstract these differences, providing a consistent interface regardless of the OpenSSL version.

```mermaid
flowchart TD
    subgraph "OpenSSL 3.0+ Implementation"
        A["fetch_ossl_objects()"]
        B["free_ossl_objects()"]
        C["EVP_MD_fetch() / EVP_CIPHER_fetch()"]
        D["EVP_MD_free() / EVP_CIPHER_free()"]
    end

    subgraph "OpenSSL 1.1.1 Implementation"
        E["Direct Function Calls"]
        F["EVP_sha256() / EVP_aes_128_ecb()"]
    end

    subgraph "Helper Function Example"
        G["oqs_sha256()"]
    end

    G -->|"OPENSSL_VERSION_NUMBER >= 0x30000000L"| H["Check if sha256_ptr exists"]
    G -->|"OPENSSL_VERSION_NUMBER < 0x30000000L"| I["Return EVP_sha256()"]
    
    H -->|"NULL"| A
    H -->|"Not NULL"| J["Return sha256_ptr"]
    
    A --> C
    A --> K["Store in static pointers"]
    
    L["OQS_destroy()"] --> M["Check if objects exist"]
    M -->|"Objects exist"| B
    B --> D
```

Sources: [src/common/ossl_helpers.c:11-238](), [src/common/ossl_helpers.h:15-41]()

## Dynamic Loading of OpenSSL

liboqs supports dynamically loading OpenSSL at runtime using `dlopen()` when the `OQS_DLOPEN_OPENSSL` option is enabled. This approach provides several benefits:

1. Avoids hard dependencies on specific OpenSSL versions
2. Allows liboqs to be used in environments where OpenSSL is loaded by other components
3. Provides flexibility in OpenSSL version selection at runtime

```mermaid
flowchart TD
    subgraph "Dynamic Loading Implementation"
        A["ensure_library()"]
        B["ensure_symbol()"]
        C["dlopen(OQS_OPENSSL_CRYPTO_SONAME)"]
        D["dlsym() for each function"]
    end

    subgraph "Function Redirection"
        E["OSSL_FUNC() Macro"]
        F["_oqs_ossl_* Function Wrappers"]
        G["_oqs_ossl_sym_* Function Pointers"]
    end

    subgraph "OpenSSL Function Usage"
        H["liboqs Code"]
        I["OSSL_FUNC(function_name)"]
    end

    H --> I
    I -->|"OQS_DLOPEN_OPENSSL=ON"| F
    I -->|"OQS_DLOPEN_OPENSSL=OFF"| J["Direct OpenSSL Call"]
    
    F --> K["ENSURE_LIBRARY Macro"]
    K --> L["Check if library loaded"]
    L -->|"Not loaded"| A
    A --> C
    A --> M["For each function"]
    M --> B
    B --> D
    
    F --> G
    G -->|"Initialized by dlsym()"| N["OpenSSL Functions"]
```

Sources: [src/common/ossl_helpers.c:308-387](), [src/common/ossl_helpers.h:43-57](), [CMakeLists.txt:195-207]()

### Implementation Details

The dynamic loading implementation uses a combination of macros and function pointers:

1. The `OSSL_FUNC()` macro redirects function calls to wrapper functions when `OQS_DLOPEN_OPENSSL` is defined
2. Wrapper functions (`_oqs_ossl_*`) ensure the library is loaded and call the actual function via a function pointer
3. Function pointers (`_oqs_ossl_sym_*`) are initialized by `dlsym()` when the library is first loaded
4. The `ensure_library()` function loads the OpenSSL library using `dlopen()` and initializes all function pointers

This approach allows liboqs to use OpenSSL functions without directly linking against the OpenSSL library.

Sources: [src/common/ossl_helpers.c:308-387](), [src/common/ossl_functions.h:1-68]()

## Build System Integration

The build system handles the integration of external libraries through CMake configuration options and target properties.

```mermaid
flowchart TD
    subgraph "CMake Configuration"
        A["OQS_USE_OPENSSL Option"]
        B["OPENSSL_ROOT_DIR Variable"]
        C["OQS_DLOPEN_OPENSSL Option"]
    end

    subgraph "Build System Actions"
        D["find_package(OpenSSL 1.1.1)"]
        E["Configure oqsconfig.h"]
        F["Link Libraries"]
        G["Extract SONAME for dlopen"]
    end

    subgraph "Build Outputs"
        H["liboqs Library"]
        I["oqsconfig.h Header"]
        J["OQS_OPENSSL_CRYPTO_SONAME Definition"]
    end

    A -->|"ON"| D
    B --> D
    C -->|"ON"| G
    
    D --> E
    D --> F
    G --> J
    
    E --> I
    F -->|"OQS_DLOPEN_OPENSSL=OFF"| K["target_link_libraries(oqs PRIVATE ${OPENSSL_CRYPTO_LIBRARY})"]
    F -->|"OQS_DLOPEN_OPENSSL=ON"| L["target_link_libraries(oqs PRIVATE ${CMAKE_DL_LIBS})"]
    
    K --> H
    L --> H
    I --> H
```

Sources: [CMakeLists.txt:183-208](), [src/CMakeLists.txt:101-109]()

## Troubleshooting

### Common Issues

1. **OpenSSL not found**: Ensure OpenSSL 1.1.1 or later is installed. You may need to set `OPENSSL_ROOT_DIR` on macOS or other systems.

2. **cuPQC integration fails**: Verify that:
   - CMake 3.18 or later is installed
   - CUDA toolkit is installed and in PATH
   - cuPQC 0.2.0 or later is installed
   - You're using a compatible compiler

3. **libjade integration fails on unsupported platform**: libjade implementations are only available on Linux and Darwin on x86_64 processors.

Sources: [CMakeLists.txt:154-156](), [CONFIGURE.md:105-226]()

## Conclusion

External library integration in liboqs provides flexible options for optimizing performance, enhancing security, and leveraging specialized implementations of post-quantum cryptographic algorithms. By configuring the appropriate build options, users can choose which external libraries to use based on their specific requirements for performance, security, and platform compatibility.

For information about general build configuration options, see [Building and Configuring](#3).