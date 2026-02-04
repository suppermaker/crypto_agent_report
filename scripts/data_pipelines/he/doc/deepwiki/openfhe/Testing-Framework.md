# Testing Framework

> **Relevant source files**
> * [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/encoding/ckkspackedencoding.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/unittest/UnitTestENCRYPT.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestENCRYPT.cpp)
> * [src/pke/unittest/UnitTestEvalMult.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestEvalMult.cpp)
> * [src/pke/unittest/UnitTestMultiparty.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp)
> * [src/pke/unittest/UnitTestPRE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestPRE.cpp)
> * [src/pke/unittest/UnitTestSHE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp)
> * [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp)

This page provides a detailed overview of the testing framework used in the OpenFHE library. It documents the structure, organization, and components of the testing system to help developers understand how tests are implemented, how to run them, and how to add new tests.

## Purpose and Scope

The OpenFHE testing framework is designed to verify the correctness, performance, and reliability of the library's homomorphic encryption implementations. The framework extensively tests various encryption schemes (CKKS, BGV, BFV), their operations (encryption, decryption, homomorphic operations), and advanced features (bootstrapping, proxy re-encryption, multiparty computation).

## Overview of Testing Architecture

The OpenFHE testing framework is built on Google Test (gtest), a popular C++ testing framework. It employs a parameterized testing approach that allows running the same test with different configurations and parameters.

```mermaid
flowchart TD

subgraph Test_Types ["Test Types"]
end

subgraph Test_Suites ["Test Suites"]
end

subgraph Test_Infrastructure ["Test Infrastructure"]
end

GTest["Google Test Framework"]
TestUtils["UnitTestUtils"]
CCParams["UnitTestCCParams"]
CCTest["UnitTestCryptoContext"]
CKKS["CKKS Tests"]
BGV["BGV Tests"]
BFV["BFV Tests"]
SHE["SHE Tests"]
MPFHE["Multiparty FHE Tests"]
PRE["Proxy Re-Encryption Tests"]
BinFHE["Binary FHE Tests"]
Basic["Basic Encryption/Decryption"]
LeveledSHE["Leveled SHE Operations"]
AdvancedSHE["Advanced SHE Operations"]
Bootstrap["Bootstrapping"]
KeySwitch["Key Switching"]
Serialization["Serialization"]
Automorphism["Automorphism"]

    GTest --> TestUtils
    TestUtils --> CCParams
    CCParams --> CCTest
    CCTest --> CKKS
    CCTest --> BGV
    CCTest --> BFV
    CCTest --> SHE
    CCTest --> MPFHE
    CCTest --> PRE
    CCTest --> BinFHE
    CKKS --> Basic
    CKKS --> LeveledSHE
    CKKS --> AdvancedSHE
    CKKS --> Bootstrap
    CKKS --> Serialization
    CKKS --> Automorphism
    BGV --> Basic
    BGV --> LeveledSHE
    BGV --> AdvancedSHE
    BGV --> Serialization
    BGV --> Automorphism
    BFV --> Basic
    BFV --> LeveledSHE
    BFV --> AdvancedSHE
    BFV --> Serialization
    SHE --> LeveledSHE
    SHE --> AdvancedSHE
    SHE --> KeySwitch
```

Sources:

* [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp)
* [src/pke/unittest/UnitTestSHE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp)

## Test Case Structure

The testing framework is organized around parameterized test cases, which allows running the same test logic with different configurations. Each test suite defines a structure to hold test parameters, a set of test cases, and the test logic.

```mermaid
classDiagram
    class TEST_CASE_TYPE {
        «enumeration»
        +ADD_PACKED
        +MULT_PACKED
        +EVAL_FAST_ROTATION
        +EVALATINDEX
        +BOOTSTRAP_FULL
        +METADATA
        +etc...
    }
    class TEST_CASE_STRUCT {
        +TEST_CASE_TYPE testCaseType
        +string description
        +UnitTestCCParams params
        +additional test data
        +buildTestName()
        +toString()
    }
    class UnitTestCCParams {
        +SCHEME scheme
        +usint ringDimension
        +usint multiplicativeDepth
        +usint scalingModSize
        +usint digitSize
        +usint batchSize
        +SecurityKeyDistribution secKeyDist
        +usint maxRelinSkDeg
        +usint firstModSize
        +SecurityLevel securityLevel
        +KeySwitchTechnique ksTech
        +ScalingTechnique scalTech
        +usint numLargeDigits
        +usint ptModulus
        +double standardDeviation
        +usint evalAddCount
        +usint keySwitchCount
        +MultiplicationTechnique multTech
        +EncryptionTechnique encTech
        +PREMode preMode
        +toString()
    }
    class TestFixture {
        «GoogleTest Fixture»
        +SetUp()
        +TearDown()
        +GetParam()
        +TestLogic()
    }
    TEST -- CASE : defines type
    TEST -- CASE : contains
    TestFixture -- TEST : uses
```

Sources:

* [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp L46-L159](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L46-L159)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L44-L127](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L44-L127)
* [src/pke/unittest/UnitTestSHE.cpp L48-L139](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L48-L139)

## Parameterized Testing

OpenFHE uses parameterized testing to run tests with different configurations. This allows testing multiple scenarios without duplicating test code. A typical test case includes parameters like encryption scheme, ring dimension, multiplicative depth, batch size, and other cryptographic parameters.

Here's how a typical test case definition looks like:

```mermaid
flowchart TD

subgraph Test_Logic ["Test Logic"]
end

subgraph Test_Case_Definition ["Test Case Definition"]
end

TC["TEST_CASE_TYPE: ADD_PACKEDDescription: '01'Scheme: CKKSRNS_SCHEMERingDim: 512MultDepth: 7ScalModSize: DefaultBatchSize: 8KeySwitchTech: BVScalingTech: FIXEDMANUALPtMod: 65537..."]
Setup[""]

    TC --> Setup
```

Sources:

* [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp L175-L307](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L175-L307)
* [src/pke/unittest/UnitTestSHE.cpp L150-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L150-L191)

## Test Execution Flow

The testing framework follows a consistent pattern for executing tests:

```mermaid
sequenceDiagram
  participant Test
  participant CC
  participant Data
  participant Result

  Test->CC: Get Test Parameters
  Test->CC: Create CryptoContext with Parameters
  Test->Data: Generate Keys (Public, Private, Eval)
  Test->CC: Prepare Input Data
  Test->CC: Encode Input
  Test->CC: Encrypt Input
  Test->CC: Perform Operation (Add/Mult/Rotate/etc.)
  Test->CC: Decrypt Result
  Test->Result: Decode Result
  Test->Result: Verify Correctness
  Note over Test,Result: Compare against expected result
```

Sources:

* [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp)

## Test Categories

The testing framework includes several categories of tests, each focusing on different aspects of the library:

### 1. Basic Operation Tests

Tests basic encryption and decryption functionality:

* Encryption/decryption of different plaintext types
* Correct handling of different parameter sets
* Error cases and boundary conditions

### 2. Leveled SHE Tests

Tests somewhat homomorphic encryption operations:

* EvalAdd, EvalAddMany
* EvalSub
* EvalMult, EvalMultMany
* EvalSquare
* EvalNegate

### 3. Advanced SHE Tests

Tests advanced homomorphic operations:

* EvalRotate
* EvalAtIndex
* EvalMerge
* EvalSum, EvalSumRows, EvalSumCols
* EvalLinearWSum
* EvalPoly

### 4. Bootstrapping Tests

Tests bootstrapping functionality:

* Bootstrapping with different parameters
* Edge cases for bootstrapping
* Iterative bootstrapping
* Bootstrapping serialization

### 5. Scheme-Specific Tests

Tests specific to different encryption schemes:

* CKKS: Complex number encoding, scaling, rotations
* BGV: Integer arithmetic, modular operations
* BFV: Integer arithmetic, different multiplication techniques

### 6. Utility Tests

Tests for utility functions and features:

* Serialization/deserialization
* Key management
* Parameter validation

## Core Testing Components

The testing framework relies on several core components:

### 1. Test Case Definitions

Each test suite defines a set of test cases with specific parameters. These are typically defined as a vector of test case structures.

### 2. UnitTestCCParams

This structure encapsulates the cryptographic parameters used for each test case, including:

* Encryption scheme
* Ring dimension
* Multiplicative depth
* Scaling factor size
* Batch size
* Security parameters
* Key switching technique
* Scaling technique
* And many others

### 3. Test Fixtures

Test fixtures provide the setup and teardown logic for tests. They handle:

* Creating a CryptoContext with the specified parameters
* Generating keys
* Setting up test data
* Cleaning up resources after tests

### 4. Utility Functions

The testing framework includes various utility functions for:

* Creating test vectors
* Comparing results
* Formatting output
* Handling errors

## Adding New Tests

To add new tests to the OpenFHE library, follow these general steps:

1. Identify the appropriate test suite for your test (or create a new one if needed)
2. Define test parameters in the existing test case structure
3. Add your test case to the test cases vector
4. Implement the test logic using Google Test's TEST_P macro
5. Verify your test works correctly with the existing build system

## Running Tests

Tests are typically run as part of the build process, or can be run manually using the test executables generated by the build system. The tests are organized by component and can be run selectively.

## Test Organization

The tests are organized in the following directory structure:

```
src/pke/unittest/
├── utbgvrns/                  # BGV scheme tests
├── utbfvrns/                  # BFV scheme tests
├── utckksrns/                 # CKKS scheme tests
├── UnitTestCCParams.h         # Common crypto parameters
├── UnitTestCryptoContext.h    # CryptoContext test utilities
├── UnitTestEncrypt.cpp        # Encryption tests
├── UnitTestEvalMult.cpp       # Multiplication tests
├── UnitTestMultiparty.cpp     # Multiparty computation tests
├── UnitTestPRE.cpp            # Proxy re-encryption tests
├── UnitTestSHE.cpp            # SHE operations tests
└── UnitTestUtils.h            # Common test utilities
```

Sources:

* File structure from the provided file list

## Test Utility Classes

OpenFHE's testing framework includes several utility classes to simplify test implementation:

```mermaid
classDiagram
    class UnitTestUtils {
        +AssertEqual<T>()
        +CheckRelativeError()
        +FillVectorRealWithRandom()
        +FillVectorComplexWithRandom()
        +GenerateNoise()
        +...()
    }
    class UnitTestCCParams {
        +SCHEME scheme
        +usint ringDimension
        +usint multiplicativeDepth
        +usint scalingModSize
        +usint digitSize
        +usint batchSize
        +SecurityKeyDistribution secKeyDist
        +usint maxRelinSkDeg
        +usint firstModSize
        +SecurityLevel securityLevel
        +KeySwitchTechnique ksTech
        +ScalingTechnique scalTech
        +usint numLargeDigits
        +usint ptModulus
        +double standardDeviation
        +usint evalAddCount
        +usint keySwitchCount
        +MultiplicationTechnique multTech
        +EncryptionTechnique encTech
        +PREMode preMode
        +toString()
    }
    class UnitTestCryptoContext {
        +GenerateCryptoContext()
        +KeyGen()
        +Encrypt()
        +Decrypt()
        +CompareVectors()
        +...()
    }
    UnitTestUtils -- UnitTestCryptoContext : uses
    UnitTestCCParams -- UnitTestCryptoContext : uses
```

Sources:

* [src/pke/unittest/UnitTestUtils.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestUtils.h)

 (inferred from usage)
* [src/pke/unittest/UnitTestCCParams.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestCCParams.h)

 (inferred from usage)
* [src/pke/unittest/UnitTestCryptoContext.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestCryptoContext.h)

 (inferred from usage)

## Error Handling in Tests

The testing framework includes comprehensive error handling to test both normal and error conditions:

```mermaid
flowchart TD

subgraph Error_Handling_Mechanism ["Error Handling Mechanism"]
end

subgraph Error_Test_Types ["Error Test Types"]
end

InvParam["Invalid Parameters"]
InvKeys["Invalid Keys"]
InvInput["Invalid Input"]
InvOper["Invalid Operations"]
CornerCases["Corner Cases"]
TryCatch["Try-Catch Block"]
ExpectThrow["EXPECT_THROW Macro"]
ExpectNoThrow["EXPECT_NO_THROW Macro"]
AssertThrow["ASSERT_THROW Macro"]
Validation["Validate Exception Type and Message"]
Success["Validate Successful Execution"]

    InvParam --> TryCatch
    InvKeys --> ExpectThrow
    InvInput --> ExpectThrow
    InvOper --> TryCatch
    CornerCases --> ExpectNoThrow
    TryCatch --> Validation
    ExpectThrow --> Validation
    ExpectNoThrow --> Success
    AssertThrow --> Validation
```

Sources:

* [src/pke/unittest/UnitTestEvalMult.cpp L67-L81](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestEvalMult.cpp#L67-L81)
* [src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp L75-L86](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp#L75-L86)

## Conclusion

The OpenFHE testing framework provides a comprehensive system for verifying the correctness and performance of the library's homomorphic encryption implementations. Its parameterized approach allows testing a wide range of configurations with minimal code duplication, while the organization into test suites provides a clear structure for understanding and extending the tests.

The framework is essential for maintaining the reliability of the library as new features are added or existing ones are modified, ensuring that each component works correctly both individually and as part of the larger system.