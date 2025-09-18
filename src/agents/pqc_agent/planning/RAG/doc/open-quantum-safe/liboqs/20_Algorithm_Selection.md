# Algorithm Selection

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
- [docs/algorithms/kem/classic_mceliece.md](docs/algorithms/kem/classic_mceliece.md)
- [docs/algorithms/kem/classic_mceliece.yml](docs/algorithms/kem/classic_mceliece.yml)
- [docs/algorithms/kem/hqc.md](docs/algorithms/kem/hqc.md)
- [docs/algorithms/kem/hqc.yml](docs/algorithms/kem/hqc.yml)
- [docs/algorithms/kem/ntruprime.md](docs/algorithms/kem/ntruprime.md)
- [docs/algorithms/sig/falcon.md](docs/algorithms/sig/falcon.md)
- [docs/algorithms/sig/falcon.yml](docs/algorithms/sig/falcon.yml)
- [docs/algorithms/sig/sphincs.md](docs/algorithms/sig/sphincs.md)
- [docs/algorithms/sig/sphincs.yml](docs/algorithms/sig/sphincs.yml)
- [scripts/copy_from_upstream/.CMake/alg_support.cmake/add_enable_by_alg.fragment](scripts/copy_from_upstream/.CMake/alg_support.cmake/add_enable_by_alg.fragment)
- [scripts/copy_from_upstream/copy_from_upstream.yml](scripts/copy_from_upstream/copy_from_upstream.yml)
- [scripts/copy_from_upstream/src/sig/family/CMakeLists.txt](scripts/copy_from_upstream/src/sig/family/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/common/CMakeLists.txt](src/common/CMakeLists.txt)
- [src/common/rand/rand.c](src/common/rand/rand.c)
- [src/common/sha3/xkcp_sha3.c](src/common/sha3/xkcp_sha3.c)
- [src/common/sha3/xkcp_sha3x4.c](src/common/sha3/xkcp_sha3x4.c)
- [src/kem/hqc/kem_hqc_128.c](src/kem/hqc/kem_hqc_128.c)
- [src/kem/hqc/kem_hqc_192.c](src/kem/hqc/kem_hqc_192.c)
- [src/kem/hqc/kem_hqc_256.c](src/kem/hqc/kem_hqc_256.c)
- [src/oqsconfig.h.cmake](src/oqsconfig.h.cmake)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/system_info.c](tests/system_info.c)
- [tests/test_sha3.c](tests/test_sha3.c)

</details>



This document explains how to select specific cryptographic algorithms when building the liboqs library. Algorithm selection allows users to customize which post-quantum cryptographic algorithms are included in the final library build, which is important for managing binary size, focused testing, and deploying only required algorithms. For information on other build configuration options, see [CMake Configuration Options](#3.1). For platform-specific optimizations, see [Platform Optimization](#3.3).

## Overview of Algorithm Selection

The liboqs library implements a wide range of post-quantum cryptographic algorithms, including Key Encapsulation Mechanisms (KEMs), Digital Signature Algorithms (SIGs), and Stateful Signature Algorithms (SIG_STFL). By default, most algorithms are enabled, but you can customize which ones are included in your build through several mechanisms. 

```mermaid
flowchart TD
    A["CMake Configuration"]
    B["Algorithm Selection Options"]
    C["Build System"]
    D["Compiled Library"]
    
    A --> B
    B --> C
    C --> D
    
    subgraph "Selection Options"
        E["Individual Algorithms<br/>OQS_ENABLE_KEM_*<br/>OQS_ENABLE_SIG_*<br/>OQS_ENABLE_SIG_STFL_*"]
        F["Algorithm Categories<br/>OQS_ALGS_ENABLED=STD|NIST_R4|NIST_SIG_ONRAMP|All"]
        G["Minimal Build<br/>OQS_MINIMAL_BUILD=list of algorithms"]
    end
    
    B --- E
    B --- F
    B --- G
```

Sources: [.CMake/alg_support.cmake:1-45](), [CMakeLists.txt:25-26](), [.CMake/alg_support.cmake:238-256]()

## Methods for Selecting Algorithms

There are three main methods for selecting which algorithms to include in your liboqs build:

### 1. Individual Algorithm Control

You can enable or disable specific algorithms using the `OQS_ENABLE_*` CMake options.

```bash
# Enable specific algorithms
cmake -DOQS_ENABLE_KEM_kyber_768=ON -DOQS_ENABLE_SIG_dilithium_3=ON ..

# Disable specific algorithms
cmake -DOQS_ENABLE_KEM_BIKE=OFF ..
```

### 2. Algorithm Categories

You can select predefined groups of algorithms using the `OQS_ALGS_ENABLED` option:

| Category Value | Description | Included Algorithms |
|----------------|-------------|---------------------|
| `All` (default) | All algorithms | All available algorithms |
| `STD` | Standardized algorithms | ML-KEM, ML-DSA, Falcon, SPHINCS+ |
| `NIST_R4` | NIST Round 4 candidates | Classic McEliece, HQC, BIKE |
| `NIST_SIG_ONRAMP` | NIST Additional Signatures | MAYO, CROSS, UOV, SNOVA |

```bash
# Build only standardized algorithms
cmake -DOQS_ALGS_ENABLED=STD ..
```

### 3. Minimal Builds

For the most precise control, you can specify exactly which algorithms to include using the `OQS_MINIMAL_BUILD` option:

```bash
# Build only specified algorithms
cmake -DOQS_MINIMAL_BUILD="KEM_ml_kem_768;SIG_ml_dsa_65" ..
```

This will build only the specified algorithms and disable all others.

Sources: [.CMake/alg_support.cmake:238-256](), [.CMake/alg_support.cmake:6-45](), [CONFIGURE.md:66-73]()

## Algorithm Hierarchy and Naming

Algorithms in liboqs are organized hierarchically, which is important to understand when selecting algorithms:

```mermaid
graph TD
    subgraph "Algorithm Categories"
        A["Post-Quantum Cryptographic Algorithms"]
        A --> B["Key Encapsulation Mechanisms (KEMs)"]
        A --> C["Digital Signatures (SIGs)"]
        A --> D["Stateful Signatures (SIG_STFL)"]
    end

    subgraph "Algorithm Families"
        B --> B1["KEM_BIKE"]
        B --> B2["KEM_CLASSIC_MCELIECE"]
        B --> B3["KEM_FRODOKEM"]
        B --> B4["KEM_HQC"]
        B --> B5["KEM_KYBER"]
        B --> B6["KEM_ML_KEM"]
        B --> B7["KEM_NTRUPRIME"]
        
        C --> C1["SIG_CROSS"]
        C --> C2["SIG_DILITHIUM"]
        C --> C3["SIG_FALCON"]
        C --> C4["SIG_MAYO"]
        C --> C5["SIG_ML_DSA"]
        C --> C6["SIG_SPHINCS"]
        C --> C7["SIG_UOV"]
        C --> C8["SIG_SNOVA"]
        
        D --> D1["SIG_STFL_XMSS"]
        D --> D2["SIG_STFL_LMS"]
    end
    
    subgraph "Algorithm Variants"
        B6 --> B6_1["ml_kem_512"]
        B6 --> B6_2["ml_kem_768"]
        B6 --> B6_3["ml_kem_1024"]
        
        C5 --> C5_1["ml_dsa_44"]
        C5 --> C5_2["ml_dsa_65"]
        C5 --> C5_3["ml_dsa_87"]
    end
```

### Naming Convention

The naming convention for algorithm selection options follows this pattern:

- **Family options**: `OQS_ENABLE_KEM_FAMILY` or `OQS_ENABLE_SIG_FAMILY` or `OQS_ENABLE_SIG_STFL_FAMILY`
- **Specific algorithm options**: `OQS_ENABLE_KEM_algorithm_variant` or `OQS_ENABLE_SIG_algorithm_variant` or `OQS_ENABLE_SIG_STFL_algorithm_variant`
- **Platform-specific implementations**: `OQS_ENABLE_KEM_algorithm_variant_platform` or `OQS_ENABLE_SIG_algorithm_variant_platform`

For example:
- `OQS_ENABLE_KEM_ML_KEM` (family)
- `OQS_ENABLE_KEM_ml_kem_768` (specific algorithm)
- `OQS_ENABLE_KEM_ml_kem_768_x86_64` (platform-specific implementation)

Sources: [.CMake/alg_support.cmake:114-224](), [src/oqsconfig.h.cmake:93-344](), [scripts/copy_from_upstream/copy_from_upstream.yml:94-344]()

## Implementation Variants and Optimizations

Many algorithms in liboqs have multiple implementation variants optimized for different platforms or with different characteristics:

```mermaid
flowchart TD
    A["Algorithm Selection"]
    B["Implementation Variants"]
    
    A --> B
    
    B --> C["Reference/Clean Implementation"]
    B --> D["Optimized Implementations"]
    
    D --> D1["AVX2 Optimized<br/>*_avx2"]
    D --> D2["ARM NEON Optimized<br/>*_aarch64"]
    D --> D3["CUDA Optimized<br/>*_cuda"]
    D --> D4["Formally Verified<br/>libjade_*"]
    D --> D5["AVX512 Optimized<br/>*_avx512"]
    
    E["Runtime CPU<br/>Feature Detection"] --- B
    
    subgraph "Example: ML-KEM-768"
        F["OQS_ENABLE_KEM_ml_kem_768=ON"]
        F --> G["Clean Implementation<br/>(Always included)"]
        F --> H["x86_64 Implementation<br/>OQS_ENABLE_KEM_ml_kem_768_x86_64"]
        F --> I["ARM Implementation<br/>OQS_ENABLE_KEM_ml_kem_768_aarch64"]
        F --> J["CUDA Implementation<br/>OQS_ENABLE_KEM_ml_kem_768_cuda"]
    end
```

When building with `OQS_DIST_BUILD=ON` (the default), liboqs will include multiple implementation variants and use runtime CPU feature detection to choose the best one. When building for a specific platform, you can disable this and optimize for your specific CPU architecture using `OQS_OPT_TARGET`.

The library also supports SHA3 implementations optimized for AVX2 and AVX512VL instructions, which are automatically selected at runtime when available.

Sources: [.CMake/alg_support.cmake:320-429](), [.CMake/compiler_opts.cmake:39-91](), [CMakeLists.txt:23-27](), [src/common/sha3/xkcp_sha3.c:42-84]()

## How Algorithm Selection Affects the Build Process

When you select algorithms for your build, here's what happens behind the scenes:

1. CMake processes the algorithm selection options
2. If `OQS_MINIMAL_BUILD` or `OQS_ALGS_ENABLED` is set, the `filter_algs` function is called to enable only the specified algorithms
3. The resulting `OQS_ENABLE_*` options determine which algorithm subdirectories are included in the build
4. The selected algorithms are compiled and linked into the library
5. Preprocessor definitions for enabled algorithms are set in `oqsconfig.h`

```mermaid
flowchart TD
    A["CMake Configuration"]
    B["Algorithm Selection Options"]
    C["filter_algs() Function"]
    D["OQS_ENABLE_* Variables"]
    E["Preprocessor Definitions"]
    F["Compiled Library"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    
    subgraph "Build Process"
        G["src/CMakeLists.txt"]
        H["src/kem/CMakeLists.txt"]
        I["src/sig/CMakeLists.txt"]
        J["src/sig_stfl/CMakeLists.txt"]
        
        G --> H
        G --> I
        G --> J
        
        H --> K["Algorithm-specific<br/>subdirectories"]
        I --> L["Algorithm-specific<br/>subdirectories"]
        J --> M["Algorithm-specific<br/>subdirectories"]
    end
```

This selective compilation significantly affects:

- Library size (only selected algorithms are included)
- Compile time (fewer algorithms = faster build)
- Runtime behavior (only enabled algorithms are available through the API)

Sources: [src/CMakeLists.txt:6-102](), [.CMake/alg_support.cmake:6-45](), [.CMake/alg_support.cmake:238-256]()

## Checking Enabled Algorithms

At runtime, you can check which algorithms are available using the API:

```c
// Check if a specific algorithm is enabled
if (OQS_KEM_alg_is_enabled("ML-KEM-768")) {
    // Algorithm is available
}

// List all enabled algorithms
for (size_t i = 0; i < OQS_KEM_algs_length; i++) {
    printf("%s\n", OQS_KEM_alg_identifier(i));
}
```

You can also use the `dump_alg_info` utility in the `tests` directory to see which algorithms are enabled in your build:

```bash
# Build and run the dump_alg_info utility
cd build
make dump_alg_info
./tests/dump_alg_info
```

This will output a list of all enabled algorithms and their properties.

Sources: [tests/CMakeLists.txt:196-197](), [tests/system_info.c:304-313](), [tests/test_kem.c:359-364]()

## Common Configuration Examples

Here are some common algorithm selection configurations:

| Use Case | CMake Command |
|----------|---------------|
| Standardized algorithms only | `cmake -DOQS_ALGS_ENABLED=STD ..` |
| ML-KEM and ML-DSA only | `cmake -DOQS_MINIMAL_BUILD="KEM_ML_KEM;SIG_ML_DSA" ..` |
| Single algorithm with all variants | `cmake -DOQS_MINIMAL_BUILD="KEM_ml_kem_768" ..` |
| Specific algorithm variants | `cmake -DOQS_ENABLE_KEM_ML_KEM=OFF -DOQS_ENABLE_KEM_ml_kem_768=ON ..` |
| NIST Signature Additional Round | `cmake -DOQS_ALGS_ENABLED=NIST_SIG_ONRAMP ..` |
| NIST Round 4 candidates | `cmake -DOQS_ALGS_ENABLED=NIST_R4 ..` |
| Stateful signatures | `cmake -DOQS_ENABLE_SIG_STFL_XMSS=ON -DOQS_ENABLE_SIG_STFL_LMS=ON ..` |

Sources: [CONFIGURE.md:66-73](), [.CMake/alg_support.cmake:238-256](), [CONFIGURE.md:139-159]()

## Tips and Best Practices

1. **For deployments**: Use `OQS_ALGS_ENABLED=STD` to include only standardized algorithms.

2. **For testing specific algorithms**: Use `OQS_MINIMAL_BUILD` with the specific algorithms you need.

3. **For constrained environments**: Disable large algorithms like Classic McEliece to reduce binary size.

4. **For maximum performance**: Enable only the algorithms and optimized implementations you need.

5. **For research and development**: Keep the default `OQS_ALGS_ENABLED=All` to have access to all algorithms.

Sources: [README.md:86-92](), [SECURITY.md:7-8]()