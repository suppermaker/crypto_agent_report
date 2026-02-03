# Testing and Performance

> **Relevant source files**
> * [dotnet/tests/EvaluatorTests.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/EvaluatorTests.cs)
> * [native/tests/seal/batchencoder.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/batchencoder.cpp)
> * [native/tests/seal/ciphertext.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/ciphertext.cpp)
> * [native/tests/seal/ckks.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/ckks.cpp)
> * [native/tests/seal/encryptionparams.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptionparams.cpp)
> * [native/tests/seal/encryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp)
> * [native/tests/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp)
> * [native/tests/seal/galoiskeys.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/galoiskeys.cpp)
> * [native/tests/seal/keygenerator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/keygenerator.cpp)
> * [native/tests/seal/plaintext.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/plaintext.cpp)
> * [native/tests/seal/publickey.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/publickey.cpp)
> * [native/tests/seal/relinkeys.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/relinkeys.cpp)
> * [native/tests/seal/secretkey.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/secretkey.cpp)

This document provides a comprehensive overview of the testing framework and performance considerations in the Microsoft SEAL library. It explains how the library ensures correctness through rigorous testing and discusses the performance characteristics of homomorphic encryption operations.

## Testing Framework

Microsoft SEAL employs a robust testing infrastructure using Google Test (gtest) to verify the correctness of all library components. The testing framework is designed to validate the library's functionality across all supported encryption schemes (BFV, BGV, and CKKS) and to ensure that cryptographic operations behave as expected.

```mermaid
flowchart TD

A["Test Framework"]
B["Unit Tests"]
C["Integration Tests"]
D["Performance Tests"]
B1["Component Tests"]
B2["Algorithm Tests"]
E1["Encryptor Tests"]
E2["Evaluator Tests"]
E3["KeyGenerator Tests"]
E4["Decryptor Tests"]
F1["BFV Scheme Tests"]
F2["BGV Scheme Tests"]
F3["CKKS Scheme Tests"]
G1["End-to-End Tests"]
G2["Cross-Component Tests"]
H1["Microbenchmarks"]
H2["Parameter Impact Tests"]

    A --> B
    A --> C
    A --> D
    B --> B1
    B --> B2
    B1 --> E1
    B1 --> E2
    B1 --> E3
    B1 --> E4
    B2 --> F1
    B2 --> F2
    B2 --> F3
    C --> G1
    C --> G2
    D --> H1
    D --> H2
```

Sources: [native/tests/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp)

 [native/tests/seal/encryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp)

 [dotnet/tests/EvaluatorTests.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/EvaluatorTests.cs)

### Test File Organization

The SEAL testing codebase is organized into two main directories:

1. **C++ Tests**: Located in `native/tests/seal/` directory, containing tests for all native library components
2. **.NET Tests**: Located in `dotnet/tests/` directory, containing tests for the .NET API bindings

Each major component of the library has its own dedicated test file:

| Component | Test File | Purpose |
| --- | --- | --- |
| Encryptor | encryptor.cpp | Tests encryption operations across schemes |
| Evaluator | evaluator.cpp | Tests homomorphic operations (add, multiply, etc.) |
| KeyGenerator | keygenerator.cpp | Tests key generation processes |
| Ciphertext | ciphertext.cpp | Tests ciphertext data structure operations |
| BatchEncoder | batchencoder.cpp | Tests batch encoding functionality |
| CKKS | ckks.cpp | Tests CKKS-specific functionality |
| RelinKeys | relinkeys.cpp | Tests relinearization keys |
| GaloisKeys | galoiskeys.cpp | Tests Galois keys |

Sources: [native/tests/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp)

 [native/tests/seal/encryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp)

 [native/tests/seal/keygenerator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/keygenerator.cpp)

## Testing Methodologies

### Parameter Testing Pattern

The tests in SEAL follow a consistent pattern of testing various parameter combinations to ensure the library works correctly under different configurations:

```mermaid
flowchart TD

A["Parameter Selection"]
B["Test Case Setup"]
C["Operation Execution"]
D["Result Validation"]
E["Next Parameter Set"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> A
```

For example, the encryption tests validate results across multiple polynomial modulus degrees (64, 128, 256, etc.) and coefficient modulus sizes to ensure the library behaves correctly across all supported parameters.

Sources: [native/tests/seal/encryptor.cpp L21-L266](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp#L21-L266)

 [native/tests/seal/evaluator.cpp L23-L179](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L23-L179)

### Test Matrix Across Schemes

SEAL tests cover all three supported homomorphic encryption schemes:

| Operation | BFV | BGV | CKKS |
| --- | --- | --- | --- |
| Encrypt/Decrypt | ✓ | ✓ | ✓ |
| Add | ✓ | ✓ | ✓ |
| Subtract | ✓ | ✓ | ✓ |
| Multiply | ✓ | ✓ | ✓ |
| Rotate | ✓ | ✓ | ✓ |
| Relinearize | ✓ | ✓ | ✓ |
| Rescale | N/A | N/A | ✓ |
| Encoding | Integer | Integer | Real/Complex |

Tests for each scheme verify both the correctness of operations and proper error handling.

Sources: [native/tests/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp)

 [native/tests/seal/encryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp)

 [native/tests/seal/ckks.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/ckks.cpp)

## Unit Test Structure

Unit tests in SEAL follow a consistent pattern:

1. **Setup**: Create encryption parameters and context
2. **Key Generation**: Generate necessary keys
3. **Operation Execution**: Perform the operation being tested
4. **Validation**: Verify the results match expected outputs

For example, here's how encryption/decryption tests are structured:

```mermaid
sequenceDiagram
  participant P
  participant K
  participant E
  participant D
  participant V

  P->K: Configure parameters
  K->E: Create SEALContext
  K->D: Create KeyGenerator
  E->D: Generate keys
  D->V: Provide public key
```

Sources: [native/tests/seal/encryptor.cpp L21-L96](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp#L21-L96)

 [dotnet/tests/EvaluatorTests.cs L16-L85](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/EvaluatorTests.cs#L16-L85)

## Performance Considerations

### Performance Testing Approach

Performance testing in SEAL focuses on measuring:

1. **Execution Time**: How long operations take to complete
2. **Memory Usage**: How much memory is required for different operations
3. **Scaling Behavior**: How performance changes with increasing parameters

The CKKS tests in particular include randomized testing across multiple iterations to ensure performance consistency with different inputs.

Sources: [native/tests/seal/evaluator.cpp L356-L517](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L356-L517)

 [native/tests/seal/ckks.cpp L18-L247](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/ckks.cpp#L18-L247)

### Performance Tradeoffs

The tests reveal several key performance tradeoffs in homomorphic encryption:

```mermaid
flowchart TD

subgraph Performance_Impact ["Performance Impact"]
end

A["Performance Parameters"]
B["Security Level"]
C["Polynomial Degree"]
D["Coefficient Modulus"]
E["Plain Modulus"]
G["Computation Capacity"]
F["Precision"]
H["Accuracy"]
I["Max Multiplicative Depth"]
J["Operation Speed"]

    A --> B
    A --> C
    A --> D
    A --> E
    B --> C
    C --> D
    C --> G
    D --> F
    E --> F
    F --> H
    G --> I
    G --> J
```

The test cases carefully balance these tradeoffs, particularly in:

1. **Parameter Selection**: Testing different polynomial modulus degrees (64, 128, 256) and coefficient modulus configurations
2. **Scale Management**: For CKKS, testing different scale values to ensure numerical stability
3. **Operation Chains**: Testing sequences of operations to ensure deep computation circuits work correctly

Sources: [native/tests/seal/evaluator.cpp L356-L457](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L356-L457)

 [native/tests/seal/ckks.cpp L195-L245](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/ckks.cpp#L195-L245)

## Error Testing and Validation

SEAL tests include extensive validation of error conditions:

1. **Boundary Testing**: Verifying behavior at parameter boundaries
2. **Invalid Input Testing**: Ensuring proper handling of invalid inputs
3. **Error Propagation**: Testing how errors propagate through operation chains

For example, tests verify that operations involving mismatched parameter sets are properly rejected, and that operations exceeding the computational capacity of a given parameter set fail gracefully.

Sources: [native/tests/seal/encryptor.cpp L331-L387](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp#L331-L387)

 [native/tests/seal/evaluator.cpp L17-L86](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L17-L86)

## Cross-Language Testing

SEAL ensures consistent behavior across language bindings through parallel test suites:

1. **C++ Tests**: Verify core library functionality
2. **.NET Tests**: Ensure .NET wrappers provide the same functionality and correctness

The .NET tests mirror the C++ tests in structure and coverage, ensuring consistency across language bindings.

Sources: [dotnet/tests/EvaluatorTests.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/EvaluatorTests.cs)

 [native/tests/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp)

## Test Case Coverage By Component

Each component in SEAL has dedicated test cases that verify its functionality:

| Component | Test Coverage |
| --- | --- |
| Encryptor | Encryption of plaintexts, zero encryption, proper parameter handling |
| Evaluator | Homomorphic operations, relinearization, rotation, rescaling |
| KeyGenerator | Secret key, public key, relinearization keys, Galois keys generation |
| BatchEncoder | Slot encoding/decoding, vector operations |
| CKKSEncoder | Real/complex number encoding, scale management |
| Context | Parameter validation, polynomial modulus handling |
| Ciphertext | Serialization, memory management, metadata preservation |

Sources: [native/tests/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp)

 [native/tests/seal/encryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp)

 [native/tests/seal/keygenerator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/keygenerator.cpp)

 [native/tests/seal/batchencoder.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/batchencoder.cpp)

 [native/tests/seal/ckks.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/ckks.cpp)

## Performance Optimization

SEAL's tests reflect several performance optimization strategies:

1. **NTT Optimizations**: Tests verify the Number Theoretic Transform implementation's correctness and performance
2. **Memory Pooling**: Tests validate proper memory management through pooled allocations
3. **Parameter Selection**: Tests demonstrate optimal parameter selections for different workloads

The test structure helps developers understand performance implications of different parameter choices and operation sequences.

Sources: [native/tests/seal/evaluator.cpp L356-L517](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L356-L517)

## Conclusion

The testing framework in Microsoft SEAL provides comprehensive validation of the library's functionality, correctness, and performance characteristics. Through extensive test coverage across different encryption schemes, parameter configurations, and operational sequences, SEAL ensures reliable homomorphic encryption operations even as the library evolves.