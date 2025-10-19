# CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/code-coverage.yml](.github/workflows/code-coverage.yml)
- [.github/workflows/commit-to-main.yml](.github/workflows/commit-to-main.yml)
- [.github/workflows/downstream-basic.yml](.github/workflows/downstream-basic.yml)
- [.github/workflows/downstream-release.yml](.github/workflows/downstream-release.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/platforms.yml](.github/workflows/platforms.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/weekly.yml](.github/workflows/weekly.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [CI.md](CI.md)
- [PLATFORMS.md](PLATFORMS.md)
- [src/common/sha3/ossl_sha3.c](src/common/sha3/ossl_sha3.c)
- [src/common/sha3/ossl_sha3x4.c](src/common/sha3/ossl_sha3x4.c)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure used in the liboqs project. It covers the automated testing, building, and quality assurance processes that ensure code reliability across different platforms, architectures, and configurations.

For information about how new algorithms are integrated into the codebase, see [Algorithm Integration Process](#6.2).

## Overview of CI/CD Systems

The liboqs project uses a comprehensive CI/CD setup primarily based on GitHub Actions, with additional Travis CI pipelines for specific architectures. This infrastructure ensures that code changes are thoroughly tested across a wide range of environments before being merged into the main codebase.

```mermaid
flowchart TD
    A["Pull Request / Push to Repository"] --> B["GitHub Actions Workflows"]
    B --> C["Basic Checks"]
    B --> D["Platform Tests"]
    B --> E["Security Analysis"]
    B --> F["Downstream Integration Tests"]
    
    C --> C1["Style Checks"]
    C --> C2["Build Validation"]
    
    D --> D1["Linux Tests"]
    D --> D2["macOS Tests"]
    D --> D3["Windows Tests"]
    D --> D4["ARM/ARM64 Tests"]
    
    E --> E1["OSSF Scorecard"]
    E --> E2["Address Sanitizer"]
    E --> E3["Scan-Build"]
    
    F --> F1["OpenSSL Integration"]
    F --> F2["Cross-Compilation"]
    
    G["Travis CI"] --> G1["IBM Power (ppc64le)"]
    G --> G2["s390x Architecture"]
```

Sources: [.github/workflows/pr.yml](), [.github/workflows/linux.yml](), [.github/workflows/weekly.yml](), [.travis.yml]()

## GitHub Actions Workflow Structure

The liboqs project uses several interconnected GitHub Actions workflows that are triggered by different events:

```mermaid
flowchart TD
    PR["Pull Request\n.github/workflows/pr.yml"] --> |"calls"| Basic["Basic Checks"]
    PR --> |"calls"| Platform["Platform Tests"]
    PR --> |"calls"| Score["Scorecard"]
    
    Main["Push to Main Branch\n.github/workflows/commit-to-main.yml"] --> |"calls"| Platform
    Main --> |"calls"| Score
    Main --> |"calls"| Downstream["Basic Downstream Tests"]
    
    Weekly["Weekly Schedule\n.github/workflows/weekly.yml"] --> |"calls"| Score
    Weekly --> |"calls"| Extended["Extended Tests"]
    
    Platform --> Linux["Linux Tests\n.github/workflows/linux.yml"]
    
    Linux --> L1["Ubuntu/ARM64"]
    Linux --> L2["Alpine/x86_64"]
    Linux --> L3["Ubuntu/x86_64"]
    Linux --> L4["Different Algorithm Sets"]
    Linux --> L5["Various Compiler Flags"]
    Linux --> L6["Sanitizers"]
    Linux --> L7["Cross-compilation"]
    Linux --> L8["OpenSSL 3.3.0"]
```

Sources: [.github/workflows/pr.yml](), [.github/workflows/linux.yml](), [.github/workflows/weekly.yml](), [.github/workflows/commit-to-main.yml]()

## Test Matrix Configuration

One of the key features of the CI/CD system is the extensive test matrix that ensures code works across many different environments and configurations. The matrix is defined in the workflows, particularly in the Linux workflow:

```mermaid
flowchart TD
    subgraph "Test Dimensions"
        A1["Operating Systems"] --> A11["Ubuntu"]
        A1 --> A12["Alpine"]
        A1 --> A13["macOS"]
        A1 --> A14["Windows"]
        
        A2["Architectures"] --> A21["x86_64"]
        A2 --> A22["ARM64"]
        A2 --> A23["ARM32"]
        A2 --> A24["ppc64le (IBM Power)"]
        A2 --> A25["s390x"]
        
        A3["Compilers"] --> A31["GCC"]
        A3 --> A32["Clang"]
        
        A4["Build Types"] --> A41["Debug"]
        A4 --> A42["Release"]
        A4 --> A43["Sanitizers"]
        
        A5["Algorithm Sets"] --> A51["All Algorithms"]
        A5 --> A52["NIST Round 4"]
        A5 --> A53["NIST Standardized"]
        A5 --> A54["Minimal Build"]
        
        A6["Library Types"] --> A61["Static Library"]
        A6 --> A62["Shared Library"]
        
        A7["Optimizations"] --> A71["Generic Build"]
        A7 --> A72["Distribution Build"]
        A7 --> A73["Architecture-Specific"]
    end
```

Sources: [.github/workflows/linux.yml:10-114]()

## Docker Container Infrastructure

The CI/CD system uses several Docker containers to provide consistent testing environments. These containers are maintained in a separate repository but are referenced in the workflows:

| Container | Purpose | Used In |
|-----------|---------|---------|
| `openquantumsafe/ci-ubuntu-latest` | Ubuntu with latest toolchain | Primary Linux tests |
| `openquantumsafe/ci-ubuntu-jammy` | Ubuntu 22.04 with OpenSSL 3 | OpenSSL 3 tests |
| `openquantumsafe/ci-alpine-amd64` | Alpine Linux for minimal environment | Alpine tests |
| `openquantumsafe/ci-debian-buster-amd64` | Debian for cross-compilation | ARM emulation |
| `openquantumsafe/ci-debian-buster-armhf` | ARM32 container | ARM tests |

Sources: [.github/workflows/linux.yml:16-113]()

## Workflow Jobs and Stages

The CI/CD pipelines are composed of several key jobs that validate different aspects of the code:

```mermaid
flowchart TD
    A["CI/CD Pipeline"] --> B["linux"]
    A --> C["linux_arm_emulated"]
    A --> D["linux_cross_compile"]
    A --> E["linux_openssl330-dev"]
    A --> F["scan_build"]
    
    subgraph "linux job"
        B1["Configure with CMake"]
        B2["Build"]
        B3["Check library artifacts"]
        B4["Run tests"]
        B5["Package .deb"]
        B1 --> B2 --> B3 --> B4 --> B5
    end
    
    subgraph "linux_arm_emulated job"
        C1["Install emulation handlers"]
        C2["Build in x86_64 container"]
        C3["Run tests in ARM container"]
        C1 --> C2 --> C3
    end
    
    subgraph "linux_cross_compile job"
        D1["Configure with cross-toolchain"]
        D2["Build for Windows target"]
        D1 --> D2
    end
    
    subgraph "linux_openssl330-dev job"
        E1["Cache OpenSSL"]
        E2["Build/Test with OpenSSL 3.3.0"]
        E1 --> E2
    end
    
    subgraph "scan_build job"
        F1["Static Analysis"]
    end
```

Sources: [.github/workflows/linux.yml:115-273]()

## Key Build Configurations

The CI/CD system tests a variety of build configurations to ensure the library works with different feature sets:

| Configuration | Purpose | CMake Option |
|---------------|---------|--------------|
| Standard build | Tests all algorithms | `OQS_ALGS_ENABLED=All` |
| NIST Round 4 | Tests NIST Round 4 algorithms | `OQS_ALGS_ENABLED=NIST_R4` |
| NIST Standardized | Tests standardized algorithms | `OQS_ALGS_ENABLED=STD` |
| No OpenSSL | Tests without OpenSSL dependency | `OQS_USE_OPENSSL=OFF` |
| Shared library | Tests shared library build | `BUILD_SHARED_LIBS=ON` |
| Address sanitizer | Tests for memory errors | `USE_SANITIZER=Address` |
| libjade | Tests with libjade implementations | `OQS_LIBJADE_BUILD=ON` |
| Stateful signatures | Tests stateful signature schemes | `OQS_ENABLE_SIG_STFL_LMS=ON` |

Sources: [.github/workflows/linux.yml:15-114](), [CONFIGURE.md]()

## Travis CI for Additional Architectures

In addition to GitHub Actions, Travis CI is used for testing on less common architectures:

```mermaid
flowchart LR
    subgraph "Travis CI"
        A["Travis Configuration\n.travis.yml"]
        B["ppc64le Job\n(IBM Power)"]
        C["s390x Job"]
        A --> B
        A --> C
    end
    
    subgraph "Build & Test"
        D["Configure with CMake"]
        E["Ninja Build"]
        F["Run Tests"]
        D --> E --> F
    end
    
    B --> D
    C --> D
```

Sources: [.travis.yml]()

## Security Analysis

The CI/CD infrastructure includes dedicated security analysis tools:

```mermaid
flowchart TD
    A["Security Analysis"] --> B["OSSF Scorecard\nscorecard.yml"]
    A --> C["Address Sanitizer"]
    A --> D["Static Analysis\nscan_build job"]
    
    B --> B1["Branch Protection"]
    B --> B2["Dependency Management"]
    B --> B3["Binary Artifacts"]
    
    C --> C1["Memory Leaks"]
    C --> C2["Use-After-Free"]
    C --> C3["Buffer Overflows"]
    
    D --> D1["Code Quality"]
    D --> D2["Potential Bugs"]
```

Sources: [.github/workflows/scorecard.yml](), [.github/workflows/linux.yml:100-114]()

## Algorithm Integration Testing

The CI/CD system also verifies that algorithm implementations from upstream sources are correctly integrated:

```mermaid
flowchart TD
    A["Algorithm Integration"] --> B["Upstream Sources"]
    A --> C["copy_from_upstream.py"]
    A --> D["Testing Process"]
    
    B --> B1["PQClean"]
    B --> B2["pqcrystals-kyber"]
    B --> B3["pqcrystals-dilithium"]
    B --> B4["Other Algorithm Repos"]
    
    C --> C1["Clone/Patch Repos"]
    C --> C2["Extract Implementations"]
    C --> C3["Copy to liboqs"]
    
    D --> D1["Build Tests"]
    D --> D2["Correctness Tests"]
    D --> D3["Performance Tests"]
    D --> D4["KAT Tests"]
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.yml](), [scripts/copy_from_upstream/copy_from_upstream.py]()

## Common CI Test Types

The CI/CD system runs several types of tests across the different workflows:

| Test Type | Description | Examples |
|-----------|-------------|----------|
| Correctness | Tests algorithm correctness | KAT tests, API tests |
| Performance | Benchmarks algorithm performance | Speed tests |
| Memory Usage | Checks for memory leaks | Memory tests, ASan |
| Constant Time | Verifies constant-time operations | Valgrind tests |
| Downstream | Tests integration with other projects | OpenSSL tests |
| Cross-Platform | Tests on different OSes and architectures | Linux, macOS, Windows |
| Static Analysis | Detects potential code issues | Scan-build |

Sources: [.github/workflows/linux.yml:134](), [CONFIGURE.md]()

## Managing CI Configuration Changes

When modifying the CI/CD configuration, several considerations should be kept in mind:

1. **Matrix Expansion**: Adding new test configurations multiplies the CI workload
2. **Platform Specifics**: Tests for specific platforms may need special container environments
3. **Algorithm Selection**: The `OQS_ALGS_ENABLED` and `OQS_MINIMAL_BUILD` options control which algorithms are tested
4. **Resource Constraints**: Some tests (particularly ARM emulation) are resource-intensive

Sources: [CONFIGURE.md:63-83]()

## Packaging and Deployment

The CI/CD system also handles packaging for distribution:

```mermaid
flowchart TD
    A["Build Process"] --> B["Successful Tests"]
    B --> C["Package .deb"]
    C --> D["Upload Artifact"]
    D --> E["Available for Download"]
    
    subgraph "Package Configuration"
        F["OQS_DIST_BUILD=ON"]
        G["BUILD_SHARED_LIBS=ON"]
        H["Standard Algorithm Set"]
    end
    
    F --> C
    G --> C
    H --> C
```

Sources: [.github/workflows/linux.yml:135-144]()

## Conclusion

The liboqs CI/CD infrastructure provides comprehensive testing across multiple dimensions of variability, ensuring that the library works correctly across a wide range of environments and configurations. This robust testing approach helps maintain the high quality and security standards required for a post-quantum cryptography library.