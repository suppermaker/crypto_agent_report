# Test Framework Architecture

> **Relevant source files**
> * [src/pke/unittest/UnitTestENCRYPT.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestENCRYPT.cpp)
> * [src/pke/unittest/UnitTestEvalMult.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp)
> * [src/pke/unittest/UnitTestMultiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp)
> * [src/pke/unittest/UnitTestPRE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestPRE.cpp)
> * [src/pke/unittest/UnitTestSHE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp)

## Purpose and Scope

This page documents the testing infrastructure used in OpenFHE to validate correctness across the vast parameter space of homomorphic encryption schemes. The framework uses Google Test for test execution and provides a sophisticated parameterized testing system to systematically test combinations of schemes, parameters, and operations.

For information about specific test cases and coverage, see [Test Coverage Matrix](/pfsongzw/openfhe-development/15.2-test-coverage-matrix). For details on building and running tests, see [Build System and Integration](/pfsongzw/openfhe-development/16-build-system-and-integration).

---

## Framework Overview

The OpenFHE test framework is built on Google Test and provides a structured approach to defining, organizing, and executing tests across multiple schemes (CKKS, BFV, BGV, BinFHE) with varying parameters.

### Core Testing Architecture

```

```

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L1-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L1-L143)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L45-L130](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L45-L130)

---

## Test Case Structure

### Test Case Type Enumeration

Each test file defines a `TEST_CASE_TYPE` enum to categorize different types of tests:

```

```

The enum is accompanied by an output operator for readable test names:

[src/pke/unittest/UnitTestSHE.cpp L64-L111](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L64-L111)

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L48-L62](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L48-L62)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L46-L97](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L46-L97)

### Test Case Structure Pattern

All test files follow a consistent pattern for defining test case structures:

```

```

Example structure definition:

[src/pke/unittest/UnitTestSHE.cpp L113-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L113-L143)

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L113-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L113-L143)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L99-L129](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L99-L129)

---

## Parameter Management System

### UnitTestCCParams Structure

The `UnitTestCCParams` structure encapsulates all cryptographic context parameters needed for testing:

| Parameter Group | Fields | Description |
| --- | --- | --- |
| **Scheme** | `scheme` | CKKSRNS_SCHEME, BFVRNS_SCHEME, BGVRNS_SCHEME |
| **Ring** | `ringDim` | Ring dimension (power of 2) |
| **Modulus** | `multDepth`, `scalingModSize`, `firstModSize` | Modulus chain parameters |
| **Key Switching** | `dsize`, `keySwitchTech` | BV or HYBRID key switching |
| **Scaling** | `scalingTechnique` | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, etc. |
| **Security** | `securityLevel`, `secretKeyDist` | Security parameters |
| **Plaintext** | `batchSize`, `plaintextModulus` | Plaintext configuration |
| **Techniques** | `multiplicationTechnique`, `encryptionTechnique` | BFV-specific techniques |
| **PRE** | `PREMode`, `PRENumHops` | Proxy re-encryption settings |

### Parameter Flow Diagram

```

```

Example parameter definition from test data:

[src/pke/unittest/UnitTestSHE.cpp L154-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L154-L196)

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L154-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L154-L196)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L149-L161](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L149-L161)

---

## Parameterized Testing Pattern

### Test Class Definition

Test classes inherit from `::testing::TestWithParam<TEST_CASE_UT*>` to enable parameterized testing:

```

```

### Test Instantiation

Tests are instantiated using `INSTANTIATE_TEST_SUITE_P` with a naming lambda:

```

```

### Test Method Registration

Individual test methods are registered using `TEST_P` macro:

```

```

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L135-L139](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L135-L139)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L121-L125](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L121-L125)

---

## Test Execution Flow

### Complete Test Lifecycle

```

```

### Example Test Method Implementation

[src/pke/unittest/UnitTestSHE.cpp L277-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L277-L334)

The test follows this pattern:

1. **Context Setup**: Create `CryptoContext` using `UnitTestGenerateContext()`
2. **Data Preparation**: Define input vectors and expected results
3. **Key Generation**: Generate public/secret keys and evaluation keys
4. **Encryption**: Encrypt plaintexts
5. **Operation**: Perform homomorphic operation
6. **Decryption**: Decrypt result
7. **Verification**: Compare with expected values using `checkEquality()`

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L277-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L277-L334)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L277-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L277-L334)

---

## Verification Helpers

### checkEquality Function

The `checkEquality()` function is the primary verification helper, comparing actual vs expected results:

```

```

Usage patterns:

* For exact integer schemes (BFV/BGV): `checkEquality(actual, expected, eps, msg)`
* For approximate schemes (CKKS): Uses epsilon tolerance
* Provides detailed failure messages with actual vs expected values

### CheckAutomorphism Function

For rotation and automorphism tests, specialized verification:

```

```

Verifies that the output matches the expected permutation pattern for the given automorphism index.

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L311-L313](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L311-L313)
* [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L228-L236](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L228-L236)

---

## Test File Organization

### File Naming Convention

| Pattern | Purpose | Example |
| --- | --- | --- |
| `UnitTest<Feature>.cpp` | General feature tests | `UnitTestSHE.cpp`, `UnitTestENCRYPT.cpp` |
| `ut<scheme>/UnitTest<Scheme>.cpp` | Scheme-specific tests | `utbgvrns/UnitTestBGVrns.cpp` |
| `ut<scheme>/UnitTest<Scheme><Feature>.cpp` | Scheme-specific feature | `utbgvrns/UnitTestBGVrnsSerialize.cpp` |

### Test Categories by File

```

```

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L1-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L1-L50)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L1-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L1-L50)
* [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L1-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L1-L50)

---

## Context Generation and Cleanup

### UnitTestGenerateContext

The `UnitTestGenerateContext()` function is the central point for creating test crypto contexts:

```

```

This abstraction ensures:

* Consistent parameter handling across all tests
* Automatic validation of parameters
* Proper feature enablement
* Unified error handling

### Test Lifecycle Management

```

```

The `TearDown()` method is critical for test isolation:

```

```

Some tests also clear specific caches:

```

```

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L270-L275](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L270-L275)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L271-L275](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L271-L275)
* [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L193-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L193-L196)

---

## Error Handling and Edge Cases

### Error Condition Testing

Tests systematically validate error handling by defining error enumerations:

```

```

Test cases include the error condition in their structure:

[src/pke/unittest/UnitTestEvalMult.cpp L67-L82](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp#L67-L82)

### Error Testing Pattern

Tests conditionally introduce errors based on the error field:

```

```

This allows the same test logic to validate both success and failure paths.

**Sources:**

* [src/pke/unittest/UnitTestEvalMult.cpp L67-L113](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp#L67-L113)
* [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L75-L103](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L75-L103)

---

## Serialization Testing

### Serialization Test Pattern

Serialization tests follow a specific pattern to validate persistence:

```

```

Example from CKKS serialization tests:

[src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L205-L227](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L205-L227)

### Serialization Types

Tests validate both JSON and binary serialization:

```

```

### Key and Ciphertext Serialization

Tests systematically validate serialization of:

* **Crypto Contexts**: Parameters and configuration
* **Public/Private Keys**: Key material
* **Evaluation Keys**: Multiplication, sum, and rotation keys
* **Ciphertexts**: Encrypted data at various levels

[src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L262-L298](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L262-L298)

**Sources:**

* [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L185-L375](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L185-L375)
* [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L168-L323](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L168-L323)

---

## Special Test Utilities

### Test Data from CSV Files

Some tests read parameter combinations from CSV files:

```

```

This approach enables:

* External test configuration
* Easy addition of new test cases
* Systematic parameter space exploration

[src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L138-L176](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L138-L176)

### Signal Handling

Tests can register signal handlers for debugging:

```

```

**Sources:**

* [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L138-L176](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L138-L176)

---

## Summary

The OpenFHE test framework provides:

| Component | Purpose | Key Classes/Functions |
| --- | --- | --- |
| **Structure** | Define test cases with parameters | `TEST_CASE_UT*`, `TEST_CASE_TYPE` |
| **Parameters** | Manage crypto context configuration | `UnitTestCCParams`, `UnitTestGenerateContext()` |
| **Execution** | Run parameterized tests | `TestWithParam`, `INSTANTIATE_TEST_SUITE_P` |
| **Verification** | Validate results | `checkEquality()`, `CheckAutomorphism()` |
| **Lifecycle** | Manage test isolation | `SetUp()`, `TearDown()`, `ReleaseAllContexts()` |
| **Serialization** | Test persistence | `Serial::Serialize()`, `Serial::Deserialize()` |

This architecture enables comprehensive testing across the vast parameter space of homomorphic encryption schemes while maintaining code clarity and test isolation.

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L1-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L1-L334)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L1-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L1-L334)
* [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L1-L375](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L1-L375)