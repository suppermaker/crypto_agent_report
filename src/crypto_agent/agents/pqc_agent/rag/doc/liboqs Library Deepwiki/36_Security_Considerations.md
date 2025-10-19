# Security Considerations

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



This page outlines key security aspects of the liboqs library for both users and contributors. It covers the current security status, threat model, security testing mechanisms, and procedures for handling security vulnerabilities. For information about specific algorithm security, see the algorithm documentation in the [Supported Algorithms](#1.2) section.

## Security Status and Limitations

liboqs implements post-quantum cryptographic algorithms that are in various stages of standardization and analysis. The library's primary goal is to facilitate research, prototyping, and experimentation with post-quantum cryptography.

### Production Use Advisory

```
WE DO NOT CURRENTLY RECOMMEND RELYING ON THIS LIBRARY IN A PRODUCTION 
ENVIRONMENT OR TO PROTECT ANY SENSITIVE DATA.
```

This advisory appears in the library documentation for important reasons:

1. **Evolving Standards**: Many of the implemented algorithms are still undergoing standardization and may change.
2. **Limited Scrutiny**: The implementations have not received the same level of cryptographic review as traditional cryptographic libraries.
3. **Implementation Maturity**: Security hardening and side-channel protections are not comprehensive.

Sources: [README.md:94-96]()

### Hybrid Cryptography Recommendation

For entities that must deploy quantum-safe cryptography before the conclusion of standardization efforts, the OQS team strongly recommends using hybrid approaches that combine quantum-safe algorithms with traditional cryptography. This ensures security is at least as strong as current standards.

```
We strongly recommend such attempts make use of so-called hybrid cryptography, 
in which quantum-safe public-key algorithms are used alongside traditional 
public key algorithms (like RSA or elliptic curves) so that the solution is 
at least no less secure than existing traditional cryptography.
```

Sources: [README.md:92-93]()

## Threat Model

The security design of liboqs defines specific threats it addresses and those it explicitly excludes.

### Diagram: liboqs Threat Model

```mermaid
flowchart TD
    subgraph "In Scope"
        A["Timing-based Side Channels\n(Control Flow)"] --> A1["Secret-dependent\nBranches"]
        A --> A2["Secret-dependent\nMemory Accesses"]
        B["Memory Safety"] --> B1["Buffer Overflows"]
        B --> B2["Memory Leaks"]
        B --> B3["Use-after-free"]
    end
    
    subgraph "Out of Scope"
        C["Physical Side Channels"] --> C1["Power Analysis"]
        C --> C2["Electromagnetic Emissions"]
        D["Fault Injection"] --> D1["Hardware Faults"]
        D --> D2["Rowhammer-style Attacks"]
        E["CPU/Hardware Flaws"] --> E1["Spectre"]
        E --> E2["Meltdown"]
        F["Same Physical System\nSide Channels"]
    end
    
    G["Security Response Process"] --> G1["Vulnerability\nReporting"]
    G --> G2["Vulnerability\nAssessment"]
    G --> G3["Patch Development"]
    G --> G4["Disclosure"]
```

### Testing for Timing Side-Channels

liboqs tests for secret-dependent branches and memory accesses on Linux on x86_64 platforms. All test failures are documented as either:

- **Passes**: False positives assessed to be non-issues
- **Issues**: Potential non-constant-time behavior that may require mitigation

Each algorithm's datasheets indicate whether implementations pass constant-time tests and whether they're expected to pass. Detailed reports are available in the tests/constant_time directory.

The library uses the `test_leaks.py` script to run memory leak tests using Valgrind, which helps identify potential memory safety issues:

```python
@helpers.filtered_test
@pytest.mark.parametrize('kem_name', helpers.available_kems_by_name())
def test_kem_leak(kem_name):
    # Run Valgrind to check for memory leaks in KEM implementations
    helpers.run_subprocess(
        ["valgrind", "-s", "--error-exitcode=1", "--leak-check=full", 
         "--show-leak-kinds=all", "--vex-guest-max-insns=25", 
         "--track-origins=yes", helpers.path_to_executable('test_kem'), kem_name],
    )
```

Sources: [tests/test_leaks.py:1-45]()

### Out-of-Scope Threats

The following threats are explicitly outside the scope of liboqs's security model:

- Same physical system side channel attacks
- CPU/hardware flaws (like Spectre, Meltdown)
- Physical fault injection attacks (including Rowhammer)
- Physical observation side channels (power analysis, electromagnetic emissions)

Note that mitigations for out-of-scope issues may still be applied depending on the nature of the issue and the practicality of mitigation.

Sources: [SECURITY.md:19-32](), [README.md:83-92](), [tests/test_leaks.py:1-45]()

## Security Testing Framework

liboqs employs multiple testing approaches to verify security properties of the implemented algorithms.

### Diagram: Security Testing Mechanisms

```mermaid
flowchart TD
    subgraph "Security Testing Framework"
        A["Memory Tests"] --> A1["OQS_MEM_secure_free"]
        A --> A2["OQS_MEM_cleanse"]
        A --> A3["Valgrind Leak Checks"]
        A --> A4["Address Sanitizer"]
        
        B["Side-Channel Testing"] --> B1["Constant-Time\nBranch Analysis"]
        B --> B2["Constant-Time\nMemory Access Analysis"]
        
        C["Fuzzing"] --> C1["fuzz_test_sig"]
        C --> C2["LLVMFuzzerTestOneInput"]
        C --> C3["OQS_randombytes_custom_algorithm"]
        
        D["Correctness Tests"] --> D1["test_kem"]
        D --> D2["test_sig"]
        D --> D3["test_sig_stfl"]
        D --> D4["kat_kem/kat_sig"]
        
        E["CI/CD Security Tests"] --> E1["GitHub Actions"]
        E --> E2["Travis CI"]
        E --> E3["test_code_conventions.py"]
    end
    
    F["Test Result Analysis"] --> F1["Documentation\nof Issues"]
    F --> F2["Algorithm\nDatasheets"]
```

Sources: [tests/test_leaks.py:1-45](), [tests/fuzz_test_sig.c:1-132](), [.github/workflows/basic.yml:1-174](), [.travis.yml:1-22]()

### Memory Safety Testing

Memory safety is verified through:

1. **Valgrind Analysis**: Detects memory leaks, use-after-free, and other memory errors.
2. **Sanitizers**: Address and Undefined Behavior sanitizers can be enabled during builds.

### Constant-Time Analysis

Tests verify that implementations do not leak secrets through timing side channels:

1. **Branch Testing**: Ensures execution flow doesn't depend on secret values.
2. **Memory Access Testing**: Verifies memory access patterns don't leak information about secrets.

### Fuzzing Tests

Fuzzing tests automatically generate random inputs to identify security issues. The library includes a dedicated fuzzing infrastructure that can be enabled during build:

1. **Building Fuzz Tests**:
   ```
   mkdir build && cd build
   cmake -GNinja .. -DOQS_BUILD_FUZZ_TESTS=ON
   ninja -j$(nproc)
   ```

2. **Running with Sanitizers**:
   ```
   export CFLAGS=-fsanitize=fuzzer-no-link,address
   export LDFLAGS=-fsanitize=address
   ```

The fuzzing framework uses the `LLVMFuzzerTestOneInput` function to test cryptographic operations with random inputs:

```c
int LLVMFuzzerTestOneInput(const char *data, size_t size) {
    OQS_init();
    if (OQS_ERROR == fuzz_sig((const uint8_t *)data, size)) {
        // If we get an error prune testcase from corpus.
        return -1;
    }
    OQS_destroy();
    return 0;
}
```

The CI pipeline includes a basic fuzzing check that runs for a short period to catch obvious issues:

```yaml
- name: Short fuzz check (30s)
  run: ./tests/fuzz_test_sig -max_total_time=30
  working-directory: ${{ env.RANDOM_BUILD_DIR }}
```

Sources: [docs/FUZZING.md:1-78](), [tests/fuzz_test_sig.c:124-132](), [.github/workflows/basic.yml:156-158]()

## Vulnerability Handling

liboqs has established procedures for handling security vulnerabilities.

### Diagram: Security Vulnerability Response Process

```mermaid
flowchart TD
    A["Vulnerability Discovery"] --> B["Report to Security Team\nsecurity@openquantumsafe.org"]
    B --> C["Assessment and Triage"]
    C --> D["Develop Mitigation"]
    D --> E["Prepare Disclosure"]
    E --> F["Release Update"]
    F --> G["Public Disclosure"]
    
    C -->|"Critical Issue"| H["Expedited Process"]
    H --> D
    
    subgraph "Security Response Team Actions"
        C
        D
        E
    end
    
    subgraph "Public Actions"
        F
        G
    end
    
    I["SECURITY.md"] --> B
    J["GitHub Security Tab"] --> B
    K["OQS_MEM_secure_free"] --> D
    L["OQS_MEM_cleanse"] --> D
```

Sources: [README.md:96-96]()

### Supported Versions

Only the most recent release of liboqs is supported with security updates:

| Version | Supported          |
| ------- | ------------------ |
| 0.13.0  | :white_check_mark: |
| < 0.13  | :x:                |

### Reporting Process

Security vulnerabilities should be reported to the security team according to the [security policy](https://openquantumsafe.org/liboqs/security.html#reporting-security-bugs). The security response process follows the [defined OQS security response protocol](https://github.com/open-quantum-safe/tsc/blob/main/security/response-process.md).

Sources: [SECURITY.md:1-36](), [README.md:94-94]()

## Security Considerations for Algorithm Implementation

The integration and implementation of cryptographic algorithms in liboqs follows specific security practices.

### Diagram: Security Considerations in Algorithm Integration

```mermaid
flowchart LR
    subgraph "Algorithm Integration Security"
        A["copy_from_upstream.py"] --> B["verify_from_upstream"]
        B --> C["OQS_MEM_cleanse"]
        C --> D["test_kem/test_sig"]
        D --> E["run_tests"]
        E --> F["docs/algorithms"]
    end
    
    subgraph "Security Controls"
        G["OQS_ENABLE_TEST_CONSTANT_TIME"]
        H["kat_kem.c/kat_sig.c"]
        I["test_leaks.py"]
        J["OQS_API"]
    end
    
    C --> G
    D --> H
    D --> I
    E --> J
```

Sources: [scripts/copy_from_upstream/copy_from_upstream.py](), [.github/workflows/basic.yml:48-59]()

### Implementation Security Practices

1. **Constant-Time Code**: Critical operations involving secret data should be implemented to run in constant time.
2. **Memory Management**: Sensitive values must be securely erased using `OQS_MEM_cleanse()` or `OQS_MEM_secure_free()`.
3. **Input Validation**: All externally provided inputs must be validated before use.
4. **Error Handling**: Security-relevant errors must be properly communicated to callers.

The library includes a code style checking mechanism to ensure consistent security practices:

```bash
# Check code formatting
find src tests -name '*.[ch]' | grep -v '/external/' | grep -v 'kem/.*/.*/.*' | grep -v 'sig/.*/.*/.*' | xargs astyle $dryrun --options=.astylerc | grep Format

# Check for CRLF line endings (security issue)
find . \( -type d -name repos -prune \) -o -name '*.[chS]' -exec file "{}" ";" | grep CRLF
```

Sources: [tests/run_astyle.sh:1-28](), [scripts/format_code.sh:1-23]()

### Build-Time Security Options

Several build options affect the security properties of liboqs:

- **OQS_ENABLE_TEST_CONSTANT_TIME**: Enables testing for constant-time behavior.
- **OQS_STRICT_WARNINGS**: Treats compiler warnings as errors to catch potential issues.
- **Sanitizers**: Can be enabled through build flags for runtime detection of security issues.

Sources: [.CMake/compiler_opts.cmake:1-224](), [CMakeLists.txt:26-30](), [tests/CMakeLists.txt:3-13](), [src/common/sha3/ossl_sha3.c:1-270]()

## Platform Security Considerations

The security guarantees of liboqs vary based on the target platform.

### Platform Support Tiers

liboqs uses a tiered platform support system, with different security guarantees for each tier:

1. **Tier 1 (Guaranteed to Work)**:
   - Linux x86_64
   - macOS x86_64
   - Windows x64

2. **Tier 2 (Guaranteed to Build)**:
   - Linux ARM64
   - macOS ARM64
   - Windows ARM64
   - Android
   - Zephyr RTOS

3. **Tier 3 (May or May Not Work)**:
   - Other platforms (including PPC64 and s390x which are tested in Travis CI)

Constant-time guarantees are primarily tested on Tier 1 platforms. When using liboqs on Tier 2 or 3 platforms, additional security validation may be necessary.

```bash
# Travis CI tests for non-x86 platforms
- arch: ppc64le         # The IBM Power LXD container based build for OSS only
  os: linux             # required for arch different than amd64
  dist: focal           # or bionic | xenial with xenial as default
  compiler: gcc
  if: NOT branch =~ /^ghactionsonly-/
  script:
    - mkdir build && cd build && cmake -GNinja -DOQS_ENABLE_SIG_STFL_LMS=ON -DOQS_ENABLE_SIG_STFL_XMSS=ON -DOQS_HAZARDOUS_EXPERIMENTAL_ENABLE_STFL_SIG_KEY_SIG_GEN=ON .. && cmake -LA -N .. && ninja
    - cd build & ninja run_tests
```

Sources: [.travis.yml:4-21](), [README.md:98-103]()

### Platform-Specific Compilation Flags

Different platforms may require specific compilation flags to maintain security properties:

- **Architecture-specific optimizations**: May affect constant-time behavior.
- **Stack size configuration**: Required for algorithms with large stack usage.
- **Compiler optimizations**: Could potentially break constant-time implementations if improperly configured.

Sources: [README.md:96-104](), [CMakeLists.txt:67-141](), [.CMake/compiler_opts.cmake:1-224]()

## Security Best Practices for Users

When using liboqs, consider the following security best practices:

### Secure Integration Recommendations

1. **Use Hybrid Cryptography**: Combine post-quantum algorithms with traditional cryptography.
2. **Handle Keys Securely**: Properly manage keys and sensitive cryptographic material.
3. **Stay Updated**: Follow security advisories and update to the latest versions.
4. **Test on Target Platforms**: Verify security properties on your specific platform.

The C++ example demonstrates secure key handling practices:

```cpp
struct OQSSecureDeleter {
    size_t length;

    explicit OQSSecureDeleter(size_t len) : length(len) {}

    void operator()(uint8_t* ptr) const {
        if (ptr) {
            OQS_MEM_secure_free(ptr, length);
        }
    }
};

// Usage with smart pointers for automatic secure cleanup
std::unique_ptr<uint8_t[], OQSSecureDeleter> secret_key(
    static_cast<uint8_t*>(malloc(sig->length_secret_key)), 
    OQSSecureDeleter(sig->length_secret_key)
);
```

Sources: [cpp/sig_linking_test.cpp:22-33](), [cpp/sig_linking_test.cpp:132-133]()

### Memory Management

liboqs provides specialized memory management functions for sensitive data:

- **OQS_MEM_secure_free()**: Securely erases memory before freeing.
- **OQS_MEM_cleanse()**: Erases sensitive data, preventing compiler optimizations from removing the operation.
- **OQS_MEM_insecure_free()**: For non-sensitive data that doesn't need secure erasure.

Always use these functions when dealing with cryptographic secrets such as private keys. The fuzzing tests demonstrate proper memory management:

```c
void cleanup_heap(uint8_t *public_key, uint8_t *secret_key, uint8_t *signature,
                  OQS_SIG *sig) {
    if (sig != NULL) {
        OQS_MEM_secure_free(secret_key, sig->length_secret_key);
    }
    OQS_MEM_insecure_free(public_key);
    OQS_MEM_insecure_free(signature);
    OQS_SIG_free(sig);
}
```

Sources: [tests/fuzz_test_sig.c:114-122]()

### Expectations and Limitations

Users should be aware that:

1. liboqs is primarily for research and prototyping.
2. Security guarantees vary by algorithm and platform.
3. The project does not provide commercial support.
4. Security practices are based on current standards and may evolve.

Sources: [README.md:83-106](), [SECURITY.md:1-36](), [src/common/sha3/ossl_sha3.c:180-216]()

## Conclusion

Security is a critical consideration when using and contributing to liboqs. The library implements quantum-resistant cryptographic algorithms that are still evolving as standards develop. While significant effort is made to ensure secure implementations, the library is primarily intended for research and prototyping purposes.

Contributors should adhere to the security practices outlined in this document, and users should be aware of the current security limitations, particularly when considering deployment in security-sensitive contexts.

Sources: [README.md:83-92](), [SECURITY.md:1-36]()