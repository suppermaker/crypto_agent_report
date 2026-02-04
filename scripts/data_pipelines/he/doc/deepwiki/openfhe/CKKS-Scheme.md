# CKKS Scheme

> **Relevant source files**
> * [docs/sphinx_rsts/intro/quickstart.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst)
> * [docs/sphinx_rsts/intro/using_the_library.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/using_the_library.rst)
> * [docs/sphinx_rsts/modules/binfhe.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/binfhe.rst)
> * [docs/sphinx_rsts/modules/pke/pke_keyswitch.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_keyswitch.rst)
> * [docs/sphinx_rsts/modules/pke/pke_scheme.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_scheme.rst)
> * [src/pke/examples/README.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md)
> * [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/encoding/ckkspackedencoding.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp)
> * [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)

## Purpose and Scope

This document describes the Cheon-Kim-Kim-Song (CKKS) scheme implementation in OpenFHE. CKKS is a homomorphic encryption scheme designed for approximate arithmetic on encrypted real numbers. Unlike the BGV and BFV schemes which provide exact computations on integers, CKKS enables operations on real or complex numbers with controlled precision loss. For information about integer-based homomorphic encryption schemes, see [BGV Scheme](/openfheorg/openfhe-development/3.1-bgv-scheme) and [BFV Scheme](/openfheorg/openfhe-development/3.2-bfv-scheme).

## CKKS Overview

The CKKS scheme allows for efficient homomorphic operations on encrypted real and complex numbers. It introduces the concept of "approximate" homomorphic encryption, where small amounts of error are introduced during computations—similar to floating-point arithmetic in traditional computing.

### Core Features

* **Approximate Arithmetic**: Operations on real/complex numbers with controllable precision
* **Efficient Packing**: Multiple values packed into a single ciphertext (SIMD-like operations)
* **Scaling Management**: Various strategies for managing the scaling factor
* **Bootstrapping Support**: Enables unlimited depth circuits through refreshing ciphertexts

### Scheme Position in OpenFHE

```mermaid
flowchart TD

subgraph CKKS_Applications ["CKKS Applications"]
end

subgraph OpenFHE_Encryption_Schemes ["OpenFHE Encryption Schemes"]
end

BGV["BGV Scheme(Exact Integer Arithmetic)"]
BFV["BFV Scheme(Exact Integer Arithmetic)"]
CKKS["CKKS Scheme(Approximate Real Number Arithmetic)"]
FHEW["Binary FHE(Boolean Operations)"]
ML["Machine Learning"]
SP["Signal Processing"]
FA["Financial Analytics"]

    CKKS --> ML
    CKKS --> SP
    CKKS --> FA
```

Sources: [docs/sphinx_rsts/modules/pke/pke_scheme.rst L1-L21](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_scheme.rst#L1-L21)

## Encoding Process

The CKKS scheme encodes vectors of complex numbers into polynomials that can be encrypted, and later decodes them back after homomorphic operations. This process involves discrete Fourier transforms and scaling to manage precision.

```mermaid
flowchart TD

subgraph Decryption ["Decryption"]
end

subgraph Encryption ["Encryption"]
end

Input["Input Vector(Complex Numbers)"]
DFT["Discrete FourierTransform"]
Scale["Scale byScaling Factor"]
Round["Round toNearest Integer"]
Poly["Polynomial inRing R_q"]
Encrypt["Encrypt()"]
CT["CKKS Ciphertext"]
Decrypt["Decrypt()"]
DecodedPoly["Polynomial"]
InvScale["Inverse Scaling"]
InvDFT["Inverse DFT"]
Output["Output Vector(Complex Numbers)"]

    Input --> DFT
    DFT --> Scale
    Scale --> Round
    Round --> Poly
    Poly --> Encrypt
    Encrypt --> CT
    CT --> Decrypt
    Decrypt --> DecodedPoly
    DecodedPoly --> InvScale
    InvScale --> InvDFT
    InvDFT --> Output
```

Sources: [src/pke/lib/encoding/ckkspackedencoding.cpp L125-L424](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/encoding/ckkspackedencoding.cpp#L125-L424)

## Scaling Techniques

CKKS provides multiple scaling techniques to manage the growth of errors during homomorphic operations:

| Technique | Description | Use Case |
| --- | --- | --- |
| FIXEDMANUAL | Fixed scaling factor with manual rescaling | Fine-grained control over operations |
| FIXEDAUTO | Fixed scaling factor with automatic rescaling | Simpler usage with good performance |
| FLEXIBLEAUTO | Flexible scaling factors that adapt to computation | Better precision in deep circuits |
| FLEXIBLEAUTOEXT | Extended version of FLEXIBLEAUTO | Maximum precision for complex computations |

Sources: [src/pke/examples/README.md L137-L138](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L137-L138)

 [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp L176-L204](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L176-L204)

## Key Components

### CKKSPackedEncoding

This class handles the encoding and decoding of vectors of complex numbers into polynomials suitable for encryption with CKKS.

```mermaid
classDiagram
    class PlaintextImpl {
        +GetEncodingType()
        +GetScalingFactor()
    }
    class CKKSPackedEncoding {
        -vector<complex<double>> values
        -int slots
        -double scalingFactor
        -bool isEncoded
        -int noiseScaleDeg
        +Encode() : bool
        +Decode() : bool
        +GetValues() : vector<complex<double>>
        +SetValues(values) : void
        +GetSlots() : int
        +GetScalingFactor() : double
    }
    PlaintextImpl -- CKKSPackedEncoding
```

Sources: [src/pke/lib/encoding/ckkspackedencoding.cpp L1-L424](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/encoding/ckkspackedencoding.cpp#L1-L424)

### Leveled SHE Operations

CKKS supports basic homomorphic operations through the `LeveledSHECKKSRNS` class, which implements addition, multiplication, and rotation operations on encrypted data.

```mermaid
flowchart TD

subgraph LeveledSHECKKSRNS_Operations ["LeveledSHECKKSRNS Operations"]
end

CC["CryptoContext"]
LSHE["LeveledSHECKKSRNS"]
EvalAdd["EvalAdd()"]
EvalMult["EvalMult()"]
EvalRotate["EvalRotate()"]
ModReduce["ModReduceInternal()"]
LevelReduce["LevelReduceInternal()"]

    CC --> LSHE
    LSHE --> EvalAdd
    LSHE --> EvalMult
    LSHE --> EvalRotate
    LSHE --> ModReduce
    LSHE --> LevelReduce
```

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L46-L130](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L46-L130)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L433-L491](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L433-L491)

## Bootstrapping in CKKS

Bootstrapping is a critical technique in CKKS that enables unlimited depth computations by refreshing ciphertexts when they accumulate too much noise.

```mermaid
flowchart TD

subgraph FHECKKSRNS_Class_Methods ["FHECKKSRNS Class Methods"]
end

subgraph Bootstrapping_Flow ["Bootstrapping Flow"]
end

EvalSetup["EvalBootstrapSetup()"]
Bootstrap["EvalBootstrap()"]
KeyGen["EvalBootstrapKeyGen()"]
Precompute["EvalBootstrapPrecompute()"]
Input["Input Ciphertext(High Noise)"]
ModRaise["Modulus Raising"]
CoeffToSlot["Coefficients-to-Slots Transform"]
ApproxMod["Approximate Modular Reduction"]
Chebyshev["Chebyshev Approximation"]
SlotToCoeff["Slots-to-Coefficients Transform"]
Output["Output Ciphertext(Refreshed, Low Noise)"]

    EvalSetup --> Bootstrap
    KeyGen --> Bootstrap
    Precompute --> Bootstrap
    Input --> ModRaise
    ModRaise --> CoeffToSlot
    CoeffToSlot --> ApproxMod
    ApproxMod --> Chebyshev
    Chebyshev --> SlotToCoeff
    SlotToCoeff --> Output
```

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L61-L338](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L61-L338)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L339-L411](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L339-L411)

## Parameter Selection Guide

Setting appropriate parameters is crucial for the CKKS scheme to achieve the desired security, precision, and performance.

| Parameter | Description | Impact |
| --- | --- | --- |
| ringDimension | Polynomial ring dimension (power of 2) | Affects security level and maximum number of slots |
| multiplicativeDepth | Maximum circuit depth before bootstrapping | Determines the number of moduli in the RNS chain |
| scalingModSize | Bit size of scaling factors | Controls precision vs. performance trade-off |
| batchSize | Number of slots/values in a packed ciphertext | Maximum number of values processed in parallel |
| securityLevel | Target security level (e.g., HEStd_128_classic) | Constrains other parameters to meet security requirements |
| keySwitchTechnique | Method for key switching (BV or HYBRID) | Affects performance and memory usage |

Sources: [src/pke/examples/README.md L114-L185](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L114-L185)

## Implementation Classes

The CKKS scheme is implemented through several key classes in the OpenFHE library:

```mermaid
classDiagram
    class CryptoContextCKKSRNS {
        +GenCryptoContext()
        +Enable()
        +KeyGen()
        +MultKeyGen()
        +RotateKeyGen()
        +EvalBootstrapSetup()
        +EvalBootstrapKeyGen()
        +EvalBootstrap()
    }
    class CryptoParametersCKKSRNS {
        +GetRingDimension()
        +GetScalingTechnique()
        +GetScalingFactorReal()
        +GetElementParams()
    }
    class FHECKKSRNS {
        +EvalBootstrapSetup()
        +EvalBootstrapKeyGen()
        +EvalBootstrapPrecompute()
        +EvalBootstrap()
    }
    class LeveledSHECKKSRNS {
        +EvalAdd()
        +EvalMult()
        +EvalMultMany()
        +EvalRotate()
        +ModReduceInternalInPlace()
        +LevelReduceInternalInPlace()
    }
    CryptoContextCKKSRNS --> CryptoParametersCKKSRNS : uses
    CryptoContextCKKSRNS --> FHECKKSRNS : uses
    CryptoContextCKKSRNS --> LeveledSHECKKSRNS : uses
```

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L56-L339](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L56-L339)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L46-L512](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L46-L512)

## Usage Examples

Here are the primary examples showing how to use CKKS in OpenFHE:

1. **Simple Real Numbers**: Demonstrates basic operations (addition, multiplication, rotation) on vectors of real numbers.

* [src/pke/examples/simple-real-numbers.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/simple-real-numbers.cpp)
2. **Advanced Real Numbers**: Shows advanced capabilities like rescaling, different key-switching methods, etc.

* [src/pke/examples/advanced-real-numbers.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/advanced-real-numbers.cpp)
3. **CKKS Bootstrapping**: Demonstrates how to use bootstrapping to enable unlimited computation depth.

* [src/pke/examples/simple-ckks-bootstrapping.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/simple-ckks-bootstrapping.cpp)
* [src/pke/examples/advanced-ckks-bootstrapping.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/advanced-ckks-bootstrapping.cpp)
4. **Iterative Bootstrapping**: Shows how to improve precision with multiple bootstrap iterations.

* [src/pke/examples/iterative-ckks-bootstrapping.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/iterative-ckks-bootstrapping.cpp)
5. **Function Evaluation**: Demonstrates non-polynomial function approximation using Chebyshev polynomials.

* [src/pke/examples/function-evaluation.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/function-evaluation.cpp)

Sources: [src/pke/examples/README.md L132-L156](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L132-L156)

## Error Management in CKKS

Unlike exact schemes like BGV and BFV, CKKS introduces error by design. Understanding and managing this error is essential:

1. **Sources of error**:

* Initial encoding (rounding)
* Homomorphic operations (especially multiplication)
* Bootstrapping process
2. **Controlling precision**:

* Higher scaling factors increase precision but reduce the number of operations before overflow
* Larger ring dimensions reduce error growth
* Bootstrapping introduces significant error, which can be minimized with appropriate parameters
* Iterative bootstrapping can improve precision

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L84-L95](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L84-L95)

 [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp L402-L410](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp#L402-L410)

## Scaling Techniques Implementation

The CKKS implementation in OpenFHE offers several scaling techniques to manage precision:

```mermaid
flowchart TD

subgraph Implementation_Details ["Implementation Details"]
end

Encode["Encode() scales values by 2^p"]
Mult["EvalMult() may trigger rescaling"]
ModReduce["ModReduceInternal() decreases scaling"]
Root["Scaling Techniques"]
Fixed["Fixed Scaling"]
Flexible["Flexible Scaling"]
Manual["FIXEDMANUAL:User controls rescaling"]
Auto["FIXEDAUTO:Automatic rescaling at predetermined levels"]
FlexAuto["FLEXIBLEAUTO:Dynamic scaling based on actual values"]
FlexAutoExt["FLEXIBLEAUTOEXT:Extended precision with extra modulus"]

    Root --> Fixed
    Root --> Flexible
    Fixed --> Manual
    Fixed --> Auto
    Flexible --> FlexAuto
    Flexible --> FlexAutoExt
```

Sources: [src/pke/examples/README.md L137-L138](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L137-L138)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L85-L97](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L85-L97)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L106-L130](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L106-L130)

## Limitations and Constraints

* **CKKS Bootstrapping Requirements**:

* Currently only supported with the HYBRID key switching technique
* For 128-bit implementations, only FIXEDMANUAL and FIXEDAUTO scaling techniques are supported
* **Precision Trade-offs**:

* More precise computations require larger parameters (ring dimension, scaling factors)
* Bootstrapping introduces additional error, which can accumulate in deep computations
* There is an inherent trade-off between precision, performance, and supported circuit depth

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L67-L72](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L67-L72)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L345-L352](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L345-L352)