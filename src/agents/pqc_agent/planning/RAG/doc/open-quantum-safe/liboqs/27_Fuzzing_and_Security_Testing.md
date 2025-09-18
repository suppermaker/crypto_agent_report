# Fuzzing and Security Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/basic.yml](.github/workflows/basic.yml)
- [.github/workflows/code-coverage.yml](.github/workflows/code-coverage.yml)
- [.github/workflows/commit-to-main.yml](.github/workflows/commit-to-main.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/weekly.yml](.github/workflows/weekly.yml)
- [CI.md](CI.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cpp/sig_linking_test.cpp](cpp/sig_linking_test.cpp)
- [docs/FUZZING.md](docs/FUZZING.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [scripts/format_code.sh](scripts/format_code.sh)
- [src/common/sha3/ossl_sha3.c](src/common/sha3/ossl_sha3.c)
- [src/common/sha3/ossl_sha3x4.c](src/common/sha3/ossl_sha3x4.c)
- [tests/fuzz_test_sig.c](tests/fuzz_test_sig.c)
- [tests/run_astyle.sh](tests/run_astyle.sh)
- [tests/test_leaks.py](tests/test_leaks.py)

</details>



This document provides a comprehensive overview of the fuzzing infrastructure and security testing mechanisms within liboqs. It covers how to build and run fuzz tests, the state of fuzzing coverage for different algorithms, and various security-focused testing approaches used to ensure cryptographic code quality.

## 1. Introduction to Fuzzing in liboqs

Fuzzing is an automated testing technique that injects invalid, malformed, or unexpected inputs into software components to detect vulnerabilities and bugs. In the context of cryptographic libraries like liboqs, fuzzing is particularly valuable for uncovering edge cases that might lead to security vulnerabilities, memory corruption, or unexpected behavior.

```mermaid
flowchart TD
    A["Fuzzing Process"] --> B["Input Generation"]
    B --> C["Program Execution"]
    C --> D["Crash/Error Detection"]
    D --> E["Coverage Analysis"]
    E --> B
    
    F["Security Testing"] --> G["Memory Leak Detection"]
    F --> H["Memory Usage Analysis"]
    F --> I["Undefined Behavior Detection"]
    F --> J["Constant-Time Analysis"]
```

Sources: [docs/FUZZING.md](), [tests/fuzz_test_sig.c]()

## 2. Fuzzing Infrastructure

The liboqs library uses LLVM's libFuzzer for implementing fuzzing tests. This infrastructure allows effective coverage-guided fuzzing that continuously evolves test inputs to maximize code coverage.

### 2.1 Current State of Fuzzing

As of the current implementation, fuzzing support in liboqs varies by algorithm type:

| Algorithm Type | Fuzzing Status | Implemented Algorithms |
|----------------|---------------|------------------------|
| KEM | Not started | Development in progress |
| SIG | Complete | dilithium, falcon, mayo, ml_dsa, sphincs |
| SIG_STFL | Not started | lms, xmss |

Sources: [docs/FUZZING.md:8-26]()

### 2.2 Building Fuzz Tests

To build the fuzzing tests, you need to enable the `OQS_BUILD_FUZZ_TESTS` option during configuration:

```bash
mkdir build && cd build
cmake -GNinja .. -DOQS_BUILD_FUZZ_TESTS=ON
ninja -j$(nproc)
```

This builds the fuzz test executables in the `tests/` directory of your build folder.

Sources: [docs/FUZZING.md:28-39](), [.github/workflows/basic.yml:124-154]()

```mermaid
flowchart TD
    A["CMake Configuration"] --> B["OQS_BUILD_FUZZ_TESTS=ON"]
    B --> C["Build System"]
    C -->|"Generate"| D["Fuzz Test Executables"]
    D -->|"Example"| E["fuzz_test_sig"]
    
    F["Run Fuzzing"] --> G["Launch Test"]
    G -->|"Execute"| E
    E -->|"Report"| H["Coverage & Crashes"]
    
    I["CI Integration"] -->|"fuzzbuildcheck job"| J["GitHub Actions"]
    J -->|"Runs"| K["30s Fuzz Test"]
    K -->|"Validates"| L["Basic Functionality"]
```

Sources: [docs/FUZZING.md](), [.github/workflows/basic.yml:124-159]()

## 3. Fuzzing with Sanitizers

To enhance the effectiveness of fuzzing, liboqs combines fuzzing with various sanitizers that detect specific types of issues:

### 3.1 Address Sanitizer (ASan)

ASan helps detect memory errors such as:
- Use-after-free
- Heap buffer overflow
- Stack buffer overflow
- Global buffer overflow
- Use-after-return

To enable ASan with fuzzing:

```bash
export CFLAGS=-fsanitize=fuzzer-no-link,address
export LDFLAGS=-fsanitize=address
```

Sources: [docs/FUZZING.md:53-70](), [.github/workflows/basic.yml:131-134]()

### 3.2 Undefined Behavior Sanitizer (UBSan)

UBSan catches undefined behavior in C/C++ code, such as:
- Integer overflow
- Division by zero
- Null pointer dereference
- Invalid shift operations

It can be combined with other sanitizers as needed.

Sources: [docs/FUZZING.md:63-70]()

## 4. Fuzz Test Implementation

The signature algorithm fuzzing test (`fuzz_test_sig.c`) demonstrates the implementation pattern for fuzz tests in liboqs:

```mermaid
flowchart TD
    A["LLVMFuzzerTestOneInput"] -->|"Entry Point"| B["OQS_init"]
    B --> C["fuzz_sig"]
    C --> D["init_fuzz_context"]
    D -->|"Extract seed & algorithm"| E["OQS_randombytes_custom_algorithm"]
    E -->|"Set custom RNG"| F["OQS_SIG_new"]
    F -->|"Create algorithm instance"| G["OQS_SIG_keypair"]
    G -->|"Generate keys"| H["OQS_SIG_sign"]
    H -->|"Sign data"| I["OQS_SIG_verify"]
    I -->|"Verify signature"| J["cleanup_heap"]
    J --> K["OQS_destroy"]
    
    L["libFuzzer Engine"] -->|"Mutate Inputs"| A
    A -->|"Return status"| L
```

The fuzzing framework:
1. Takes raw input data from libFuzzer through the `LLVMFuzzerTestOneInput` entry point
2. Transforms it into structured input via `init_fuzz_context`, extracting a random seed and algorithm index
3. Initializes a custom randomness source with the seed from the input
4. Creates an instance of the signature algorithm based on the extracted algorithm index
5. Executes the cryptographic operations (keypair generation, signing, verification)
6. Properly cleans up all allocated resources
7. Reports any failures or crashes back to libFuzzer

Sources: [tests/fuzz_test_sig.c:18-132]()

## 5. Memory and Security Testing

Beyond fuzzing, liboqs employs several other security testing mechanisms:

### 5.1 Memory Leak Detection

Valgrind is used to detect memory leaks in the implementation of cryptographic algorithms:

```python
# Example of running Valgrind memory leak test
@helpers.filtered_test
@pytest.mark.parametrize('kem_name', helpers.available_kems_by_name())
def test_kem_leak(kem_name):
    if not(helpers.is_kem_enabled_by_name(kem_name)): pytest.skip('Not enabled')
    if sys.platform != "linux" or os.system("grep ubuntu /etc/os-release") != 0 or os.system("uname -a | grep x86_64") != 0: pytest.skip('Leak testing not supported on this platform')
    helpers.run_subprocess(
        ["valgrind", "-s", "--error-exitcode=1", "--leak-check=full", "--show-leak-kinds=all", "--vex-guest-max-insns=25", "--track-origins=yes", helpers.path_to_executable('test_kem'), kem_name],
    )
```

The tests verify that no memory is leaked during the execution of cryptographic operations.

Sources: [tests/test_leaks.py:10-41](), [tests/helpers.py:195-228]()

### 5.2 Memory Usage Analysis

Memory usage is tracked to ensure algorithms remain within expected bounds:

```python
@helpers.filtered_test
@pytest.mark.parametrize('kem_name', helpers.available_kems_by_name())
def test_mem_kem(kem_name):
    if not(helpers.is_kem_enabled_by_name(kem_name)):
        pytest.skip('Not enabled')

    Path(helpers.get_current_build_dir_name()+'/mem-benchmark').mkdir(parents=True, exist_ok=True)

    for i in range(3):
       helpers.run_subprocess([helpers.path_to_executable('test_kem_mem'), kem_name, str(i)])
```

These tests measure and record memory consumption across multiple runs.

Sources: [tests/test_mem.py:8-27]()

## 6. Continuous Integration for Security Testing

Security testing is integrated into the continuous integration (CI) pipeline to ensure code quality and prevent regressions.

### 6.1 CI Fuzzing Jobs

The GitHub Actions workflow includes a specific job for fuzzing:

```mermaid
flowchart TD
    subgraph "GitHub Actions CI"
        A["basic.yml workflow"] --> B["fuzzbuildcheck job"]
        B -->|"Configure with"| C["CC=clang"]
        B -->|"Configure with"| D["CFLAGS=-fsanitize=fuzzer-no-link,address"]
        B -->|"Configure with"| E["LDFLAGS=-fsanitize=address"]
        C --> F["cmake -DOQS_BUILD_FUZZ_TESTS=ON"]
        D --> F
        E --> F
        F --> G["ninja fuzz_test_sig"]
        G --> H["./tests/fuzz_test_sig -max_total_time=30"]
    end
    
    subgraph "CI Pipeline Integration"
        I["push.yml"] -->|"Trigger on push"| J["basic.yml"]
        K["pr.yml"] -->|"Trigger on PR"| J
        L["commit-to-main.yml"] -->|"Trigger on merge"| M["platforms.yml"]
        N["weekly.yml"] -->|"Trigger weekly"| O["extended.yml"]
    end
```

The `fuzzbuildcheck` job:
1. Sets up the environment with clang compiler and appropriate sanitizer flags
2. Configures the build with fuzzing enabled via `OQS_BUILD_FUZZ_TESTS=ON`
3. Builds the signature fuzzing test executable
4. Runs a short 30-second fuzzing session to verify basic functionality
5. Fails the CI if any issues are detected during the fuzzing run

Sources: [.github/workflows/basic.yml:124-159](), [.github/workflows/push.yml](), [.github/workflows/pr.yml](), [.github/workflows/commit-to-main.yml](), [.github/workflows/weekly.yml]()

### 6.2 Running Security Tests Locally

Developers can run the same security tests locally to verify their changes before submitting them:

```bash
# Run memory leak tests
pytest tests/test_leaks.py

# Run memory usage tests
pytest tests/test_mem.py

# Run a specific fuzz test
./build/tests/fuzz_test_sig -max_total_time=300
```

Sources: [tests/test_leaks.py](), [tests/test_mem.py](), [docs/FUZZING.md:40-52]()

## 7. Contributing to Security Testing

When contributing to liboqs, especially for security-sensitive components, it's important to follow these guidelines:

1. **Test Coverage**: Any new cryptographic algorithm or functionality should include appropriate fuzzing tests
2. **Memory Safety**: Ensure all memory allocations are properly freed, using the liboqs memory management utilities (`OQS_MEM_*`)
3. **Security Verification**: Run security tests locally before submitting pull requests
4. **CI Integration**: Security-related changes should pass all CI checks, including fuzzing and memory tests

The CI system will automatically run security tests on pull requests to verify that changes maintain or improve security properties.

Sources: [CONTRIBUTING.md:80-84]()

## 8. Future Plans for Security Testing

The project aims to expand its security testing efforts in several ways:

1. Complete fuzzing coverage for all KEM algorithms
2. Implement fuzzing for stateful signature algorithms
3. Enhance constant-time analysis capabilities
4. Integrate formal verification where applicable

Contributors interested in improving the security testing infrastructure are encouraged to review the current state of implementation and consider areas marked for development.

Sources: [docs/FUZZING.md:8-26]()