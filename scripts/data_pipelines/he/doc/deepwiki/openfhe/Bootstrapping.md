# Bootstrapping

> **Relevant source files**
> * [benchmark/src/binfhe-paramsets.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/benchmark/src/binfhe-paramsets.cpp)
> * [src/binfhe/examples/boolean-multi-input.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/examples/boolean-multi-input.cpp)
> * [src/binfhe/include/binfhe-constants.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhe-constants.h)
> * [src/binfhe/include/binfhecontext.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhecontext.h)
> * [src/binfhe/include/rgsw-acckey.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-acckey.h)
> * [src/binfhe/include/rgsw-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-cryptoparameters.h)
> * [src/binfhe/include/rgsw-evalkey.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-evalkey.h)
> * [src/binfhe/lib/binfhe-constants-impl.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhe-constants-impl.cpp)
> * [src/binfhe/lib/binfhecontext.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp)
> * [src/binfhe/unittest/UnitTestFHEWSerial.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/unittest/UnitTestFHEWSerial.cpp)
> * [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/encoding/ckkspackedencoding.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)

Bootstrapping is a fundamental technique in Fully Homomorphic Encryption (FHE) that enables unlimited computation on encrypted data. This page explains how bootstrapping is implemented in OpenFHE for both the CKKS scheme (for approximate arithmetic on real/complex numbers) and the BinFHE scheme (for boolean circuits).

For information about scheme switching between CKKS and BinFHE, see [Scheme Switching](/openfheorg/openfhe-development/3.5-scheme-switching).
For leveled SHE operations which don't use bootstrapping, see [Leveled SHE Operations](/openfheorg/openfhe-development/4.3-leveled-she-operations).

## 1. Bootstrapping Overview

In FHE, each operation on encrypted data increases the noise level in ciphertexts. Once this noise reaches a threshold, the ciphertext can no longer be decrypted correctly. Bootstrapping is the process of "refreshing" a ciphertext by homomorphically evaluating the decryption function, thereby reducing the noise and enabling further operations.

```mermaid
flowchart TD

subgraph Bootstrapping_Process ["Bootstrapping Process"]
end

CT1["Noisy Ciphertext"]
BOOT["Bootstrapping"]
CT2["Refreshed Ciphertext with Reduced Noise"]

    CT1 --> BOOT
    BOOT --> CT2
```

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L340-L412](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L340-L412)

 [src/binfhe/lib/binfhecontext.cpp L317-L321](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L317-L321)

OpenFHE implements two main bootstrapping approaches:

1. **CKKS Bootstrapping**: For real/complex number arithmetic, supporting approximate computations
2. **BinFHE Bootstrapping**: For binary operations, supporting boolean circuits

## 2. CKKS Bootstrapping

### 2.1 Architecture and Components

CKKS bootstrapping in OpenFHE consists of the following key steps:

1. **Setup**: Initialize parameters and precomputations
2. **Key Generation**: Generate specialized keys for bootstrapping
3. **Bootstrapping Operation**: Refresh noisy ciphertexts through several transformations

```mermaid
flowchart TD

subgraph CKKS_Bootstrapping_Process ["CKKS Bootstrapping Process"]
end

Setup["EvalBootstrapSetupInitialize parameters"]
KeyGen["EvalBootstrapKeyGenGenerate keys"]
Precomp["EvalBootstrapPrecomputePrecompute transformation matrices"]
Boot["EvalBootstrapPerform bootstrapping"]
ModRaise["Modulus Raising"]
CoeffToSlot["Coefficients to Slots(Linear Transform)"]
ApproxMod["Approximate Modular Reduction(Chebyshev Series)"]
DoubleAngle["Double-Angle Formulas(For improved precision)"]
SlotToCoeff["Slots to Coefficients(Inverse Transform)"]

    Setup --> KeyGen
    KeyGen --> Precomp
    Precomp --> Boot
    Boot --> ModRaise
    ModRaise --> CoeffToSlot
    CoeffToSlot --> ApproxMod
    ApproxMod --> DoubleAngle
    DoubleAngle --> SlotToCoeff
```

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L62-L213](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L62-L213)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L340-L620](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L340-L620)

### 2.2 Setup and Key Generation

#### 2.2.1 Bootstrap Setup

The `EvalBootstrapSetup` method initializes the parameters needed for bootstrapping:

```mermaid
classDiagram
    class FHECKKSRNS {
        +EvalBootstrapSetup()
        +EvalBootstrapKeyGen()
        +EvalBootstrapPrecompute()
        +EvalBootstrap()
    }
    class CKKSBootstrapPrecom {
        +m_slots
        +m_dim1
        +m_paramsEnc
        +m_paramsDec
        +m_U0hatTPre
        +m_U0Pre
        +m_U0hatTPreFFT
        +m_U0PreFFT
    }
    FHECKKSRNS --> CKKSBootstrapPrecom : creates
```

The setup requires specifying:

* Level budget for encoding/decoding
* Dimension parameters
* Number of slots
* Correction factor (optional)

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L62-L136](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L62-L136)

#### 2.2.2 Bootstrap Key Generation

The `EvalBootstrapKeyGen` method generates specialized automorphism keys required for bootstrapping:

```
std::shared_ptr<std::map<usint, EvalKey<DCRTPoly>>> FHECKKSRNS::EvalBootstrapKeyGen(
    const PrivateKey<DCRTPoly> privateKey, uint32_t slots)
```

These keys allow rotation operations necessary for transformations in bootstrapping.

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L215-L238](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L215-L238)

### 2.3 Bootstrapping Operation

The actual bootstrapping operation is performed by `EvalBootstrap`:

```mermaid
flowchart TD

subgraph CKKS_EvalBootstrap_Components ["CKKS EvalBootstrap Components"]
end

Input["Input Ciphertext"]
RaiseModulus["Raise Modulus"]
EncodingTransform["Coefficients to Slots"]
SinEval["Evaluate Sin Function(Chebyshev Series)"]
DoubleAngle["Apply Double-Angle Formulas"]
DecodingTransform["Slots to Coefficients"]
Output["Refreshed Ciphertext"]

    Input --> RaiseModulus
    RaiseModulus --> EncodingTransform
    EncodingTransform --> SinEval
    SinEval --> DoubleAngle
    DoubleAngle --> DecodingTransform
    DecodingTransform --> Output
```

The bootstrapping includes several key steps:

1. **Modulus Raising**: Scale up the ciphertext to handle operations
2. **Linear Transformations**: Convert between coefficient and slot representations
3. **Approximate Modular Reduction**: Using Chebyshev approximation of sin function
4. **Double-Angle Formulas**: Improve precision of the approximation
5. **Iterative Bootstrapping**: For enhanced precision (optional)

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L340-L620](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L340-L620)

### 2.4 Parameter Selection and Considerations

CKKS bootstrapping performance and precision depend on several parameters:

| Parameter | Description | Impact |
| --- | --- | --- |
| Level Budget | Number of levels allocated for encoding/decoding | Higher values improve precision but increase runtime |
| Correction Factor | Adjusts the scaling in modular reduction | Affects numerical precision |
| Number of Slots | Number of slots in packed ciphertexts | Affects runtime and memory usage |
| Scaling Technique | Method for managing scaling factors | Affects precision and performance |

The library supports different scaling techniques:

* `FIXEDMANUAL`
* `FIXEDAUTO`
* `FLEXIBLEAUTO`
* `FLEXIBLEAUTOEXT`

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L77-L100](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L77-L100)

### 2.5 Iterative Bootstrapping

For applications requiring higher precision, OpenFHE implements iterative bootstrapping:

```mermaid
flowchart TD

CT1["Original Ciphertext"]
Boot1["First Bootstrap"]
CT2["First Result"]
BootError["Bootstrap Error Term"]
CTup["Scaled Ciphertext"]
CTFinal["Final Result"]

    CT1 --> Boot1
    Boot1 --> CT2
    CT2 --> BootError
    CT1 --> CTup
    CTup --> Error
    Error --> BootError
    BootError --> CT2
    CT2 --> CTFinal
```

This technique performs bootstrapping twice:

1. First to get an initial refreshed ciphertext
2. Then on the error term to further refine the result

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L366-L411](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L366-L411)

## 3. BinFHE Bootstrapping

### 3.1 Architecture and Methods

BinFHE bootstrapping supports binary operations and implements multiple bootstrapping methods:

```mermaid
classDiagram
    class BinFHEContext {
        +GenerateBinFHEContext()
        +BTKeyGen()
        +Bootstrap()
        +EvalBinGate()
    }
    class RingGSWBTKey {
        +BSkey "Bootstrapping Key"
        +KSkey "Key Switching Key"
        +Pkey "Public Key(optional) : "
    }
    BinFHEContext --> RingGSWBTKey : creates
```

The BinFHE module supports three bootstrapping methods:

| Method | Description |
| --- | --- |
| AP | Ducas-Micciancio variant |
| GINX | Chillotti-Gama-Georgieva-Izabachene variant |
| LMKCDEY | Lee-Micciancio-Kim-Choi-Deryabin-Eom-Yoo variant |

Sources: [src/binfhe/include/binfhe-constants.h L115-L120](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhe-constants.h#L115-L120)

 [src/binfhe/lib/binfhecontext.cpp L279-L300](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L279-L300)

### 3.2 Setup and Key Generation

BinFHE context initialization can be done with predefined parameter sets:

```mermaid
flowchart TD

subgraph BinFHE_Setup_Process ["BinFHE Setup Process"]
end

GenContext["GenerateBinFHEContextSelect parameters & method"]
KeyGen["KeyGenGenerate secret key"]
BTKeyGen["BTKeyGenGenerate bootstrapping keys"]
Setup["Bootstrapping Ready"]

    GenContext --> KeyGen
    KeyGen --> BTKeyGen
    BTKeyGen --> Setup
```

The parameter sets are categorized by security level:

* TOY (for testing)
* MEDIUM
* STD128, STD192, STD256 (with variants for different security levels)

Sources: [src/binfhe/include/binfhe-constants.h L49-L96](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhe-constants.h#L49-L96)

 [src/binfhe/lib/binfhecontext.cpp L104-L173](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L104-L173)

### 3.3 Bootstrapping Operation

The actual bootstrapping operation is performed by the `Bootstrap` method:

```
LWECiphertext BinFHEContext::Bootstrap(ConstLWECiphertext& ct, bool extended) const
```

This function refreshes a binary ciphertext to enable further operations. BinFHE bootstrapping is particularly optimized for binary and small-modulus operations.

Sources: [src/binfhe/lib/binfhecontext.cpp L317-L321](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L317-L321)

### 3.4 Binary Gates with Bootstrapping

The BinFHE framework supports various binary gates through bootstrapping:

```mermaid
flowchart TD

subgraph BinFHE_Gates ["BinFHE Gates"]
end

CT1["Input CT 1"]
EvalBin["EvalBinGate"]
CT2["Input CT 2"]
Bootstrap["Bootstrap"]
Result["Result CT"]

    CT1 --> EvalBin
    CT2 --> EvalBin
    EvalBin --> Bootstrap
    Bootstrap --> Result
```

Supported gates include:

* Basic gates: AND, OR, NAND, NOR, XOR, XNOR
* Multi-input gates: AND3, OR3, AND4, OR4
* Special gates: MAJORITY, CMUX (controlled multiplexer)

Sources: [src/binfhe/include/binfhe-constants.h

126](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhe-constants.h#L126-L126)

 [src/binfhe/lib/binfhecontext.cpp L303-L315](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L303-L315)

## 4. Usage Examples

### 4.1 CKKS Bootstrapping Example

```
// Create crypto context
auto cc = CryptoContextFactory<DCRTPoly>::genCryptoContextCKKS(...);

// Enable features
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);
cc->Enable(ADVANCEDSHE);
cc->Enable(FHE); // Enable bootstrapping capability

// Generate keys
auto keys = cc->KeyGen();
cc->EvalMultKeyGen(keys.secretKey);
cc->EvalBootstrapSetup({1, 1}, {32, 32});
cc->EvalBootstrapKeyGen(keys.secretKey, 32);

// Create and encrypt data
std::vector<std::complex<double>> input = {...};
auto plaintext = cc->MakeCKKSPackedPlaintext(input);
auto ciphertext = cc->Encrypt(keys.publicKey, plaintext);

// Perform operations that increase noise
// ... 

// Perform bootstrapping to refresh ciphertext
auto refreshedCT = cc->EvalBootstrap(ciphertext);
```

### 4.2 BinFHE Bootstrapping Example

```
// Create BinFHE context
auto cc = BinFHEContext();
cc.GenerateBinFHEContext(STD128, GINX);

// Generate keys
auto sk = cc.KeyGen();
cc.BTKeyGen(sk);

// Encrypt data
auto ct1 = cc.Encrypt(sk, 1);
auto ct2 = cc.Encrypt(sk, 0);

// Perform binary gate operation (includes bootstrapping)
auto ctResult = cc.EvalBinGate(AND, ct1, ct2);

// Explicit bootstrapping if needed
auto refreshedCT = cc.Bootstrap(ctResult);
```

## 5. Performance Considerations

### 5.1 CKKS Bootstrapping Performance

CKKS bootstrapping performance depends on several factors:

| Factor | Impact |
| --- | --- |
| Ring Dimension | Higher dimensions increase security but slow down bootstrapping |
| Number of Slots | More slots allow more data to be processed but increase runtime |
| Scaling Factor | Affects precision and the depth of computation possible |
| Level Budget | Higher budgets improve precision but increase runtime |

### 5.2 BinFHE Bootstrapping Performance

BinFHE bootstrapping performance considerations:

| Factor | Impact |
| --- | --- |
| Security Parameter | Higher security parameters increase runtime |
| Bootstrapping Method | GINX is typically faster than AP; LMKCDEY offers different tradeoffs |
| Number of Gates | Complex circuits require more bootstrapping operations |

### 5.3 Optimization Techniques

OpenFHE implements several optimization techniques for bootstrapping:

1. **CKKS Optimizations**:

* Precomputation of transformation matrices
* Sparse linear transforms for large dimensions
* Double-angle formula iterations for improved precision
* Iterative bootstrapping for enhanced precision
2. **BinFHE Optimizations**:

* Time optimization for dynamic bootstrapping
* Parameter set selection based on security requirements
* Specialized variants for multi-input gates

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L366-L411](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L366-L411)

 [src/binfhe/lib/binfhecontext.cpp L286-L300](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L286-L300)

## 6. Summary

Bootstrapping in OpenFHE enables fully homomorphic encryption by allowing unlimited computation depth on encrypted data. The library provides two main implementations:

1. **CKKS Bootstrapping**: For real/complex number arithmetic, enabling advanced applications like privacy-preserving machine learning
2. **BinFHE Bootstrapping**: For boolean operations, enabling privacy-preserving boolean circuits and logical computations

Both implementations offer various parameter settings and optimization techniques to balance performance, security, and precision based on application requirements.