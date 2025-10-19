# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.CMake/alg_support.cmake](.CMake/alg_support.cmake)
- [.CMake/compiler_opts.cmake](.CMake/compiler_opts.cmake)
- [.CMake/detect_gcc_clang_intrinsics.c](.CMake/detect_gcc_clang_intrinsics.c)
- [.CMake/gcc_clang_intrinsics.cmake](.CMake/gcc_clang_intrinsics.cmake)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/downstream-basic.yml](.github/workflows/downstream-basic.yml)
- [.github/workflows/downstream-release.yml](.github/workflows/downstream-release.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/platforms.yml](.github/workflows/platforms.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [CONFIGURE.md](CONFIGURE.md)
- [PLATFORMS.md](PLATFORMS.md)
- [scripts/copy_from_upstream/.CMake/alg_support.cmake/add_enable_by_alg.fragment](scripts/copy_from_upstream/.CMake/alg_support.cmake/add_enable_by_alg.fragment)
- [scripts/copy_from_upstream/src/sig/family/CMakeLists.txt](scripts/copy_from_upstream/src/sig/family/CMakeLists.txt)
- [src/common/CMakeLists.txt](src/common/CMakeLists.txt)
- [src/common/sha3/xkcp_sha3.c](src/common/sha3/xkcp_sha3.c)
- [src/common/sha3/xkcp_sha3x4.c](src/common/sha3/xkcp_sha3x4.c)
- [src/oqsconfig.h.cmake](src/oqsconfig.h.cmake)
- [tests/system_info.c](tests/system_info.c)
- [tests/test_sha3.c](tests/test_sha3.c)

</details>



This document outlines the platforms officially supported by liboqs, the tier system used to classify support levels, and platform-specific implementation details. For information about building and configuring liboqs for specific platforms, see [Building and Configuring](#3).

## Support Tier Classification

The liboqs library uses a three-tier classification system for platform support, inspired by the [Rust platform support tier classification](https://doc.rust-lang.org/beta/rustc/platform-support.html). This system helps developers and users understand what level of support to expect across different platforms.

```mermaid
flowchart TD
    subgraph "Platform Support Tiers"
        T1["Tier 1: Guaranteed to Work"] --> |"Full CI testing"| T1A["Automated testing, bug fixes prioritized"]
        T1 --> |"Constant-time testing†"| T1B["Some platforms have additional security testing"]
        
        T2["Tier 2: Guaranteed to Build"] --> |"CI builds, some tests"| T2A["May have known limitations"]
        
        T3["Tier 3: May or May Not Work"] --> |"No guarantees"| T3A["Community support"]
    end
```

Sources: [PLATFORMS.md:9-34]()

### Tier 1 (Guaranteed to Work)

Tier 1 platforms are fully supported and tested. The CI system automatically builds and tests liboqs for each Tier 1 platform to ensure functionality. Platform-specific build documentation exists, and all failures on these platforms are treated as high priority.

Platforms with a dagger (†) undergo additional constant-time behavior testing, though this does not guarantee complete absence of timing side-channels. Security issues on these platforms have higher priority according to the [OQS security response process](https://github.com/open-quantum-safe/tsc/blob/main/security/response-process.md).

### Tier 2 (Guaranteed to Build)

Tier 2 platforms are guaranteed to build but might not have complete testing coverage. The CI system builds liboqs for these platforms, but testing may be limited based on CI system availability. Tier 2 platforms often work well in practice but may have known issues or limitations. Contributions to improve support for these platforms are welcomed.

### Tier 3 (May or May Not Work)

Tier 3 platforms have some support in the codebase but are not routinely built or tested in CI. They may or may not work in practice. Platform-specific build documentation should exist, but success is not guaranteed.

Sources: [PLATFORMS.md:9-43]()

## Supported Platforms

The following table summarizes the platforms supported by liboqs across all three tiers:

| Platform | Architecture | Operating System | Support Tier | CI Testing | Notes |
|----------|--------------|------------------|--------------|------------|-------|
| x86_64 | AMD64/x64 | Ubuntu Linux (Noble) | Tier 1† | Full | Constant-time testing |
| x86_64 | AMD64/x64 | macOS (XCode 15) | Tier 1 | Full | |
| aarch64 | ARM64 | Ubuntu (Noble) | Tier 1 | Full | |
| aarch64 | ARM64 | macOS (XCode 15/16) | Tier 1 | Full | |
| armhf | ARM32v7 | Ubuntu (emulated) | Tier 1 | Full | |
| x86_64 | AMD64/x64 | Windows (VS 2022/2025) | Tier 2 | Build | |
| arm64 | ARM64 | Windows (VS 2022/2025) | Tier 2 | Build | |
| armeabi-v7a, arm64-v8a, x86, x86_64 | ARM, x86 | Android | Tier 2 | Build | |
| arm64 | ARM64 | iOS/tvOS | Tier 2 | Build | CMake `-DPLATFORM=OS64/TVOS` |
| arm64, arm32, x86, x86_64, riscv32, riscv64 | Multiple | Zephyr RTOS | Tier 2 | Build | |
| x86 | x86 | Windows (VS) | Tier 3 | None | |
| ppc641e | PowerPC | Ubuntu (Focal) | Tier 3 | None | |
| s390x | IBM Z | Ubuntu (Focal) | Tier 3 | None | |
| loongarch64 | LoongArch | Debian Linux (trixie) | Tier 3 | None | |
| NVIDIA | GPU (with x86_64 CPU) | Linux | Tier 3 | None | CUDA architectures 70-90 |

Sources: [PLATFORMS.md:46-69](), [.github/workflows/linux.yml:9-196](), [.github/workflows/windows.yml:9-46](), [.github/workflows/macos.yml:10-64]()

## Platform-Specific Implementation Architecture

liboqs has been designed to support multiple platforms with different capabilities, providing optimized implementations where possible while maintaining fallback reference implementations for broad compatibility.

```mermaid
flowchart TD
    subgraph "Platform-Specific Implementation Architecture"
        A["Algorithm"] --> B["Runtime CPU Feature Detection"]
        B --> C{"CPU Features Available?"}
        C -->|"AVX2 (x86_64)"| D["AVX2 Optimized Implementation"]
        C -->|"AVX512 (x86_64)"| D2["AVX512 Optimized Implementation"]
        C -->|"NEON (ARM64)"| E["ARM NEON Optimized Implementation"]
        C -->|"CUDA (NVIDIA)"| F["GPU Accelerated Implementation"]
        C -->|"Basic"| G["Reference/Clean Implementation"]
        
        D --> R["Algorithm Operation"]
        D2 --> R
        E --> R
        F --> R
        G --> R
    end
```

Sources: [.CMake/alg_support.cmake:259-599](), [src/common/sha3/xkcp_sha3.c:41-83](), [src/common/sha3/xkcp_sha3x4.c:36-73]()

### Runtime CPU Feature Detection

liboqs employs runtime CPU feature detection to select the most optimized implementation available for the current platform. This allows a single binary to run efficiently across different CPU variants by automatically selecting AVX2/AVX512 implementations on supported x86_64 processors, ARM NEON implementations on supported ARM processors, or falling back to clean implementations when specialized instructions are unavailable.

```mermaid
flowchart TD
    subgraph "Algorithm Implementation Selection Process"
        A["Algorithm Operation Requested"] --> B["OQS_CPU_has_extension() Checks"]
        B --> C{"Platform Capabilities"}
        
        C -->|"x86_64 with AVX2"| D["AVX2 Implementation"]
        C -->|"x86_64 with AVX512"| D2["AVX512 Implementation"]
        C -->|"ARM64 with NEON"| E["ARM NEON Implementation"]
        C -->|"No Special Instructions"| F["Reference/Clean Implementation"]
        
        D --> G["Best Performance"]
        D2 --> G
        E --> G
        F --> H["Universal Compatibility"]
    end
```

Sources: [tests/system_info.c:95-201](), [.CMake/detect_gcc_clang_intrinsics.c:1-67](), [.CMake/gcc_clang_intrinsics.cmake:1-28]()

## Platform-Specific Build System Integration

liboqs uses CMake to configure and build the library across different platforms, with special handling for platform-specific features and limitations.

### Build Configuration Options

The build system provides several platform-specific configuration options that control how liboqs is built for different target platforms:

```mermaid
flowchart TD
    subgraph "Platform-Specific Build Configuration"
        A["CMake Configuration"] --> B{"OQS_DIST_BUILD"}
        B -->|"ON"| C["Build for distribution"]
        B -->|"OFF"| D["Build for single machine"]
        
        D --> E{"OQS_OPT_TARGET"}
        E -->|"auto"| F["Native CPU optimization"]
        E -->|"generic"| G["Generic build"]
        E -->|"specific"| H["Target-specific optimization"]
        
        A --> I{"Platform Detection"}
        I -->|"x86_64"| J["x86_64 optimizations"]
        I -->|"ARM64"| K["ARM64 optimizations"]
        I -->|"ARM32"| L["ARM32 optimizations"]
        I -->|"Other"| M["Generic build"]
    end
```

Sources: [.CMake/compiler_opts.cmake:1-235](), [CONFIGURE.md:1-245](), [src/oqsconfig.h.cmake:1-406]()

### CPU Feature Detection and Utilization

liboqs detects available CPU features at both compile-time and runtime to optimize performance:

```mermaid
flowchart TD
    subgraph "CPU Feature Detection"
        A["Build Process"] --> B["Compile-Time Detection"]
        B --> C["detect_gcc_clang_intrinsics.c"]
        C --> D["Set OQS_USE_*_INSTRUCTIONS flags"]
        
        E["Runtime"] --> F["OQS_CPU_has_extension()"]
        F --> G["Select optimized implementation"]
        
        H["Distribution Build"] --> I["Include all implementations"]
        I --> J["Runtime selection based on CPU"]
        
        K["Single Machine Build"] --> L["Include only needed implementations"]
        L --> M["Optimized for target CPU"]
    end
```

Sources: [.CMake/detect_gcc_clang_intrinsics.c:1-67](), [.CMake/gcc_clang_intrinsics.cmake:1-28](), [tests/system_info.c:95-201]()

### Platform-Specific Algorithm Implementations

Different platforms have optimized implementations for various algorithms:

```mermaid
flowchart TD
    subgraph "Platform-Specific Algorithm Implementations"
        A["Algorithm Family"] --> B{"Platform"}
        
        B -->|"x86_64"| C["AVX2/AVX512 Implementations"]
        C --> C1["ML-KEM/Kyber"]
        C --> C2["ML-DSA/Dilithium"]
        C --> C3["Falcon"]
        C --> C4["SPHINCS+"]
        
        B -->|"ARM64"| D["NEON Implementations"]
        D --> D1["ML-KEM/Kyber"]
        D --> D2["ML-DSA/Dilithium"]
        D --> D3["Falcon"]
        
        B -->|"All Platforms"| E["Reference Implementations"]
        E --> E1["All algorithms"]
    end
```

Sources: [.CMake/alg_support.cmake:259-599](), [src/common/CMakeLists.txt:19-44](), [src/common/CMakeLists.txt:45-62]()

## Algorithm Implementations Across Platforms

Different cryptographic algorithms in liboqs may have varying levels of optimization across platforms. The following diagram shows some key algorithms and their optimized implementations:

```mermaid
flowchart TB
    subgraph "Algorithm Implementation Matrix"
        A["Algorithm Families"]
        
        A --> KEM["Key Encapsulation Mechanisms"]
        KEM --> KEM1["ML-KEM/Kyber"]
        KEM --> KEM2["Classic McEliece"]
        KEM --> KEM3["HQC"]
        KEM --> KEM4["NTRU Prime"]
        
        A --> SIG["Digital Signatures"]
        SIG --> SIG1["ML-DSA/Dilithium"]
        SIG --> SIG2["Falcon"]
        SIG --> SIG3["SPHINCS+"]
        
        subgraph "Platform-specific Implementations"
            P1["x86_64-avx2"]
            P2["ARM64-neon"]
            P3["Clean/Reference"]
            P4["GPU-CUDA"]
        end
        
        KEM1 --> P1
        KEM1 --> P2
        KEM1 --> P3
        KEM1 --> P4
        
        KEM2 --> P1
        KEM2 --> P3
        
        KEM3 --> P3
        
        KEM4 --> P1
        KEM4 --> P3
        
        SIG1 --> P1
        SIG1 --> P2
        SIG1 --> P3
        
        SIG2 --> P1
        SIG2 --> P2
        SIG2 --> P3
        
        SIG3 --> P1
        SIG3 --> P3
    end
```

Sources: [docs/algorithms/kem/kyber.md:32-64](), [docs/algorithms/kem/classic_mceliece.md:34-124](), [docs/algorithms/kem/hqc.md:23-47](), [docs/algorithms/sig/dilithium.md:26-54](), [docs/algorithms/sig/falcon.md:27-67](), [docs/algorithms/sig/sphincs.md:35-142]()

## Platform Support Policy

The liboqs project has established a formal policy for evaluating and advancing platforms through the tier system.

### Requirements for Tier Advancement

Moving a platform to a higher tier requires demonstrating that the platform meets all the requirements of that tier and has already spent sufficient time at the next lower tier. The technical governance team reviews and approves tier changes based on both objective criteria and subjective evaluations of platform stability and value to the project.

Contribution of a new platform typically starts at Tier 3, with advancement to higher tiers possible after demonstrating reliability, usefulness, and ongoing maintenance commitment.

### Platform Testing Infrastructure

The liboqs testing infrastructure includes:

```mermaid
flowchart TD
    subgraph "Platform Testing Infrastructure"
        A["CI/CD System"] --> B["Platform Test Matrix"]
        
        B --> C["Tier 1 Platforms"]
        C --> C1["Full Test Suite"]
        C --> C2["Known Answer Tests (KAT)"]
        C --> C3["Performance Benchmarks"]
        C --> C4["Memory Leak Detection"]
        C --> C5["API Consistency Tests"]
        
        B --> D["Tier 2 Platforms"]
        D --> D1["Build Verification"]
        D --> D2["Basic Functionality Tests"]
        
        A --> E["CI Platform Coverage"]
        E --> E1["Linux (x86_64, ARM64, etc.)"]
        E --> E2["macOS (x86_64, ARM64)"]
        E --> E3["Windows (x86_64, ARM64)"]
        E --> E4["Android"]
        E --> E5["Zephyr RTOS"]
    end
```

Sources: [.github/workflows/linux.yml:9-196](), [.github/workflows/windows.yml:1-46](), [.github/workflows/macos.yml:1-59](), [.github/workflows/zephyr.yml:1-62](), [.github/workflows/extended.yml:1-74](), [.github/workflows/weekly.yml:1-22]()

## Platform-Specific Limitations

Some known platform-specific limitations include:

1. **Windows**: Some algorithms, such as SPHINCS+, are not tested on Windows.
2. **Memory-intensive algorithms**: Classic McEliece has large stack usage which may cause issues in threaded or constrained environments.
3. **ARM32 (armhf)**: Has limitations with certain algorithms that require more computational resources.
4. **Constant-time behavior**: While many implementations claim constant-time behavior, this is only verified on specific platforms marked with †.

Sources: [docs/algorithms/sig/sphincs.md:15-16](), [docs/algorithms/kem/classic_mceliece.md:15-17]()

## Conclusion

liboqs provides a structured approach to platform support through its tier system, ensuring that users understand the level of support and reliability they can expect across different platforms. The project continuously improves platform support through CI/CD testing and welcomes contributions to enhance support for existing platforms or add support for new platforms.

For platform-specific build instructions, see [Building and Configuring](#3), and for integration examples for specific platforms, see [Integration and Usage](#5).