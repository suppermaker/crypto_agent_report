# Leveled SHE Operations

> **Relevant source files**
> * [src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)
> * [src/pke/include/schemebase/base-leveledshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-leveledshe.h)
> * [src/pke/include/schemebase/base-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-parametergeneration.h)
> * [src/pke/include/schemerns/rns-leveledshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemerns/rns-leveledshe.h)
> * [src/pke/include/schemerns/rns-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemerns/rns-parametergeneration.h)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp)
> * [src/pke/lib/schemebase/base-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-leveledshe.cpp)
> * [src/pke/lib/schemerns/rns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-leveledshe.cpp)

## Purpose and Scope

This page documents the Leveled Somewhat Homomorphic Encryption (SHE) operations in OpenFHE. Leveled SHE supports a limited number of homomorphic operations on encrypted data before noise growth makes decryption impossible. Unlike fully homomorphic encryption (covered in [Bootstrapping](/openfheorg/openfhe-development/4.1-bootstrapping)), Leveled SHE has a predetermined limit on circuit depth, particularly for multiplication operations.

This documentation covers the homomorphic operations (addition, multiplication, rotation, etc.), noise management mechanisms, and level reduction techniques implemented across different encryption schemes in OpenFHE.

## Architecture Overview

Leveled SHE operations in OpenFHE follow a hierarchical class structure that enables scheme-specific implementations while sharing common functionality.

```mermaid
classDiagram
    class LeveledSHEBase {
        +EvalAdd()
        +EvalSub()
        +EvalMult()
        +EvalNegate()
        +EvalSquare()
        +Relinearize()
        +ModReduce()
        +LevelReduce()
    }
    class LeveledSHERNS {
        +EvalAddMutable()
        +EvalMultMutable()
        +ModReduceInternalInPlace()
        +LevelReduceInternalInPlace()
        +AdjustLevelsAndDepth()
    }
    class LeveledSHEBFVRNS {
        +EvalMultCore()
        +FindLevelsToDrop()
        +RelinearizeCore()
    }
    class LeveledSHEBGVRNS {
        +ModReduceInternalInPlace()
        +LevelReduceInternalInPlace()
        +AdjustLevelsAndDepthInPlace()
    }
    class LeveledSHECKKSRNS {
        +EvalMultCoreInPlace()
        +ModReduceInternalInPlace()
        +LevelReduceInternalInPlace()
    }
    LeveledSHEBase -- LeveledSHERNS
    LeveledSHERNS -- LeveledSHEBFVRNS
    LeveledSHERNS -- LeveledSHEBGVRNS
    LeveledSHERNS -- LeveledSHECKKSRNS
```

Sources:

* [src/pke/include/schemebase/base-leveledshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-leveledshe.h)
* [src/pke/include/schemerns/rns-leveledshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemerns/rns-leveledshe.h)
* [src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h)
* [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)
* [src/pke/lib/schemebase/base-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-leveledshe.cpp)

## Core Homomorphic Operations

OpenFHE's Leveled SHE provides a comprehensive set of homomorphic operations that allow computations on encrypted data. Each operation is implemented with considerations for noise growth, computational efficiency, and ciphertext structure.

### Homomorphic Addition and Subtraction

The Leveled SHE framework supports addition and subtraction between:

* Two ciphertexts
* A ciphertext and a plaintext
* A ciphertext and a constant

```mermaid
flowchart TD

subgraph Homomorphic_AdditionSubtraction_Operations ["Homomorphic Addition/Subtraction Operations"]
end

C1["Ciphertext 1"]
Add["EvalAdd/EvalSub"]
C2["Ciphertext 2"]
Result["Result Ciphertext"]
CP1["Ciphertext"]
AddP["EvalAdd/EvalSub"]
ResultP["Result Ciphertext"]
CP2["Ciphertext"]
AddC["EvalAdd/EvalSub(with constant)"]
Const["Constant Value"]
ResultC["Result Ciphertext"]

    C1 --> Add
    C2 --> Add
    Add --> Result
    CP1 --> AddP
    P1 --> AddP
    AddP --> ResultP
    CP2 --> AddC
    Const --> AddC
    AddC --> ResultC
```

Addition and subtraction operations are implemented with specific adjustments for different schemes:

1. **BFV Scheme**: Uses scaled addition that incorporates the plaintext modulus [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L47-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L47-L87)
2. **Standard Implementation**:

* `EvalAdd` creates a copy of the first ciphertext and calls `EvalAddInPlace`
* `EvalAddInPlace` adds elements component-wise
* `EvalSub` and `EvalSubInPlace` work similarly with subtraction operations

```
// Example implementation (simplified) from base-leveledshe.cpp
void EvalAddInPlace(Ciphertext<Element>& ciphertext, ConstPlaintext plaintext) const {
    std::vector<Element>& cv = ciphertext->GetElements();
    Element pt = plaintext->GetElement<Element>();
    pt.SetFormat(cv[0].GetFormat());
    cv[0] += pt;  // Add plaintext to first ciphertext component
}
```

Sources:

* [src/pke/lib/schemebase/base-leveledshe.cpp L44-L128](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-leveledshe.cpp#L44-L128)
* [src/pke/lib/schemerns/rns-leveledshe.cpp L43-L179](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-leveledshe.cpp#L43-L179)
* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L47-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L47-L87)

### Homomorphic Multiplication

Multiplication is more complex than addition as it significantly increases noise and changes the structure of ciphertexts. The framework provides various multiplication operations:

* Multiplication between two ciphertexts
* Multiplication of a ciphertext by a plaintext
* Squaring of a ciphertext
* Multiplication by constants or monomials

```mermaid
flowchart TD

subgraph Homomorphic_Multiplication_Flow ["Homomorphic Multiplication Flow"]
end

C1["Ciphertext 1"]
AdM["Adjust Levels(if necessary)"]
C2["Ciphertext 2"]
Mult["Perform Multiplication(EvalMultCore)"]
Relin["Relinearize(if evaluation key provided)"]
ModR["ModReduce(control noise growth)"]
Result["Result Ciphertext"]

    C1 --> AdM
    C2 --> AdM
    AdM --> Mult
    Mult --> Relin
    Relin --> ModR
    ModR --> Result
```

Key aspects of homomorphic multiplication:

1. **Level Adjustment**: Before multiplication, ciphertexts may need level adjustment to ensure compatibility [src/pke/lib/schemerns/rns-leveledshe.cpp L499-L507](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-leveledshe.cpp#L499-L507)
2. **Scheme-Specific Implementation**:

* BFV uses high-precision scaling techniques with RNS (Residue Number System) [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L182-L426](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L182-L426)
* BGV employs modular arithmetic with noise management [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L69-L77](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L69-L77)
* CKKS handles approximate arithmetic with scaling [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h

158](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h#L158-L158)
3. **Relinearization**: After multiplication, ciphertexts typically grow in size (more elements). Relinearization uses key-switching techniques to reduce the size back to two elements [src/pke/lib/schemebase/base-leveledshe.cpp L201-L219](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-leveledshe.cpp#L201-L219)

Sources:

* [src/pke/lib/schemebase/base-leveledshe.cpp L180-L219](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-leveledshe.cpp#L180-L219)
* [src/pke/lib/schemerns/rns-leveledshe.cpp L185-L244](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-leveledshe.cpp#L185-L244)
* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L182-L721](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L182-L721)

### Automorphism Operations

Automorphism operations are crucial for homomorphic rotation and permutation of encrypted data. These operations enable efficient computation on encrypted vectors or matrices.

```mermaid
flowchart TD

subgraph Homomorphic_Automorphism_Process ["Homomorphic Automorphism Process"]
end

Ct["Input Ciphertext"]
Find["Find Automorphism Index"]
Apply["Apply AutomorphismTransform"]
KeyS["Key Switching"]
Result["Result Ciphertext"]

    Ct --> Find
    Find --> Apply
    Apply --> KeyS
    KeyS --> Result
```

Key components:

1. **EvalAutomorphismKeyGen**: Generates special evaluation keys for automorphism operations.
2. **EvalAutomorphism**: Applies the automorphism transformation and key switching to maintain proper encryption.
3. **EvalAtIndex**: Higher-level function that applies automorphism for a specific rotation index (simpler interface for users).
4. **FindAutomorphismIndex**: Converts the user's logical index to the actual automorphism index based on the cyclotomic ring structure.

```
// Example (simplified) from base-leveledshe.cpp
Ciphertext<Element> EvalAutomorphism(ConstCiphertext<Element> ciphertext, usint i,
                                     const std::map<usint, EvalKey<Element>>& evalKeyMap) const {
    usint N = ciphertext->GetElements()[0].GetRingDimension();
    std::vector<usint> vec(N);
    PrecomputeAutoMap(N, i, &vec);  // Precompute permutation mapping
    
    auto result = ciphertext->Clone();
    // Apply key switching using the evaluation key
    algo->KeySwitchInPlace(result, evalKeyMap.at(i));
    
    // Apply automorphism transform
    std::vector<Element>& rcv = result->GetElements();
    rcv[0] = rcv[0].AutomorphismTransform(i, vec);
    rcv[1] = rcv[1].AutomorphismTransform(i, vec);
    
    return result;
}
```

Sources:

* [src/pke/lib/schemebase/base-leveledshe.cpp L378-L522](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-leveledshe.cpp#L378-L522)
* [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L255-L258](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L255-L258)

## Noise Management and Level Operations

A critical aspect of Leveled SHE is managing the noise growth that occurs during homomorphic operations, particularly multiplication. OpenFHE employs several techniques to control noise growth and optimize performance.

### ModReduce Operation

ModReduce reduces the noise magnitude by scaling down the ciphertext using modulus switching, which drops the least significant prime in the RNS representation.

```mermaid
flowchart TD

subgraph ModReduce_Operation ["ModReduce Operation"]
end

Ct["Ciphertext withnoise level n"]
ModR["ModReduce(Drop towers/moduli)"]
Adj["Adjust scaling factors"]
Result["Ciphertext withreduced noise"]
Note["Reduces noise at thecost of precision"]

    Ct --> ModR
    ModR --> Adj
    Adj --> Result
```

Implementation details:

* BGV implementation: [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L45-L77](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L45-L77)
* RNS base implementation: [src/pke/lib/schemerns/rns-leveledshe.cpp L334-L346](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-leveledshe.cpp#L334-L346)

### LevelReduce Operation

LevelReduce is primarily used to lower the precision of ciphertexts by dropping the least significant RNS components without rescaling.

```mermaid
flowchart TD

subgraph LevelReduce_Operation ["LevelReduce Operation"]
end

Ct["Full-precisionCiphertext"]
LvlR["LevelReduce(Drop RNS towers)"]
Update["Update levelmetadata"]
Result["Lower-precisionCiphertext"]
Note["Reduces size withoutchanging plaintext value"]

    Ct --> LvlR
    LvlR --> Update
    Update --> Result
```

Implementation details:

* Base implementation in [src/pke/lib/schemerns/rns-leveledshe.cpp L354-L372](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-leveledshe.cpp#L354-L372)
* BGV specific implementation in [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L79-L85](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L79-L85)

### Level Adjustment Mechanisms

Before performing operations between ciphertexts, their levels and depths may need to be aligned. This is handled through adjustment functions:

```mermaid
flowchart TD

subgraph Level_Adjustment_Mechanisms ["Level Adjustment Mechanisms"]
end

Ct1["Ciphertext 1(Level L1, Depth D1)"]
Check["Check level/depthcompatibility"]
Ct2["Ciphertext 2(Level L2, Depth D2)"]
Decision["Are levelscompatible?"]
Op["Perform Operation"]
Adjust["Adjust levels usingModReduce or LevelReduce"]
Result["Result withproper level/depth"]

    Ct1 --> Check
    Ct2 --> Check
    Check --> Decision
    Decision --> Op
    Decision --> Adjust
    Adjust --> Op
    Op --> Result
```

Key adjustment functions:

* `AdjustLevelsInPlace`: Aligns the number of RNS towers between ciphertexts [src/pke/lib/schemerns/rns-leveledshe.cpp L410-L420](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-leveledshe.cpp#L410-L420)
* `AdjustLevelsAndDepthInPlace`: Aligns both level and noise scale degree (BGV implementation) [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L87-L228](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L87-L228)
* `AdjustForAddOrSubInPlace`: Prepares ciphertexts for addition/subtraction [src/pke/lib/schemerns/rns-leveledshe.cpp L422-L497](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-leveledshe.cpp#L422-L497)
* `AdjustForMultInPlace`: Prepares ciphertexts for multiplication [src/pke/lib/schemerns/rns-leveledshe.cpp L499-L508](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-leveledshe.cpp#L499-L508)

Sources:

* [src/pke/lib/schemerns/rns-leveledshe.cpp L334-L508](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-leveledshe.cpp#L334-L508)
* [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L45-L228](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L45-L228)

## Scheme-Specific Implementations

The Leveled SHE framework in OpenFHE adapts its operations to the specific characteristics of each encryption scheme. Here's a comparison of key implementation differences:

### BFV Implementation

BFV (Brakerski/Fan-Vercauteren) is designed for integer arithmetic and uses scaling techniques to handle plaintext operations.

Key features:

* Uses `TimesQovert` operation for plaintext arithmetic [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp

62](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L62-L62)
* Employs multiple multiplication techniques: BEHZ, HPS, HPSPOVERQ, HPSPOVERQLEVELED [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L210-L313](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L210-L313)
* Includes a `FindLevelsToDrop` function that optimally determines how many levels to drop based on noise analysis [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L89-L180](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L89-L180)

### BGV Implementation

BGV (Brakerski-Gentry-Vaikuntanathan) is an integer-based scheme that employs modulus switching for noise management.

Key features:

* Implements specific `ModReduceInternalInPlace` that handles BGV's modular arithmetic requirements [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L45-L77](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L45-L77)
* Uses scaling factor tracking with `SetScalingFactorInt` for maintaining exact arithmetic [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L71-L75](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L71-L75)
* Implements complex level adjustment logic specific to BGV's noise characteristics [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L87-L228](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L87-L228)

### CKKS Implementation

CKKS (Cheon-Kim-Kim-Song) enables approximate arithmetic on real and complex numbers, with distinct scaling considerations.

Key features:

* Supports operations with floating-point constants (addition, subtraction, multiplication) [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h L67-L111](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h#L67-L111)
* Maintains scaling factors to track precision through operations
* Includes specialized functions for maintaining appropriate precision during operations

```mermaid
flowchart TD

subgraph Scheme_Comparison_by_Operation_Type ["Scheme Comparison by Operation Type"]
end

BFV["BFV Scheme(Exact Integer)"]
IntOps["TimesQovertScaleAndRound"]
BGV["BGV Scheme(Modular Integer)"]
ModOps["ModReducewith t-scaling"]
CKKS["CKKS Scheme(Approximate)"]
RealOps["Double operationsApproximate scaling"]

    BFV --> IntOps
    BGV --> ModOps
    CKKS --> RealOps
```

Sources:

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
* [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp)
* [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)

## Parameter Selection and Noise Analysis

Proper parameter selection is essential for effective Leveled SHE operations. The library includes parameter generation classes that analyze circuit requirements and determine optimal parameters.

### Parameter Generation Process

```mermaid
flowchart TD

subgraph Parameter_Generation_for_Leveled_SHE ["Parameter Generation for Leveled SHE"]
end

Start["User Requirements- Multiplicative depth- Security level- Precision needed"]
Analyze["Analyze CircuitRequirements"]
ComputeNoise["Compute NoiseEstimates"]
DetermineParams["Determine Parameter Values- Ring dimension- Modulus chain- Scaling factors"]
GenContext["Generate CryptoContextwith Parameters"]

    Start --> Analyze
    Analyze --> ComputeNoise
    ComputeNoise --> DetermineParams
    DetermineParams --> GenContext
```

Key parameter considerations:

* **Ring Dimension**: Determines security level and computational overhead
* **Modulus Chain**: Controls precision and number of levels available for operations
* **Plaintext Modulus**: Affects precision and correctness (BFV/BGV)
* **Scaling Factor**: Affects precision in CKKS operations

For BGV specifically, the noise estimates include:

* Fresh encryption noise
* Key switching noise
* Modulus switching noise
* Noise growth per level

These are calculated in [src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h L59-L77](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h#L59-L77)

Sources:

* [src/pke/include/schemebase/base-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-parametergeneration.h)
* [src/pke/include/schemerns/rns-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemerns/rns-parametergeneration.h)
* [src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-parametergeneration.h)

## Usage Guidelines

When working with Leveled SHE operations, consider the following guidelines:

1. **Operation Planning**: Plan your computation circuit to minimize multiplicative depth, as multiplication operations cause the most noise growth.
2. **Level Management**: Use the appropriate level reduction operations:

* Use `ModReduce` when you need to reduce noise after multiplications
* Use `LevelReduce` when you want to reduce ciphertext size without affecting the encrypted value
3. **Scheme Selection**:

* For exact integer arithmetic: Use BFV or BGV
* For approximate real/complex arithmetic: Use CKKS
* When bootstrapping is needed: Use BGV or CKKS with bootstrapping enabled
4. **Performance Optimization**:

* Use the mutable variants of operations (`EvalAddMutable`, `EvalMultMutable`) when possible, as they can reuse memory and optimize level adjustments
* Consider using batch encoding to perform SIMD-like operations on vectors of data
5. **Parameter Selection**:

* Ensure sufficient multiplicative depth is allocated for your computation
* Balance security, performance, and precision requirements