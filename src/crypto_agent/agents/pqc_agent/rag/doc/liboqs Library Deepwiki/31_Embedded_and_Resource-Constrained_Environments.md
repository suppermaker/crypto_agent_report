# Embedded and Resource-Constrained Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.CMake/toolchain_rasppi.cmake](.CMake/toolchain_rasppi.cmake)
- [.CMake/toolchain_windows-amd64.cmake](.CMake/toolchain_windows-amd64.cmake)
- [.github/workflows/zephyr.yml](.github/workflows/zephyr.yml)
- [tests/speed_common.c](tests/speed_common.c)
- [zephyr/CMakeLists.txt](zephyr/CMakeLists.txt)
- [zephyr/Kconfig](zephyr/Kconfig)
- [zephyr/samples/KEMs/prj.conf](zephyr/samples/KEMs/prj.conf)
- [zephyr/samples/KEMs/sample.yaml](zephyr/samples/KEMs/sample.yaml)
- [zephyr/samples/Signatures/prj.conf](zephyr/samples/Signatures/prj.conf)
- [zephyr/samples/Signatures/sample.yaml](zephyr/samples/Signatures/sample.yaml)

</details>



## Purpose and Scope

This document describes how to use liboqs in embedded systems and resource-constrained environments. It covers platform support, build configuration, memory considerations, and algorithm selection for environments with limited computational resources and memory. For general information about building and configuring liboqs, see [Building and Configuring](#3).

## Supported Embedded Platforms

liboqs supports several embedded and resource-constrained platforms with varying levels of support according to the platform tier system.

```mermaid
graph TD
    subgraph "Platform Support Tiers"
        T1["Tier 1: Guaranteed to Work"]
        T2["Tier 2: Guaranteed to Build"]
        T3["Tier 3: May or May Not Work"]
    end

    subgraph "Embedded Platforms"
        Z["Zephyr RTOS"] --> T2
        A["Android"] --> T2
        I["iOS/tvOS"] --> T2
        E["ARM Embedded"] --> T2
        R["RISC-V"] --> T2
    end

    subgraph "Supported Architectures"
        Z --> ZA["ARM (32-bit)"]
        Z --> ZB["ARM64 (aarch64)"]
        Z --> ZC["x86"]
        Z --> ZD["x86_64"]
        Z --> ZE["RISC-V (32-bit)"]
        Z --> ZF["RISC-V (64-bit)"]
        
        A --> AA["armeabi-v7a"]
        A --> AB["arm64-v8a"]
        A --> AC["x86"]
        A --> AD["x86_64"]
    end
```

Sources: [.github/workflows/zephyr.yml:1-62]()

### Platform Support Tiers

liboqs categorizes platform support into three tiers:

1. **Tier 1** platforms are "guaranteed to work" with comprehensive CI testing
2. **Tier 2** platforms are "guaranteed to build" but may not have complete testing
3. **Tier 3** platforms "may or may not work" with limited support

Most embedded platforms fall under Tier 2, meaning they are guaranteed to build but may not have complete testing or optimization.

### Embedded Platform Details

| Platform | Support Tier | Supported Architectures | CI Testing |
|----------|--------------|--------------------------|------------|
| Zephyr RTOS | Tier 2 | arm (32-bit), aarch64, x86, x86_64, riscv32, riscv64 | Yes |
| Android | Tier 2 | armeabi-v7a, arm64-v8a, x86, x86_64 | Yes |
| iOS/tvOS | Tier 2 | aarch64 | Yes |
| ARM Embedded | Tier 1/2 | armhf/ARM7, aarch64 | Yes |

Sources: [PLATFORMS.md:46-68]()

## Architecture and Integration

The following diagram illustrates how liboqs integrates with embedded platforms, specifically using Zephyr RTOS as an example:

```mermaid
flowchart TD
    subgraph "Embedded Application"
        A["Application Code"]
    end

    subgraph "liboqs Integration Layer"
        C["Zephyr Module Integration"]
        K["Kconfig Options"]
        D["Platform-Specific Adaptations"]
    end

    subgraph "liboqs Core"
        E["OQS Core API"]
        F["KEM Algorithms"]
        G["Signature Algorithms"]
        H["Common Utilities"]
    end

    subgraph "Platform Resources"
        I["Memory Management"]
        J["Random Number Generator"]
        L["CPU Features"]
    end

    A --> C
    C --> E
    K --> F
    K --> G
    D --> I
    D --> J
    D --> L
    E --> F
    E --> G
    E --> H
    C --> K
    C --> D
```

Sources: [zephyr/CMakeLists.txt:1-202](), [zephyr/Kconfig:1-85]()

## Adapting liboqs for Resource Constraints

### Embedded Build Mode

liboqs provides specific build options for embedded environments. When building for embedded systems, the `OQS_EMBEDDED_BUILD` flag is set to `ON`, which adjusts various aspects of the library for resource-constrained environments:

```mermaid
graph TD
    subgraph "Embedded Build Configuration"
        EB["OQS_EMBEDDED_BUILD=ON"]
        EB --> DI["Disable Dependencies"]
        EB --> OL["Optimize for Low Resources"]
        EB --> MM["Adapt Memory Management"]
        
        DI --> DO["OQS_USE_OPENSSL=OFF"]
        OL --> BL["OQS_BUILD_ONLY_LIB=ON"]
        OL --> DB["OQS_DIST_BUILD=OFF"]
        
        MM --> DS1["CMAKE_HAVE_GETENTROPY=OFF"]
        MM --> DS2["CMAKE_HAVE_ALIGNED_ALLOC=OFF"]
        MM --> DS3["CMAKE_HAVE_POSIX_MEMALIGN=OFF"]
        MM --> DS4["CMAKE_HAVE_MEMALIGN=OFF"]
        MM --> DS5["CMAKE_HAVE_EXPLICIT_BZERO=OFF"]
        MM --> DS6["CMAKE_HAVE_MEMSET_S=OFF"]
    end
```

Sources: [zephyr/CMakeLists.txt:39-56]()

These configuration options ensure that liboqs can operate in environments with limited resources by:

1. Disabling dependency on OpenSSL
2. Building only the core library without tests and examples
3. Adapting memory management for embedded environments
4. Disabling features that may not be available on embedded platforms

### Cross-Platform Architecture Considerations

liboqs includes workarounds for architecture-specific issues in embedded environments. For example, in Zephyr:

```mermaid
flowchart TD
    subgraph "Architecture Mapping in Zephyr"
        A["CMake System Processor"] --> B{"Architecture Check"}
        B -->|"arm"| C["Set to armv7 for 32-bit ARM"]
        B -->|"riscv"| D{"64-bit Check"}
        D -->|"CONFIG_64BIT=true"| E["Set to riscv64"]
        D -->|"CONFIG_64BIT=false"| F["Set to riscv32"]
        B -->|"posix"| G{"Board Check"}
        G -->|"native_posix or native_sim"| H["Use host processor"]
        G -->|"other"| I["Error: Unsupported board"]
        B -->|"x86"| J{"64-bit Check"}
        J -->|"CONFIG_64BIT=true"| K["Set to x86_64"]
        J -->|"CONFIG_64BIT=false"| L["Keep as x86"]
    end
```

The CMake configuration also sets `CMAKE_SIZEOF_VOID_P` manually since CMake can't detect it properly in Zephyr:
- For 64-bit systems: `CMAKE_SIZEOF_VOID_P=8`
- For 32-bit systems: `CMAKE_SIZEOF_VOID_P=4`

Sources: [zephyr/CMakeLists.txt:7-37]()

## Memory Requirements and Considerations

Post-quantum cryptography algorithms generally require more memory than classical algorithms. When deploying liboqs on resource-constrained devices, memory usage is a critical consideration.

### Memory Requirements for Sample Applications

The sample Zephyr applications demonstrate typical memory requirements:

| Resource | Size | Configuration |
|----------|------|---------------|
| Stack Size | 512 KB | `CONFIG_MAIN_STACK_SIZE=524288` |
| Heap/Malloc | 256 KB | `CONFIG_COMMON_LIBC_MALLOC_ARENA_SIZE=262144` |

These memory settings are significantly larger than typical embedded applications because post-quantum cryptographic algorithms require more memory for operations.

Sources: [zephyr/samples/KEMs/prj.conf:18-23](), [zephyr/samples/Signatures/prj.conf:13-18]()

### Memory Usage by Algorithm Type

Different post-quantum algorithms have varying memory requirements:

```mermaid
graph LR
    subgraph "Memory Footprint Comparison"
        A["Algorithm Types"] --> B["Lattice-based (ML-KEM, ML-DSA)"]
        A --> C["Hash-based (SPHINCS+)"]
        A --> D["Code-based (McEliece, BIKE)"]
        A --> E["Multivariate (MAYO, CROSS)"]
        
        B --> B1["Medium memory footprint"]
        C --> C1["Small code size, variable runtime memory"]
        D --> D1["Large key sizes, high memory usage"]
        E --> E1["Variable memory requirements"]
    end
```

Sources: [zephyr/samples/KEMs/prj.conf:5-11](), [zephyr/samples/Signatures/prj.conf:6-7]()

## Algorithm Selection for Embedded Systems

When deploying liboqs on embedded systems, algorithm selection is crucial for balancing security with resource constraints.

### Default Algorithm Configuration for Zephyr

Zephyr's Kconfig system provides a flexible way to enable or disable specific algorithms:

| Algorithm Type | Default Enabled | Notes |
|----------------|-----------------|-------|
| ML-KEM | Yes | Efficient lattice-based KEM (FIPS 203) |
| ML-DSA | Yes | Lattice-based signature scheme (FIPS 204) |
| Kyber | No | Predecessor to ML-KEM |
| Dilithium | No | Predecessor to ML-DSA |
| Falcon | Yes | Compact signatures but complex implementation |
| SPHINCS+ | Yes | Hash-based signatures with small code size but slower |
| MAYO | Yes | Multivariate-based signature scheme |
| CROSS | Yes | With larger variants disabled |
| SNOVA | Yes | With larger variants disabled |
| BIKE | No | Resource-intensive |
| FrodoKEM | No | Resource-intensive |
| NTRU-Prime | No | Resource-intensive |
| Classic McEliece | No | Very large keys, not recommended for constrained devices |
| HQC | No | Resource-intensive |
| UOV | No | Resource-intensive |

Sources: [zephyr/Kconfig:10-87](), [zephyr/CMakeLists.txt:57-160]()

### Algorithm Disabling for Resource Constraints

For extremely constrained devices, certain algorithm variants are automatically disabled to reduce memory usage. The Zephyr integration specifically disables variants with large stack usage:

```mermaid
flowchart TD
    subgraph "Algorithm Variant Disabling"
        A["Resource-Intensive Variants"] --> B["CROSS Variants"]
        A --> C["SNOVA Variants"]
        A --> D["MAYO Variants"]
        
        B --> B1["cross_rsdp_128_small"]
        B --> B2["cross_rsdp_192_small"]
        B --> B3["cross_rsdp_256_balanced"]
        B --> B4["cross_rsdp_256_small"]
        B --> B5["cross_rsdpg_192_small"]
        B --> B6["cross_rsdpg_256_small"]
        
        C --> C1["snova_SNOVA_56_25_2"]
        C --> C2["snova_SNOVA_49_11_3"]
        C --> C3["snova_SNOVA_37_8_4"]
        C --> C4["snova_SNOVA_60_10_4"]
        C --> C5["snova_SNOVA_24_5_5"]
        C --> C6["snova_SNOVA_29_6_5"]
        
        D --> D1["mayo_5"]
    end
```

Sources: [zephyr/CMakeLists.txt:126-160]()

## Building for Embedded Targets

### Zephyr RTOS Integration

liboqs integrates with the Zephyr RTOS as a module. To build liboqs for Zephyr:

1. Add liboqs as a module in your Zephyr workspace
2. Enable liboqs in your project's configuration with `CONFIG_LIBOQS=y`
3. Select specific algorithms via Kconfig options
4. Configure memory requirements based on your device constraints

The following diagram illustrates the build process for Zephyr:

```mermaid
flowchart TD
    subgraph "Zephyr Project Configuration"
        A["prj.conf"] --> B["CONFIG_LIBOQS=y"]
        A --> C["Algorithm Selection"]
        A --> D["Memory Configuration"]
        A --> E["Other Settings"]
        
        C --> C1["CONFIG_LIBOQS_ENABLE_KEM_ML_KEM=y"]
        C --> C2["CONFIG_LIBOQS_ENABLE_SIG_ML_DSA=y"]
        C --> C3["CONFIG_LIBOQS_ENABLE_KEM_BIKE=y"]
        C --> C4["CONFIG_LIBOQS_ENABLE_KEM_FRODOKEM=y"]
        
        D --> D1["CONFIG_MAIN_STACK_SIZE=524288"]
        D --> D2["CONFIG_COMMON_LIBC_MALLOC_ARENA_SIZE=262144"]
        
        E --> E1["CONFIG_PICOLIBC=y"]
        E --> E2["CONFIG_TEST_RANDOM_GENERATOR=y"]
        E --> E3["CONFIG_SPEED_OPTIMIZATIONS=y"]
    end
    
    subgraph "liboqs Zephyr Module"
        F["zephyr/CMakeLists.txt"] --> G["Architecture Detection"]
        F --> H["liboqs Configuration"]
        F --> I["Algorithm Enabling/Disabling"]
        F --> J["Zephyr Integration"]
        
        H --> H1["OQS_EMBEDDED_BUILD=ON"]
        H --> H2["OQS_USE_OPENSSL=OFF"]
        H --> H3["OQS_BUILD_ONLY_LIB=ON"]
        H --> H4["OQS_DIST_BUILD=OFF"]
        
        I --> I1["OQS_ENABLE_KEM_*"]
        I --> I2["OQS_ENABLE_SIG_*"]
        
        J --> J1["Target Include Directories"]
        J --> J2["Compile Definitions"]
        J --> J3["Compile Options"]
        J --> J4["Dependencies"]
    end
    
    B --> F
    C --> I
```

Sources: [zephyr/CMakeLists.txt:1-214](), [zephyr/Kconfig:1-89](), [zephyr/samples/KEMs/prj.conf:1-27](), [zephyr/samples/Signatures/prj.conf:1-22]()

### Android Integration

liboqs also provides support for Android platforms. Android is considered a Tier 2 platform supporting multiple architectures (armeabi-v7a, arm64-v8a, x86, x86_64).

## Testing on Embedded Platforms

liboqs includes testing infrastructure for embedded platforms to ensure correct operation in resource-constrained environments.

### Zephyr Testing Process

The liboqs CI/CD pipeline includes automated testing for Zephyr RTOS integration:

```mermaid
flowchart TD
    subgraph "Zephyr Test Infrastructure"
        A["GitHub Actions Workflow"] --> B["Container Setup: ghcr.io/zephyrproject-rtos/ci:v0.27.4"]
        B --> C["Zephyr Workspace Initialization"]
        C --> D["West Update"]
        D --> E["Run Tests"]
        
        C --> C1["Create west.yml manifest"]
        C --> C2["Configure Zephyr version"]
        C --> C3["Configure liboqs as module"]
        
        E --> E1["Signature Tests"]
        E --> E2["KEM Tests"]
        
        E1 --> E1a["west twister --integration -T modules/crypto/liboqs/zephyr -s samples/Signatures/sample.crypto.liboqs_signature_example"]
        E2 --> E2a["west twister --integration -T modules/crypto/liboqs/zephyr -s samples/KEMs/sample.crypto.liboqs_kem_example"]
        
        E1a --> F1["Report Results"]
        E2a --> F1
    end
```

The testing process uses the following platforms as defined in the sample YAML files:
- qemu_x86
- qemu_cortex_a53
- qemu_riscv32
- qemu_riscv64

These virtual platforms provide a representative environment for testing without requiring physical hardware.

Sources: [.github/workflows/zephyr.yml:1-62](), [zephyr/samples/Signatures/sample.yaml:1-19](), [zephyr/samples/KEMs/sample.yaml:1-19]()

The testing process uses the following platforms:
- qemu_x86
- qemu_cortex_a53
- qemu_riscv32
- qemu_riscv64

These virtual platforms provide a representative environment for testing without requiring physical hardware.

## Example Applications

liboqs provides sample applications for Zephyr demonstrating KEM and signature functionality:

```mermaid
flowchart TD
    subgraph "liboqs Zephyr Examples"
        A["Sample Applications"] --> B["KEM Example"]
        A --> C["Signature Example"]
        
        B --> B1["Configuration: prj.conf"]
        B --> B2["Test Definition: sample.yaml"]
        B --> B3["Algorithm Selection"]
        
        C --> C1["Configuration: prj.conf"]
        C --> C2["Test Definition: sample.yaml"]
        C --> C3["Algorithm Selection"]
        
        B3 --> B3a["ML-KEM (enabled by default)"]
        B3 --> B3b["BIKE (optional)"]
        B3 --> B3c["FrodoKEM (optional)"]
        B3 --> B3d["NTRU-Prime (optional)"]
        B3 --> B3e["HQC (optional)"]
        B3 --> B3f["Kyber (optional)"]
        
        C3 --> C3a["ML-DSA (enabled by default)"]
        C3 --> C3b["Dilithium (optional)"]
        C3 --> C3c["Falcon (enabled by default)"]
        C3 --> C3d["SPHINCS+ (enabled by default)"]
    end
```

The sample applications demonstrate:
1. Algorithm initialization
2. Key generation
3. Encapsulation/decapsulation (for KEMs)
4. Signing/verification (for signatures)
5. Memory management
6. Error handling

These examples provide a starting point for integrating liboqs into your embedded applications.

Sources: [zephyr/samples/KEMs/prj.conf:1-27](), [zephyr/samples/Signatures/prj.conf:1-22](), [zephyr/samples/KEMs/sample.yaml:1-19](), [zephyr/samples/Signatures/sample.yaml:1-19]()

## Best Practices for Embedded Deployment

When deploying liboqs in embedded environments, consider the following best practices:

### Algorithm Selection and Memory Management

```mermaid
flowchart LR
    subgraph "Embedded Deployment Strategy"
        A["Resource Assessment"] --> B["Algorithm Selection"]
        B --> C["Memory Configuration"]
        C --> D["Performance Testing"]
        D --> E["Security Validation"]
        
        A --> A1["CPU Capabilities"]
        A --> A2["Available RAM"]
        A --> A3["Flash Storage"]
        
        B --> B1["Select Minimal Set of Algorithms"]
        B --> B2["Prefer Standardized Algorithms"]
        B --> B3["Disable Unused Variants"]
        
        C --> C1["Configure Stack Size"]
        C --> C2["Configure Heap Size"]
        C --> C3["Optimize Memory Usage"]
        
        D --> D1["Benchmark on Target Hardware"]
        D --> D2["Measure Power Consumption"]
        D --> D3["Evaluate Timing Consistency"]
        
        E --> E1["Verify Implementation Security"]
        E --> E2["Check for Side-Channel Vulnerabilities"]
        E --> E3["Validate Against Test Vectors"]
    end
```

Key recommendations:

1. **Selective Algorithm Enabling**: Only enable the algorithms you need to minimize code size and memory usage
2. **Memory Optimization**: Configure stack and heap sizes according to your device capabilities
3. **Performance Testing**: Benchmark algorithms on your specific hardware using the provided test infrastructure
4. **Security Tradeoffs**: Understand the security vs. performance tradeoffs for your use case
5. **Platform Compatibility**: Check the support tier for your platform
6. **Compiler Optimizations**: Enable speed optimizations with `CONFIG_SPEED_OPTIMIZATIONS=y`
7. **Random Number Generation**: Ensure proper entropy sources for your platform
8. **Resource Monitoring**: Monitor memory usage during cryptographic operations

Sources: [zephyr/samples/KEMs/prj.conf:1-27](), [zephyr/samples/Signatures/prj.conf:1-22](), [tests/speed_common.c:1-443]()

## Summary

liboqs provides robust support for embedded and resource-constrained environments through:

1. Configurable builds with embedded-specific optimizations
2. Support for multiple embedded platforms including Zephyr RTOS and Android
3. Selective algorithm enabling to manage resource usage
4. Testing infrastructure for embedded targets
5. Sample applications demonstrating integration

While post-quantum cryptography algorithms require more resources than classical algorithms, liboqs's flexible configuration options allow deployment on a wide range of embedded platforms.