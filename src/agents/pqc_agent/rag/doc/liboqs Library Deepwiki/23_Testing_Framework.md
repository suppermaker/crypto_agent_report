# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.CMake/toolchain_armel.cmake](.CMake/toolchain_armel.cmake)
- [.CMake/toolchain_armhf.cmake](.CMake/toolchain_armhf.cmake)
- [.CMake/toolchain_x86.cmake](.CMake/toolchain_x86.cmake)
- [tests/ds_benchmark.h](tests/ds_benchmark.h)
- [tests/example_kem.c](tests/example_kem.c)
- [tests/example_sig.c](tests/example_sig.c)
- [tests/helpers.py](tests/helpers.py)
- [tests/speed_kem.c](tests/speed_kem.c)
- [tests/speed_sig.c](tests/speed_sig.c)
- [tests/speed_sig_stfl.c](tests/speed_sig_stfl.c)
- [tests/test_aes.c](tests/test_aes.c)
- [tests/test_cmdline.py](tests/test_cmdline.py)
- [tests/test_code_conventions.py](tests/test_code_conventions.py)
- [tests/test_hash.py](tests/test_hash.py)
- [tests/test_kat.py](tests/test_kat.py)
- [tests/test_kem.c](tests/test_kem.c)
- [tests/test_kem_mem.c](tests/test_kem_mem.c)
- [tests/test_mem.py](tests/test_mem.py)
- [tests/test_sig.c](tests/test_sig.c)
- [tests/test_sig_mem.c](tests/test_sig_mem.c)
- [tests/test_sig_stfl.c](tests/test_sig_stfl.c)
- [tests/test_spdx.sh](tests/test_spdx.sh)
- [tests/tmp_store.c](tests/tmp_store.c)

</details>



The liboqs Testing Framework provides a comprehensive suite of tools and methods to verify the correctness, performance, and security of post-quantum cryptographic algorithms implemented in the library. This document describes the architecture, components, and usage of the testing framework, focusing on how tests are organized, executed, and extended.

## Framework Architecture

The liboqs testing framework consists of multiple components working together to provide thorough testing of cryptographic implementations across different platforms and configurations.

### Test Framework Components

```mermaid
flowchart TD
    subgraph "Test Utilities"
        helpers["helpers.py\n(Test Helper Functions)"]
        test_helpers["test_helpers.h\n(C Helper Functions)"]
        ds_benchmark["ds_benchmark.h\n(Benchmarking Macros)"]
        system_info["system_info.c\n(System Information)"]
        tmp_store["tmp_store.c\n(Temporary Storage)"]
    end

    subgraph "Test Types"
        correctness["Correctness Tests"]
        kat["Known Answer Tests (KAT)"]
        perf["Performance Benchmarks"]
        mem["Memory Usage Tests"]
        leak["Memory Leak Tests"]
        constant["Constant-Time Tests"]
        code_conv["Code Conventions Tests"]
    end

    subgraph "Test Runners"
        pytest["Python pytest Framework"]
        cmake["CMake Test Integration"]
        ci["CI/CD Pipeline (GitHub Actions)"]
    end

    subgraph "Algorithm Types"
        kem["Key Encapsulation Mechanisms (KEM)"]
        sig["Digital Signatures (SIG)"]
        sigstfl["Stateful Signatures (SIG_STFL)"]
        crypto_prim["Cryptographic Primitives\n(AES, SHA2, SHA3)"]
    end

    helpers --> correctness
    helpers --> kat
    helpers --> perf
    helpers --> mem
    helpers --> leak
    helpers --> code_conv

    test_helpers --> kem
    test_helpers --> sig
    test_helpers --> sigstfl

    ds_benchmark --> perf

    correctness --> kem
    correctness --> sig
    correctness --> sigstfl
    correctness --> crypto_prim

    kat --> kem
    kat --> sig
    kat --> sigstfl

    pytest --> helpers
    cmake --> helpers
    ci --> pytest
    ci --> cmake
```

Sources: [tests/helpers.py](), [tests/test_helpers.h](), [tests/ds_benchmark.h](), [tests/system_info.c](), [tests/tmp_store.c](), [tests/test_kem.c](), [tests/test_sig.c](), [tests/test_sig_stfl.c](), [tests/test_kat.py](), [tests/test_code_conventions.py](), [tests/test_aes.c](), [tests/test_hash.py]()

### Test Execution Flow

```mermaid
flowchart LR
    subgraph "Test Initialization"
        init["OQS_init()"]
        config["Parse Command Line Arguments"]
        alg["Select Algorithm"]
        rng["Configure RNG"]
    end

    subgraph "Test Execution"
        setup["Allocate Memory & Initialize"]
        run["Execute Algorithm Operations"]
        verify["Verify Results"]
    end

    subgraph "Test Reporting"
        collect["Collect Results"]
        report["Print Success/Failure"]
        cleanup["Free Memory & OQS_destroy()"]
    end

    init --> config --> alg --> rng
    rng --> setup --> run --> verify
    verify --> collect --> report --> cleanup
```

Sources: [tests/test_kem.c:338-421](), [tests/test_sig.c:262-356](), [tests/test_cmdline.py:8-49]()

## Test Types

The liboqs testing framework includes several types of tests, each serving a specific purpose in validating the correctness, performance, and security of the cryptographic implementations.

| Test Type | Purpose | Key Files |
|-----------|---------|-----------|
| Correctness Tests | Verify the basic functionality of cryptographic algorithms | test_kem.c, test_sig.c, test_sig_stfl.c |
| Known Answer Tests (KAT) | Validate algorithm outputs against known input-output pairs | test_kat.py, kat_kem.c, kat_sig.c, kat_sig_stfl.c |
| Performance Benchmarks | Measure algorithm performance metrics | speed_kem.c, speed_sig.c, speed_sig_stfl.c |
| Memory Usage Tests | Monitor memory consumption | test_mem.py, test_kem_mem.c, test_sig_mem.c |
| Cryptographic Primitives Tests | Verify basic cryptographic building blocks | test_aes.c, test_hash.py, test_sha3.c |
| Constant-Time Tests | Validate resistance to timing side-channel attacks | OQS_TEST_CT_CLASSIFY, OQS_TEST_CT_DECLASSIFY macros |
| Code Conventions Tests | Ensure code follows project standards | test_code_conventions.py, test_spdx.sh |

Sources: [tests/test_kem.c](), [tests/test_sig.c](), [tests/test_sig_stfl.c](), [tests/test_kat.py](), [tests/test_mem.py](), [tests/test_aes.c](), [tests/test_hash.py](), [tests/test_code_conventions.py](), [tests/test_spdx.sh]()

### Correctness Tests

Correctness tests verify that algorithms behave as expected under normal operating conditions. These tests exercise the basic API functions and verify that operations like key generation, encryption/decryption, and signing/verification work correctly.

```mermaid
flowchart TD
    subgraph "KEM Correctness Testing"
        kem_keypair["OQS_KEM_keypair()"]
        kem_encaps["OQS_KEM_encaps()"]
        kem_decaps["OQS_KEM_decaps()"]
        kem_verify["Verify Shared Secret"]
        kem_invalid["Test Invalid Ciphertext"]
        kem_derand["Test Derandomized Keygen"]
        
        kem_keypair --> kem_encaps
        kem_encaps --> kem_decaps
        kem_decaps --> kem_verify
        kem_verify --> kem_invalid
        kem_invalid --> kem_derand
    end

    subgraph "SIG Correctness Testing"
        sig_keypair["OQS_SIG_keypair()"]
        sig_sign["OQS_SIG_sign()"]
        sig_verify["OQS_SIG_verify()"]
        sig_bitflip["Test Bit Flipping"]
        sig_ctx["Test Context Strings"]
        
        sig_keypair --> sig_sign
        sig_sign --> sig_verify
        sig_verify --> sig_bitflip
        sig_bitflip --> sig_ctx
    end
```

Example KEM test from [tests/test_kem.c:113-303]():
```c
// Generate keypair
rc = OQS_KEM_keypair(kem, public_key, secret_key);
// Encapsulate shared secret
rc = OQS_KEM_encaps(kem, ciphertext, shared_secret_e, public_key);
// Decapsulate shared secret
rc = OQS_KEM_decaps(kem, shared_secret_d, ciphertext, secret_key);
// Verify that shared_secret_e equals shared_secret_d
rv = memcmp(shared_secret_e, shared_secret_d, kem->length_shared_secret);
// Test with invalid ciphertext (should fail or produce different shared secret)
OQS_randombytes(ciphertext, kem->length_ciphertext);
rc = OQS_KEM_decaps(kem, shared_secret_d, ciphertext, secret_key);
```

Example SIG test from [tests/test_sig.c:24-229]():
```c
// Generate keypair
rc = OQS_SIG_keypair(sig, public_key, secret_key);
// Sign message
rc = OQS_SIG_sign(sig, signature, &signature_len, message, message_len, secret_key);
// Verify signature
rc = OQS_SIG_verify(sig, message, message_len, signature, signature_len, public_key);
// Test bit flipping (EUF-CMA and SUF-CMA security)
rc = test_sig_bitflip(sig, message, message_len, signature, signature_len, public_key, bitflips_all, bitflips);
// Test with context strings if supported
if (sig->sig_with_ctx_support) {
    rc = OQS_SIG_sign_with_ctx_str(sig, signature, &signature_len, message, message_len, ctx, ctx_len, secret_key);
    rc = OQS_SIG_verify_with_ctx_str(sig, message, message_len, signature, signature_len, ctx, ctx_len, public_key);
}
```

Sources: [tests/test_kem.c:113-303](), [tests/test_sig.c:24-229](), [tests/test_sig_stfl.c:402-597]()

### Known Answer Tests (KAT)

Known Answer Tests compare algorithm outputs against pre-computed values to ensure consistent behavior across implementations and platforms. These tests are essential for verifying that algorithm implementations remain correct during development and optimization.

```mermaid
flowchart LR
    subgraph "KAT Testing Process"
        input["Test Input"] --> alg["Algorithm Implementation"]
        alg --> output["Algorithm Output"]
        expected["Expected Output\n(from KAT file)"] --> compare["Compare"]
        output --> compare
        compare --> result{"Match?"}
        result -->|"Yes"| pass["Test Passes"]
        result -->|"No"| fail["Test Fails"]
    end
```

The KAT files are stored in the `tests/KATs/` directory, with separate subdirectories for KEM, SIG, and SIG_STFL algorithms. The Python test framework runs the appropriate KAT executable and compares the output hash with the expected value.

```python
# Example Python code for running a KAT test from tests/test_kat.py
@helpers.filtered_test
@pytest.mark.parametrize('kem_name', helpers.available_kems_by_name())
def test_kem(kem_name):
    kats = helpers.get_kats("kem")
    if not(helpers.is_kem_enabled_by_name(kem_name)): pytest.skip('Not enabled')
    output = helpers.run_subprocess(
        [helpers.path_to_executable('kat_kem'), kem_name],
    )
    output = output.replace("\r\n", "\n")
    h256 = sha256()
    h256.update(output.encode())
    
    assert(kats[kem_name]['single'] == h256.hexdigest())
```

For stateful signature schemes, the KAT tests may also load pre-generated keypairs from KAT files, as generating new keys can be time-consuming:

```c
// Example from tests/test_sig_stfl.c for reading from KAT files
OQS_STATUS sig_stfl_keypair_from_KATs(OQS_SIG_STFL *sig, uint8_t *public_key, 
                                      OQS_SIG_STFL_SECRET_KEY *secret_key, const char *katfile) {
    FILE *fp_rsp = NULL;
    if ((fp_rsp = fopen(katfile, "r")) == NULL) {
        fprintf(stderr, "Couldn't open <%s> for read\n", katfile);
        return OQS_ERROR;
    }
    // Read public key and secret key from KAT file
    if (!ReadHex(fp_rsp, public_key, sig->length_public_key, (char *)"pk = ")) {
        fprintf(stderr, "ERROR: unable to read 'pk' from <%s>\n", katfile);
        return OQS_ERROR;
    }
    if (!ReadHex(fp_rsp, secret_key->secret_key_data, sig->length_secret_key, (char *)"sk = ")) {
        fprintf(stderr, "ERROR: unable to read 'sk' from <%s>\n", katfile);
        return OQS_ERROR;
    }
    return OQS_SUCCESS;
}
```

Sources: [tests/test_kat.py:10-52](), [tests/helpers.py:196-214](), [tests/test_sig_stfl.c:209-241]()

### Performance Benchmarks

Performance benchmarks measure the execution time and throughput of cryptographic operations. These tests help identify performance bottlenecks and evaluate the practical usability of algorithms in different contexts.

```mermaid
flowchart TD
    subgraph "Benchmarking Framework"
        init["Initialize Timing Variables"]
        start["Start Timer"]
        op["Execute Operation"]
        stop["Stop Timer"]
        calc["Calculate Statistics"]
        report["Report Results"]
        
        init --> start --> op --> stop --> calc --> report
    end
    
    subgraph "Benchmark Types"
        keygen["Key Generation"]
        encaps["Encapsulation/Signing"]
        decaps["Decapsulation/Verification"]
        fullcycle["Full Cycle Test"]
    end
    
    init --> keygen
    init --> encaps
    init --> decaps
    init --> fullcycle
```

The benchmarking framework uses the `ds_benchmark.h` macros to measure performance metrics:

```c
// Example from speed_kem.c
TIME_OPERATION_SECONDS(OQS_KEM_keypair(kem, public_key, secret_key), "keygen", duration)
TIME_OPERATION_SECONDS(OQS_KEM_encaps(kem, ciphertext, shared_secret_e, public_key), "encaps", duration)
TIME_OPERATION_SECONDS(OQS_KEM_decaps(kem, shared_secret_d, ciphertext, secret_key), "decaps", duration)
```

Key metrics measured include:
- Key generation time (microseconds)
- Encapsulation/signing time (microseconds)
- Decapsulation/verification time (microseconds)
- CPU cycles per operation
- Operations per second

The results are displayed in a formatted table:

```
Operation                           |  Iterations | Total time (s) | Time (us): mean | pop. stdev | CPU cycles: mean          | pop. stdev
------------------------------------|-------------|----------------|-----------------|------------|----------------------------|------------
keygen                              |        3425 |          3.002 |          876.3 |       11.9 |                     2315.0 |        31.0
encaps                              |        4012 |          3.001 |          748.0 |        9.8 |                     1976.0 |        26.0
decaps                              |        4523 |          3.001 |          663.5 |        8.7 |                     1753.0 |        23.0
```

Sources: [tests/ds_benchmark.h:1-308](), [tests/speed_kem.c:20-207](), [tests/speed_sig.c:20-213](), [tests/speed_sig_stfl.c:20-276]()

### Memory Usage Tests

Memory usage tests monitor the memory consumption patterns of algorithms during operation. These tests help identify potential memory issues and ensure efficient resource utilization, especially on constrained devices.

```mermaid
flowchart TD
    subgraph "Memory Test Process"
        init["Initialize Test"]
        keygen["Test Key Generation\n(Operation 0)"]
        encaps["Test Encapsulation/Signing\n(Operation 1)"]
        decaps["Test Decapsulation/Verification\n(Operation 2)"]
        store["Store Results"]
        
        init --> keygen --> store
        init --> encaps --> store
        init --> decaps --> store
    end
```

The memory tests use temporary file storage to save intermediate results between operations:

```c
// Example from test_kem_mem.c
static OQS_STATUS kem_test_correctness(const char *method_name, KEM_OPS op) {
    // ...
    switch (op) {
    case KEM_KEYGEN:
        // Generate keypair
        rc = OQS_KEM_keypair(kem, public_key, secret_key);
        // Store keys to files for later operations
        if (oqs_fstore("pk", method_name, public_key, kem->length_public_key) != OQS_SUCCESS) {
            goto err;
        }
        if (oqs_fstore("sk", method_name, secret_key, kem->length_secret_key) != OQS_SUCCESS) {
            goto err;
        }
        break;
    case KEM_ENCAPS:
        // Load keys from files
        if (oqs_fload("pk", method_name, public_key, kem->length_public_key, &retlen) != OQS_SUCCESS) {
            goto err;
        }
        // Perform encapsulation
        rc = OQS_KEM_encaps(kem, ciphertext, shared_secret_e, public_key);
        // Store results for later operations
        if (oqs_fstore("ct", method_name, ciphertext, kem->length_ciphertext) != OQS_SUCCESS) {
            goto err;
        }
        break;
    // ...
    }
}
```

The Python test framework runs each operation separately to isolate memory usage:

```python
# Example from tests/test_mem.py
@helpers.filtered_test
@pytest.mark.parametrize('kem_name', helpers.available_kems_by_name())
def test_mem_kem(kem_name):
    if not(helpers.is_kem_enabled_by_name(kem_name)):
        pytest.skip('Not enabled')

    Path(helpers.get_current_build_dir_name()+'/mem-benchmark').mkdir(parents=True, exist_ok=True)

    for i in range(3):  # Run keygen (0), encaps (1), and decaps (2) operations
       helpers.run_subprocess([helpers.path_to_executable('test_kem_mem'), kem_name, str(i)])
```

Sources: [tests/test_mem.py:8-32](), [tests/test_kem_mem.c:24-178](), [tests/test_sig_mem.c:22-166](), [tests/tmp_store.c:1-84]()

### Constant-Time Tests

Constant-time tests verify that cryptographic operations execute in time independent of secret values, which is crucial for preventing timing side-channel attacks. These tests use specialized tools (like Valgrind with the memcheck tool) to track data flow and identify potential timing vulnerabilities.

```mermaid
flowchart TD
    subgraph "Constant-Time Testing"
        classify["OQS_TEST_CT_CLASSIFY\n(Mark Data as Secret)"]
        operation["Execute Cryptographic Operation"]
        declassify["OQS_TEST_CT_DECLASSIFY\n(Mark Data as Public)"]
        check["Valgrind Checks for\nSecret-Dependent Branches"]
        
        classify --> operation --> declassify --> check
    end
```

The constant-time testing framework uses special macros to mark data as secret or public:

```c
// Example from tests/test_kem.c
#ifdef OQS_ENABLE_TEST_CONSTANT_TIME
static void TEST_KEM_randombytes(uint8_t *random_array, size_t bytes_to_read) {
    // We can't make direct calls to the system randombytes on some platforms,
    // so we have to swap out the OQS_randombytes provider.
    (void)OQS_randombytes_switch_algorithm("system");
    OQS_randombytes(random_array, bytes_to_read);
    OQS_randombytes_custom_algorithm(&TEST_KEM_randombytes);

    // OQS_TEST_CT_CLASSIFY tells Valgrind's memcheck tool to issue a warning if
    // the program branches on any byte that depends on random_array. This helps us
    // identify timing side-channels, as these bytes often contain secret data.
    OQS_TEST_CT_CLASSIFY(random_array, bytes_to_read);
}
#endif
```

During testing, secret data is marked using `OQS_TEST_CT_CLASSIFY` and then unmarked using `OQS_TEST_CT_DECLASSIFY` after operations that should be constant-time:

```c
// Example usage in tests/test_kem.c
rc = OQS_KEM_keypair(kem, public_key, secret_key);
OQS_TEST_CT_DECLASSIFY(&rc, sizeof rc);

OQS_TEST_CT_DECLASSIFY(public_key, kem->length_public_key);
rc = OQS_KEM_encaps(kem, ciphertext, shared_secret_e, public_key);
OQS_TEST_CT_DECLASSIFY(&rc, sizeof rc);

OQS_TEST_CT_DECLASSIFY(ciphertext, kem->length_ciphertext);
rc = OQS_KEM_decaps(kem, shared_secret_d, ciphertext, secret_key);
OQS_TEST_CT_DECLASSIFY(&rc, sizeof rc);
```

Sources: [tests/test_kem.c:305-318](), [tests/test_sig.c:231-244](), [tests/test_sig_stfl.c:733-746](), [tests/test_kem.c:202-227]()

### Code Conventions Tests

Code conventions tests ensure that the codebase follows the project's coding standards and practices. These tests check for proper formatting, license headers, and adherence to memory management guidelines.

```mermaid
flowchart TD
    subgraph "Code Conventions Testing"
        style["Style Checks\n(astyle)"]
        license["License Header Checks\n(SPDX)"]
        memory["Memory Function Checks"]
        docs["Documentation Checks"]
        
        style --> report["Report Issues"]
        license --> report
        memory --> report
        docs --> report
    end
```

The code conventions tests include:

1. **Style Checks**: Verify that code follows the project's formatting guidelines using astyle.
   ```python
   # Example from tests/test_code_conventions.py
   @helpers.filtered_test
   @pytest.mark.skipif(sys.platform.startswith("win"), reason="Not needed on Windows")
   def test_style():
       result = helpers.run_subprocess(['tests/run_astyle.sh'])
       assert 'Formatted' not in result
   ```

2. **License Header Checks**: Ensure all source files have proper SPDX license identifiers.
   ```python
   @helpers.filtered_test
   @pytest.mark.skipif(sys.platform.startswith("win"), reason="Not needed on Windows")
   def test_spdx():
       result = helpers.run_subprocess(['tests/test_spdx.sh'])
       if len(result) != 0:
           print("The following files do not have proper SPDX-License-Identifier headers:")
           print(result)
           assert False
   ```

3. **Memory Function Checks**: Verify that standard memory functions are not used directly (should use OQS_MEM_* equivalents).
   ```python
   def test_memory_functions():
       c_h_files = []
       for path, _, files in os.walk('src'):
           c_h_files += [os.path.join(path, f) for f in files if f.endswith(('.c', '.h', '.fragment'))]

       memory_functions = ['free', 'malloc', 'calloc', 'realloc', 'strdup']
       okay = True

       for fn in c_h_files:
           with open(fn) as f:
               content = f.read()
               # Check for standard memory functions
               # ...
   ```

4. **Documentation Checks**: Ensure all algorithms are documented.
   ```python
   @helpers.filtered_test
   @pytest.mark.skipif(sys.platform.startswith("win"), reason="Not needed on Windows")
   @pytest.mark.parametrize('kem_name', helpers.available_kems_by_name())
   def test_datasheet_kem(kem_name):
       helpers.run_subprocess(['grep', '-r', kem_name, 'docs/algorithms'])
   ```

Sources: [tests/test_code_conventions.py:8-93](), [tests/test_spdx.sh:1-6](), [tests/run_astyle.sh]()

## Test Organization

The liboqs testing framework organizes tests in multiple ways to ensure comprehensive coverage of all algorithms and test types.

### File Structure

```mermaid
flowchart TD
    tests["tests/"] --> helpers["helpers.py\n(Test Utilities)"]
    tests --> kat["test_kat.py\n(Known Answer Tests)"]
    tests --> cmdline["test_cmdline.py\n(Command Line Tests)"]
    tests --> mem["test_mem.py\n(Memory Tests)"]
    tests --> leaks["test_leaks.py\n(Leak Tests)"]
    tests --> conv["test_code_conventions.py\n(Code Conventions)"]
    
    tests --> kem["test_kem.c\n(KEM Tests)"]
    tests --> sig["test_sig.c\n(SIG Tests)"]
    tests --> stfl["test_sig_stfl.c\n(Stateful SIG Tests)"]
    
    tests --> KATs["KATs/\n(Known Answer Test Data)"]
    KATs --> kem_kats["kem/"]
    KATs --> sig_kats["sig/"]
    KATs --> stfl_kats["sig_stfl/"]
    
    tests --> examples["example_*.c\n(Example Programs)"]
    tests --> fuzz["fuzz_test_*.c\n(Fuzzing Tests)"]
```

Sources: [tests/helpers.py](), [tests/test_kat.py](), [tests/test_cmdline.py](), [tests/test_mem.py](), [tests/test_leaks.py](), [tests/test_code_conventions.py](), [tests/test_kem.c](), [tests/test_sig.c](), [tests/test_sig_stfl.c](), [tests/example_kem.c](), [tests/example_sig.c](), [tests/fuzz_test_sig.c]()

### By Algorithm Type

Tests are organized by the type of cryptographic algorithm they validate:

```mermaid
flowchart TD
    subgraph "Algorithm Test Organization"
        kem["Key Encapsulation Mechanisms (KEM)"]
        sig["Digital Signatures (SIG)"]
        sig_stfl["Stateful Signatures (SIG_STFL)"]
        primitives["Cryptographic Primitives"]
        
        kem --> kem_tests["test_kem.c\nkat_kem.c\nspeed_kem.c\ntest_kem_mem.c"]
        sig --> sig_tests["test_sig.c\nkat_sig.c\nspeed_sig.c\ntest_sig_mem.c"]
        sig_stfl --> stfl_tests["test_sig_stfl.c\nkat_sig_stfl.c\nspeed_sig_stfl.c"]
        primitives --> prim_tests["test_aes.c\ntest_sha3.c\ntest_hash.py"]
    end
```

1. **Key Encapsulation Mechanisms (KEM)**
   - Tests for algorithms like ML-KEM (Kyber), BIKE, Classic McEliece, etc.
   - Primary test files:
     - `test_kem.c`: Basic correctness tests
     - `kat_kem.c`: Known answer tests
     - `speed_kem.c`: Performance benchmarks
     - `test_kem_mem.c`: Memory usage tests

2. **Digital Signatures (SIG)**
   - Tests for algorithms like ML-DSA (Dilithium), Falcon, SPHINCS+, etc.
   - Primary test files:
     - `test_sig.c`: Basic correctness tests
     - `kat_sig.c`: Known answer tests
     - `speed_sig.c`: Performance benchmarks
     - `test_sig_mem.c`: Memory usage tests

3. **Stateful Signatures (SIG_STFL)**
   - Tests for stateful signature schemes like XMSS and LMS
   - Primary test files:
     - `test_sig_stfl.c`: Basic correctness tests
     - `kat_sig_stfl.c`: Known answer tests
     - `speed_sig_stfl.c`: Performance benchmarks

4. **Cryptographic Primitives**
   - Tests for basic cryptographic building blocks
   - Primary test files:
     - `test_aes.c`: AES implementation tests
     - `test_sha3.c`: SHA3 implementation tests
     - `test_hash.py`: Hash function tests

Sources: [tests/test_kem.c](), [tests/test_sig.c](), [tests/test_sig_stfl.c](), [tests/test_aes.c](), [tests/test_hash.py](), [tests/speed_kem.c](), [tests/speed_sig.c](), [tests/speed_sig_stfl.c]()

### By Test Framework

Tests are implemented using different frameworks to leverage the strengths of each language and testing approach:

```mermaid
flowchart TD
    subgraph "Test Framework Organization"
        c_tests["C Tests"]
        python_tests["Python Tests"]
        shell_tests["Shell Scripts"]
        
        c_tests --> c_files["test_*.c\nspeed_*.c\nkat_*.c\nexample_*.c"]
        python_tests --> py_files["test_*.py\nhelpers.py"]
        shell_tests --> sh_files["*.sh"]
    end
```

1. **C Tests**
   - Core functionality tests implemented in C
   - Directly access the liboqs API
   - Provide detailed control over memory and execution
   - Example files:
     - `test_kem.c`: KEM correctness tests
     - `test_sig.c`: Signature correctness tests
     - `speed_kem.c`: KEM performance benchmarks
     - `example_kem.c`: Example usage of KEM API

2. **Python Tests**
   - Higher-level tests using pytest
   - Automate test execution and validation
   - Provide better test organization and reporting
   - Example files:
     - `test_kat.py`: Known answer test runner
     - `test_cmdline.py`: Command-line interface tests
     - `test_mem.py`: Memory usage test runner
     - `test_code_conventions.py`: Code style and convention tests

3. **Shell Scripts**
   - Used for style checking and other auxiliary tests
   - Provide integration with system tools
   - Example files:
     - `run_astyle.sh`: Code formatting checker
     - `test_spdx.sh`: License header checker

The Python test framework uses the `helpers.py` module to provide common functionality:
- Running subprocesses
- Finding available algorithms
- Checking if algorithms are enabled
- Loading KAT data
- Filtering tests based on environment variables

Sources: [tests/test_kat.py](), [tests/test_cmdline.py](), [tests/helpers.py:1-252](), [tests/run_astyle.sh](), [tests/test_spdx.sh:1-6]()

## Running Tests

The liboqs testing framework provides multiple ways to run tests, depending on the specific requirements and test scope.

### Running Individual Tests

Individual tests can be run directly using the executable files generated during the build process:

```bash
# Run KEM correctness test for a specific algorithm
./build/tests/test_kem <algorithm_name>

# Run SIG correctness test for a specific algorithm
./build/tests/test_sig <algorithm_name>

# Run KAT tests using pytest
python3 -m pytest tests/test_kat.py::test_kem[<algorithm_name>] -v
```

Sources: [tests/test_cmdline.py]()

### Running Test Suites

Test suites can be run using the pytest framework:

```bash
# Run all tests
python3 -m pytest

# Run all KAT tests
python3 -m pytest tests/test_kat.py

# Run all command line tests
python3 -m pytest tests/test_cmdline.py
```

Sources: [tests/helpers.py:145-162]()

### Test Environment Variables

The testing framework supports several environment variables to control test execution:

| Variable | Purpose | Example |
|----------|---------|---------|
| `OQS_BUILD_DIR` | Specify the build directory | `OQS_BUILD_DIR=build_debug` |
| `SKIP_ALGS` | Skip specific algorithms | `SKIP_ALGS=ml_kem_768,dilithium_2` |
| `SKIP_TESTS` | Skip specific test types | `SKIP_TESTS=kat,mem` |

The `filtered_test` decorator in `helpers.py` uses these environment variables to selectively skip tests:

```python
def filtered_test(func):
    funcname = func.__name__[len("test_"):]

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        if ('SKIP_ALGS' in os.environ) and len(os.environ['SKIP_ALGS'])>0:
            for algexp in os.environ['SKIP_ALGS'].split(','):
                for arg in args:
                    if len(re.findall(algexp, arg))>0:
                        pytest.skip("Test disabled by alg filter")
                for arg in kwargs:
                    if len(re.findall(algexp, kwargs[arg]))>0:
                        pytest.skip("Test disabled by alg filter")
        if ('SKIP_TESTS' in os.environ) and (funcname in os.environ['SKIP_TESTS'].lower().split(',')):
            pytest.skip("Test disabled by filter")
        else:
            return func(*args, **kwargs)
    return wrapper
```

The build directory can be customized using the `OQS_BUILD_DIR` environment variable:

```python
def get_current_build_dir_name():
    if 'OQS_BUILD_DIR' in os.environ:
        return os.environ['OQS_BUILD_DIR']
    return 'build'
```

This allows for flexible test execution in different environments and configurations.

Sources: [tests/helpers.py:145-162](), [tests/helpers.py:165-183]()

## Test Framework Integration

### Integration with Build System

The liboqs testing framework is integrated with the CMake build system, which allows for selective compilation of tests and configuration of test parameters.

```mermaid
flowchart TD
    cmake["CMake Configuration"] --> options["Build Options"]
    options --> alg_options["Algorithm Options\n(OQS_ENABLE_*)"]
    options --> test_options["Test Options\n(OQS_ENABLE_TEST_*)"]
    
    alg_options --> build["Build Process"]
    test_options --> build
    
    build --> lib["liboqs Library"]
    build --> tests["Test Executables"]
    
    tests --> run["Test Execution"]
    lib --> run
```

The build system uses conditional compilation macros to control which algorithms and tests are included in the build:

```cmake
cmake_dependent_option(OQS_ENABLE_TEST_CONSTANT_TIME "Enable testing of constant-time behavior" OFF "..." OFF)
```

Sources: [.CMake/alg_support.cmake](), [src/oqsconfig.h.cmake:68-69]()

### Integration with CI/CD Pipeline

The testing framework is integrated with GitHub Actions for continuous integration and delivery. This ensures that tests are automatically run on multiple platforms and configurations whenever changes are made to the codebase.

The CI/CD pipeline includes jobs for:
- Basic style and convention checks
- Upstream code integration verification
- Building and testing on various platforms (Linux, macOS, Windows)
- Fuzzing tests
- Performance benchmarks

Sources: [.github/workflows/basic.yml]()

## Extending the Testing Framework

### Adding Tests for New Algorithms

To add tests for a new algorithm, follow these steps:

1. Add the algorithm to the appropriate header file (`kem.h`, `sig.h`, or `sig_stfl.h`)
2. Enable the algorithm in the build system via `alg_support.cmake`
3. Add KAT files to the `tests/KATs/` directory
4. Update the test files to include the new algorithm if necessary

The testing framework automatically detects enabled algorithms using functions in `helpers.py`:

```python
def available_kems_by_name():
    available_names = []
    with open(os.path.join('src', 'kem', 'kem.h')) as fh:
        for line in fh:
            if line.startswith("#define OQS_KEM_alg_"):
                kem_name = line.split(' ')[2]
                kem_name = kem_name[1:-2]
                available_names.append(kem_name)
    return available_names

def is_kem_enabled_by_name(name):
    symbol = None
    with open(os.path.join('src', 'kem', 'kem.h')) as fh:
        for line in fh:
            if line.startswith("#define OQS_KEM_alg_"):
                kem_symbol = line.split(' ')[1]
                kem_symbol = kem_symbol[len("OQS_KEM_alg_"):]
                kem_name = line.split(' ')[2]
                kem_name = kem_name[1:-2]
                if kem_name == name:
                    symbol = kem_symbol
                    break
    if symbol == None: return False
    header = os.path.join(get_current_build_dir_name(), 'include', 'oqs', 'oqsconfig.h')
    with open(header) as fh:
        for line in fh:
            if line.startswith("#define OQS_ENABLE_KEM_"):
                kem_symbol = line.split(' ')[1]
                kem_symbol = kem_symbol[len("OQS_ENABLE_KEM_"):].rstrip()
                if kem_symbol == symbol:
                    return True
    return False
```

Similar functions exist for signature algorithms (`available_sigs_by_name()`, `is_sig_enabled_by_name()`) and stateful signature algorithms (`available_sig_stfls_by_name()`, `is_sig_stfl_enabled_by_name()`).

Most tests use pytest's parametrization to automatically test all enabled algorithms:

```python
@helpers.filtered_test
@pytest.mark.parametrize('kem_name', helpers.available_kems_by_name())
def test_kem(kem_name):
    if not(helpers.is_kem_enabled_by_name(kem_name)): pytest.skip('Not enabled')
    helpers.run_subprocess(
        [helpers.path_to_executable('test_kem'), kem_name],
    )
```

This approach ensures that new algorithms are automatically included in the test suite without requiring changes to the test files themselves.

Sources: [tests/helpers.py:46-77](), [tests/helpers.py:79-110](), [tests/helpers.py:112-143](), [tests/test_cmdline.py:16-45]()

### Creating New Test Types

To create a new test type, follow these steps:

1. Create a new test file in the `tests/` directory
2. Use the helper functions in `helpers.py` to handle common tasks
3. Implement the test logic
4. Add the test to the CI/CD pipeline if needed

Example skeleton for a new test file:

```python
# tests/test_new_feature.py
import helpers
import pytest

@helpers.filtered_test
@pytest.mark.parametrize('kem_name', helpers.available_kems_by_name())
def test_new_feature_kem(kem_name):
    if not(helpers.is_kem_enabled_by_name(kem_name)): pytest.skip('Not enabled')
    # Implement test logic here
    
@helpers.filtered_test
@pytest.mark.parametrize('sig_name', helpers.available_sigs_by_name())
def test_new_feature_sig(sig_name):
    if not(helpers.is_sig_enabled_by_name(sig_name)): pytest.skip('Not enabled')
    # Implement test logic here

if __name__ == "__main__":
    import sys
    pytest.main(sys.argv)
```

Sources: [tests/test_kat.py](), [tests/test_cmdline.py](), [tests/test_mem.py](), [tests/test_leaks.py]()