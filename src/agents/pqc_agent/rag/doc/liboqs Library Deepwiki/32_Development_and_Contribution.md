# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/basic.yml](.github/workflows/basic.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cpp/sig_linking_test.cpp](cpp/sig_linking_test.cpp)
- [docs/.Doxyfile](docs/.Doxyfile)
- [docs/FUZZING.md](docs/FUZZING.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [scripts/doxyfy.py](scripts/doxyfy.py)
- [scripts/format_code.sh](scripts/format_code.sh)
- [scripts/run_doxygen.sh](scripts/run_doxygen.sh)
- [tests/fuzz_test_sig.c](tests/fuzz_test_sig.c)
- [tests/run_astyle.sh](tests/run_astyle.sh)
- [tests/test_leaks.py](tests/test_leaks.py)

</details>



This page documents the development workflow, contribution process, and infrastructure for the liboqs project. It serves as a comprehensive reference for developers who want to contribute to the Open Quantum Safe library.

For information about using the library in applications, see [Integration and Usage](#5). For details on building and configuring the library, see [Building and Configuring](#3).

## Development Workflow

liboqs follows a collaborative open-source development model using GitHub. This section outlines the typical development process and available development environments.

### Contribution Process Overview

```mermaid
flowchart TD
    A["Discussion/Issue"] --> B["Local Development"]
    B --> C["Code Formatting"]
    C --> D["Local Testing"]
    D --> E["Pull Request"]
    E --> F["CI/CD Tests"]
    F --> G["Code Review"]
    G --> H["PR Approval/Merge"]
```

Sources: [CONTRIBUTING.md]()

### Development Environments

liboqs provides multiple options for setting up development environments:

1. **Direct Local Setup**:
   - Install required dependencies manually
   - Configure and build using CMake

2. **Docker-based Development**:
   - CI Docker images available for consistent development environments
   - Used especially for code formatting to ensure consistency

3. **Nix Flake Environment**:
   - Declarative, reproducible development environment
   - Supports multiple compiler configurations

To use the Nix flake environment:

```bash
# Default (gcc) environment
nix develop

# Use clang environment
nix develop .#clang
```

Sources: [flake.nix](), [flake.lock](), [scripts/format_code.sh]()

## CI/CD Infrastructure

liboqs uses an extensive CI/CD infrastructure to ensure code quality, compatibility across platforms, and security.

### Overview of CI/CD Pipeline

```mermaid
flowchart TD
    subgraph "CI Workflow"
        A["GitHub Events"] --> B["GitHub Actions Workflows"]
        B --> C["Basic Checks"]
        B --> D["Platform Tests"]
        B --> E["Security Tests"]
        
        C --> C1["Code Style & Documentation"]
        C --> C2["Build Verification"]
        C --> C3["Upstream Integration Verification"]
        
        D --> D1["Linux (multiple configurations)"]
        D --> D2["macOS (x86/ARM)"]
        D --> D3["Windows"]
        D --> D4["ARM (emulated/native)"]
        
        E --> E1["Fuzzing Tests"]
        E --> E2["Memory Leak Tests"]
        E --> E3["Address/UB Sanitizers"]
    end
```

Sources: [.github/workflows/basic.yml](), [.github/workflows/linux.yml](), [.travis.yml]()

### Platform and Configuration Testing Matrix

The CI system tests across a comprehensive matrix of:

- **Architectures**: x86_64, ARM64, ARMhf
- **Operating Systems**: Ubuntu, Alpine, macOS, Windows
- **Compilers**: GCC, Clang
- **Build Modes**: Static, Shared libraries
- **Dependencies**: With/without OpenSSL
- **Optimizations**: Various CPU feature flags (AVX2, NEON, etc.)

### Running CI Locally

You can run GitHub Actions locally using the `act` tool:

```bash
act -l          # Display all GitHub CI jobs
act -j some-job # Execute "some-job"
```

If installed as a GitHub extension, prefix commands with `gh`.

For code formatting, use the provided script which runs `astyle` in the same Docker container used for CI:

```bash
LIBOQS_DIR=<liboqs directory> ./scripts/format_code.sh
```

Sources: [CONTRIBUTING.md:57-65](), [scripts/format_code.sh]()

### Triggering Full CI Tests

To trigger a more comprehensive test suite before creating a PR, include the string `[full tests]` in a commit message.

Source: [CONTRIBUTING.md:52-56]()

## Algorithm Integration Process

liboqs integrates post-quantum cryptographic algorithms from upstream sources through a well-defined process.

### Algorithm Integration Workflow

```mermaid
flowchart TD
    subgraph "Algorithm Integration"
        A["Define Algorithm Metadata in YAML"] --> B["Run copy_from_upstream.py script"]
        B --> C["Clone Upstream Repository"]
        C --> D["Apply Patches"]
        D --> E["Copy Implementation Files"]
        E --> F["Generate API Bindings"]
        F --> G["Generate Documentation"]
        G --> H["Verify with Tests"]
    end
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.yml](), [scripts/copy_from_upstream/copy_from_upstream.py]()

### Upstream Sources and Metadata

Algorithms are integrated from various upstream sources, which are defined in `copy_from_upstream.yml`. Common upstream sources include:

- PQClean
- pqcrystals-kyber
- pqcrystals-dilithium
- mlkem-native
- Other algorithm-specific repositories

Each algorithm is defined with metadata including:
- Name and parameter sets
- Upstream location and commit hash
- Implementation types (clean, optimized)
- Architecture-specific implementations

Example for Kyber in the YAML configuration:

```yaml
name: kyber
default_implementation: ref
libjade_implementation: True
arch_specific_implementations:
                              aarch64: aarch64
upstream_location: pqcrystals-kyber
schemes:
  - scheme: "512"
    pqclean_scheme: kyber512
    pretty_name_full: Kyber512
    libjade_implementation: True
    # ... more configuration ...
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.yml:153-183]()

### Documentation Generation

For each integrated algorithm, documentation is automatically generated in both Markdown and YAML formats. This documentation includes:
- Algorithm metadata
- Parameter set information
- Implementation characteristics
- Platform support

Sources: [docs/algorithms/kem/kyber.md](), [docs/algorithms/kem/kyber.yml]()

## Contribution Guidelines

### Baseline Design Goals

liboqs is a collection of many different PQC algorithms maintained by a small team, so contributions should follow these principles:

1. **Algorithm Independence**: General logic should be independent of any single algorithm to ease maintenance
2. **Consistency**: Changes for specific algorithms should consider impacts on all algorithms of the same type
3. **Support**: Algorithm contributors should ideally provide long-term support or a contact person

Source: [CONTRIBUTING.md:8-15]()

### Coding Style

liboqs uses a modified Google code formatting style enforced by the `astyle` tool:

```bash
# Check formatting
find src tests -name '*.[ch]' | grep -v '/external/' | grep -v 'kem/.*/.*/.*' | grep -v 'sig/.*/.*/.*' | xargs astyle --options=.astylerc
```

The CI system checks code formatting automatically through the `basic.yml` workflow.

Sources: [CONTRIBUTING.md:33-43](), [tests/run_astyle.sh]()

### Pull Request Process

1. **Preparation**: Consider opening an issue or discussion for feedback before significant work
2. **Submission**: PRs should clearly state their purpose and reference any related issues
3. **CI Passing**: All CI tests must pass (be green) before a PR is marked ready for review
4. **Review Process**: The OQS core team reviews PRs and provides feedback
5. **Approval**: After addressing feedback, PRs can be approved and merged

Source: [CONTRIBUTING.md:24-31]()

### New Features

Any PR introducing a new feature is expected to include tests for the feature, and these tests should be integrated into the CI pipeline.

Source: [CONTRIBUTING.md:82-84]()

## Security Considerations

### Fuzzing

liboqs includes fuzzing capabilities to detect potential vulnerabilities. Fuzzing can be combined with sanitizers to catch different types of bugs:

```bash
# Build with fuzzing support
mkdir build && cd build
cmake -GNinja .. -DOQS_BUILD_FUZZ_TESTS=ON
ninja -j$(nproc)

# Run fuzzer (example for signatures)
./tests/fuzz_test_sig
```

Current fuzzing coverage includes:
- Signature algorithms (Dilithium, Falcon, ML-DSA, SPHINCS+, MAYO)
- Support for KEM algorithms is under development

Sources: [docs/FUZZING.md](), [tests/fuzz_test_sig.c]()

### Memory Leak Testing

Memory leak testing is performed using Valgrind on Linux platforms:

```bash
# Example from CI scripts
valgrind -s --error-exitcode=1 --leak-check=full --show-leak-kinds=all ./test_sig <sig_name>
```

The CI system automatically runs memory leak tests as part of the test suite.

Source: [tests/test_leaks.py:18-25]()

### Sanitizers

liboqs CI uses various sanitizers to detect different types of bugs:

- **Address Sanitizer**: Detects memory errors like buffer overflows
- **Undefined Behavior Sanitizer**: Finds undefined behavior issues
- **Fuzzing Sanitizer**: Aids in coverage-driven fuzzing

Example from CI configuration:

```yaml
- name: address-sanitizer
  CMAKE_ARGS: -DCMAKE_C_COMPILER=clang -DCMAKE_BUILD_TYPE=Debug -DUSE_SANITIZER=Address
```

Source: [.github/workflows/linux.yml:100-104]()

## Contributing a New Algorithm

To contribute a new algorithm to liboqs, follow these steps:

1. **Upstream Preparation**:
   - Ensure your algorithm has a clean, well-maintained upstream repository
   - Implement proper testing and documentation

2. **Integration Configuration**:
   - Add your algorithm to `scripts/copy_from_upstream/copy_from_upstream.yml`
   - Define metadata, parameter sets, and implementations

3. **Integration Process**:
   - Run the integration script: `python3 copy_from_upstream.py -d copy`
   - Fix any integration issues that arise

4. **Documentation**:
   - Create YAML metadata file in `docs/algorithms/[type]/[algorithm].yml`
   - Generate Markdown documentation

5. **Testing**:
   - Ensure all tests pass with your algorithm
   - Add algorithm-specific tests if needed

6. **Pull Request**:
   - Submit a PR with your integration
   - Respond to feedback during review

Sources: [scripts/copy_from_upstream/copy_from_upstream.py](), [scripts/copy_from_upstream/copy_from_upstream.yml]()