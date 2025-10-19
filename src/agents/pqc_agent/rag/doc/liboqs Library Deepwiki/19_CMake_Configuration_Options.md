# CMake Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.CMake/alg_support.cmake](.CMake/alg_support.cmake)
- [.CMake/compiler_opts.cmake](.CMake/compiler_opts.cmake)
- [.CMake/detect_gcc_clang_intrinsics.c](.CMake/detect_gcc_clang_intrinsics.c)
- [.CMake/gcc_clang_intrinsics.cmake](.CMake/gcc_clang_intrinsics.cmake)
- [.CMake/toolchain_rasppi.cmake](.CMake/toolchain_rasppi.cmake)
- [.CMake/toolchain_windows-amd64.cmake](.CMake/toolchain_windows-amd64.cmake)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CMakeLists.txt](CMakeLists.txt)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONFIGURE.md](CONFIGURE.md)
- [CONTRIBUTORS](CONTRIBUTORS)
- [RELEASE.md](RELEASE.md)
- [SECURITY.md](SECURITY.md)
- [scripts/copy_from_upstream/.CMake/alg_support.cmake/add_enable_by_alg.fragment](scripts/copy_from_upstream/.CMake/alg_support.cmake/add_enable_by_alg.fragment)
- [scripts/copy_from_upstream/src/sig/family/CMakeLists.txt](scripts/copy_from_upstream/src/sig/family/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/common/CMakeLists.txt](src/common/CMakeLists.txt)
- [src/common/rand/rand.c](src/common/rand/rand.c)
- [src/common/sha3/xkcp_sha3.c](src/common/sha3/xkcp_sha3.c)
- [src/common/sha3/xkcp_sha3x4.c](src/common/sha3/xkcp_sha3x4.c)
- [src/oqsconfig.h.cmake](src/oqsconfig.h.cmake)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/speed_common.c](tests/speed_common.c)
- [tests/system_info.c](tests/system_info.c)
- [tests/test_sha3.c](tests/test_sha3.c)

</details>



This document describes all the CMake configuration options available for building the liboqs library. These options allow you to customize the build process to include only the algorithms you need, optimize for your target platform, and control how the library interacts with external dependencies.

For information about the general build process, see [Building and Configuring](#3).

## Overview of the Configuration System

The liboqs build system is based on CMake, with configuration options defined in several files:
- The main `CMakeLists.txt` file at the root of the project
- Algorithm-specific options in `.CMake/alg_support.cmake`
- Compiler and optimization options in `.CMake/compiler_opts.cmake`

Options are specified when generating the build files using the `-D` flag:

```
cmake -DOPTION_NAME=VALUE ..
```

Multiple options can be specified in a single command:

```
cmake -DBUILD_SHARED_LIBS=ON -DOQS_USE_OPENSSL=OFF ..
```

### Configuration System Architecture

```mermaid
flowchart TD
    subgraph "CMake Configuration Files"
        A["CMakeLists.txt"]
        B[".CMake/alg_support.cmake"]
        C[".CMake/compiler_opts.cmake"]
    end
    
    subgraph "Configuration Categories"
        D["General Build Options"]
        E["Algorithm Selection"]
        F["Platform Optimization"]
        G["External Libraries"]
        H["Debugging & Testing"]
        I["Other Options"]
    end
    
    subgraph "Build System Components"
        J["Algorithm Registration"]
        K["CPU Feature Detection"]
        L["External Library Integration"]
        M["Compiler Flags & Optimization"]
    end
    
    subgraph "Build Outputs"
        N["Library (liboqs.a/.so)"]
        O["Headers (oqs.h, kem.h, sig.h)"]
        P["Tests (test_kem, test_sig, etc.)"]
        Q["Documentation (Doxygen)"]
    end
    
    A --> B
    A --> C
    
    B --> E
    C --> F
    C --> M
    
    D --> A
    E --> J
    F --> K
    F --> M
    G --> L
    H --> M
    I --> A
    
    J --> N
    K --> N
    L --> N
    M --> N
    
    A --> O
    A --> P
    A --> Q
    
    J --- K
```

Sources: [CMakeLists.txt:20-52](), [.CMake/compiler_opts.cmake:1-42]()

## General Build Options

### BUILD_SHARED_LIBS
Controls whether liboqs is built as a static or shared library.
- `OFF` (default): Build a static library (`liboqs.a`)
- `ON`: Build a shared/dynamic library (`liboqs.so|dylib|dll`)

### CMAKE_BUILD_TYPE
Sets the build type, affecting compiler optimizations and debugging information.
- `Debug`: No optimizations, includes debugging information
- `Release` (default): Full optimizations, no debugging information
- `RelWithDebInfo`: Optimizations with debugging information

### CMAKE_INSTALL_PREFIX
Sets the installation location for the library and headers. This follows the standard CMake convention.

### OQS_BUILD_ONLY_LIB
Controls whether only the library is built or additional targets are included.
- `OFF` (default): Build library, tests, documentation, and other targets
- `ON`: Build only the library, exclude test programs, documentation, etc.

Sources: [CMakeLists.txt:24](), [CMakeLists.txt:40-42](), [CMakeLists.txt:286-309]()

## Algorithm Selection Options

The liboqs library supports a variety of post-quantum cryptographic algorithms, including Key Encapsulation Mechanisms (KEMs) and signature algorithms (SIGs). Several options control which algorithms are included in the build.

### Algorithm Selection Hierarchy

```mermaid
flowchart TD
    subgraph "Algorithm Selection Hierarchy"
        A["OQS_ALGS_ENABLED (Highest Priority)"]
        B["OQS_MINIMAL_BUILD (Second Priority)"]
        C["OQS_ENABLE_KEM_* Family Options"]
        D["OQS_ENABLE_SIG_* Family Options"]
        E["OQS_ENABLE_SIG_STFL_* Family Options"]
        F["OQS_ENABLE_KEM_*_* Variant Options"]
        G["OQS_ENABLE_SIG_*_* Variant Options"]
        H["OQS_ENABLE_SIG_STFL_*_* Variant Options"]
    end
    
    subgraph "Algorithm Registration"
        I["KEM Algorithm Implementations"]
        J["SIG Algorithm Implementations"]
        K["SIG_STFL Algorithm Implementations"]
        L["OQS_KEM API (kem.c)"]
        M["OQS_SIG API (sig.c)"]
        N["OQS_SIG_STFL API (sig_stfl.c)"]
    end
    
    A -->|Overrides all other options| I
    A -->|Overrides all other options| J
    A -->|Overrides all other options| K
    
    B -->|Overrides family and variant options| I
    B -->|Overrides family and variant options| J
    B -->|Overrides family and variant options| K
    
    C -->|Enables/disables family| F
    D -->|Enables/disables family| G
    E -->|Enables/disables family| H
    
    F -->|Enables/disables specific algorithm| I
    G -->|Enables/disables specific algorithm| J
    H -->|Enables/disables specific algorithm| K
    
    I --> L
    J --> M
    K --> N
```

Sources: [CONFIGURE.md:59-67](), [CMakeLists.txt:25]()

### OQS_ALGS_ENABLED
Selects a predefined set of algorithms to include in the build.
- `STD`: Only NIST standardized algorithms (ML-KEM and ML-DSA)
- `NIST_R4`: Algorithms from NIST Round 4
- `NIST_SIG_ONRAMP`: Algorithms from NIST signature "onramp"
- `All` (default): All available algorithms

If this option is set, it takes precedence over individual algorithm selection options.

### OQS_ENABLE_KEM_ALG/OQS_ENABLE_SIG_ALG/OQS_ENABLE_SIG_STFL_ALG
Controls the inclusion of algorithm families, where `ALG` is replaced with the algorithm name (e.g., `OQS_ENABLE_KEM_BIKE`).
- `ON` (default): Include the algorithm family
- `OFF`: Exclude the algorithm family

For each algorithm family that is enabled, additional options become available to control individual variants. For example, enabling `OQS_ENABLE_KEM_BIKE` makes available the options `OQS_ENABLE_KEM_bike_l1`, `OQS_ENABLE_KEM_bike_l3`, etc.

### OQS_MINIMAL_BUILD
Specifies a semicolon-delimited list of specific algorithms to include in a minimal build. Only the listed algorithms will be included, resulting in a minimal-size library.

Example: `-DOQS_MINIMAL_BUILD="KEM_kyber_768;SIG_dilithium_3"`

Sources: [CONFIGURE.md:79-82](), [CMakeLists.txt:25]()

### Stateful Signatures
Three options control stateful signature support:
- `OQS_ENABLE_SIG_STFL_XMSS`: Enable XMSS algorithms
- `OQS_ENABLE_SIG_STFL_LMS`: Enable LMS algorithms
- `OQS_HAZARDOUS_EXPERIMENTAL_ENABLE_SIG_STFL_KEY_SIG_GEN`: Enable key generation and signing for stateful signatures (security risk)

All three are `OFF` by default. When all three are `ON`, stateful signatures are fully functional for key generation, signing, and verification. When only the first two are `ON`, only verification is available.

Sources: [CONFIGURE.md:136-156](), [CMakeLists.txt:72-80]()

## Platform and Optimization Options

### Platform Optimization System

```mermaid
flowchart TD
    subgraph "Optimization Configuration"
        A["OQS_DIST_BUILD"]
        B["OQS_OPT_TARGET"]
        C["OQS_USE_*_INSTRUCTIONS"]
    end
    
    subgraph "Build-time Configuration"
        D["Compiler Flags (-march, -mcpu)"]
        E["CPU Feature Detection Macros"]
        F["Algorithm Implementation Selection"]
    end
    
    subgraph "Runtime Components"
        G["OQS_CPU_has_extension()"]
        H["Implementation Dispatch Tables"]
        I["Algorithm Implementation Selection"]
    end
    
    subgraph "Algorithm Implementations"
        J["Reference Implementation"]
        K["AVX2 Optimized Implementation"]
        L["ARM NEON Optimized Implementation"]
        M["CUDA/GPU Optimized Implementation"]
    end
    
    A -->|ON: Runtime dispatch| G
    A -->|OFF: Build-time selection| D
    
    B -->|Sets optimization target| D
    C -->|Enables/disables features| E
    
    D --> F
    E --> F
    F -->|Selects at build time| J
    F -->|Selects at build time| K
    F -->|Selects at build time| L
    F -->|Selects at build time| M
    
    G --> H
    H --> I
    I -->|Selects at runtime| J
    I -->|Selects at runtime| K
    I -->|Selects at runtime| L
    I -->|Selects at runtime| M
```

Sources: [.CMake/compiler_opts.cmake:10-94](), [CMakeLists.txt:23](), [CMakeLists.txt:38]()

### OQS_DIST_BUILD
Controls whether the library is built for distribution or a single machine.
- `ON` (default): Build for any CPU of the target architecture, with runtime dispatch
- `OFF`: Build with optimizations specific to the target micro-architecture

When built for distribution, the library includes multiple implementations of algorithms and selects the appropriate one at runtime based on CPU feature detection. When built for a single machine, only the best implementation for the target CPU is included.

Sources: [CONFIGURE.md:86-96](), [CMakeLists.txt:23]()

### OQS_OPT_TARGET
Specifies the optimization target when `OQS_DIST_BUILD=OFF` and the compiler is GCC or Clang.
- `auto` (default): Use `-march=native` or `-mcpu=native`
- `generic`: Use basic architecture flags (e.g., `-march=x86-64` or `-mcpu=cortex-a53`)
- Any valid target for `-march` (on x86-64) or `-mcpu` (on ARM)

Sources: [CONFIGURE.md:158-164](), [CMakeLists.txt:38]()

### OQS_USE_CPUFEATURE_INSTRUCTIONS
Controls whether specific CPU feature instructions are used in the build. These options are automatically set based on the detected CPU features but can be manually overridden.

On x86-64:
- `OQS_USE_AES_INSTRUCTIONS`: Use AES-NI instructions
- `OQS_USE_AVX_INSTRUCTIONS`: Use AVX instructions
- `OQS_USE_AVX2_INSTRUCTIONS`: Use AVX2 instructions
- `OQS_USE_AVX512_INSTRUCTIONS`: Use AVX-512 instructions
- `OQS_USE_BMI1_INSTRUCTIONS`: Use BMI1 instructions
- `OQS_USE_BMI2_INSTRUCTIONS`: Use BMI2 instructions
- `OQS_USE_PCLMULQDQ_INSTRUCTIONS`: Use PCLMULQDQ instructions
- `OQS_USE_VPCLMULQDQ_INSTRUCTIONS`: Use VPCLMULQDQ instructions
- `OQS_USE_POPCNT_INSTRUCTIONS`: Use POPCNT instructions
- `OQS_USE_SSE_INSTRUCTIONS`: Use SSE instructions
- `OQS_USE_SSE2_INSTRUCTIONS`: Use SSE2 instructions
- `OQS_USE_SSE3_INSTRUCTIONS`: Use SSE3 instructions

On ARM64v8:
- `OQS_USE_ARM_AES_INSTRUCTIONS`: Use ARM AES instructions
- `OQS_USE_ARM_SHA2_INSTRUCTIONS`: Use ARM SHA2 instructions
- `OQS_USE_ARM_SHA3_INSTRUCTIONS`: Use ARM SHA3 instructions
- `OQS_USE_ARM_NEON_INSTRUCTIONS`: Use ARM NEON instructions

Sources: [CONFIGURE.md:98-105](), [.CMake/compiler_opts.cmake:88-94]()

## External Libraries and Integration

### OQS_USE_OPENSSL
Controls whether OpenSSL is used as a cryptographic provider.
- `ON` (default): Use OpenSSL for supported crypto operations
- `OFF`: Use liboqs's internal implementations

When `ON`, additional options become available:
- `OQS_USE_AES_OPENSSL`: Use OpenSSL's AES implementation
- `OQS_USE_SHA2_OPENSSL`: Use OpenSSL's SHA-2 implementation
- `OQS_USE_SHA3_OPENSSL`: Use OpenSSL's SHA-3 implementation

The default settings are optimized for performance, with `OQS_USE_AES_OPENSSL` and `OQS_USE_SHA2_OPENSSL` enabled by default, and `OQS_USE_SHA3_OPENSSL` disabled.

Sources: [CONFIGURE.md:107-121](), [CMakeLists.txt:183-207]()

### OQS_DLOPEN_OPENSSL
Controls whether OpenSSL is dynamically loaded at runtime.
- `ON`: Load OpenSSL dynamically using `dlopen`
- `OFF` (default): Link OpenSSL at compile time

This option is useful when integrating liboqs into other cryptographic libraries that may have their own OpenSSL dependencies. It only has an effect on systems that support `dlopen` and use the ELF binary format.

Sources: [CONFIGURE.md:123-127](), [CMakeLists.txt:195-207]()

### OQS_USE_CUPQC
Controls whether NVIDIA's cuPQC library is used for GPU acceleration.
- `ON`: Use cuPQC where available (currently only for ML-KEM)
- `OFF` (default): No GPU acceleration

When enabled, liboqs may not run correctly on machines without supported GPUs.

Sources: [CONFIGURE.md:129-134](), [CMakeLists.txt:30, 144-152]()

### OQS_LIBJADE_BUILD
Controls whether Libjade implementations are used for supported algorithms.
- `ON`: Use Libjade implementations where available
- `OFF` (default): Use standard implementations

Libjade provides high-assurance implementations of cryptographic algorithms with formal verification. Currently, it supports Kyber512 and Kyber768 KEMs, and only on Linux and Darwin-based operating systems on x86-64 platforms.

Sources: [CONFIGURE.md:214-220](), [CMakeLists.txt:26](), [CMakeLists.txt:154-156]()

## Debugging and Testing Options

### USE_SANITIZER
Enables sanitizers when using Clang and `CMAKE_BUILD_TYPE=Debug`.
- `Address`: AddressSanitizer for memory errors
- `Memory`: MemorySanitizer for uninitialized memory access
- `MemoryWithOrigins`: MemorySanitizer with origin tracking
- `Undefined`: UndefinedBehaviorSanitizer
- `Thread`: ThreadSanitizer for data races
- `Leak`: LeakSanitizer for memory leaks

Sources: [CONFIGURE.md:176-187](), [.CMake/compiler_opts.cmake:116-140]()

### OQS_ENABLE_TEST_CONSTANT_TIME
Enables testing for constant-time behavior to detect potential timing side channels.
- `ON`: Enable constant-time testing
- `OFF` (default): Disable constant-time testing

This option requires `CMAKE_BUILD_TYPE=Debug`.

Sources: [CONFIGURE.md:189-195](), [tests/CMakeLists.txt:3](), [tests/CMakeLists.txt:209-213]()

### OQS_BUILD_FUZZ_TESTS
Controls whether fuzz tests are built to help find vulnerabilities.
- `ON`: Build fuzz tests
- `OFF` (default): Do not build fuzz tests

This option is only available when using Clang as the compiler.

Sources: [CONFIGURE.md:229-233](), [CMakeLists.txt:33-35](), [tests/CMakeLists.txt:114-120]()

## Other Options

### OQS_EMBEDDED_BUILD
Controls whether liboqs is built for embedded environments with limited standard library support.
- `ON`: Build for embedded environments
- `OFF` (default): Build for regular environments

When enabled, calls to standard library functions typically not present in bare-metal embedded environments are excluded from compilation. Currently, this primarily affects random number generation.

Sources: [CONFIGURE.md:197-211](), [CMakeLists.txt:29]()

### OQS_STRICT_WARNINGS
Controls whether strict compiler warnings are enabled and treated as errors.
- `ON`: Enable all warnings and treat them as errors
- `OFF` (default): Use normal warning levels

This setting is recommended during development to catch potential issues, and it is enabled in the continuous integration system.

Sources: [CONFIGURE.md:197-200](), [CMakeLists.txt:28](), [.CMake/compiler_opts.cmake:17-25](), [.CMake/compiler_opts.cmake:94-159]()

### OQS_SPEED_USE_ARM_PMU
Controls whether the ARM Performance Monitoring Unit is used for benchmarking.
- `ON`: Use ARM PMU for more accurate cycle counts
- `OFF` (default): Do not use ARM PMU

When enabled, the benchmarking code will try to use the ARMv8 Performance Monitoring Unit. This requires kernel support for user-mode PMU access, which typically requires a kernel module.

Sources: [CONFIGURE.md:166-174](), [CMakeLists.txt:174]()

## Common Configuration Examples

Here are some common configuration scenarios:

### Minimal Production Build
For a minimal production build that only includes NIST standardized algorithms:

```
cmake -DOQS_ALGS_ENABLED=STD -DOQS_BUILD_ONLY_LIB=ON -DCMAKE_BUILD_TYPE=Release ..
```

### Development Build with Debugging
For development with debugging information and sanitizers:

```
cmake -DCMAKE_BUILD_TYPE=Debug -DUSE_SANITIZER=Address -DOQS_STRICT_WARNINGS=ON ..
```

### Performance-Optimized Build
For maximum performance on a specific machine:

```
cmake -DOQS_DIST_BUILD=OFF -DOQS_OPT_TARGET=native -DCMAKE_BUILD_TYPE=Release ..
```

### Build for Embedded Systems
For use in embedded environments:

```
cmake -DOQS_EMBEDDED_BUILD=ON -DOQS_MINIMAL_BUILD="KEM_kyber_768;SIG_dilithium_3" ..
```

### Build with GPU Acceleration
For GPU acceleration using NVIDIA's cuPQC:

```
cmake -DOQS_USE_CUPQC=ON -DCMAKE_CUDA_ARCHITECTURES="80 90" ..
```

## Algorithm-Specific Configuration

The liboqs library includes many different post-quantum algorithms. Each algorithm family can be enabled or disabled using its own CMake option. For example:

```
cmake -DOQS_ENABLE_KEM_BIKE=OFF -DOQS_ENABLE_SIG_DILITHIUM=ON ..
```

Within each algorithm family, individual variants can also be controlled:

```
cmake -DOQS_ENABLE_KEM_kyber_512=OFF -DOQS_ENABLE_KEM_kyber_768=ON -DOQS_ENABLE_KEM_kyber_1024=OFF ..
```

For a complete list of available algorithm options, see the `.CMake/alg_support.cmake` file.

Sources: [src/CMakeLists.txt:9-100](), [src/kem/bike/CMakeLists.txt:12-101]()