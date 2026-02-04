# Testing Framework

> **Relevant source files**
> * [.github/workflows/benchmarks.yml](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/benchmarks.yml)
> * [.github/workflows/ossar-analysis.yml](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/ossar-analysis.yml)
> * [.github/workflows/tests.yml](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml)
> * [tenseal/cpp/tensors/encrypted_vector.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/encrypted_vector.h)
> * [tenseal/cpp/tensors/utils/utils.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/utils/utils.h)
> * [tests/cpp/tensors/bfvvector_test.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensors/bfvvector_test.cpp)
> * [tests/cpp/tensors/ckksvector_test.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensors/ckksvector_test.cpp)
> * [tests/python/tenseal/tensors/test_bfv_vector.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_bfv_vector.py)

This document describes the comprehensive testing infrastructure used in TenSEAL to ensure correctness, performance, and reliability of the homomorphic encryption operations. It covers both C++ and Python test suites, the CI/CD testing pipeline, and benchmarking systems.

## Overview

TenSEAL employs a multi-layered testing approach to verify the correctness of its homomorphic encryption operations across different platforms, languages, and encryption schemes. The testing framework consists of:

1. **C++ Unit Tests**: Using Google Test and Google Mock to test low-level functionality
2. **Python Unit Tests**: Using pytest to test the Python API and integration
3. **Cross-platform CI/CD**: Automated testing on Windows, macOS, and Linux
4. **Benchmarks**: Performance measurements to detect regressions
5. **Security Analysis**: Static code analysis for security vulnerabilities

```mermaid
flowchart TD

subgraph Test_Coverage_Areas ["Test Coverage Areas"]
end

subgraph CICD_Pipeline ["CI/CD Pipeline"]
end

subgraph Testing_Framework ["Testing Framework"]
end

CppTests["C++ Tests (Google Test)"]
PyTests["Python Tests (pytest)"]
Benchmarks["Performance Benchmarks"]
SecurityAnalysis["Security Analysis (OSSAR)"]
GithubActions["GitHub Actions"]
LinterChecks["Linter Checks"]
BuildTests["Build Tests"]
TestExecution["Test Execution"]
BenchmarkExecution["Benchmark Execution"]
ContextTests["TenSEALContext Tests"]
BFVTests["BFV Scheme Tests"]
CKKSTests["CKKS Scheme Tests"]
SerializationTests["Serialization Tests"]
VectorOperations["Vector Operations"]
TensorOperations["Tensor Operations"]

    CppTests --> ContextTests
    CppTests --> BFVTests
    CppTests --> CKKSTests
    CppTests --> SerializationTests
    PyTests --> VectorOperations
    PyTests --> TensorOperations
    PyTests --> SerializationTests
    GithubActions --> LinterChecks
    GithubActions --> BuildTests
    GithubActions --> TestExecution
    GithubActions --> BenchmarkExecution
    TestExecution --> CppTests
    TestExecution --> PyTests
    BenchmarkExecution --> Benchmarks
    GithubActions --> SecurityAnalysis
```

Sources: [.github/workflows/tests.yml

1-83](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml#L1-L83)

 [.github/workflows/benchmarks.yml

1-59](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/benchmarks.yml#L1-L59)

 [.github/workflows/ossar-analysis.yml

1-30](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/ossar-analysis.yml#L1-L30)

## Test Infrastructure

TenSEAL uses GitHub Actions to automate testing across multiple environments. The CI/CD pipeline is designed to test against different platforms and Python versions to ensure broad compatibility.

### Continuous Integration Setup

The testing infrastructure is organized into several jobs:

1. **Linter**: Performs code style checks using flake8 for Python and clang-format for C++
2. **TenSEAL**: Builds and tests the main library
3. **SEAL_API**: Tests the SEAL API integration
4. **Benchmarks**: Runs performance benchmarks and tracks results

Each job runs on multiple platforms and Python versions:

| Platform | Python Versions | Test Command |
| --- | --- | --- |
| Ubuntu | 3.9, 3.10, 3.11, 3.12, 3.13 | `pytest -m "not slow" -v ./tests/python/tenseal` |
| macOS | 3.9, 3.10, 3.11, 3.12, 3.13 | `pytest -m "not slow" -v ./tests/python/tenseal` |
| Windows | 3.9, 3.10, 3.11, 3.12, 3.13 | `pytest -m "not slow" -v ./tests/python/tenseal` |

C++ tests are run using Google Test with platform-specific scripts for each operating system.

Sources: [.github/workflows/tests.yml

9-82](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml#L9-L82)

### Test Dependencies and Build Process

Before running tests, the CI system installs necessary dependencies and builds the library. This involves:

1. Setting up the appropriate compiler (clang for Ubuntu)
2. Installing platform-specific dependencies
3. Building the library
4. Running tests

```mermaid
sequenceDiagram
  participant GH
  participant Build
  participant CPP
  participant PY

  GH->Build: Checkout code
  Build-->GH: Setup Python environment
  GH->PY: Install dependencies
  PY-->GH: Build library
  GH->CPP: Build complete
  CPP-->GH: Run pytest
```

Sources: [.github/workflows/tests.yml

52-82](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/tests.yml#L52-L82)

## C++ Test Suite

The C++ tests use Google Test and Google Mock for testing the core functionality of TenSEAL. These tests are organized as test fixtures and parameterized tests to cover various scenarios and edge cases.

### Test Organization

C++ tests are typically organized into test fixtures that inherit from `::testing::Test` or `::testing::TestWithParam` for parameterized tests. Each test file focuses on a specific component of TenSEAL:

```mermaid
classDiagram
    class TestBase {
    }
    class TestWithParam {
    }
    class BFVVectorTest {
    }
    class CKKSVectorTest {
    }
    class BFVVectorTests {
        +TestCreateBFV()
        +TestBFVAdd()
        +TestBFVMul()
        +TestBFVAddPlain()
        +TestBFVMulPlain()
        +TestEmptyPlaintext()
        +TestBFVLazyLoading()
        +TestSum()
        +TestDot()
    }
    class CKKSVectorTests {
        +TestCreateCKKS()
        +TestCKKSAdd()
        +TestCKKSMul()
        +TestCKKSSum()
        +TestCKKSReplicateFirstSlot()
        +TestCKKSPlainMatMul()
        +TestCKKSLazyContext()
    }
    TestWithParam -- BFVVectorTest
    TestWithParam -- CKKSVectorTest
    BFVVectorTest -- BFVVectorTests
    CKKSVectorTest -- CKKSVectorTests
```

Sources: [tests/cpp/tensors/bfvvector_test.cpp L15-L20](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensors/bfvvector_test.cpp#L15-L20)

 [tests/cpp/tensors/ckksvector_test.cpp L28-L33](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensors/ckksvector_test.cpp#L28-L33)

### Test Coverage

C++ tests cover the following key areas:

1. **Core Functionality**: Creation, encryption, and decryption of data
2. **Vector Operations**: Addition, subtraction, multiplication of encrypted vectors
3. **Plain Operations**: Operations between encrypted and plaintext data
4. **Advanced Operations**: Dot products, sums, polynomial evaluation
5. **Serialization**: Testing save/load functionality and lazy loading
6. **Error Handling**: Testing behavior with invalid inputs

Each test validates that the operations produce the expected mathematical results and ensures that memory integrity is maintained.

Example test pattern from BFVVector tests:

```
1. Create a context with specific parameters
2. Create encrypted vector(s) with test data
3. Perform operation(s)
4. Decrypt result
5. Verify decrypted result matches expected output
6. Verify original vectors remain unchanged
```

The tests also verify behavior after serialization to ensure operations work correctly with saved and loaded data.

Sources: [tests/cpp/tensors/bfvvector_test.cpp L22-L136](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensors/bfvvector_test.cpp#L22-L136)

 [tests/cpp/tensors/ckksvector_test.cpp L34-L102](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensors/ckksvector_test.cpp#L34-L102)

## Python Test Suite

The Python tests use pytest to test the Python API and ensure it correctly interfaces with the underlying C++ library. These tests are designed to be comprehensive and parametrized to cover a wide range of inputs and operations.

### Test Organization

Python tests are organized by functionality, with parametrized tests to cover numerous test cases efficiently. Each test function typically verifies a specific operation with various inputs.

Example test organization from BFV vector tests:

```
- test_add: Tests addition between two encrypted vectors
- test_add_inplace: Tests in-place addition
- test_add_plain: Tests addition with plaintext data
- test_sub: Tests subtraction
- test_mul: Tests multiplication
- test_dot_product: Tests dot product operation
- test_sum: Tests vector sum operation
- test_polynomial: Tests polynomial evaluation
```

Sources: [tests/python/tenseal/tensors/test_bfv_vector.py L14-L643](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_bfv_vector.py#L14-L643)

### Test Parameterization

Tests are heavily parameterized to cover different scenarios with a single test function. For example, the `test_add` function in BFV vector tests covers:

* Empty vectors
* Single-element vectors
* Negative values
* Multi-element vectors
* Large vectors (10,000+ elements)
* Very large vectors (100,000+ elements)

This approach ensures thorough testing without code duplication.

```
@pytest.mark.parametrize(
    "vec1, vec2",
    [
        ([0], [0]),
        ([1], [0]),
        ([-1], [0]),
        # ... many more test cases
        ([2 * i for i in range(10000)], [3 * i for i in range(10000)]),
        ([2 * i for i in range(100000)], [3 * i for i in range(100000)]),
    ],
)
def test_add(context, vec1, vec2):
    # Test implementation
```

Sources: [tests/python/tenseal/tensors/test_bfv_vector.py L15-L43](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_bfv_vector.py#L15-L43)

### Test Coverage

Python tests cover:

1. **Basic Operations**: Addition, subtraction, multiplication
2. **Advanced Operations**: Dot products, sums, polynomial evaluation
3. **In-place Operations**: Testing operations that modify vectors in place
4. **Error Handling**: Testing behavior with invalid inputs
5. **Memory Integrity**: Ensuring operations don't modify original operands

The tests also include special cases such as operations between vectors of different sizes, operations with scalar values, and edge cases like empty vectors.

## Benchmarks

TenSEAL includes a benchmarking system to measure and track performance over time. This helps detect performance regressions during development.

### Benchmark Setup

The benchmarking infrastructure:

1. Runs on each supported platform (Ubuntu, macOS, Windows)
2. Uses pytest-benchmark to measure performance
3. Stores results in a consistent format
4. Compares against previous results to detect regressions

```mermaid
flowchart TD

subgraph Measured_Operations ["Measured Operations"]
end

subgraph Benchmark_Process ["Benchmark Process"]
end

Run["Run Benchmarks"]
Store["Store Results"]
Compare["Compare with Baseline"]
Alert["Alert if Regression"]
ContextCreation["Context Creation"]
Encryption["Encryption"]
Addition["Vector Addition"]
Multiplication["Vector Multiplication"]
DotProduct["Dot Product"]
Decryption["Decryption"]

    Run --> Store
    Store --> Compare
    Compare --> Alert
    Run --> ContextCreation
    Run --> Encryption
    Run --> Addition
    Run --> Multiplication
    Run --> DotProduct
    Run --> Decryption
```

Sources: [.github/workflows/benchmarks.yml

43-58](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/benchmarks.yml#L43-L58)

### Performance Regression Detection

Performance regressions are detected automatically by comparing benchmark results with previous runs:

1. Benchmark results are stored in JSON format
2. GitHub Actions uses `github-action-benchmark` to process results
3. The system alerts with a commit comment if performance drops by 200% or more
4. Benchmark data is stored by platform to compare like-with-like

This approach ensures that performance issues are detected early in the development process.

Sources: [.github/workflows/benchmarks.yml

46-58](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/benchmarks.yml#L46-L58)

## Security Testing

In addition to functional testing, TenSEAL incorporates security testing through static code analysis.

### OSSAR Integration

The OSSAR (Open Source Static Analysis Runner) is integrated into the CI/CD pipeline to detect potential security vulnerabilities:

1. Runs on Windows platform
2. Performs static code analysis
3. Uploads results to GitHub's Security tab
4. Identifies potential security issues early in development

This provides an additional layer of security beyond the functional testing to ensure that TenSEAL maintains high security standards.

Sources: [.github/workflows/ossar-analysis.yml

11-29](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/.github/workflows/ossar-analysis.yml#L11-L29)

## Best Practices for Writing Tests

When contributing new features to TenSEAL, tests should follow these guidelines:

1. **C++ Tests**:

* Use Google Test and Google Mock frameworks
* Create parameterized tests to cover multiple scenarios
* Test both normal operation and edge cases
* Verify correct operation after serialization/deserialization
* Check for proper error handling
2. **Python Tests**:

* Use pytest with parametrization for multiple test cases
* Test both encrypted-encrypted and encrypted-plain operations
* Verify inplace operations work correctly
* Ensure memory isolation (operations don't modify source operands)
* Include edge cases and error conditions
3. **Benchmarks**:

* Benchmark performance-critical operations
* Use pytest-benchmark for consistent measurement
* Compare against baseline performance

Following these guidelines ensures that TenSEAL maintains high quality and reliability as it evolves.