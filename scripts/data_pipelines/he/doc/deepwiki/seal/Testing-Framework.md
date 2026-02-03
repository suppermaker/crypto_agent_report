# Testing Framework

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

## Purpose and Scope

This document describes the testing methodology and framework used in the Microsoft SEAL library to ensure correctness and robustness of homomorphic encryption operations. It covers test organization, common testing patterns, and verification techniques used throughout the codebase. For information about performance measurement of the library, see [Performance Benchmarks](/microsoft/SEAL/9.2-performance-benchmarks).

## Testing Framework Overview

Microsoft SEAL uses Google Test (gtest) as its testing framework, with tests organized by component. Tests comprehensively validate functionality across different encryption schemes (BFV, BGV, CKKS) and parameter configurations.

Test Organization Diagram:

```mermaid
flowchart TD

A["SEAL Testing Framework"]
B["Test Categories"]
C["Test Organization"]
D["Testing Methodology"]
B1["Functionality Tests"]
B2["Edge Case Tests"]
B3["Serialization Tests"]
C1["C++ Native Tests"]
C2[".NET Tests"]
D1["Scheme-specific Testing"]
D2["Parameter Variations"]
D3["Correctness Verification"]
E1["native/tests/seal/*.cpp"]
E2["dotnet/tests/*.cs"]
F1["BFV Tests"]
F2["BGV Tests"]
F3["CKKS Tests"]

    A --> B
    A --> C
    A --> D
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    D --> D1
    D --> D2
    D --> D3
    C1 --> E1
    C2 --> E2
    D1 --> F1
    D1 --> F2
    D1 --> F3
```

Sources: [native/tests/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp)

 [dotnet/tests/EvaluatorTests.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/EvaluatorTests.cs)

## Test File Organization

Tests are organized by the component they test, with strong mapping between library components and test files:

```mermaid
flowchart TD

A["SEAL Components"]
B["Core Data Structures"]
C["Cryptographic Operations"]
D["Encoders"]
B1["EncryptionParameters"]
B2["Keys"]
B3["Plaintext/Ciphertext"]
C1["Encryptor"]
C2["Decryptor"]
C3["Evaluator"]
D1["BatchEncoder"]
D2["CKKSEncoder"]
T1["encryptionparams.cpp"]
T2["keygenerator.cpp"]
T3["publickey.cpp"]
T4["secretkey.cpp"]
T5["relinkeys.cpp"]
T6["galoiskeys.cpp"]
T7["plaintext.cpp"]
T8["ciphertext.cpp"]
T9["encryptor.cpp"]
T11["evaluator.cpp"]
T12["batchencoder.cpp"]
T13["ckks.cpp"]

    A --> B
    A --> C
    A --> D
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    D --> D2
    B1 --> T1
    B2 --> T2
    B2 --> T3
    B2 --> T4
    B2 --> T5
    B2 --> T6
    B3 --> T7
    B3 --> T8
    C1 --> T9
    C3 --> T11
    D1 --> T12
    D2 --> T13
```

Sources: [native/tests/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp)

 [native/tests/seal/encryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp)

 [native/tests/seal/keygenerator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/keygenerator.cpp)

## Test Structure

Each test file follows a consistent structure:

1. Include necessary SEAL headers and Google Test
2. Define tests within the `sealtest` namespace
3. Organize tests into logical test cases using `TEST()` macro
4. For each test:
* Set up encryption parameters and context
* Generate necessary keys
* Initialize the components being tested
* Execute operations
* Verify results using assertions

Typical Test Workflow:

```mermaid
sequenceDiagram
  participant Test
  participant Params
  participant Context
  participant KeyGen
  participant Component
  participant Verify

  Test->Params: Set up parameters
  Test->Context: Create context
  Test->KeyGen: Generate keys
  KeyGen-->Test: Return keys
  Test->Component: Initialize
  Test->Component: Execute operations
  Component-->Test: Return results
  Test->Verify: Assert correctness
```

Sources: [native/tests/seal/evaluator.cpp L23-L86](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L23-L86)

 [native/tests/seal/encryptor.cpp L21-L105](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp#L21-L105)

## Common Testing Patterns

### Scheme-Specific Testing

Tests commonly use lambdas to create scheme-agnostic test implementations:

```
auto test_function = [](scheme_type scheme) {
    // Test implementation for any scheme
    EncryptionParameters parms(scheme);
    // ... rest of test
};

// Execute the test for each scheme
test_function(scheme_type::bfv);
test_function(scheme_type::bgv);
// CKKS tests may be separate if they require special handling
```

Sources: [native/tests/seal/relinkeys.cpp L20-L83](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/relinkeys.cpp#L20-L83)

 [native/tests/seal/galoiskeys.cpp L101-L214](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/galoiskeys.cpp#L101-L214)

### Parameter Variations

Tests validate functionality across different parameter settings:

* Various polynomial modulus degrees (64, 128, 256, etc.)
* Different coefficient modulus configurations
* Multiple plain modulus values
* Different security levels

This table shows common parameter combinations used in tests:

| Scheme | Poly Modulus Degree | Coeff Modulus | Plain Modulus |
| --- | --- | --- | --- |
| BFV | 64 | {40} or {60} | 1 << 6 |
| BFV | 128 | {40, 40} or {60, 60} | 1 << 6 |
| BFV | 256 | {60, 30, 30} | 1 << 20 |
| BGV | 64 | {40} or {60} | 65 |
| BGV | 256 | {60, 30, 30} | 65537 |
| CKKS | 64 | {30, 30, 30, 30, 30} | N/A |
| CKKS | 128 | {60, 60, 60} | N/A |

Sources: [native/tests/seal/encryptor.cpp L106-L185](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp#L106-L185)

 [native/tests/seal/ckks.cpp L19-L137](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/ckks.cpp#L19-L137)

### Correctness Verification

Tests verify that operations on encrypted data produce the same results as equivalent operations on plaintext data:

1. Perform operation on plaintext data (generating expected result)
2. Encrypt the data, perform the operation on ciphertext
3. Decrypt the result
4. Verify the decrypted result matches the expected result

Sources: [native/tests/seal/evaluator.cpp L88-L169](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L88-L169)

 [dotnet/tests/EvaluatorTests.cs L118-L224](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/EvaluatorTests.cs#L118-L224)

## Test Categories

### Functionality Tests

These tests verify that components correctly implement their intended functionality:

* **Basic Operations**: Tests for encryption/decryption, encoding/decoding
* **Homomorphic Operations**: Addition, subtraction, multiplication, rotation, etc.
* **Key Generation**: Creating and using public, secret, relin, and Galois keys

Example:

```
TEST(EvaluatorTest, BFVEncryptAddDecrypt)
{
    EncryptionParameters parms(scheme_type::bfv);
    parms.set_poly_modulus_degree(64);
    parms.set_plain_modulus(plain_modulus);
    parms.set_coeff_modulus(CoeffModulus::Create(64, { 40 }));
    SEALContext context(parms, false, sec_level_type::none);
    
    KeyGenerator keygen(context);
    PublicKey pk;
    keygen.create_public_key(pk);
    
    Encryptor encryptor(context, pk);
    Evaluator evaluator(context);
    Decryptor decryptor(context, keygen.secret_key());
    
    Plaintext plain1, plain2, result;
    Ciphertext encrypted1, encrypted2;
    
    // Set up inputs
    plain1 = "1x^2 + 2x^1 + 3";
    plain2 = "3x^1 + 4";
    
    // Encrypt
    encryptor.encrypt(plain1, encrypted1);
    encryptor.encrypt(plain2, encrypted2);
    
    // Perform homomorphic addition
    evaluator.add_inplace(encrypted1, encrypted2);
    
    // Decrypt and verify
    decryptor.decrypt(encrypted1, result);
    ASSERT_EQ("1x^2 + 5x^1 + 7", result.to_string());
}
```

Sources: [native/tests/seal/evaluator.cpp L21-L179](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L21-L179)

 [native/tests/seal/encryptor.cpp L21-L329](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp#L21-L329)

### Edge Case Tests

Tests verify behavior with special inputs:

* Zero values
* Maximum values
* Empty objects
* Default-constructed objects

Sources: [native/tests/seal/evaluator.cpp L356-L518](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L356-L518)

 [native/tests/seal/plaintext.cpp L22-L72](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/plaintext.cpp#L22-L72)

### Serialization Tests

Tests verify that objects can be correctly serialized and deserialized:

1. Create and configure an object
2. Save the object to a stream
3. Load a new object from the stream
4. Verify the loaded object matches the original

```
TEST(EncryptionParametersTest, SaveLoad)
{
    // Create original parameters
    EncryptionParameters parms(scheme_type::bfv);
    parms.set_poly_modulus_degree(64);
    parms.set_plain_modulus(1 << 6);
    parms.set_coeff_modulus(CoeffModulus::Create(64, { 40 }));
    
    // Save to stream
    stringstream stream;
    parms.save(stream);
    
    // Load into new object
    EncryptionParameters loaded_parms;
    loaded_parms.load(stream);
    
    // Verify equality
    ASSERT_EQ(parms.scheme(), loaded_parms.scheme());
    ASSERT_EQ(parms.poly_modulus_degree(), loaded_parms.poly_modulus_degree());
    ASSERT_EQ(parms.plain_modulus().value(), loaded_parms.plain_modulus().value());
}
```

Sources: [native/tests/seal/encryptionparams.cpp L119-L153](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptionparams.cpp#L119-L153)

 [native/tests/seal/ciphertext.cpp L93-L128](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/ciphertext.cpp#L93-L128)

## Native vs .NET Tests

SEAL's testing framework includes tests for both the native C++ library and the .NET wrapper:

* **Native C++ Tests**: Located in `native/tests/seal/`

* Use Google Test framework
* Organized by component
* Comprehensive scheme and parameter testing
* **.NET Tests**: Located in `dotnet/tests/`

* Use MSTest framework
* Mirror native tests to ensure wrapper correctness
* Test .NET-specific functionality and usability

Sources: [native/tests/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp)

 [dotnet/tests/EvaluatorTests.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/EvaluatorTests.cs)

## Test Execution Flow

The following diagram illustrates the execution flow of a typical homomorphic operation test:

```mermaid
flowchart TD

A["Start Test"]
B["Create EncryptionParameters"]
C["Create SEALContext"]
D["Generate Keys"]
E["Create Encryptor, Evaluator, Decryptor"]
F["Create Plaintext Inputs"]
G["Encrypt Plaintexts"]
H["Perform Homomorphic Operations"]
I["Decrypt Result"]
J["Compare with Expected Result"]
K["Assert Correctness"]
L["Test Complete"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
```

Sources: [native/tests/seal/evaluator.cpp L88-L169](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L88-L169)

 [native/tests/seal/encryptor.cpp L580-L680](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp#L580-L680)

## Conclusion

The Microsoft SEAL testing framework is comprehensive, systematically testing all components across different encryption schemes and parameter configurations. By using structured test patterns and thorough verification techniques, the framework ensures the correctness and robustness of the library's homomorphic encryption functionality.