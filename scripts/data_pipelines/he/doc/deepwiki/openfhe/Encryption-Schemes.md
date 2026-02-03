# Encryption Schemes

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
> * [src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h)
> * [src/pke/include/schemebase/base-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-parametergeneration.h)
> * [src/pke/include/schemerns/rns-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemerns/rns-parametergeneration.h)
> * [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/encoding/ckkspackedencoding.cpp)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)

This page provides a comprehensive overview of the homomorphic encryption schemes implemented in the OpenFHE library. OpenFHE offers a versatile suite of homomorphic encryption schemes, each designed for different computational needs and security requirements. For general information about homomorphic encryption concepts, see [Overview](/openfheorg/openfhe-development/1-overview). For advanced features built on these schemes, see [Advanced Features](/openfheorg/openfhe-development/4-advanced-features).

## Scheme Overview

OpenFHE implements four main homomorphic encryption schemes:

1. **BFV** (Brakerski/Fan-Vercauteren): Optimized for integer arithmetic
2. **BGV** (Brakerski-Gentry-Vaikuntanathan): Optimized for integer arithmetic with different noise growth characteristics
3. **CKKS** (Cheon-Kim-Kim-Song): For approximate arithmetic on real/complex numbers
4. **BinFHE** (Binary FHE): Implementation of FHEW/TFHE schemes for boolean operations

Each scheme builds on a common foundation but provides specialized capabilities for different computational tasks.

```mermaid
flowchart TD

subgraph Scheme_Hierarchy ["Scheme Hierarchy"]
end

BaseScheme["Base Scheme (Abstract)"]
BaseRNS["Base RNS (Abstract)"]
BFVRNS["BFV RNS"]
BGVRNS["BGV RNS"]
CKKRNS["CKKS RNS"]
BFV_Leveled["BFV Leveled SHE"]
BGV_Leveled["BGV Leveled SHE"]
BGV_FHE["BGV FHE"]
CKKS_Leveled["CKKS Leveled SHE"]
CKKS_FHE["CKKS FHE"]
BinFHE["BinFHEContext"]
BooleanSchemes["FHEW/TFHE Schemes"]
SchemeSwitch["Scheme Switching"]

    BaseScheme --> BaseRNS
    BaseRNS --> BFVRNS
    BaseRNS --> BGVRNS
    BaseRNS --> CKKRNS
    BinFHE --> BooleanSchemes
    SchemeSwitch --> BinFHE
```

Sources: [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L33-L34](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L33-L34)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L32-L34](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L32-L34)

## Scheme Selection Guidance

| Scheme | Data Type | Operations | Key Feature | Primary Use Cases |
| --- | --- | --- | --- | --- |
| BFV | Integers | +, -, ×, rotate | Exact computation | Integer arithmetic applications |
| BGV | Integers | +, -, ×, rotate | Efficient bootstrapping | Integer arithmetic with deep circuits |
| CKKS | Real/Complex numbers | +, -, ×, rotate | Approximate computation | Machine learning, statistical analysis |
| BinFHE | Bits | Boolean gates | Fast boolean operations | Logical circuits, comparisons, lookup tables |

## Implementation Architecture

The encryption schemes in OpenFHE are implemented with a hierarchical architecture that promotes code reuse and optimization.

```mermaid
classDiagram
    class CryptoContext {
        +KeyGen()
        +Encrypt()
        +Decrypt()
        +EvalAdd()
        +EvalMult()
        +EvalRotate()
        +EvalBootstrap()
    }
    class Schemes {
        BFVRNS_SCHEME
        BGVRNS_SCHEME
        CKKSRNS_SCHEME
    }
    class ScalingTechniques {
        FIXEDMANUAL
        FIXEDAUTO
        FLEXIBLEAUTO
        FLEXIBLEAUTOEXT
    }
    class BinFHEContext {
        +GenerateBinFHEContext()
        +KeyGen()
        +BTKeyGen()
        +Encrypt()
        +Decrypt()
        +EvalBinGate()
        +Bootstrap()
    }
    class BootstrappingMethods {
        AP_DM
        GINX_CGGI
        LMKCDEY
    }
    CryptoContext --> Schemes : uses
    CryptoContext --> ScalingTechniques : configured with
    BinFHEContext --> BootstrappingMethods : uses
```

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp)

 [src/binfhe/lib/binfhecontext.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp)

## BFV Scheme (Integer Arithmetic)

The BFV scheme provides homomorphic operations on integers, with RNS (Residue Number System) optimizations for efficient computation.

### Key Features

* Supports exact integer arithmetic operations
* Uses RNS for efficient large-integer operations
* Various multiplication techniques for performance optimization
* No native bootstrapping (leveled homomorphic encryption)

### Implementation

BFV is implemented in the `BFVRNS` class, with specialized components for leveled operations, PRE (Proxy Re-Encryption), and multiparty computation.

```mermaid
flowchart TD

subgraph BFV_Operations ["BFV Operations"]
end

Encrypt["Encrypt(plaintext)"]
Ciphertext["Ciphertext"]
EvalAdd["EvalAdd(ct1, ct2)"]
EvalSub["EvalSub(ct1, ct2)"]
EvalMult["EvalMult(ct1, ct2)"]
EvalAddPlain["EvalAdd(ct, pt)"]
EvalMultPlain["EvalMult(ct, pt)"]
EvalRotate["EvalRotate(ct, k)"]
Decrypt["Decrypt(ct)"]

    Encrypt --> Ciphertext
    Ciphertext --> EvalAdd
    Ciphertext --> EvalSub
    Ciphertext --> EvalMult
    Ciphertext --> EvalAddPlain
    Ciphertext --> EvalMultPlain
    Ciphertext --> EvalRotate
    Ciphertext --> Decrypt
```

Sources: [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L46-L400](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L46-L400)

## BGV Scheme (Integer Arithmetic)

BGV is similar to BFV in that it operates on integers but has different noise growth characteristics that can be advantageous for certain applications.

### Key Features

* Integer arithmetic with efficient noise management
* Supports bootstrapping for fully homomorphic encryption
* Parameter generation based on noise estimates
* Can be optimized for different security levels

### Noise Estimates and Parameter Generation

BGV includes specialized noise estimation for parameter generation:

```
struct BGVNoiseEstimates {
    double Berr;                  // Error distribution bound
    double Bkey;                  // Key distribution bound
    double expansionFactor;       // Ring expansion factor
    double freshEncryptionNoise;  // Initial noise
    double keySwitchingNoise;     // Noise from key switching
    double modSwitchingNoise;     // Noise from modulus switching
    double noisePerLevel;         // Target noise per level
};
```

Sources: [src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h L59-L77](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h#L59-L77)

## CKKS Scheme (Approximate Arithmetic)

CKKS enables computation on real and complex numbers by using approximate arithmetic. It is particularly useful for machine learning and statistical applications.

### Key Features

* Supports approximate arithmetic on real/complex numbers
* Different scaling techniques for noise management
* Rotation operations for vector processing
* Bootstrapping support for deep circuits

### Scaling Techniques

CKKS implements multiple scaling techniques to manage precision:

1. **FIXEDMANUAL**: Manual scaling factor management
2. **FIXEDAUTO**: Automatic scaling with fixed scaling factors
3. **FLEXIBLEAUTO**: Flexible automatic scaling (64-bit only)
4. **FLEXIBLEAUTOEXT**: Extended flexible automatic scaling (64-bit only)

### Bootstrapping Process

CKKS implements bootstrapping to refresh noisy ciphertexts, enabling deep computational circuits:

```mermaid
sequenceDiagram
  participant User
  participant CC
  participant Bootstrap

  User->CC: EvalBootstrapSetup(levelBudget, dim1, slots)
  CC->Bootstrap: Setup parameters
  User->CC: EvalBootstrapKeyGen(privateKey, slots)
  CC->Bootstrap: Generate bootstrapping keys
  User->CC: EvalBootstrap(ciphertext)
  Bootstrap-->User: 1. ModReduce
```

CKKS can also perform iterative bootstrapping to achieve higher precision:

```
// For higher precision, numIterations can be set to 2
Ciphertext<DCRTPoly> refreshedCT = cc->EvalBootstrap(ciphertext, numIterations, precision);
```

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L62-L411](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L62-L411)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L46-L130](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L46-L130)

### CKKS Encoding

CKKS uses specialized encoding (`CKKSPackedEncoding`) to handle complex numbers:

```
// Convert complex vector to CKKS-encoded polynomial
std::vector<std::complex<double>> input = {...};
Plaintext plaintext = cc->MakeCKKSPackedPlaintext(input);
```

Sources: [src/pke/lib/encoding/ckkspackedencoding.cpp L46-L111](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/encoding/ckkspackedencoding.cpp#L46-L111)

## BinFHE Scheme (Boolean Operations)

BinFHE implements the FHEW/TFHE schemes for efficient boolean circuit evaluation. This component of OpenFHE is particularly useful for applications requiring bit-level operations.

### Key Features

* Fast boolean operations on encrypted bits
* Multiple bootstrapping methods
* Pre-defined parameter sets for various security levels
* Support for arbitrary function evaluation

### Parameter Sets

BinFHE offers pre-defined parameter sets for different security levels:

| Parameter Set | Security Level | Notes |
| --- | --- | --- |
| TOY | None (testing) | For development only |
| STD128 | 128-bit classical | Standard security |
| STD128_3 | 128-bit classical | For 3 binary inputs |
| STD128_4 | 128-bit classical | For 4 binary inputs |
| STD192Q | 192-bit quantum | Quantum-resistant |
| STD256Q | 256-bit quantum | Highest security |

### Bootstrapping Methods

BinFHE supports multiple bootstrapping techniques:

1. **AP (DM)**: Original FHEW method
2. **GINX (CGGI)**: TFHE-compatible method
3. **LMKCDEY**: Optimized method for certain applications

```mermaid
flowchart TD

subgraph BinFHE_Framework ["BinFHE Framework"]
end

subgraph Boolean_Gates ["Boolean Gates"]
end

AND["AND"]
Init["GenerateBinFHEContext(PARAMSET, METHOD)"]
KeyGen["KeyGen()"]
BTKeyGen["BTKeyGen(sk)"]
Encrypt["Encrypt(sk, bit)"]
EvalGate["EvalBinGate(GATE, ct1, ct2)"]
OR["OR"]
NAND["NAND"]
NOR["NOR"]
XOR["XOR"]
XNOR["XNOR"]
EvalFunc["EvalFunc(ct, LUT)"]
Decrypt["Decrypt(sk, ct)"]

    Init --> KeyGen
    KeyGen --> BTKeyGen
    BTKeyGen --> Encrypt
    Encrypt --> EvalGate
    EvalGate --> AND
    EvalGate --> OR
    EvalGate --> NAND
    EvalGate --> NOR
    EvalGate --> XOR
    EvalGate --> XNOR
    EvalGate --> EvalFunc
    EvalGate --> Decrypt
    EvalFunc --> Decrypt
```

### Usage Example

```
// Create BinFHE context with standard security
auto cc = BinFHEContext();
cc.GenerateBinFHEContext(STD128, GINX);

// Generate keys
auto sk = cc.KeyGen();
cc.BTKeyGen(sk);

// Encrypt bits
auto ct1 = cc.Encrypt(sk, 1);
auto ct2 = cc.Encrypt(sk, 0);

// Evaluate AND gate
auto ctAND = cc.EvalBinGate(AND, ct1, ct2);

// Decrypt result
LWEPlaintext result;
cc.Decrypt(sk, ctAND, &result);
```

Sources: [src/binfhe/lib/binfhecontext.cpp L42-L102](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L42-L102)

 [src/binfhe/include/binfhecontext.h L80-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhecontext.h#L80-L191)

 [src/binfhe/include/binfhe-constants.h L49-L96](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhe-constants.h#L49-L96)

## Scheme Switching

OpenFHE supports switching between CKKS and BinFHE schemes, allowing for hybrid computations that leverage the strengths of both schemes.

### Key Applications

* Convert approximate values to bits for comparisons
* Apply boolean functions to real number computations
* Combine machine learning (CKKS) with logical decisions (BinFHE)

This capability enhances the expressiveness of homomorphic computations, enabling more complex applications that require both arithmetic and boolean operations.

## Security Considerations

Selecting appropriate parameters for each scheme is crucial for security. The key factors to consider are:

1. **Ring Dimension** (`n`): Higher provides more security but reduces performance
2. **Ciphertext Modulus** (`q`): Affects noise growth and computational depth
3. **Error Distribution** (`σ`): Standard deviation of error distribution
4. **Secret Key Distribution**: Affects security and noise growth

OpenFHE provides parameter generation functions that automatically select secure parameters based on desired security levels and computational capabilities.

## Parameter Selection

Each scheme has dedicated parameter generation classes:

* `ParameterGenerationBFVRNS`
* `ParameterGenerationBGVRNS`
* `ParameterGenerationCKKSRNS`
* Pre-defined sets for `BinFHEContext`

For advanced users who understand FHE parameter selection, manual parameter configuration is also supported.

Sources: [src/pke/include/schemerns/rns-parametergeneration.h L46-L90](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemerns/rns-parametergeneration.h#L46-L90)

 [src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h L78-L134](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h#L78-L134)