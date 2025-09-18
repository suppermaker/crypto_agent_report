# Platform Optimization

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



This page documents how liboqs detects and utilizes platform-specific optimizations to improve the performance of post-quantum cryptographic algorithms. It covers runtime CPU feature detection, compiler optimizations, and architecture-specific implementations. For information about selecting which algorithms to include in your build, see [Algorithm Selection](#3.2).

## Overview of Platform Optimization in liboqs

liboqs provides several mechanisms to optimize performance across different platforms:

1. **Runtime CPU feature detection**: Automatically detects available CPU extensions (AVX2, AES-NI, ARM crypto extensions, etc.)
2. **Distributed builds**: Includes multiple implementations of performance-critical code optimized for different CPU features
3. **Architecture-specific optimizations**: Provides specialized implementations for x86_64, ARM64, and other architectures
4. **Compiler optimizations**: Uses platform-specific compiler flags to improve performance
5. **External library acceleration**: Optional use of OpenSSL and other libraries for optimized cryptographic primitives

These optimizations are controlled through CMake build options, with sensible defaults for most use cases.

Sources: [CMakeLists.txt:23-30](), [.CMake/compiler_opts.cmake:1-42]()

## CPU Feature Detection System

liboqs includes a sophisticated system for runtime detection of CPU features, allowing optimized code paths to be selected dynamically.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        A["OQS_DIST_BUILD=ON/OFF"]
        B["OQS_OPT_TARGET=auto/generic/specific"]
    end
    
    subgraph "Runtime CPU Feature Detection"
        C["OQS_CPU_has_extension()"]
        D["set_available_cpu_extensions()"]
        E["cpu_ext_data[] Array"]
    end
    
    subgraph "Platform-Specific Detection"
        F["x86_64 Detection\n(CPUID instruction)"]
        G["ARM64 Detection\n(getauxval/sysctlbyname)"]
        H["Other Platforms"]
    end
    
    subgraph "CPU Extensions"
        I["x86: AVX, AVX2, AES-NI, BMI1/2, etc."]
        J["ARM: NEON, AES, SHA2, SHA3"]
    end
    
    A -->|"Controls"| C
    B -->|"Influences"| D
    D -->|"Populates"| E
    C -->|"Reads"| E
    
    F -->|"Used by"| D
    G -->|"Used by"| D
    H -->|"Used by"| D
    
    D -->|"Detects"| I
    D -->|"Detects"| J
```

Sources: [tests/system_info.c:95-201](), [src/oqsconfig.h.cmake:48-65]()

### How CPU Feature Detection Works

1. At runtime, if `OQS_DIST_BUILD` is enabled, liboqs calls architecture-specific code to detect CPU features
2. For x86_64, it uses the CPUID instruction to detect features like AVX, AVX2, AES-NI
3. For ARM, it uses platform-specific mechanisms like `getauxval` on Linux or `sysctlbyname` on macOS
4. The detected features are stored in the `cpu_ext_data` array
5. The `OQS_CPU_has_extension` function is then used by algorithm implementations to choose optimized code paths

```c
// Example usage in code
if (OQS_CPU_has_extension(OQS_CPU_EXT_AVX2)) {
    // Use AVX2-optimized implementation
} else if (OQS_CPU_has_extension(OQS_CPU_EXT_AVX)) {
    // Fall back to AVX implementation
} else {
    // Use portable C implementation
}
```

Sources: [src/common/sha3/xkcp_sha3x4.c:34-74](), [src/common/sha3/xkcp_sha3.c:40-84]()

## Building for Optimal Performance

### CMake Build Options for Optimization

liboqs provides several CMake options to control optimizations:

| Option | Description | Default |
|--------|-------------|---------|
| `OQS_DIST_BUILD` | Build with multiple implementations for runtime CPU detection | ON |
| `OQS_OPT_TARGET` | Target architecture for optimization: "auto", "generic", or specific CPU | auto |
| `OQS_USE_OPENSSL` | Use OpenSSL for optimized cryptographic primitives | ON (Linux/macOS), OFF (Windows) |
| `OQS_USE_CUPQC` | Use NVIDIA cuPQC for GPU-accelerated implementations | OFF |
| `OQS_LIBJADE_BUILD` | Use formally verified implementations from libjade | OFF |

Sources: [CMakeLists.txt:23-30](), [.CMake/alg_support.cmake:55-60](), [.CMake/compiler_opts.cmake:1-42]()

### Platform-Specific Optimization Flags

```mermaid
flowchart TD
    A["CMake Configuration"] -->|"Detects"| B["Compiler/Platform"]
    
    B -->|"GCC"| C["GCC Flags"]
    B -->|"Clang"| D["Clang Flags"]
    B -->|"MSVC"| E["MSVC Flags"]
    
    C -->|"Debug"| F1["GCC Debug Flags\n-ggdb3, -Wstrict-overflow"]
    C -->|"Release"| F2["GCC Release Flags\n-O3, -fomit-frame-pointer\n-fdata-sections, -ffunction-sections"]
    
    D -->|"Debug"| G1["Clang Debug Flags\n-g3, -fno-omit-frame-pointer"]
    D -->|"Release"| G2["Clang Release Flags\n-O3, -fomit-frame-pointer"]
    
    E -->|"Debug"| H1["MSVC Debug Flags"]
    E -->|"Release"| H2["MSVC Release Flags\n/MT"]
    
    subgraph "OQS_OPT_TARGET Settings"
        I1["auto: -march=native (x86) or -mcpu=native (ARM)"]
        I2["generic: Default architecture flags"]
        I3["specific: -march=<target> (x86) or -mcpu=<target> (ARM)"]
    end
    
    C --- I1
    C --- I2
    C --- I3
    D --- I1
    D --- I2
    D --- I3
```

Sources: [.CMake/compiler_opts.cmake:39-95](), [.CMake/compiler_opts.cmake:153-199]()

### Selecting Optimization Target

The `OQS_OPT_TARGET` option controls architecture-specific optimizations:

- `auto`: Optimizes for the CPU running the build (uses `-march=native` or `-mcpu=native`)
- `generic`: Uses conservative defaults compatible with most CPUs in the architecture family
- specific value (e.g., `skylake`, `cortex-a72`): Optimizes for the specified CPU model

```bash
# Example: Build optimized for current CPU
cmake -DOQS_OPT_TARGET=auto ..

# Example: Build for maximum compatibility
cmake -DOQS_OPT_TARGET=generic ..

# Example: Build optimized for specific CPU model
cmake -DOQS_OPT_TARGET=skylake ..
```

Sources: [.CMake/compiler_opts.cmake:49-83](), [CMakeLists.txt:38]()

## Architecture-Specific Optimizations

liboqs includes specialized implementations for different architectures:

### x86_64 Optimizations

- **AVX2**: Used for vectorized operations in many algorithms (ML-KEM, ML-DSA, etc.)
- **AES-NI**: Hardware-accelerated AES implementations
- **PCLMULQDQ**: Used for efficient GCM operations
- **BMI1/2**: Used for bit manipulation operations
- **ADX**: Used for multi-precision arithmetic
- **AVX512**: Used for optimized SHA3 implementations when available

### ARM64 Optimizations

- **NEON**: Vector operations for many algorithms
- **Crypto Extensions**: Hardware-accelerated AES, SHA-2, SHA-3 operations

### Optimization Selection Process

```mermaid
flowchart TD
    A["Algorithm Implementation"] -->|"Needs Optimization"| B["Check Build Configuration"]
    
    B -->|"OQS_DIST_BUILD=ON"| C["Runtime Selection"]
    B -->|"OQS_DIST_BUILD=OFF"| D["Compile-Time Selection"]
    
    C -->|"Check CPU Features"| E["OQS_CPU_has_extension()"]
    E -->|"AVX512 Available"| F0["Use AVX512 Implementation"]
    E -->|"AVX2 Available"| F1["Use AVX2 Implementation"]
    E -->|"NEON Available"| F2["Use NEON Implementation"]
    E -->|"No Extensions"| F3["Use Portable C Implementation"]
    
    D -->|"Check OQS_OPT_TARGET"| G["Compile with Target-Specific Flags"]
    G -->|"Target Has AVX512"| H0["Compile AVX512 Code"]
    G -->|"Target Has AVX2"| H1["Compile AVX2 Code"]
    G -->|"Target Has NEON"| H2["Compile NEON Code"]
    G -->|"Target is Generic"| H3["Compile Portable Code"]
```

Sources: [src/common/sha3/xkcp_sha3.c:40-84](), [src/common/sha3/xkcp_sha3x4.c:34-74](), [.CMake/alg_support.cmake:82-86]()

## Cryptographic Primitive Optimizations

liboqs optimizes cryptographic primitives that are heavily used in post-quantum algorithms:

### AES Implementations

1. **OpenSSL**: When `OQS_USE_AES_OPENSSL=ON`, uses OpenSSL's optimized implementations
2. **AES-NI**: Hardware-accelerated implementation for x86_64 with AES-NI support
3. **ARM Crypto**: Hardware-accelerated implementation for ARM64 with crypto extensions
4. **C reference**: Portable C implementation as fallback

### SHA-2 and SHA-3 Implementations

1. **OpenSSL**: When `OQS_USE_SHA2_OPENSSL=ON` or `OQS_USE_SHA3_OPENSSL=ON`
2. **ARM Crypto**: Hardware-accelerated SHA implementations on supported ARM processors
3. **AVX2**: Optimized XKCP SHA-3 implementation for AVX2-capable processors
4. **AVX512VL**: Highly optimized SHA-3 implementation for processors with AVX512VL support
5. **C reference**: Portable implementations as fallback

```mermaid
flowchart TD
    A["SHA3 Implementation Selection"] -->|"OQS_USE_SHA3_OPENSSL=ON"| B["OpenSSL SHA3"]
    A -->|"OQS_USE_SHA3_OPENSSL=OFF"| C["Check CPU Features"]
    
    C -->|"OQS_USE_SHA3_AVX512VL=ON\nAVX512 Available"| D["AVX512VL SHA3"]
    C -->|"OQS_ENABLE_SHA3_xkcp_low_avx2=ON\nAVX2 Available"| E["AVX2 SHA3"]
    C -->|"No Extensions"| F["Portable C SHA3"]
```

Sources: [src/common/CMakeLists.txt:20-73](), [src/common/sha3/xkcp_sha3.c:40-84](), [.CMake/alg_support.cmake:82-86]()

## External Acceleration Libraries

liboqs can leverage external libraries for additional optimizations:

### OpenSSL Integration

- Provides optimized implementations of AES, SHA-2, SHA-3
- Controlled by `OQS_USE_OPENSSL`, `OQS_USE_AES_OPENSSL`, `OQS_USE_SHA2_OPENSSL`, and `OQS_USE_SHA3_OPENSSL`
- Can be dynamically loaded at runtime with `OQS_DLOPEN_OPENSSL` option

### NVIDIA cuPQC Integration

- Provides GPU-accelerated implementations for supported algorithms (e.g., ML-KEM)
- Controlled by `OQS_USE_CUPQC`
- Requires CUDA-capable NVIDIA GPU
- Targets CUDA compute capabilities 80 and 90 by default

### libjade Integration

- Provides formally verified implementations of algorithms
- Controlled by `OQS_LIBJADE_BUILD`
- Currently limited to Linux and Darwin on x86_64
- Currently supports Kyber512 and Kyber768 KEMs

```mermaid
flowchart TD
    A["External Acceleration Options"] --> B["OpenSSL Integration"]
    A --> C["NVIDIA cuPQC Integration"]
    A --> D["libjade Integration"]
    
    B --> B1["OQS_USE_OPENSSL"]
    B --> B2["OQS_USE_AES_OPENSSL"]
    B --> B3["OQS_USE_SHA2_OPENSSL"]
    B --> B4["OQS_USE_SHA3_OPENSSL"]
    B --> B5["OQS_DLOPEN_OPENSSL"]
    
    C --> C1["OQS_USE_CUPQC"]
    C --> C2["CMAKE_CUDA_ARCHITECTURES"]
    
    D --> D1["OQS_LIBJADE_BUILD"]
    D --> D2["OQS_ENABLE_LIBJADE_KEM_KYBER"]
```

Sources: [CMakeLists.txt:144-156](), [.CMake/alg_support.cmake:55-86](), [.CMake/alg_support.cmake:227-234]()

## Testing and Benchmarking Performance

liboqs includes tools to measure and compare the performance of different optimizations:

### Benchmark Tools

- `speed_kem`: Benchmarks KEM operations
- `speed_sig`: Benchmarks signature operations
- `speed_sig_stfl`: Benchmarks stateful signature operations
- `speed_common`: Benchmarks cryptographic primitives

### System Information Tool

The library includes functionality to display system information and available optimizations:

```
System Information Example Output:
Target platform:  x86_64-Linux
Compiler:         gcc (11.4.0)
OQS version:      0.14.0-dev
OpenSSL enabled:  Yes (OpenSSL 3.0.2)
AES:              NI
SHA-2:            OpenSSL
SHA-3:            AVX512VL
CPU exts active:  AVX AVX2 BMI1 BMI2 PCLMULQDQ POPCNT AES
```

The system information output shows:
- Target platform and compiler
- OQS version
- External library usage (OpenSSL)
- Implementation choices for cryptographic primitives
- Active CPU extensions

Sources: [tests/system_info.c:9-313](), [tests/speed_common.c:1-85]()

## Best Practices for Optimal Performance

1. **For production distributions**:
   - Use `OQS_DIST_BUILD=ON` to include optimizations for multiple CPU variants
   - This ensures good performance across different deployment targets

2. **For specific deployment environments**:
   - If you know the exact CPU model, use `OQS_DIST_BUILD=OFF` and `OQS_OPT_TARGET=specific-cpu`
   - This produces smaller binaries optimized for your target

3. **For maximum performance**:
   - Enable OpenSSL integration with `OQS_USE_OPENSSL=ON`
   - If using NVIDIA GPUs, enable cuPQC with `OQS_USE_CUPQC=ON`
   - For x86_64, ensure your CPU supports AVX2 or AVX512 for best performance
   - For ARM64, ensure your CPU supports NEON and crypto extensions

4. **For embedded environments**:
   - Use `OQS_EMBEDDED_BUILD=ON`
   - Set appropriate optimization targets for your embedded CPU
   - Provide a custom random number generator using `OQS_randombytes_custom_algorithm()`

Sources: [CMakeLists.txt:23-30](), [.CMake/compiler_opts.cmake:1-42](), [src/common/rand/rand.c:48-54](), [CONFIGURE.md:215-222]()

## Platform Support Tiers

liboqs classifies platforms into support tiers:

### Tier 1 (Guaranteed to work)
- x86_64/amd64 for Ubuntu Linux (Noble)
- x86_64/amd64 for MacOS (XCode 15)
- aarch64 for Ubuntu (Noble)
- aarch64 for MacOS (XCode 15 and 16)
- armhf/ARM7 and aarch64 emulation on Ubuntu

### Tier 2 (Guaranteed to build)
- x86_64/amd64 for Windows (Visual Studio 2022 and 2025)
- armeabi-v7a, arm64-v8a, x86, x86_64 for Android
- aarch64 for Apple iOS and tvOS
- arm64, arm (32 bit), x86, x86_64, riscv32, riscv64 for Zephyr

### Tier 3 (May or may not work)
- x86 for Windows
- ppc64le for Ubuntu
- s390x for Ubuntu
- loongarch64 for Debian Linux
- NVIDIA GPU architectures with x86_64 CPU for Linux

Sources: [CMakeLists.txt:68-142]()

## Cross-Compilation

liboqs supports cross-compilation for various platforms. The process typically involves:

1. Setting up the appropriate toolchain file
2. Using the appropriate CMake options for the target architecture

For detailed information on cross-compilation, refer to the project wiki.

Sources: [README.md:184-186]()