# Test Organization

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



This page describes the testing framework in liboqs, explaining how tests are organized, their purpose, and how they interact with the library components. The testing framework ensures the correctness, performance, and security of the post-quantum cryptographic algorithms implemented in liboqs.

## Overview

The liboqs testing framework consists of several types of tests:

1. **Correctness tests** - Verify that algorithms work as expected
2. **Performance benchmarks** - Measure the speed of cryptographic operations
3. **Known Answer Tests (KATs)** - Validate implementations against test vectors
4. **Memory tests** - Test memory management and detect leaks
5. **Code quality tests** - Ensure code follows project conventions

These tests are organized into separate executables and Python scripts that can be run individually or as part of the continuous integration pipeline.

Sources: [tests/test_kem.c:109-303](), [tests/test_sig.c:24-229](), [tests/test_sig_stfl.c:402-597]()

## Test Structure

```mermaid
flowchart TD
    subgraph "Test Categories"
        A["Correctness Tests"] --> A1["test_kem.c"]
        A --> A2["test_sig.c"]
        A --> A3["test_sig_stfl.c"]
        A --> A4["test_aes.c"]
        A --> A5["test_sha3.c"]
        
        B["Performance Tests"] --> B1["speed_kem.c"]
        B --> B2["speed_sig.c"]
        B --> B3["speed_sig_stfl.c"]
        
        C["Known Answer Tests"] --> C1["kat_kem.c"]
        C --> C2["kat_sig.c"]
        C --> C3["kat_sig_stfl.c"]
        
        D["Memory Tests"] --> D1["test_kem_mem.c"]
        D --> D2["test_sig_mem.c"]
        
        E["Code Quality Tests"] --> E1["test_code_conventions.py"]
        E --> E2["test_spdx.sh"]
    end
    
    subgraph "Test Runners"
        F["Python Test Framework"] --> F1["test_cmdline.py"]
        F --> F2["test_kat.py"]
        F --> F3["test_hash.py"]
        F --> F4["test_mem.py"]
        F --> F5["helpers.py"]
    end
    
    subgraph "Example Code"
        G["Usage Examples"] --> G1["example_kem.c"]
        G --> G2["example_sig.c"]
        G --> G3["example_sig_stfl.c"]
    end
    
    H["ds_benchmark.h"] --> B1
    H --> B2
    H --> B3
```

Sources: [tests/test_kem.c](), [tests/test_sig.c](), [tests/test_sig_stfl.c](), [tests/speed_kem.c](), [tests/speed_sig.c](), [tests/speed_sig_stfl.c](), [tests/test_kem_mem.c](), [tests/test_sig_mem.c](), [tests/test_cmdline.py](), [tests/test_kat.py](), [tests/helpers.py]()

## Correctness Tests

Correctness tests verify that the cryptographic algorithms function as expected. They test the complete lifecycle of cryptographic operations, including key generation, encapsulation/decapsulation (for KEMs), and signing/verification (for signatures).

### KEM Correctness Tests

The KEM correctness tests in `test_kem.c` perform the following operations:

1. Generate a key pair
2. Encapsulate a shared secret using the public key
3. Decapsulate the shared secret using the secret key
4. Verify that the encapsulated and decapsulated shared secrets match
5. Test with invalid inputs to ensure proper error handling

```mermaid
sequenceDiagram
    participant Tester as "test_kem.c"
    participant KEM as "OQS_KEM"
    
    Tester->>KEM: OQS_KEM_keypair(public_key, secret_key)
    KEM-->>Tester: Success/Error
    
    Tester->>KEM: OQS_KEM_encaps(ciphertext, shared_secret_e, public_key)
    KEM-->>Tester: Success/Error
    
    Tester->>KEM: OQS_KEM_decaps(shared_secret_d, ciphertext, secret_key)
    KEM-->>Tester: Success/Error
    
    Note over Tester: Compare shared_secret_e and shared_secret_d
    
    Tester->>KEM: OQS_KEM_decaps with invalid ciphertext
    KEM-->>Tester: Error (expected)
```

Sources: [tests/test_kem.c:113-303]()

### Signature Correctness Tests

The signature correctness tests in `test_sig.c` perform the following operations:

1. Generate a key pair
2. Sign a message using the secret key
3. Verify the signature using the public key
4. Test with modified messages and signatures to ensure proper error handling
5. For algorithms that support context strings, test signing and verification with various context strings

```mermaid
sequenceDiagram
    participant Tester as "test_sig.c"
    participant SIG as "OQS_SIG"
    
    Tester->>SIG: OQS_SIG_keypair(public_key, secret_key)
    SIG-->>Tester: Success/Error
    
    Tester->>SIG: OQS_SIG_sign(signature, &signature_len, message, message_len, secret_key)
    SIG-->>Tester: Success/Error
    
    Tester->>SIG: OQS_SIG_verify(message, message_len, signature, signature_len, public_key)
    SIG-->>Tester: Success/Error
    
    Note over Tester: Modify message or signature
    
    Tester->>SIG: OQS_SIG_verify with modified data
    SIG-->>Tester: Error (expected)
    
    Note over Tester: Test with context strings if supported
    
    Tester->>SIG: OQS_SIG_sign_with_ctx_str(...)
    SIG-->>Tester: Success/Error
    
    Tester->>SIG: OQS_SIG_verify_with_ctx_str(...)
    SIG-->>Tester: Success/Error
```

Sources: [tests/test_sig.c:24-229]()

### Stateful Signature Correctness Tests

The stateful signature tests in `test_sig_stfl.c` are similar to the regular signature tests but include additional steps to handle the stateful nature of these algorithms:

1. Generate a key pair
2. Sign a message using the secret key
3. Verify the signature using the public key
4. Test with modified messages and signatures
5. Test serialization and deserialization of the stateful secret key
6. Test the secure storage callback mechanism

Sources: [tests/test_sig_stfl.c:402-597](), [tests/test_sig_stfl.c:599-730]()

## Performance Benchmarks

Performance benchmarks measure the execution time of cryptographic operations. The benchmarking framework uses the `ds_benchmark.h` header to provide timing macros.

### Benchmark Structure

```mermaid
flowchart TD
    subgraph "Benchmark Framework"
        A["ds_benchmark.h"] --> B["TIME_OPERATION_SECONDS macro"]
        A --> C["TIME_OPERATION_ITERATIONS macro"]
        A --> D["TIME_OPERATION_SECONDS_MAXIT macro"]
    end
    
    subgraph "KEM Benchmarks"
        E["speed_kem.c"] --> E1["Keypair generation"]
        E --> E2["Encapsulation"]
        E --> E3["Decapsulation"]
        E --> E4["Full cycle"]
    end
    
    subgraph "Signature Benchmarks"
        F["speed_sig.c"] --> F1["Keypair generation"]
        F --> F2["Signing"]
        F --> F3["Verification"]
        F --> F4["Full cycle"]
    end
    
    subgraph "Stateful Signature Benchmarks"
        G["speed_sig_stfl.c"] --> G1["Keypair generation"]
        G --> G2["Signing"]
        G --> G3["Verification"]
        G --> G4["Full cycle"]
    end
    
    B --> E
    B --> F
    B --> G
    C --> E
    C --> F
    C --> G
    D --> G
```

Sources: [tests/ds_benchmark.h:170-306](), [tests/speed_kem.c:20-96](), [tests/speed_sig.c:20-96](), [tests/speed_sig_stfl.c:20-150]()

### KEM Benchmarks

The KEM benchmarks in `speed_kem.c` measure the time taken for:

1. Key generation
2. Encapsulation
3. Decapsulation
4. Full cycle (all operations together)

The benchmarks can be run for a specified duration or number of iterations.

Sources: [tests/speed_kem.c:36-92]()

### Signature Benchmarks

The signature benchmarks in `speed_sig.c` measure the time taken for:

1. Key generation
2. Signing
3. Verification
4. Full cycle (all operations together)

Sources: [tests/speed_sig.c:35-96]()

### Stateful Signature Benchmarks

The stateful signature benchmarks in `speed_sig_stfl.c` are similar to the regular signature benchmarks but include additional logic to handle the stateful nature of these algorithms:

1. Reset the secret key between key generation operations
2. Track the number of available signatures and regenerate keys when needed

Sources: [tests/speed_sig_stfl.c:51-150]()

## Known Answer Tests (KATs)

Known Answer Tests verify that the implementations produce the expected outputs for predefined inputs. These tests are essential for ensuring that the implementations conform to the algorithm specifications.

### KAT Structure

```mermaid
flowchart TD
    subgraph "KAT Files"
        A["tests/KATs/kem/kats.json"] --> A1["KEM test vectors"]
        B["tests/KATs/sig/kats.json"] --> B1["Signature test vectors"]
        C["tests/KATs/sig_stfl/*.rsp"] --> C1["Stateful signature test vectors"]
    end
    
    subgraph "KAT Test Runners"
        D["test_kat.py"] --> D1["test_kem()"]
        D --> D2["test_sig()"]
        D --> D3["test_sig_stfl()"]
    end
    
    subgraph "KAT Executables"
        E["kat_kem.c"]
        F["kat_sig.c"]
        G["kat_sig_stfl.c"]
    end
    
    A1 --> D1
    B1 --> D2
    C1 --> D3
    
    D1 --> E
    D2 --> F
    D3 --> G
```

Sources: [tests/test_kat.py:10-52](), [tests/helpers.py:196-214]()

### KAT Test Process

1. The Python test runner (`test_kat.py`) loads the test vectors from the KAT files
2. It runs the corresponding KAT executable for each algorithm
3. The executable performs the cryptographic operations with the predefined inputs
4. The output is hashed and compared against the expected hash in the KAT files

Sources: [tests/test_kat.py:10-52]()

## Memory Tests

Memory tests verify that the cryptographic operations properly manage memory and don't leak sensitive information.

### Memory Test Structure

```mermaid
flowchart TD
    subgraph "Memory Test Executables"
        A["test_kem_mem.c"] --> A1["KEM memory tests"]
        B["test_sig_mem.c"] --> B1["Signature memory tests"]
    end
    
    subgraph "Memory Test Runner"
        C["test_mem.py"] --> C1["test_mem_kem()"]
        C --> C2["test_mem_sig()"]
    end
    
    subgraph "Temporary Storage"
        D["tmp_store.c"] --> D1["oqs_fstore()"]
        D --> D2["oqs_fload()"]
    end
    
    A1 --> D1
    A1 --> D2
    B1 --> D1
    B1 --> D2
    
    C1 --> A
    C2 --> B
```

Sources: [tests/test_kem_mem.c:24-178](), [tests/test_sig_mem.c:22-166](), [tests/tmp_store.c:18-82](), [tests/test_mem.py:8-32]()

### Memory Test Process

The memory tests perform cryptographic operations in stages, storing intermediate results to disk:

1. Key generation - Generate keys and store them to disk
2. Encapsulation/Signing - Load keys, perform operation, store results to disk
3. Decapsulation/Verification - Load all data, perform operation, verify results

This approach allows testing each operation in isolation and ensures proper memory management between operations.

Sources: [tests/test_kem_mem.c:24-178](), [tests/test_sig_mem.c:22-166]()

## Python Test Framework

The Python test framework provides utilities for running tests and collecting results. It includes:

1. `helpers.py` - Common utilities for running tests
2. `test_cmdline.py` - Tests for command-line examples
3. `test_kat.py` - Known Answer Tests
4. `test_hash.py` - Tests for hash functions
5. `test_mem.py` - Memory tests
6. `test_code_conventions.py` - Code quality tests

### Test Helpers

The `helpers.py` module provides utilities for:

1. Running subprocesses and capturing output
2. Checking which algorithms are enabled
3. Loading KAT files
4. Filtering tests based on environment variables

```mermaid
flowchart TD
    subgraph "helpers.py"
        A["run_subprocess()"] --> A1["Run command and capture output"]
        B["available_kems_by_name()"] --> B1["List available KEMs"]
        C["is_kem_enabled_by_name()"] --> C1["Check if KEM is enabled"]
        D["available_sigs_by_name()"] --> D1["List available signatures"]
        E["is_sig_enabled_by_name()"] --> E1["Check if signature is enabled"]
        F["available_sig_stfls_by_name()"] --> F1["List available stateful signatures"]
        G["is_sig_stfl_enabled_by_name()"] --> G1["Check if stateful signature is enabled"]
        H["filtered_test()"] --> H1["Decorator to filter tests"]
        I["get_kats()"] --> I1["Load KAT files"]
    end
    
    subgraph "Test Runners"
        J["test_cmdline.py"]
        K["test_kat.py"]
        L["test_hash.py"]
        M["test_mem.py"]
    end
    
    A --> J
    A --> K
    A --> L
    A --> M
    
    B --> J
    B --> K
    B --> M
    
    C --> J
    C --> K
    C --> M
    
    D --> J
    D --> K
    D --> M
    
    E --> J
    E --> K
    E --> M
    
    F --> J
    F --> K
    
    G --> J
    G --> K
    
    H --> J
    H --> K
    H --> L
    H --> M
    
    I --> K
```

Sources: [tests/helpers.py:17-251]()

## Example Code

The example code demonstrates how to use the liboqs library for common cryptographic operations. These examples serve as both documentation and tests.

### Example Structure

```mermaid
flowchart TD
    subgraph "KEM Example"
        A["example_kem.c"] --> A1["Stack-based example"]
        A --> A2["Heap-based example"]
    end
    
    subgraph "Signature Example"
        B["example_sig.c"] --> B1["Stack-based example"]
        B --> B2["Heap-based example"]
    end
    
    subgraph "Stateful Signature Example"
        C["example_sig_stfl.c"]
    end
    
    subgraph "Test Runner"
        D["test_cmdline.py"] --> D1["test_examples()"]
    end
    
    D1 --> A
    D1 --> B
    D1 --> C
```

Sources: [tests/example_kem.c:41-154](), [tests/example_sig.c:38-153](), [tests/test_cmdline.py:8-14]()

## Test Execution

Tests can be run individually or as part of the build process. The CMake build system configures and builds the test executables.

### Running Tests

```mermaid
flowchart TD
    subgraph "Manual Test Execution"
        A["Individual Tests"] --> A1["./test_kem algorithm_name"]
        A --> A2["./test_sig algorithm_name"]
        A --> A3["./speed_kem algorithm_name"]
        A --> A4["./speed_sig algorithm_name"]
    end
    
    subgraph "Python Test Execution"
        B["pytest"] --> B1["pytest tests/test_cmdline.py"]
        B --> B2["pytest tests/test_kat.py"]
        B --> B3["pytest tests/test_hash.py"]
        B --> B4["pytest tests/test_mem.py"]
    end
    
    subgraph "CI/CD Pipeline"
        C["GitHub Actions"] --> C1["Run all tests"]
        C1 --> A
        C1 --> B
    end
```

Sources: [tests/test_kem.c:338-421](), [tests/test_sig.c:262-356](), [tests/test_cmdline.py:8-49](), [tests/test_kat.py:10-52]()

## Constant-Time Testing

Liboqs includes support for testing whether cryptographic operations run in constant time, which is important for preventing timing side-channel attacks.

### Constant-Time Test Structure

```mermaid
flowchart TD
    subgraph "Constant-Time Testing"
        A["OQS_TEST_CT_CLASSIFY"] --> A1["Mark data as secret"]
        B["OQS_TEST_CT_DECLASSIFY"] --> B1["Mark data as public"]
    end
    
    subgraph "Test Executables"
        C["test_kem.c"] --> C1["TEST_KEM_randombytes()"]
        D["test_sig.c"] --> D1["TEST_SIG_randombytes()"]
        E["test_sig_stfl.c"] --> E1["TEST_SIG_STFL_randombytes()"]
    end
    
    A --> C
    A --> D
    A --> E
    
    B --> C
    B --> D
    B --> E
```

Sources: [tests/test_kem.c:305-318](), [tests/test_sig.c:231-244](), [tests/test_sig_stfl.c:732-746]()

### Constant-Time Test Process

1. Custom random number generation functions are used to mark random data as secret
2. The cryptographic operations are performed with this marked data
3. Tools like Valgrind's memcheck can detect if the program branches on secret data

Sources: [tests/test_kem.c:305-318](), [tests/test_sig.c:231-244]()

## Multi-Threading Support

Liboqs tests can use pthreads to run tests in separate threads, which is useful for detecting thread-safety issues and for running tests in parallel.

### Multi-Threading Structure

```mermaid
flowchart TD
    subgraph "Thread Support"
        A["OQS_USE_PTHREADS"] --> A1["Enable thread support"]
    end
    
    subgraph "Test Executables"
        B["test_kem.c"] --> B1["test_wrapper()"]
        C["test_sig.c"] --> C1["test_wrapper()"]
        D["test_sig_stfl.c"] --> D1["Thread-safe key operations"]
    end
    
    A --> B
    A --> C
    A --> D
```

Sources: [tests/test_kem.c:320-336](), [tests/test_sig.c:246-260](), [tests/test_sig_stfl.c:26-196]()

### Multi-Threading Process

1. If thread support is enabled, tests can be run in separate threads
2. Some algorithms with large stack usage are excluded from thread-based testing
3. For stateful signatures, thread-safe locking mechanisms are tested

Sources: [tests/test_kem.c:378-407](), [tests/test_sig.c:322-346](), [tests/test_sig_stfl.c:154-196]()

## Summary

The liboqs testing framework provides comprehensive testing for the cryptographic algorithms implemented in the library. It includes correctness tests, performance benchmarks, Known Answer Tests, memory tests, and code quality tests. The framework is designed to be flexible and extensible, allowing for easy addition of new tests and algorithms.