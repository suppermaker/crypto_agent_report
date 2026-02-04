# Development Guide

> **Relevant source files**
> * [docs/sphinx_rsts/intro/quickstart.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst)
> * [docs/sphinx_rsts/intro/using_the_library.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/using_the_library.rst)
> * [docs/sphinx_rsts/modules/binfhe.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/binfhe.rst)
> * [docs/sphinx_rsts/modules/pke/pke_keyswitch.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_keyswitch.rst)
> * [docs/sphinx_rsts/modules/pke/pke_scheme.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_scheme.rst)
> * [src/pke/examples/README.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md)
> * [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp)
> * [src/pke/unittest/UnitTestENCRYPT.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestENCRYPT.cpp)
> * [src/pke/unittest/UnitTestEvalMult.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestEvalMult.cpp)
> * [src/pke/unittest/UnitTestMultiparty.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp)
> * [src/pke/unittest/UnitTestPRE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestPRE.cpp)
> * [src/pke/unittest/UnitTestSHE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp)

This guide provides resources, tools, and best practices for developers working with or contributing to the OpenFHE library. It covers environment setup, development workflows, testing procedures, and utilities available to support effective development.

For information about specific examples demonstrating library capabilities, see [Examples and Usage](/openfheorg/openfhe-development/5.1-examples-and-usage).

## Development Environment Setup

### Building and Installing OpenFHE

To develop with OpenFHE, you first need to build and install the library. After installation, you can link your own projects against the installed library.

```
git clone https://github.com/openfheorg/openfhe-development.git
cd openfhe-development
mkdir build
cd build
cmake ..
make
make install
```

### Linking Your Own Project

After installing OpenFHE, you can link your own project by following these steps:

1. Create a new directory for your project
2. Copy `openfhe-development/CMakeLists.User.txt` to your project directory and rename it to `CMakeLists.txt`
3. Add your executables to the CMakeLists.txt file as instructed in the comments
4. Build your project with CMake

```
mkdir build
cd build
cmake ..
make
```

Sources: [src/pke/examples/README.md L47-L63](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L47-L63)

## Creating CryptoContexts

The `CryptoContext` is the primary interface for all cryptographic operations in OpenFHE. Most development work will involve creating and configuring these contexts properly.

### Using GenCryptoContext

The recommended way to generate a CryptoContext is using the `GenCryptoContext()` function:

1. Choose the scheme you want to use (CKKS, BGV, BFV)
2. Create a parameter object of type `CCParams<GeneratorName>`
3. Set the parameter values using setter methods
4. Call `GenCryptoContext()` to generate the context
5. Enable the features you need (ENCRYPTION, KEYSWITCH, LEVELEDSHE, etc.)

```
// Example for CKKS scheme
#include "openfhe.h"

CCParams<CryptoContextCKKS> parameters;
parameters.SetMultiplicativeDepth(1);
parameters.SetScalingModSize(50);
parameters.SetBatchSize(8);
parameters.SetSecurityLevel(HEStd_NotSet);
parameters.SetRingDim(16);

auto cryptoContext = GenCryptoContext(parameters);

cryptoContext->Enable(ENCRYPTION);
cryptoContext->Enable(KEYSWITCH);
cryptoContext->Enable(LEVELEDSHE);
```

Sources: [src/pke/examples/README.md L65-L111](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L65-L111)

### CryptoContext Parameter Flow

The following diagram illustrates the process of selecting parameters and generating a CryptoContext:

```mermaid
flowchart TD

subgraph Features ["Features"]
end

subgraph Parameter_Selection ["Parameter Selection"]
end

A["Choose Scheme"]
B["Create CCParams Object"]
C["Set Parameter Values"]
D["GenCryptoContext()"]
E["Enable Features"]
F1["ENCRYPTION"]
F2["KEYSWITCH"]
F3["LEVELEDSHE"]
F4["ADVANCEDSHE"]
F5["MULTIPARTY"]
F6["FHE"]
F7["PRE"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F1
    E --> F2
    E --> F3
    E --> F4
    E --> F5
    E --> F6
    E --> F7
```

Sources: [src/pke/examples/README.md L65-L111](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L65-L111)

 [docs/sphinx_rsts/intro/using_the_library.rst L17-L43](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/using_the_library.rst#L17-L43)

### Parameter Validation

OpenFHE validates the parameters you provide to ensure they're compatible with the selected scheme. Parameter validation occurs during the creation of the CryptoContext.

Common validation checks include:

* Ensuring scaling technique is compatible with the scheme
* Checking ring dimension is a power of 2
* Verifying multiplicative depth is computationally feasible
* Validating that security parameters are consistent

If validation fails, the library will throw an exception with a message explaining the issue.

```mermaid
flowchart TD

A["CCParams Object"]
B["GenCryptoContext()"]
C["Parameter Validation"]
D["Valid Parameters?"]
E["Create CryptoContext"]
F["Throw Exception"]

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
```

Sources: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L31-L147](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L31-L147)

## Understanding CryptoContext Parameters

Choosing appropriate parameters is critical for security and performance. Below is a summary of key parameters and their implications:

| Parameter | Description | Restrictions |
| --- | --- | --- |
| **PlaintextModulus** | Modulus for BGV/BFV schemes | Must be non-zero for BGV/BFV |
| **RingDimension** | Polynomial ring dimension N | Must be a power of 2 |
| **MultiplicativeDepth** | Max number of multiplications before bootstrapping | Should be ≤ 1000 |
| **ScalingTechnique** | Method for rescaling/modulus switching | Scheme-specific restrictions |
| **BatchSize** | Number of slots for packed encoding | Must be ≤ ring dimension/2 |
| **SecurityLevel** | Level of security according to standards | Affects parameter selection |
| **KeySwitchTechnique** | BV or HYBRID | Affects performance and parameter selection |
| **DigitSize/NumLargeDigits** | Parameters for digit decomposition | Affects noise growth |

Sources: [src/pke/examples/README.md L113-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L113-L191)

## Testing Your Implementation

OpenFHE uses a comprehensive testing framework based on Google Test. Understanding this framework is essential for validating your own implementations.

### Test Structure Overview

```mermaid
flowchart TD

subgraph OpenFHE_Testing_Framework ["OpenFHE Testing Framework"]
end

A["Test Suite"]
B["Test Case Definitions"]
C["Test Parameters"]
D["Test Fixture"]
E["Assertions"]

    A --> B
    B --> C
    B --> D
    D --> E
```

Sources: [src/pke/unittest/UnitTestSHE.cpp L31-L146](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L31-L146)

 [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L31-L128](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L31-L128)

### Creating Unit Tests

To create unit tests for your implementation:

1. Define test case types using an enum
2. Create a test case struct with parameters
3. Define test fixtures by inheriting from `::testing::TestWithParam`
4. Implement test methods
5. Instantiate test suites with `INSTANTIATE_TEST_SUITE_P`

The example below shows a simplified test case structure:

```
// Define test case types
enum TEST_CASE_TYPE {
    MY_TEST_CASE = 0,
    // Add other test case types...
};

// Define test case struct
struct TEST_CASE_MYTEST {
    TEST_CASE_TYPE testCaseType;
    std::string description;
    UnitTestCCParams params;
    // Additional test parameters...
};

// Create test fixture
class MyTest : public ::testing::TestWithParam<TEST_CASE_MYTEST> {
protected:
    void SetUp() override {
        // Setup code...
    }
    
    void TearDown() override {
        // Cleanup code...
    }
    
    // Test methods...
};

// Define test cases
INSTANTIATE_TEST_SUITE_P(
    MyTestInstantiation,
    MyTest,
    ::testing::ValuesIn(testCases),
    testName
);
```

Sources: [src/pke/unittest/UnitTestSHE.cpp L108-L139](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L108-L139)

 [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L248-L274](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L248-L274)

## Example Programs

OpenFHE includes numerous example programs that demonstrate various capabilities. These examples serve as excellent starting points for your own implementations.

### Example Categories

OpenFHE examples are categorized by functionality:

1. **Basic HE Operations**

* Homomorphic additions, multiplications, and rotations
* Examples: `simple-integers.cpp`, `simple-integers-bgvrns.cpp`, `simple-real-numbers.cpp`
2. **Advanced Operations**

* Bootstrapping, scheme switching, advanced CKKS functionality
* Examples: `simple-ckks-bootstrapping.cpp`, `scheme-switching.cpp`, `advanced-real-numbers.cpp`
3. **Special Functions**

* Evaluation of polynomials, linear weighted sums
* Examples: `polynomial-evaluation.cpp`, `linearwsum-evaluation.cpp`
4. **Multiparty FHE**

* Threshold FHE with multiple parties
* Examples: `threshold-fhe.cpp`, `threshold-fhe-5p.cpp`
5. **Serialization**

* Saving and loading contexts, keys, and ciphertexts
* Examples: `simple-integers-serial.cpp`, `simple-real-numbers-serial.cpp`

Sources: [src/pke/examples/README.md L19-L46](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L19-L46)

 [docs/sphinx_rsts/intro/quickstart.rst L94-L184](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst#L94-L184)

## Development Workflow

The typical development workflow with OpenFHE is illustrated below:

```mermaid
flowchart TD

A["Setup Development Environment"]
B["Explore Relevant Examples"]
C["Create CryptoContext with GenCryptoContext()"]
D["Generate Keys"]
E["Implement Operations"]
F["Write Unit Tests"]
G["Validate Results"]
H["Optimize for Performance"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> E
    G --> H
```

Sources: [src/pke/examples/README.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md)

 [docs/sphinx_rsts/intro/using_the_library.rst L1-L66](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/using_the_library.rst#L1-L66)

## Debugging and Troubleshooting

### Common Issues

1. **Parameter Validation Errors**

* Check scheme compatibility with your selected parameters
* Ensure plaintext modulus is set for BGV/BFV schemes
* Verify ring dimension is a power of 2
2. **Context Mismatch Errors**

* Ensure operations are performed between objects from the same CryptoContext
* When deserializing, verify the parameters match the target CryptoContext
3. **Performance Issues**

* Review parameter selection (ring dimension, number of towers, etc.)
* Consider the impact of security level on performance
* Optimize operations sequence to minimize noise growth

Sources: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L145](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L145)

 [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L197-L213](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L197-L213)

## Serialization

OpenFHE supports serialization of cryptographic objects for storage and transmission:

1. **Supported Formats**

* JSON format for human-readable serialization
* Binary format for efficient storage
2. **Serializable Objects**

* CryptoContext
* Public keys, private keys
* Evaluation keys
* Ciphertexts and plaintexts
3. **Serialization Methods**

* Use `Serial::Serialize()` for in-memory serialization
* Use `Serial::SerializeToFile()` for file serialization
* Use `Serial::Deserialize()` for in-memory deserialization
* Use `Serial::DeserializeFromFile()` for file deserialization

Sources: [docs/sphinx_rsts/intro/using_the_library.rst L44-L66](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/using_the_library.rst#L44-L66)

 [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L185-L350](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L185-L350)

## Utilities

OpenFHE provides various utilities to aid in development:

1. **Pre-computation Tables**

* Can be enabled/disabled to balance memory usage vs. performance
* Control with `DisablePrecomputeCRTTablesAfterDeserializaton()`
2. **Parallel Processing**

* Leverages OpenMP for parallel operations
* Configure with environment variables (OMP_NUM_THREADS)
3. **Logging and Debug Support**

* Use `OPENFHE_DEBUG_FLAG()` to enable/disable debug output
* Use `OPENFHE_DEBUG()` for debug logging
* Use `OPENFHE_THROW()` for throwing exceptions with informative messages

Sources: [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L198-L217](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L198-L217)

 [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L198-L203](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L198-L203)

## Advanced Topics

### Scheme Selection and Inheritance

OpenFHE implements multiple encryption schemes with a hierarchical inheritance structure:

```mermaid
flowchart TD

A["Scheme Base"]
B["Scheme RNS"]
C["BFV-RNS"]
D["BGV-RNS"]
E["CKKS-RNS"]

    A --> B
    B --> C
    B --> D
    B --> E
```

Sources: [docs/sphinx_rsts/modules/pke/pke_scheme.rst L12-L21](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_scheme.rst#L12-L21)

### Key Switching Mechanisms

Key switching is essential for operations like rotation and relinearization:

```mermaid
flowchart TD

A["KeySwitch Base"]
B["KeySwitch RNS"]
C["KeySwitch BV"]
D["KeySwitch Hybrid"]

    A --> B
    B --> C
    B --> D
```

Sources: [docs/sphinx_rsts/modules/pke/pke_keyswitch.rst L26-L32](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_keyswitch.rst#L26-L32)

## Conclusion

This guide provides a foundation for developers working with OpenFHE. For more detailed information:

* Consult the provided examples in `src/pke/examples/` and `src/binfhe/examples/`
* Review the unit tests for implementation patterns
* Refer to the library documentation for detailed API descriptions

When contributing to OpenFHE, ensure your changes maintain compatibility with existing code and include appropriate tests to validate functionality.