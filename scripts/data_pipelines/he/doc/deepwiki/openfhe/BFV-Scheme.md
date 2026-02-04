# BFV Scheme

> **Relevant source files**
> * [src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h)
> * [src/pke/include/schemebase/base-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-parametergeneration.h)
> * [src/pke/include/schemerns/rns-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemerns/rns-parametergeneration.h)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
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

This page provides a comprehensive overview of the BFV (Brakerski/Fan-Vercauteren) scheme implementation in OpenFHE. BFV is one of the primary encryption schemes supported by the library, designed for integer arithmetic operations on encrypted data. For information about other schemes like BGV, see [BGV Scheme](/openfheorg/openfhe-development/3.1-bgv-scheme), and for approximate arithmetic on real numbers, see [CKKS Scheme](/openfheorg/openfhe-development/3.3-ckks-scheme).

## Introduction to BFV

The BFV scheme is a fully homomorphic encryption (FHE) scheme that operates on integer plaintexts. It allows computations (additions and multiplications) to be performed directly on encrypted data without requiring decryption. The OpenFHE implementation follows the optimized RNS (Residue Number System) variant described in the paper at [https://eprint.iacr.org/2021/204](https://eprint.iacr.org/2021/204).

BFV has the following key characteristics in OpenFHE:

* Support for modular integer arithmetic on encrypted data
* Multiple optimization techniques for performance
* Configurable parameters for security and performance trade-offs
* RNS-based implementation for efficient large integer operations

Sources:

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L32-L34](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L32-L34)

## BFV in OpenFHE Architecture

```mermaid
flowchart TD

subgraph OpenFHE_Architecture ["OpenFHE Architecture"]
end

subgraph BFV_Components ["BFV Components"]
end

BFVScheme["BFVRNS_SCHEME"]
Core["Core Library"]
PKE["Public Key Encryption (PKE)"]
Schemes["Encryption Schemes"]
BFVCryptoParams["CryptoParametersBFVRNS"]
BFVSHE["LeveledSHEBFVRNS"]
BFVOps["Homomorphic Operations"]
BFVMultTech["Multiplication Techniques"]
EvalAdd["EvalAdd/EvalAddInPlace"]
EvalMult["EvalMult/EvalMultInPlace"]
EvalSquare["EvalSquare/EvalSquareInPlace"]
EvalAutomorphism["EvalAutomorphism"]
HPS["HPS"]
BEHZ["BEHZ"]
HPSPOVERQ["HPSPOVERQ"]
HPSPOVERQLEVELED["HPSPOVERQLEVELED"]

    Core --> PKE
    PKE --> Schemes
    BFVScheme --> BFVCryptoParams
    BFVScheme --> BFVSHE
    BFVSHE --> BFVOps
    BFVSHE --> BFVMultTech
    BFVOps --> EvalAdd
    BFVOps --> EvalMult
    BFVOps --> EvalSquare
    BFVOps --> EvalAutomorphism
    BFVMultTech --> HPS
    BFVMultTech --> BEHZ
    BFVMultTech --> HPSPOVERQ
    BFVMultTech --> HPSPOVERQLEVELED
    Schemes --> BFVScheme
```

The diagram above shows how BFV fits into the broader OpenFHE architecture and its primary components.

Sources:

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L38-L44](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L38-L44)
* [src/pke/unittest/UnitTestSHE.cpp L152-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L152-L191)

## BFV Parameters and Configuration

BFV in OpenFHE requires several parameters that affect security, performance, and capabilities:

| Parameter | Description | Impact |
| --- | --- | --- |
| Ring Dimension | Lattice dimension, usually a power of 2 | Higher values increase security and capacity but decrease performance |
| Plaintext Modulus | The modulus for plaintext operations | Determines the range of integers that can be operated on |
| Ciphertext Modulus | Product of several primes for RNS representation | Affects noise growth and maximum computation depth |
| Security Level | Target security level (e.g., 128-bit) | Constrains other parameters to meet security requirements |
| Distribution Parameter | Standard deviation for error sampling | Affects security and noise |
| Scaling Technique | Method for scaling during operations | Affects precision and performance |
| Multiplication Technique | Algorithm used for homomorphic multiplication | Affects performance and noise growth |

### Supported Multiplication Techniques

BFV in OpenFHE supports four multiplication techniques:

1. **HPS**: Halevi-Polyakov-Shoup technique
2. **BEHZ**: Bajard-Eynard-Hasan-Zucca technique
3. **HPSPOVERQ**: HPS with special optimization for P/Q
4. **HPSPOVERQLEVELED**: Level-optimized version of HPSPOVERQ

These techniques represent different trade-offs between performance and noise growth.

Sources:

* [src/pke/unittest/UnitTestSHE.cpp L159-L167](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L159-L167)
* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L209-L313](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L209-L313)

### Encryption Techniques

BFV supports two main encryption techniques:

1. **STANDARD**: Regular encryption method
2. **EXTENDED**: An optimized method that reduces encryption noise to modulus switching noise

Sources:

* [src/pke/unittest/UnitTestSHE.cpp L175-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L175-L191)
* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L118-L124](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L118-L124)

## BFV Operations

```mermaid
flowchart TD

subgraph BFV_Homomorphic_Operations ["BFV Homomorphic Operations"]
end

Input1["Ciphertext1"]
Add["EvalAdd/EvalAddInPlace"]
Input2["Ciphertext2"]
Result1["Result Ciphertext"]
CipherA["Ciphertext1"]
Mult["EvalMult"]
CipherB["Ciphertext2"]
EvalKey["Evaluation Key"]
Relin["RelinearizeCore"]
Result2["Result Ciphertext"]
CipherC["Ciphertext"]
Square["EvalSquare"]
Relin2["RelinearizeCore"]
Result3["Result Ciphertext"]
CipherD["Ciphertext"]
Automorphism["EvalAutomorphism"]
IndexMap["Automorphism Index Map"]
Result4["Result Ciphertext"]

    Input1 --> Add
    Input2 --> Add
    Add --> Result1
    CipherA --> Mult
    CipherB --> Mult
    EvalKey --> Mult
    Mult --> Relin
    Relin --> Result2
    CipherC --> Square
    Square --> Relin2
    Relin2 --> Result3
    CipherD --> Automorphism
    IndexMap --> Automorphism
    Automorphism --> Result4
```

The diagram illustrates the main homomorphic operations in BFV and their flow.

Sources:

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L47-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L47-L87)
* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L182-L426](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L182-L426)
* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L428-L721](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L428-L721)
* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L723-L747](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L723-L747)

### Homomorphic Addition

The BFV scheme supports addition of ciphertexts (EvalAdd) and addition of ciphertext with plaintext (EvalAddPlain). The operation maintains the encrypted state while performing the underlying addition operation.

For adding a plaintext to a ciphertext, the plaintext is first scaled and converted to the appropriate format before addition:

```
void EvalAddInPlace(Ciphertext<DCRTPoly>& ciphertext, ConstPlaintext plaintext) const {
    // Convert plaintext to coefficient representation
    // Scale plaintext by t/Q
    // Add to the first element of the ciphertext
}
```

Sources:

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L47-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L47-L87)

### Homomorphic Multiplication

Multiplication is more complex than addition and involves several steps:

1. Convert ciphertexts to an appropriate CRT basis depending on the multiplication technique
2. Perform tensor product of the ciphertext vectors
3. Scale down the result by t/Q
4. Convert back to the original CRT basis

The BFV implementation offers different multiplication techniques (HPS, BEHZ, HPSPOVERQ, HPSPOVERQLEVELED) that provide trade-offs between performance and noise growth.

The operation increases the size of the ciphertext, requiring relinearization to bring it back to the original size.

Sources:

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L182-L426](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L182-L426)

### Relinearization

After multiplication, the ciphertext size grows. Relinearization is the process of reducing the size back to its original dimensions using evaluation keys (also called relinearization keys).

```
void RelinearizeCore(Ciphertext<DCRTPoly>& ciphertext, const EvalKey<DCRTPoly> evalKey) const {
    // Use evaluation key to transform the ciphertext
    // Maintain the encrypted value while reducing dimension
}
```

Sources:

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L723-L747](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L723-L747)

## Noise Management

Noise growth is a critical aspect of FHE schemes. BFV operations, especially multiplication, increase the noise in ciphertexts.

```mermaid
flowchart TD

subgraph BFV_Noise_Management ["BFV Noise Management"]
end

Parameters["Cryptographic Parameters"]
FreshCiphertext["Fresh Ciphertext"]
Add["Addition"]
AddResult["Result after Addition"]
Mult["Multiplication"]
MultResult["Result before Relinearization"]
Relin["Relinearization"]
RelinResult["Result after Relinearization"]
NoiseEstimation["Noise Estimation"]
FindLevelsToDrop["FindLevelsToDrop Function"]
ModulusSelection["Modulus Selection"]

    Parameters --> FreshCiphertext
    FreshCiphertext --> Add
    Add --> AddResult
    FreshCiphertext --> Mult
    Mult --> MultResult
    MultResult --> Relin
    Relin --> RelinResult
    Parameters --> NoiseEstimation
    NoiseEstimation --> FindLevelsToDrop
    FindLevelsToDrop --> ModulusSelection
```

The `FindLevelsToDrop` function in the BFV implementation calculates how many levels of the modulus chain can be dropped to maintain correctness while optimizing performance.

Sources:

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L89-L180](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L89-L180)
* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L255-L260](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L255-L260)

### Noise Calculation

The BFV implementation includes detailed noise calculations that take into account:

* Bound of the Gaussian error polynomial (Berr)
* Bound on the secret key distribution (Bkey)
* Ring dimension (n)
* Relinearization window size (w)
* Plaintext modulus (p)

These calculations are used to determine the appropriate moduli sizes and when to perform modulus switching operations to manage noise growth.

Sources:

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L104-L138](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L104-L138)

## Supported Parameter Sets and Testing

OpenFHE extensively tests the BFV scheme with various parameter combinations to ensure correctness and performance:

| Operation | Parameters Tested |
| --- | --- |
| Addition | Different plaintext moduli, batch sizes, security key distributions |
| Multiplication | Various scaling techniques, multiplication techniques, encryption methods |
| Automorphism | Different distribution parameters, security levels |
| Error Handling | Invalid inputs, edge cases |

The test cases in the OpenFHE repository provide a valuable reference for correctly configuring BFV for different applications.

Sources:

* [src/pke/unittest/UnitTestSHE.cpp L150-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L150-L191)
* [src/pke/unittest/UnitTestENCRYPT.cpp L99-L117](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestENCRYPT.cpp#L99-L117)

## BFV vs. Other Schemes

BFV is one of several homomorphic encryption schemes supported by OpenFHE:

| Scheme | Main Purpose | Key Differentiator |
| --- | --- | --- |
| BFV | Integer arithmetic | Good for exact integer operations |
| BGV | Integer arithmetic | Different noise growth characteristics |
| CKKS | Approximate arithmetic on real numbers | Suitable for floating-point calculations |
| FHEW/TFHE | Boolean operations | Optimized for bit-level operations |

The choice between schemes depends on the specific requirements of the application, including the type of data, required operations, and performance constraints.

Sources:

* [src/pke/unittest/UnitTestSHE.cpp L150-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L150-L191)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L147-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L147-L191)

## Performance Considerations

The performance of BFV operations depends on several factors:

1. **Parameter Selection**: Ring dimension, modulus sizes, and security parameters significantly impact performance
2. **Multiplication Technique**: Different techniques offer trade-offs between speed and noise growth
3. **Encoding Method**: The way data is encoded into plaintexts affects operation efficiency
4. **Hardware Acceleration**: OpenFHE leverages hardware optimizations where available

For optimal performance, users should select the appropriate parameters based on their security requirements and computational needs.

The `HPSPOVERQLEVELED` multiplication technique often provides the best performance by optimizing the levels used in intermediate calculations.

Sources:

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L245-L291](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L245-L291)
* [src/pke/unittest/UnitTestSHE.cpp L165-L167](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L165-L167)

## Example Usage

While not providing explicit code examples here, the typical usage flow for BFV involves:

1. Setting up a `CryptoContext` with BFV parameters
2. Generating key pairs
3. Encoding data into plaintexts
4. Encrypting the plaintexts
5. Performing homomorphic operations
6. Decrypting the results

The extensive unit test suite in the OpenFHE repository provides numerous examples of correctly using the BFV scheme for various operations.

Sources:

* [src/pke/unittest/UnitTestSHE.cpp L142-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp#L142-L191)
* [src/pke/unittest/UnitTestENCRYPT.cpp L99-L117](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestENCRYPT.cpp#L99-L117)