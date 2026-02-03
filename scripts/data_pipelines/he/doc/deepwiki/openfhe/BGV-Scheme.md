# BGV Scheme

> **Relevant source files**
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

This document describes the Brakerski-Gentry-Vaikuntanathan (BGV) homomorphic encryption scheme as implemented in OpenFHE. BGV is an integer-based leveled fully homomorphic encryption scheme that supports both addition and multiplication operations on encrypted data. For information about other schemes in OpenFHE, see [BFV Scheme](/openfheorg/openfhe-development/3.2-bfv-scheme) and [CKKS Scheme](/openfheorg/openfhe-development/3.3-ckks-scheme).

## 1. Overview

The BGV scheme, introduced by Brakerski, Gentry, and Vaikuntanathan, is designed to perform homomorphic operations on integer data. In OpenFHE, BGV is implemented with Residue Number System (RNS) optimizations as BGVRNS, which significantly improves computational efficiency.

```mermaid
flowchart TD

subgraph Mathematical_Foundation ["Mathematical Foundation"]
end

subgraph BGV_Scheme ["BGV Scheme"]
end

BGVEncryption["BGV Encryption"]
BGVDecryption["BGV Decryption"]
BGVKeyGen["BGV Key Generation"]
BGVEvalAdd["EvalAdd (Homomorphic Addition)"]
BGVEvalMult["EvalMult (Homomorphic Multiplication)"]
BGVEvalRotate["EvalRotate (Automorphism)"]
BGVBootstrap["BGV Bootstrapping"]
RLWEProblem["RLWE Problem"]
IntegerArithmetic["Integer Arithmetic"]
ModularArithmetic["Modular Arithmetic"]
PolynomialRing["Polynomial Ring"]
DCRTPolynomials["DCRTPoly Representation"]

    RLWEProblem --> BGVEncryption
    RLWEProblem --> BGVKeyGen
    IntegerArithmetic --> BGVEvalAdd
    IntegerArithmetic --> BGVEvalMult
    ModularArithmetic --> BGVEvalAdd
    ModularArithmetic --> BGVEvalMult
    PolynomialRing --> BGVEncryption
    PolynomialRing --> BGVDecryption
    DCRTPolynomials --> BGVEncryption
    DCRTPolynomials --> BGVDecryption
    DCRTPolynomials --> BGVEvalAdd
    DCRTPolynomials --> BGVEvalMult
    DCRTPolynomials --> BGVEvalRotate
```

Sources:

* src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp
* src/pke/unittest/UnitTestSHE.cpp
* src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp

## 2. Mathematical Background

BGV operates in the polynomial ring R = ℤ[X]/(X^n + 1) where n is a power of 2. The security of BGV is based on the Ring Learning With Errors (RLWE) problem, which assumes it is computationally infeasible to distinguish between:

* A random element from the ring Rq (R mod q)
* An element in the form (a, as+e) where a is random, s is a secret, and e is a small error term

The BGV scheme uses modular arithmetic to represent integers and performs homomorphic operations. It employs a technique called "modulus switching" to manage noise growth during operations, particularly multiplication.

## 3. Implementation in OpenFHE

### 3.1 Core Components

```mermaid
classDiagram
    class CryptoContextImpl {
        +KeyGen()
        +MultKeyGen()
        +EvalMultKeyGen()
        +EvalAtIndexKeyGen()
        +EvalSumKeyGen()
        +MakePackedPlaintext()
        +Encrypt()
        +Decrypt()
        +EvalAdd()
        +EvalAddInPlace()
        +EvalMult()
        +EvalRotate()
    }
    class BGVRNS {
        +KeyGen()
        +Encrypt()
        +Decrypt()
        +EvalAdd()
        +EvalMult()
        +EvalMultAndRelinearize()
        +ModReduce()
        +ComposedEvalMult()
        +EvalMultMany()
    }
    class CryptoParametersBGVRNS {
        -Plaintext modulus
        -Ciphertext modulus
        -Ring dimension
        -Standard deviation
        -Key switching technique
        -Scaling technique
        +GetPlaintextModulus()
        +GetRingDimension()
        +GetStandardDeviation()
    }
    class DCRTPoly {
        +Plus()
        +Minus()
        +Times()
        +MultiplyAndAdd()
        +Negate()
        +Mod()
        +SwitchFormat()
    }
    CryptoContextImpl --> BGVRNS : uses
    BGVRNS --> CryptoParametersBGVRNS : configuredBy
    BGVRNS --> DCRTPoly : usesForComputation
```

Sources:

* src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp:127-146
* src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp:102-117

### 3.2 BGV Key Components

The BGV scheme in OpenFHE is primarily implemented in the following components:

1. **CryptoContext**: The main interface for cryptographic operations.
2. **BGVRNS**: The concrete implementation of the BGV scheme using RNS optimizations.
3. **CryptoParametersBGVRNS**: Parameters specific to the BGV scheme.
4. **DCRTPoly**: The polynomial representation used for operations.

In the OpenFHE architecture, BGV operations follow a typical pattern:

1. Generate a CryptoContext with BGV parameters
2. Generate keys (private, public, and evaluation keys)
3. Encrypt data
4. Perform homomorphic operations
5. Decrypt results

## 4. Parameter Configuration

BGV in OpenFHE has several crucial parameters that affect security, performance, and functionality:

| Parameter | Description | Impact |
| --- | --- | --- |
| Ring Dimension | The degree of the polynomial ring (power of 2) | Higher values increase security and capacity but reduce performance |
| Plaintext Modulus | The modulus for plaintext operations | Determines the range of integer values that can be represented |
| Multiplicative Depth | Maximum number of multiplications | Higher values require larger parameters and impact performance |
| Security Level | Standard security level (128-bit, 192-bit, etc.) | Higher security requires larger parameters |
| Batch Size | Number of plaintext values packed into one ciphertext | Higher values increase throughput but may affect precision |
| Key Switching Technique | BV or HYBRID | Affects memory usage and performance of key switching operations |
| Scaling Technique | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, or FLEXIBLEAUTOEXT | Controls how scaling is managed during operations |

Example parameter configuration for BGV:

```
SecurityLevel: HEStd_128_classic
RingDimension: 8192
PlaintextModulus: 65537
MultiplicativeDepth: 3
ScalingTechnique: FLEXIBLEAUTO
KeySwitchTechnique: BV
```

Sources:

* src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp:136-144
* src/pke/unittest/UnitTestSHE.cpp:101-191

## 5. Key Generation and Management

```mermaid
flowchart TD

subgraph Key_Types ["Key Types"]
end

subgraph Key_Generation_Process ["Key Generation Process"]
end

A["Generate Context"]
B["Generate Key Pair"]
C["Generate Evaluation Keys"]
D1["EvalMultKey"]
D2["EvalRotKey"]
D3["EvalSumKey"]
E1["SecretKey"]
E2["PublicKey"]
E3["EvalKey"]
E4["EvalMultKey"]
E5["EvalRotKey"]

    A --> B
    B --> C
    C --> D1
    C --> D2
    C --> D3
    B --> E1
    B --> E2
    D1 --> E4
    D2 --> E5
    D3 --> E3
```

The BGV scheme requires several types of keys:

1. **Secret Key (sk)**: Used for decryption.
2. **Public Key (pk)**: Used for encryption.
3. **Evaluation Keys**:
* **Relinearization/Multiplication Keys**: Used after multiplication to reduce the size of ciphertexts.
* **Rotation Keys**: Used for rotation/automorphism operations.
* **Summation Keys**: Used for efficient summation operations.

Key generation is performed sequentially:

```
CryptoContext<DCRTPoly> cc = GenCryptoContext(parameters);
KeyPair<DCRTPoly> keyPair = cc->KeyGen();
cc->EvalMultKeyGen(keyPair.secretKey);
cc->EvalAtIndexKeyGen(keyPair.secretKey, {rotationIndices});
cc->EvalSumKeyGen(keyPair.secretKey);
```

Sources:

* src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp:276-300
* src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp:204-226

## 6. Encoding and Encryption

BGV supports multiple encoding methods for plaintexts:

| Encoding | Description | Use Case |
| --- | --- | --- |
| Packed Encoding | Packs multiple integers into a single plaintext | Batch processing, SIMD-like operations |
| Coefficient Encoding | Each coefficient represents a value | Individual integer operations |

```mermaid
flowchart TD

subgraph Decryption_Process ["Decryption Process"]
end

subgraph Encryption_Process ["Encryption Process"]
end

A["Plain Data (Integers)"]
B["Encode (MakePackedPlaintext)"]
C["Plaintext Object"]
D["Encrypt(publicKey, plaintext)"]
E["Ciphertext Object"]
F["Decrypt(secretKey, ciphertext)"]
G["GetPackedValue()"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> C
    C --> G
    G --> A
```

Example encryption and decryption:

```
// Encoding
std::vector<int64_t> data = {1, 2, 3, 4};
Plaintext plaintext = cc->MakePackedPlaintext(data);

// Encryption
Ciphertext<DCRTPoly> ciphertext = cc->Encrypt(keyPair.publicKey, plaintext);

// Decryption
Plaintext result;
cc->Decrypt(keyPair.secretKey, ciphertext, &result);
```

Sources:

* src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp:275-310
* src/pke/unittest/UnitTestENCRYPT.cpp:102-134

## 7. Homomorphic Operations

### 7.1 Addition and Multiplication

BGV supports basic homomorphic operations:

| Operation | Function | Description |
| --- | --- | --- |
| Addition | EvalAdd(ct1, ct2) | Add two ciphertexts |
| Addition In-place | EvalAddInPlace(ct1, ct2) | Add ct2 to ct1 in-place |
| Multiplication | EvalMult(ct1, ct2) | Multiply two ciphertexts |
| Multiplication with relinearization | EvalMultAndRelinearize(ct1, ct2) | Multiply and relinearize |
| Multiple Multiplications | EvalMultMany(ctVector) | Multiply multiple ciphertexts efficiently |

Example:

```
Ciphertext<DCRTPoly> ciphertext1 = cc->Encrypt(keyPair.publicKey, plaintext1);
Ciphertext<DCRTPoly> ciphertext2 = cc->Encrypt(keyPair.publicKey, plaintext2);

// Addition
Ciphertext<DCRTPoly> ciphertextAdd = cc->EvalAdd(ciphertext1, ciphertext2);

// Multiplication
Ciphertext<DCRTPoly> ciphertextMult = cc->EvalMult(ciphertext1, ciphertext2);
```

Sources:

* src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp:307-317
* src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp:145-167

### 7.2 Rotations and Automorphisms

BGV supports rotation operations on packed ciphertexts:

| Operation | Function | Description |
| --- | --- | --- |
| Rotation | EvalRotate(ct, steps) | Rotate elements in a packed ciphertext |
| Index-based access | EvalAtIndex(ct, index) | Access elements at specific indices |
| Permutation | EvalPermute(ct, permutation) | Permute elements according to a pattern |

Example:

```
// Generate rotation keys
cc->EvalAtIndexKeyGen(keyPair.secretKey, {1, -1});

// Rotate ciphertext by 1 position
Ciphertext<DCRTPoly> rotatedCt = cc->EvalRotate(ciphertext, 1);
```

Sources:

* src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp:198-241

### 7.3 Level Management

BGV employs a level-based approach to manage noise growth:

| Operation | Function | Description |
| --- | --- | --- |
| Level Reduction | ModReduce(ct) | Reduce the modulus to manage noise |
| Level Synchronization | AdjustLevels(ct1, ct2) | Make two ciphertexts compatible for operations |

```mermaid
flowchart TD

subgraph Noise_Management ["Noise Management"]
end

subgraph Leveled_FHE_Operations ["Leveled FHE Operations"]
end

E["ModReduce"]
F["Reduces ciphertext modulus"]
G["Controls noise growth"]
H["Enables deeper circuits"]
A["Fresh Ciphertext (Level L)"]
B["After Multiplication (Level L-1)"]
C["After Another Multiplication (Level L-2)"]
D["Continue until Level 0"]

    E --> F
    F --> G
    G --> H
    A --> B
    B --> C
    C --> D
```

Example:

```
// After multiplication, the level is reduced
Ciphertext<DCRTPoly> multipliedCt = cc->EvalMult(ct1, ct2);
// Explicitly reduce the level if needed
Ciphertext<DCRTPoly> reducedCt = cc->ModReduce(multipliedCt);
```

Sources:

* src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp:202-209

## 8. Advanced Features

### 8.1 Bootstrapping

BGV supports bootstrapping, which allows for refreshing ciphertexts to reset noise growth and enable unlimited homomorphic operations:

```
// Set up a bootstrappable context
CryptoContext<DCRTPoly> cc = GenCryptoContext(parameters);
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);
cc->Enable(ADVANCEDSHE);
cc->Enable(FHE); // Enables bootstrapping

// Bootstrap a ciphertext
Ciphertext<DCRTPoly> refreshedCt = cc->Bootstrap(ciphertext);
```

### 8.2 Proxy Re-Encryption

BGV supports proxy re-encryption, allowing a third party to transform a ciphertext encrypted under one key to be encrypted under another key without accessing the plaintext:

```
// Generate keys for two parties
KeyPair<DCRTPoly> keyPair1 = cc->KeyGen();
KeyPair<DCRTPoly> keyPair2 = cc->KeyGen();

// Generate re-encryption key
EvalKey<DCRTPoly> reEncKey = cc->ReKeyGen(keyPair1.secretKey, keyPair2.publicKey);

// Re-encrypt
Ciphertext<DCRTPoly> ct1 = cc->Encrypt(keyPair1.publicKey, plaintext);
Ciphertext<DCRTPoly> ct2 = cc->ReEncrypt(ct1, reEncKey);
```

Sources:

* src/pke/unittest/UnitTestPRE.cpp:101-118
* src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp:191-199

### 8.3 Multiparty Computation

BGV also supports threshold FHE, enabling multiple parties to jointly compute on encrypted data without any single party having access to the secret key:

```
// Generate keys for multiple parties
KeyPair<DCRTPoly> keyPair1 = cc->KeyGen();
KeyPair<DCRTPoly> keyPair2 = cc->KeyGen();

// Generate joint evaluation keys
cc->EvalMultKeyGen(keyPair1.secretKey);
cc->EvalMultKeyGen(keyPair2.secretKey);

// Combine partial ciphertexts
Ciphertext<DCRTPoly> jointCt = cc->MultipartyDecryptFusion({partialCt1, partialCt2});
```

Sources:

* src/pke/unittest/UnitTestMultiparty.cpp:156-163

## 9. Performance Considerations

When using the BGV scheme, consider the following performance factors:

1. **Ring Dimension**: Higher dimensions provide more security but reduce performance.
2. **Plaintext Modulus**: Larger moduli support a wider range of integers but increase computation cost.
3. **Multiplication Depth**: Deeper circuits require larger parameters and more resources.
4. **Scaling Technique**: Different techniques have different performance characteristics:

* FIXEDMANUAL: User manages scaling manually
* FIXEDAUTO: System automatically manages fixed scaling
* FLEXIBLEAUTO: More flexible automatic scaling
* FLEXIBLEAUTOEXT: Extended flexible automatic scaling with improved precision
5. **Key Switching Technique**:

* BV: Standard approach
* HYBRID: Combines techniques for better performance

## 10. When to Use BGV

The BGV scheme is ideal for:

1. Integer arithmetic operations on encrypted data
2. Applications requiring exact results (unlike CKKS which gives approximate results)
3. Cases where batching/SIMD operations are beneficial
4. Deep circuits requiring multiple levels of multiplication

Choose BGV over other schemes when:

* You need exact integer arithmetic (vs. BFV which has similar capabilities but different trade-offs)
* You don't need floating-point operations (use CKKS for those)
* You need the scaling flexibility that BGV offers for managing noise growth

Sources:

* src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp:136-144
* src/pke/unittest/UnitTestSHE.cpp:150-158

## 11. Summary

The BGV scheme in OpenFHE provides a robust implementation of leveled fully homomorphic encryption for integer arithmetic. It supports:

* Efficient encryption and decryption
* Homomorphic addition and multiplication
* Rotation and permutation operations
* Level management for noise control
* Advanced features like bootstrapping, proxy re-encryption, and multiparty computation

The implementation is optimized using RNS techniques for performance and offers flexible parameter selection to balance security, functionality, and efficiency for different use cases.