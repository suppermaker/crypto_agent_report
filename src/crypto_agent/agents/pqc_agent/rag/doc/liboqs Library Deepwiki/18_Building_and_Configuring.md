# Building and Configuring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.CMake/alg_support.cmake](.CMake/alg_support.cmake)
- [.CMake/compiler_opts.cmake](.CMake/compiler_opts.cmake)
- [.CMake/detect_gcc_clang_intrinsics.c](.CMake/detect_gcc_clang_intrinsics.c)
- [.CMake/gcc_clang_intrinsics.cmake](.CMake/gcc_clang_intrinsics.cmake)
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
- [tests/system_info.c](tests/system_info.c)
- [tests/test_sha3.c](tests/test_sha3.c)

</details>



This document explains how to build and configure liboqs, the Open Quantum Safe cryptography library. It covers the build system, configuration options, platform-specific optimizations, and algorithm selection. For information about integrating liboqs into your application, see [Integration and Usage](#5).

## Overview of the Build System

liboqs uses CMake as its build system. The build process is designed to be flexible, allowing users to customize the library for their specific needs, including selecting which post-quantum algorithms to include and enabling platform-specific optimizations.

```mermaid
flowchart TD
    A["CMake Configuration"] --> B["Build Process"]
    B --> C["Library Build"]
    B --> D["Tests Build"]
    
    C --> E["Static Library (.a/.lib)"]
    C --> F["Shared Library (.so/.dll)"]
    
    G["Configuration Options"] --> A
    H["Algorithm Selection"] --> A
    I["Platform Optimization"] --> A
    J["External Dependencies"] --> A
    
    subgraph "Configuration Options"
        G1["Build Type\n(Debug/Release)"]
        G2["Library Type\n(Static/Shared)"]
        G3["CPU Optimizations"]
        G4["OpenSSL Integration"]
    end
    
    subgraph "Algorithm Selection"
        H1["All Algorithms"]
        H2["Standards Track Only"]
        H3["Minimal Build"]
        H4["Individual Algorithm Control"]
    end
```

Sources: [CMakeLists.txt:1-336](), [.CMake/alg_support.cmake:1-576](), [CONFIGURE.md:1-245]()

## Basic Build Instructions

To build liboqs, you need CMake (version 3.15 or higher) and a C compiler. The basic build process involves the following steps:

1. Clone the repository
2. Create a build directory
3. Run CMake to configure the build
4. Build the library

```
git clone https://github.com/open-quantum-safe/liboqs.git
cd liboqs
mkdir build && cd build
cmake ..
make
```

For a more customized build, you can pass options to CMake:

```
cmake .. -DOPTION_NAME=OPTION_VALUE
```

Sources: [CMakeLists.txt:3-21](), [CONFIGURE.md:4-27]()

## Configuration Options

liboqs provides numerous configuration options to customize the build. Here are the most important ones:

### Build Type and Library Type

```mermaid
flowchart LR
    A["CMAKE_BUILD_TYPE"] --> B["Debug"]
    A --> C["Release"]
    
    D["BUILD_SHARED_LIBS"] --> E["ON (Shared Library)"]
    D --> F["OFF (Static Library)"]
```

- `CMAKE_BUILD_TYPE`: Controls optimization level and debugging information
  - `Debug`: Includes debugging information, disables optimizations
  - `Release`: Enables optimizations, default option
- `BUILD_SHARED_LIBS`: Controls whether to build a shared or static library
  - `ON`: Build as a shared library (.so/.dll)
  - `OFF`: Build as a static library (.a/.lib), default option

Sources: [CONFIGURE.md:28-47](), [CMakeLists.txt:40-52](), [.CMake/compiler_opts.cmake:113-151]()

### Algorithm Selection

liboqs supports multiple ways to control which algorithms are included in the build:

```mermaid
flowchart TD
    A["Algorithm Selection"] --> B["OQS_ALGS_ENABLED"]
    A --> C["OQS_MINIMAL_BUILD"]
    A --> D["Individual Algorithm Control"]
    
    B --> B1["All (default)"]
    B --> B2["STD (standards track only)"]
    B --> B3["NIST_R4 (NIST Round 4 only)"]
    B --> B4["NIST_SIG_ONRAMP (NIST signature onramp only)"]
    
    C --> C1["Specific algorithms only"]
    
    D --> D1["OQS_ENABLE_KEM_*"]
    D --> D2["OQS_ENABLE_SIG_*"]
    D --> D3["OQS_ENABLE_SIG_STFL_*"]
```

- `OQS_ALGS_ENABLED`: Selects a predefined set of algorithms
  - `All`: All available algorithms (default)
  - `STD`: Only standardized algorithms
  - `NIST_R4`: Only NIST Round 4 algorithms
  - `NIST_SIG_ONRAMP`: Only NIST signature onramp algorithms

- `OQS_MINIMAL_BUILD`: Builds only the specified algorithms
  - Example: `-DOQS_MINIMAL_BUILD="KEM_kyber_768;SIG_dilithium_3"`

- Individual algorithm control:
  - `OQS_ENABLE_KEM_FAMILY`: Enable/disable a KEM algorithm family
  - `OQS_ENABLE_KEM_family_variant`: Enable/disable a specific KEM variant
  - `OQS_ENABLE_SIG_FAMILY`: Enable/disable a signature algorithm family
  - `OQS_ENABLE_SIG_family_variant`: Enable/disable a specific signature variant
  - `OQS_ENABLE_SIG_STFL_FAMILY`: Enable/disable a stateful signature family

Sources: [.CMake/alg_support.cmake:52-256](), [CONFIGURE.md:52-87](), [CMakeLists.txt:227-279]()

### Platform Optimization

liboqs can be optimized for specific platforms and CPU features:

```mermaid
flowchart TD
    A["Platform Optimization"] --> B["OQS_DIST_BUILD"]
    A --> C["OQS_OPT_TARGET"]
    A --> D["CPU Feature Detection"]
    
    B --> B1["ON (Distribution Build)"]
    B --> B2["OFF (Single Machine Build)"]
    
    C --> C1["auto (Native CPU)"]
    C --> C2["generic (Generic CPU)"]
    C --> C3["specific (Custom Target)"]
    
    D --> D1["Runtime Detection"]
    D --> D2["Compile-time Detection"]
    
    subgraph "CPU Features"
        E1["AVX/AVX2/AVX512"]
        E2["AES-NI"]
        E3["BMI1/BMI2"]
        E4["POPCNT"]
        E5["ARM NEON/Crypto"]
    end
```

- `OQS_DIST_BUILD`: Controls whether to build for distribution or a single machine
  - `ON`: Build for distribution with runtime CPU feature detection (default)
  - `OFF`: Build for a single machine with compile-time optimizations

- `OQS_OPT_TARGET`: Specifies the optimization target when `OQS_DIST_BUILD=OFF`
  - `auto`: Optimize for the current CPU (default)
  - `generic`: Optimize for a generic CPU
  - Custom target: Specify a CPU architecture (e.g., `skylake`, `cortex-a53`)

- CPU feature flags: Enable/disable specific CPU features
  - `OQS_USE_AES_INSTRUCTIONS`: Use AES-NI instructions
  - `OQS_USE_AVX2_INSTRUCTIONS`: Use AVX2 instructions
  - `OQS_USE_BMI1_INSTRUCTIONS`: Use BMI1 instructions
  - `OQS_USE_ARM_NEON_INSTRUCTIONS`: Use ARM NEON instructions

Sources: [.CMake/compiler_opts.cmake:1-235](), [CONFIGURE.md:88-107](), [CMakeLists.txt:68-142](), [tests/system_info.c:95-202]()

### External Dependencies

liboqs can use external libraries for certain cryptographic operations:

```mermaid
flowchart TD
    A["External Dependencies"] --> B["OpenSSL"]
    A --> C["cuPQC (NVIDIA)"]
    
    B --> B1["OQS_USE_OPENSSL"]
    B1 --> B2["OQS_USE_AES_OPENSSL"]
    B1 --> B3["OQS_USE_SHA2_OPENSSL"]
    B1 --> B4["OQS_USE_SHA3_OPENSSL"]
    
    C --> C1["OQS_USE_CUPQC"]
```

- `OQS_USE_OPENSSL`: Enable OpenSSL integration
  - `ON`: Use OpenSSL for cryptographic primitives (default on non-Windows)
  - `OFF`: Use internal implementations (default on Windows)

- `OQS_USE_AES_OPENSSL`: Use OpenSSL for AES operations
- `OQS_USE_SHA2_OPENSSL`: Use OpenSSL for SHA-2 operations
- `OQS_USE_SHA3_OPENSSL`: Use OpenSSL for SHA-3 operations

- `OQS_USE_CUPQC`: Use NVIDIA's cuPQC library for GPU-accelerated implementations
  - `ON`: Use cuPQC where available (currently ML-KEM)
  - `OFF`: Don't use cuPQC (default)

Sources: [.CMake/alg_support.cmake:55-86](), [CONFIGURE.md:108-137](), [CMakeLists.txt:183-207](), [src/common/CMakeLists.txt:19-77]()

## Building for Different Platforms

liboqs supports various platforms and architectures, with optimizations for each:

### x86-64 Architecture

On x86-64 systems, liboqs can use various CPU extensions:

- AVX/AVX2/AVX512: Vector instructions for parallel operations
- AES-NI: Hardware acceleration for AES
- BMI1/BMI2: Bit manipulation instructions
- PCLMULQDQ: Carryless multiplication

Example build with AVX2 optimizations:
```
cmake .. -DOQS_DIST_BUILD=OFF -DOQS_OPT_TARGET=haswell
```

### ARM Architecture

On ARM systems, liboqs can use:

- NEON: Vector instructions
- Crypto extensions: Hardware acceleration for AES, SHA-2, SHA-3

Example build for ARM:
```
cmake .. -DOQS_DIST_BUILD=OFF -DOQS_OPT_TARGET=cortex-a72
```

### Other Architectures

liboqs also supports:
- PowerPC (PPC64/PPC64LE)
- s390x
- RISC-V
- LoongArch64

Sources: [CMakeLists.txt:68-142](), [.CMake/compiler_opts.cmake:49-83](), [tests/system_info.c:29-43]()

## Distribution Build vs. Single Machine Build

liboqs offers two build modes:

1. **Distribution Build** (`OQS_DIST_BUILD=ON`, default):
   - Includes code for multiple CPU microarchitectures
   - Uses runtime CPU feature detection to select the best implementation
   - Produces a larger library that works on any CPU of the target architecture
   - Suitable for distributing binaries to multiple users

2. **Single Machine Build** (`OQS_DIST_BUILD=OFF`):
   - Optimizes for a specific CPU microarchitecture
   - Only includes code for the target CPU features
   - Produces a smaller, potentially faster library
   - Only works on CPUs with the same or compatible features

```mermaid
flowchart TD
    A["OQS_DIST_BUILD"] --> B["ON (Distribution)"]
    A --> C["OFF (Single Machine)"]
    
    B --> D["Runtime CPU Feature Detection"]
    D --> E["Multiple Implementation Variants"]
    E --> F["Larger Binary Size"]
    
    C --> G["Compile-time Optimization"]
    G --> H["Single Implementation Variant"]
    H --> I["Smaller Binary Size"]
    
    J["OQS_OPT_TARGET"] --> G
```

Sources: [CONFIGURE.md:88-107](), [.CMake/compiler_opts.cmake:1-47](), [CMakeLists.txt:23-24]()

## Algorithm Selection Details

liboqs supports a wide range of post-quantum cryptographic algorithms:

### Key Encapsulation Mechanisms (KEMs)

| Family | Variants | Default Status |
|--------|----------|----------------|
| ML-KEM (FIPS 203) | 512, 768, 1024 | Enabled |
| Kyber | 512, 768, 1024 | Enabled |
| BIKE | L1, L3, L5 | Enabled (except Windows) |
| Classic McEliece | Multiple variants | Enabled |
| FrodoKEM | 640-AES, 640-SHAKE, 976-AES, 976-SHAKE, 1344-AES, 1344-SHAKE | Enabled |
| HQC | 128, 192, 256 | Disabled by default |
| NTRU Prime | sntrup761 | Enabled |

### Digital Signature Schemes

| Family | Variants | Default Status |
|--------|----------|----------------|
| ML-DSA (FIPS 204) | 44, 65, 87 | Enabled |
| Dilithium | 2, 3, 5 | Enabled |
| Falcon | 512, 1024, padded-512, padded-1024 | Enabled |
| SPHINCS+ | Multiple variants | Enabled |
| CROSS | Multiple variants | Enabled |
| MAYO | 1, 2, 3, 5 | Enabled |
| UOV | Multiple variants | Enabled |
| SNOVA | Multiple variants | Enabled |

### Stateful Signature Schemes

| Family | Variants | Default Status |
|--------|----------|----------------|
| XMSS | Multiple variants | Disabled by default |
| LMS | Multiple variants | Disabled by default |

Sources: [.CMake/alg_support.cmake:89-256](), [CONFIGURE.md:52-87](), [CONFIGURE.md:139-160]()

## Examples of Common Build Configurations

Here are some common build configurations:

### Minimal Build with Only Standardized Algorithms

```
cmake .. -DOQS_ALGS_ENABLED=STD
```

### Debug Build with OpenSSL

```
cmake .. -DCMAKE_BUILD_TYPE=Debug -DOQS_USE_OPENSSL=ON
```

### Optimized Build for a Specific CPU

```
cmake .. -DOQS_DIST_BUILD=OFF -DOQS_OPT_TARGET=skylake
```

### Shared Library Build

```
cmake .. -DBUILD_SHARED_LIBS=ON
```

### Minimal Build with Specific Algorithms

```
cmake .. -DOQS_MINIMAL_BUILD="KEM_ml_kem_768;SIG_ml_dsa_65"
```

Sources: [CONFIGURE.md:1-245](), [CMakeLists.txt:1-336]()

## Testing the Build

liboqs includes a comprehensive test suite to verify the correctness of the implementation:

```
# Build and run tests
cmake .. -DOQS_BUILD_ONLY_LIB=OFF
make
make run_tests
```

The test suite includes:
- Correctness tests for KEMs and signature schemes
- Known Answer Tests (KAT)
- Performance benchmarks
- Memory tests

Sources: [tests/CMakeLists.txt:1-246](), [CMakeLists.txt:289-312]()

## Advanced Configuration Options

### Constant-Time Testing

```
cmake .. -DOQS_ENABLE_TEST_CONSTANT_TIME=ON -DCMAKE_BUILD_TYPE=Debug
```

This enables testing for constant-time behavior, which is important for side-channel resistance.

### Embedded Build

```
cmake .. -DOQS_EMBEDDED_BUILD=ON
```

This configures liboqs for embedded environments without a full standard library.

### Sanitizers and Code Coverage

```
cmake .. -DCMAKE_BUILD_TYPE=Debug -DUSE_SANITIZER=Address
```

This enables the AddressSanitizer for detecting memory errors.

```
cmake .. -DCMAKE_BUILD_TYPE=Debug -DUSE_COVERAGE=ON
```

This enables code coverage reporting.

Sources: [CONFIGURE.md:177-238](), [.CMake/compiler_opts.cmake:113-147]()

## Installation

To install liboqs:

```
cmake .. -DCMAKE_INSTALL_PREFIX=/usr/local
make
make install
```

This will install:
- Library files in `/usr/local/lib`
- Header files in `/usr/local/include/oqs`
- CMake configuration files in `/usr/local/lib/cmake/liboqs`
- pkg-config file in `/usr/local/lib/pkgconfig`

Sources: [CMakeLists.txt:172-203](), [src/CMakeLists.txt:172-203]()

## Troubleshooting

### Common Issues

1. **Missing OpenSSL**: If CMake fails to find OpenSSL, you can specify its location:
   ```
   cmake .. -DOPENSSL_ROOT_DIR=/path/to/openssl
   ```

2. **Unsupported Architecture**: If building on an unsupported architecture:
   ```
   cmake .. -DOQS_PERMIT_UNSUPPORTED_ARCHITECTURE=ON
   ```

3. **Compiler Warnings as Errors**: To treat warnings as errors:
   ```
   cmake .. -DOQS_STRICT_WARNINGS=ON
   ```

Sources: [CMakeLists.txt:137-142](), [.CMake/compiler_opts.cmake:22-25](), [CONFIGURE.md:208-212]()

## Summary

liboqs provides a flexible build system that allows for customization based on your specific needs. The key decisions to make when building liboqs are:

1. Which algorithms to include
2. Whether to build for distribution or a specific machine
3. Which external dependencies to use
4. Debug or release build
5. Static or shared library

By understanding these options, you can create an optimized build of liboqs that meets your requirements for performance, size, and functionality.