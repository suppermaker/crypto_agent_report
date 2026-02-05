# CKKS Scheme - Approximate Arithmetic

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
> * [src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-fhe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)
> * [src/pke/include/schemerns/rns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h)
> * [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/lib/schemerns/rns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp)
> * [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)

## Purpose and Scope

This document describes the **CKKS (Cheon-Kim-Kim-Song)** scheme implementation in OpenFHE, which provides homomorphic encryption for **approximate arithmetic** on real and complex numbers. CKKS is designed for applications requiring floating-point computations on encrypted data, such as machine learning inference, signal processing, and statistical analysis.

**Scope**: This page covers CKKS-specific encoding, scaling techniques, leveled operations, and parameter configuration. For bootstrapping details, see [CKKS Bootstrapping](/pfsongzw/openfhe-development/4.3-ckks-bootstrapping). For basic homomorphic operations shared across schemes, see [Leveled Homomorphic Operations](/pfsongzw/openfhe-development/8-leveled-homomorphic-operations). For parameter generation and security settings, see [Parameter System](/pfsongzw/openfhe-development/3-parameter-system).

---

## Overview

CKKS differs from exact arithmetic schemes (BFV, BGV) by encoding real or complex numbers with a **scaling factor** that controls precision. This enables efficient computation on encrypted floating-point data at the cost of introducing controlled approximation error.

### Key Characteristics

| Feature | Description |
| --- | --- |
| **Data Type** | Real numbers (`double`) or complex numbers (`std::complex<double>`) |
| **Arithmetic** | Approximate (controlled rounding errors) |
| **Encoding** | FFT-based packing into polynomial slots |
| **Scaling** | Multiple techniques: FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT |
| **Bootstrapping** | Supported via approximate modular reduction |
| **Key Switching** | HYBRID required for bootstrapping; BV also supported |
| **Primary Use Cases** | ML inference, signal processing, statistical analysis |

### When to Use CKKS

* **Use CKKS when**: Working with real/complex numbers, accepting small approximation errors, requiring many arithmetic operations
* **Use BFV/BGV when**: Exact integer arithmetic is required (e.g., database queries, voting systems)

**Sources**: [src/pke/examples/README.md L1-L207](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L1-L207)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L1-L48](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L1-L48)

---

## Architecture and Core Classes

The CKKS implementation is organized into several specialized classes that handle different aspects of the scheme.

### Class Hierarchy

```mermaid
flowchart TD

SchemeBase["SchemeBase(Abstract Interface)"]
FHERNS["FHERNS(RNS-specific FHE)"]
FHECKKSRNS["FHECKKSRNS(CKKS Bootstrap & Advanced)"]
LeveledSHERNS["LeveledSHERNS(RNS Leveled Operations)"]
LeveledSHECKKSRNS["LeveledSHECKKSRNS(CKKS Leveled Operations)"]
CKKSPackedEncoding["CKKSPackedEncoding(FFT-based Encoding)"]
CryptoParametersCKKSRNS["CryptoParametersCKKSRNS(CKKS Parameters)"]

    SchemeBase --> FHERNS
    FHERNS --> FHECKKSRNS
    SchemeBase --> LeveledSHERNS
    LeveledSHERNS --> LeveledSHECKKSRNS
    FHECKKSRNS --> CryptoParametersCKKSRNS
    LeveledSHECKKSRNS --> CryptoParametersCKKSRNS
    FHECKKSRNS --> CKKSPackedEncoding
    LeveledSHECKKSRNS --> CKKSPackedEncoding
```

**Diagram: CKKS Class Structure**

### Core Classes

| Class | Location | Responsibility |
| --- | --- | --- |
| `LeveledSHECKKSRNS` | [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h L48-L199](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h#L48-L199) | Implements basic arithmetic operations (EvalAdd, EvalMult), constant operations, and modulus/level reduction |
| `FHECKKSRNS` | [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L128-L303](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L128-L303) | Implements bootstrapping (EvalBootstrap), CoeffsToSlots/SlotsToCoeffs transforms, and advanced operations |
| `CKKSPackedEncoding` | [src/pke/lib/encoding/ckkspackedencoding.cpp L115-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L115-L334) | Handles FFT-based encoding/decoding of real/complex vectors into polynomial coefficients |
| `CryptoParametersCKKSRNS` | [src/pke/lib/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-cryptoparameters.h) | Stores CKKS-specific parameters: scaling factors, moduli chain, noise estimates |

**Sources**: [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h L1-L203](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h#L1-L203)

 [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L1-L449](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L1-L449)

 [src/pke/lib/encoding/ckkspackedencoding.cpp L1-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L1-L50)

---

## Encoding and Decoding

CKKS uses **FFT-based encoding** to pack multiple values into a single ciphertext, enabling SIMD (Single Instruction, Multiple Data) operations.

### Encoding Process

```mermaid
flowchart TD

Input["Input Vectorstd::vector<std::complex<double>>size = slots"]
InverseFFT["Inverse FFTDiscreteFourierTransform::FFTSpecialInvmaps to coefficient representation"]
Scale["Apply Scaling Factormultiply by scalingFactor^noiseScaleDegconvert to integers"]
CRT["CRT Representationconvert to DCRTPolymodulo qi for each tower"]
Encoded["DCRTPoly(ready for encryption)"]

    Input --> InverseFFT
    InverseFFT --> Scale
    Scale --> CRT
    CRT --> Encoded
```

**Diagram: CKKS Encoding Pipeline**

### CKKSPackedEncoding Implementation

The encoding process is implemented in `CKKSPackedEncoding::Encode()`:

1. **Resize and pad** input vector to `slots` size
2. **Inverse FFT**: `DiscreteFourierTransform::FFTSpecialInv(inverse, ringDim * 2)` converts from value domain to coefficient domain
3. **Scaling**: Multiply each coefficient by `scalingFactor^noiseScaleDeg`
4. **Integer conversion**: Round to nearest integer, handling overflow protection
5. **CRT decomposition**: Convert to RNS representation across all moduli

**Key Code Locations**:

* Main encoding logic: [src/pke/lib/encoding/ckkspackedencoding.cpp L115-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L115-L334)
* Scaling factor application: [src/pke/lib/encoding/ckkspackedencoding.cpp L191-L285](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L191-L285)
* Overflow detection: [src/pke/lib/encoding/ckkspackedencoding.cpp L224-L277](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L224-L277)

### Decoding Process

Decoding reverses the encoding:

1. **Extract CRT components**: Get integer values from each tower
2. **Descaling**: Divide by `scalingFactor^noiseScaleDeg`
3. **Forward FFT**: `DiscreteFourierTransform::FFTSpecial()` converts coefficients back to values
4. **Noise estimation**: Compute standard deviation using `StdDev()` function

**Key Code Location**: [src/pke/lib/encoding/ckkspackedencoding.cpp L336-L456](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L336-L456)

### Precision Considerations

The encoding introduces approximation error from:

* **Rounding error**: Converting floating-point to integers
* **Scaling factor**: Larger scaling factors → better precision but larger noise
* **FFT error**: Numerical errors in DFT computation

**Sources**: [src/pke/lib/encoding/ckkspackedencoding.cpp L115-L456](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L115-L456)

 [src/pke/lib/encoding/ckkspackedencoding.cpp L53-L113](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L53-L113)

---

## Arithmetic Operations

CKKS implements homomorphic operations on encrypted data with automatic scaling management.

### Basic Operations Flow

```mermaid
flowchart TD

CT1["Ciphertext 1level=L1, depth=D1"]
CT2["Ciphertext 2level=L2, depth=D2"]
Adjust["AdjustForAddOrSubInPlaceor AdjustForMultInPlacealigns levels and depths"]
OpAdd["EvalAddCore(element-wise addition)"]
OpMult["EvalMultCore(tensor product + relinearization)"]
ModReduce["ModReduceInternalInPlacedrops towers and rescales"]
Result["Result Ciphertextaligned parameters"]

    CT1 --> Adjust
    CT2 --> Adjust
    Adjust --> OpAdd
    Adjust --> OpMult
    OpAdd --> Result
    OpMult --> ModReduce
    ModReduce --> Result
```

**Diagram: CKKS Arithmetic Operation Flow**

### Addition Operations

**Ciphertext-Ciphertext Addition**: `LeveledSHECKKSRNS::EvalAdd(ct1, ct2)`

* Automatically adjusts levels/depths via `AdjustForAddOrSubInPlace()`
* Performs element-wise polynomial addition: `c0' = c0_1 + c0_2`, `c1' = c1_1 + c1_2`
* No change to scaling factor or noise scale degree

**Ciphertext-Constant Addition**: `LeveledSHECKKSRNS::EvalAdd(ct, double operand)`

* Computes scaled constant: `operand * scalingFactor^noiseScaleDeg`
* Adds only to `c[0]` component (constant term)
* Supports both real (`double`) and complex (`std::complex<double>`) constants

**Implementation**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L54-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L54-L95)

### Multiplication Operations

**Ciphertext-Ciphertext Multiplication**: `LeveledSHERNS::EvalMult(ct1, ct2)`

1. **Level adjustment**: Align ciphertexts via `AdjustForMultInPlace()`
2. **Tensor product**: Compute polynomial products resulting in 3 elements
3. **Relinearization**: Use `EvalMultKey` to reduce back to 2 elements
4. **Modular reduction**: `ModReduceInternalInPlace()` drops towers and rescales
5. **Scaling update**: `scalingFactor' = scalingFactor^2`

**Ciphertext-Constant Multiplication**: `LeveledSHECKKSRNS::EvalMult(ct, double operand)`

* Converts operand to scaled integer representation
* Multiplies both ciphertext elements: `c[i]' = c[i] * operand`
* For FLEXIBLE* modes, automatically calls `ModReduceInternalInPlace()` if `noiseScaleDeg == 2`

**Implementation**:

* Multiplication core: [src/pke/lib/schemerns/rns-leveledshe.cpp L182-L220](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L182-L220)
* CKKS-specific handling: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L116-L153](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L116-L153)
* Constant multiplication: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L396-L550](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L396-L550)

### Constant Handling Implementation

For both 64-bit and 128-bit integers, CKKS handles large scaling factors through iterative CRT multiplication to prevent overflow:

```
// Pseudo-code from GetElementForEvalAddOrSub
scaledConstant = operand * scalingFactor / approxFactor
for each noiseScaleDeg iteration:
    crtConstant = CRTMult(crtConstant, crtScalingFactor, moduli)
```

**Key Code**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L261-L393](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L261-L393)

**Sources**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L50-L550](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L50-L550)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L182-L220](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L182-L220)

---

## Scaling Techniques

CKKS supports multiple scaling techniques that control how the scaling factor evolves during computation.

### Scaling Technique Comparison

| Technique | Description | Auto ModReduce | Use Case |
| --- | --- | --- | --- |
| **FIXEDMANUAL** | User manually calls `ModReduce()` after each multiplication | No | Fine-grained control, research |
| **FIXEDAUTO** | Automatically rescales when `noiseScaleDeg == 2` | Yes (manual trigger) | Standard applications |
| **FLEXIBLEAUTO** | Dynamic rescaling with flexible moduli selection | Yes (automatic) | Production, ease of use |
| **FLEXIBLEAUTOEXT** | Extended flexible mode with auxiliary moduli | Yes (automatic) | Best precision for 64-bit |

### Scaling Factor Evolution

```mermaid
flowchart TD

Init["Initial CiphertextscalingFactor = SFnoiseScaleDeg = 1level = 0"]
Mult1["After EvalMultscalingFactor = SF²noiseScaleDeg = 2level = 0"]
ModRed1["After ModReducescalingFactor = SF²/q₁noiseScaleDeg = 1level = 1"]
Mult2["After EvalMultscalingFactor = (SF²/q₁)²noiseScaleDeg = 2level = 1"]
ModRed2["After ModReducescalingFactor = (SF²/q₁)²/q₂noiseScaleDeg = 1level = 2"]

    Init --> Mult1
    Mult1 --> ModRed1
    ModRed1 --> Mult2
    Mult2 --> ModRed2
```

**Diagram: Scaling Factor Evolution Through Operations**

### FIXEDMANUAL and FIXEDAUTO

* **Fixed scaling modulus size**: All `qi` (except `q0`) have same bit size = `scalingModSize`
* **Predictable behavior**: Scaling factor changes by known factor after each ModReduce
* **FIXEDAUTO difference**: Automatically calls `ModReduceInternalInPlace()` when `noiseScaleDeg == 2`

**Configuration**:

```
parameters.SetScalingTechnique(FIXEDAUTO);
parameters.SetScalingModSize(50);  // 50-bit moduli
```

**Implementation**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L122-L128](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L122-L128)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L139-L145](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L139-L145)

### FLEXIBLEAUTO and FLEXIBLEAUTOEXT

* **Flexible moduli**: Automatically selects appropriate moduli from parameter chain
* **No manual rescaling**: System handles all scaling factor adjustments
* **Better precision**: FLEXIBLEAUTOEXT adds auxiliary moduli for improved accuracy
* **64-bit limitation**: FLEXIBLEAUTO/FLEXIBLEAUTOEXT recommended only for NATIVEINT==64

**Key difference FLEXIBLEAUTOEXT**: Uses special handling for level 0 with auxiliary plaintext moduli:

```
if (cryptoParams->GetScalingTechnique() == FLEXIBLEAUTOEXT && level == 0) {
    // Use special ScalingFactorRealBig computation
}
```

**Implementation**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L273-L278](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L273-L278)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L336-L340](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L336-L340)

### Choosing a Scaling Technique

**Decision Tree**:

1. **Need manual control?** → FIXEDMANUAL
2. **Using 128-bit integers?** → FIXEDAUTO or FIXEDMANUAL only
3. **Best precision (64-bit)?** → FLEXIBLEAUTOEXT
4. **Ease of use (64-bit)?** → FLEXIBLEAUTO
5. **Standard applications** → FIXEDAUTO

**Note**: Bootstrapping requires HYBRID key switching. For 128-bit, only FIXEDMANUAL and FIXEDAUTO support bootstrapping.

**Sources**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L122-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L122-L185)

 [src/pke/examples/README.md L148-L149](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L148-L149)

---

## Modular and Level Reduction

CKKS manages noise growth through two complementary operations: modular reduction (rescaling) and level reduction (tower dropping).

### ModReduceInternalInPlace

**Purpose**: Rescale ciphertext by dropping one or more RNS towers and adjusting scaling factor.

**Process**:

```
void ModReduceInternalInPlace(Ciphertext<DCRTPoly>& ct, size_t levels) {
    // For each level to drop:
    //   1. Apply scaling: ct[i] *= (Q_l * Q_l^{-1} mod q_l) / q_l
    //   2. Drop last tower: ct[i].DropLastElementAndScale(...)
    
    // Update metadata:
    ct->SetNoiseScaleDeg(ct->GetNoiseScaleDeg() - levels / compositeDegree)
    ct->SetLevel(ct->GetLevel() + levels)
    ct->SetScalingFactor(ct->GetScalingFactor() / modReduceFactor^levels)
}
```

**When called**:

* FIXEDMANUAL: User explicitly calls `cc->ModReduce(ct)`
* FIXEDAUTO/FLEXIBLE*: Automatically after multiplication when `noiseScaleDeg == 2`

**Implementation**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L185)

### LevelReduceInternalInPlace

**Purpose**: Drop RNS towers without rescaling, used for aligning ciphertext levels.

**Process**:

```
void LevelReduceInternalInPlace(Ciphertext<DCRTPoly>& ct, size_t levels) {
    for (auto& element : ct->GetElements())
        element.DropLastElements(levels);  // Drop towers only
    ct->SetLevel(ct->GetLevel() + levels);
    // Note: scaling factor and noiseScaleDeg unchanged
}
```

**When called**: During level alignment in `AdjustLevelsAndDepthInPlace()`

**Implementation**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L191-L195](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L191-L195)

### Level and Depth Adjustment

```mermaid
flowchart TD

Input["Input: ct1 and ct2possibly different levels/depths"]
CheckLvl["CompareLevels"]
CheckDepth["CompareDepths"]
LvlEqual["Levels EqualCheck Depths"]
LvlDiff["Levels DifferentAdjust Lower One"]
DepthEqual["Depths EqualDone"]
DepthDiff["Depths DifferentModReduce Higher One"]
ModReduce["ModReduceInternalInPlacerescale and drop towers"]
LevelReduce["LevelReduceInternalInPlacedrop towers only"]
MultConst["EvalMultCoreInPlacealign scaling factors"]
Result["Both Ciphertexts AlignedReady for Operation"]

    Input --> CheckLvl
    CheckLvl --> LvlEqual
    CheckLvl --> LvlDiff
    LvlEqual --> CheckDepth
    CheckDepth --> DepthEqual
    CheckDepth --> DepthDiff
    LvlDiff --> ModReduce
    LvlDiff --> LevelReduce
    LvlDiff --> MultConst
    DepthDiff --> ModReduce
    DepthEqual --> Result
    ModReduce --> Result
    LevelReduce --> Result
    MultConst --> Result
```

**Diagram: Level and Depth Adjustment Algorithm**

The adjustment logic is complex, handling multiple cases:

1. **Both depth 2**: ModReduce both, then LevelReduce if needed
2. **One depth 2, one depth 1**: ModReduce the depth-2 ciphertext
3. **Different levels, same depth**: LevelReduce higher-level ciphertext
4. **Different scaling factors**: EvalMultCoreInPlace with correction factor

**Implementation**: [src/pke/lib/schemerns/rns-leveledshe.cpp L262-L413](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L262-L413)

**Sources**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L195](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L195)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L262-L413](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L262-L413)

---

## Parameter Configuration

Proper parameter selection is critical for CKKS performance and security.

### Key Parameters

| Parameter | Type | Description | Set Method |
| --- | --- | --- | --- |
| `multiplicativeDepth` | `uint32_t` | Maximum depth of multiplication tree before bootstrapping | `SetMultiplicativeDepth()` |
| `scalingModSize` | `uint32_t` | Bit size of scaling moduli (FIXEDMANUAL/FIXEDAUTO only) | `SetScalingModSize()` |
| `firstModSize` | `uint32_t` | Bit size of first modulus q₀ (FIXEDMANUAL only) | `SetFirstModSize()` |
| `batchSize` | `uint32_t` | Number of slots for SIMD packing | `SetBatchSize()` |
| `ringDim` | `uint32_t` | Ring dimension N (must be power of 2) | `SetRingDim()` |
| `securityLevel` | `SecurityLevel` | HEStd_128/192/256 or HEStd_NotSet | `SetSecurityLevel()` |
| `secretKeyDist` | `SecretKeyDist` | UNIFORM_TERNARY, SPARSE_TERNARY, SPARSE_ENCAPSULATED | `SetSecretKeyDist()` |

### CKKS-Specific Parameters

| Parameter | Type | Description | Set Method |
| --- | --- | --- | --- |
| `keySwitchTechnique` | `KeySwitchTechnique` | BV or HYBRID (HYBRID required for bootstrapping) | `SetKeySwitchTechnique()` |
| `numLargeDigits` | `uint32_t` | Number of digits for HYBRID key switching | `SetNumLargeDigits()` |
| `decryptionNoiseMode` | `DecryptionNoiseMode` | FIXED_NOISE_DECRYPT or NOISE_FLOODING_DECRYPT | `SetDecryptionNoiseMode()` |
| `executionMode` | `ExecutionMode` | EXEC_EVALUATION or EXEC_NOISE_ESTIMATION | `SetExecutionMode()` |

### Basic Configuration Example

```
// Configure for standard CKKS with automatic rescaling
CCParams<CryptoContextCKKSRNS> parameters;

parameters.SetMultiplicativeDepth(10);
parameters.SetScalingModSize(50);          // 50-bit scaling moduli
parameters.SetBatchSize(8);                 // 8 slots
parameters.SetSecurityLevel(HEStd_128_classic);
parameters.SetRingDim(4096);               // Auto-selected if not set
parameters.SetScalingTechnique(FLEXIBLEAUTO);
parameters.SetKeySwitchTechnique(HYBRID);
parameters.SetNumLargeDigits(3);

auto cc = GenCryptoContext(parameters);
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);
```

### Parameter Constraints

**Bootstrapping constraints**:

* `keySwitchTechnique` must be `HYBRID`
* For NATIVEINT==128, only FIXEDMANUAL and FIXEDAUTO supported
* `secretKeyDist` can be UNIFORM_TERNARY, SPARSE_TERNARY, or SPARSE_ENCAPSULATED

**Scaling technique constraints**:

* FIXEDMANUAL: `firstModSize` and `scalingModSize` both required
* FIXEDAUTO: `scalingModSize` required
* FLEXIBLEAUTO/FLEXIBLEAUTOEXT: `scalingModSize` should be < 60 for NATIVEINT==64

**Security constraints**:

* `ringDim` must be power of 2
* Larger `ringDim` → higher security but slower performance
* `securityLevel` determines maximum ciphertext modulus Q

### Computing Required Depth

The multiplicative depth determines how many moduli are needed:

```
uint32_t GetBootstrapDepth(const std::vector<uint32_t>& levelBudget,
                          SecretKeyDist secretKeyDist);
```

For a computation requiring depth `d` with bootstrapping every `k` multiplications:

```
Required depth = d + GetBootstrapDepth(levelBudget, secretKeyDist)
```

**Implementation**: [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L279-L282](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L279-L282)

**Sources**: [src/pke/examples/README.md L77-L207](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L77-L207)

 [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp L134-L157](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L134-L157)

---

## Testing and Validation

OpenFHE provides comprehensive test suites for CKKS functionality.

### Test Categories

```mermaid
flowchart TD

TestSuite["CKKS Test Suite"]
BasicOps["Basic Operations TestsADD_PACKED, MULT_PACKED"]
Scaling["Scaling TestsSCALE_FACTOR_ADJUSTMENTS"]
Rotation["Rotation TestsEVAL_FAST_ROTATION, EVALATINDEX"]
Advanced["Advanced TestsEVAL_POLY, EVALCOMPLEX"]
Precision["Precision TestsADD_PACKED_PRECISIONMULT_PACKED_PRECISION"]
Bootstrap["Bootstrap TestsBOOTSTRAP_FULLBOOTSTRAP_SPARSEBOOTSTRAP_ITERATIVE"]
AddMult["EvalAddEvalMultEvalSub"]
ModRed["ModReduceLevelReduce"]
RotOps["EvalRotateEvalAtIndex"]
PolyOps["EvalChebyshevSeriesEvalPoly"]
Techniques["FLEXIBLEAUTO vsFLEXIBLEAUTOEXT"]
BootOps["EvalBootstrapEvalBootstrapKeyGen"]

    TestSuite --> BasicOps
    TestSuite --> Scaling
    TestSuite --> Rotation
    TestSuite --> Advanced
    TestSuite --> Precision
    TestSuite --> Bootstrap
    BasicOps --> AddMult
    Scaling --> ModRed
    Rotation --> RotOps
    Advanced --> PolyOps
    Precision --> Techniques
    Bootstrap --> BootOps
```

**Diagram: CKKS Test Coverage**

### Test Structure

Tests use parameterized structure `TEST_CASE_UTCKKSRNS`:

```
struct TEST_CASE_UTCKKSRNS {
    TEST_CASE_TYPE testCaseType;           // ADD_PACKED, MULT_PACKED, etc.
    std::string description;                // Unique test identifier
    UnitTestCCParams params;                // Full parameter configuration
    uint32_t slots;                         // Number of slots to test
    ScalingTechnique lowerPrecisionTechnique;   // For precision comparison
    ScalingTechnique higherPrecisionTechnique;  // For precision comparison
};
```

### Key Test Cases

**Basic Operations** ([src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp L183-L230](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L183-L230)

):

* Tests ADD_PACKED across all scaling techniques (FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT)
* Tests MULT_PACKED with various slot configurations (0, 8, 32, 256 slots)
* Tests with both BV and HYBRID key switching

**Precision Comparison Tests** ([src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp L195-L230](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L195-L230)

):

* Compares approximation error between FLEXIBLEAUTO and FLEXIBLEAUTOEXT
* Validates MIN_PRECISION_DIFF (1.5x improvement threshold)

**Bootstrap Tests** ([src/pke/unittest/utckksrns/UnitTestBootstrap.cpp L147-L164](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp#L147-L164)

):

* BOOTSTRAP_FULL: Full slot packing
* BOOTSTRAP_SPARSE: Partial slot packing
* BOOTSTRAP_ITERATIVE: Multiple bootstrap iterations
* BOOTSTRAP_SPARSE_ENCAPSULATED: Tests with sparse encapsulated secret keys

### Running Tests

```
# Run all CKKS tests
./bin/unittest/tests_ckksrns

# Run specific test pattern
./bin/unittest/tests_ckksrns --gtest_filter="*FIXEDAUTO*"

# Run bootstrap tests
./bin/unittest/tests_bootstrap
```

**Sources**: [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp L52-L132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L52-L132)

 [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp L51-L164](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp#L51-L164)

---

## Usage Example

### Complete CKKS Workflow

```
#include "openfhe.h"

using namespace lbcrypto;

int main() {
    // 1. Configure parameters
    CCParams<CryptoContextCKKSRNS> parameters;
    parameters.SetMultiplicativeDepth(3);
    parameters.SetScalingModSize(50);
    parameters.SetBatchSize(8);
    parameters.SetSecurityLevel(HEStd_128_classic);
    parameters.SetScalingTechnique(FLEXIBLEAUTO);
    parameters.SetKeySwitchTechnique(HYBRID);
    
    // 2. Generate context
    auto cc = GenCryptoContext(parameters);
    cc->Enable(PKE);
    cc->Enable(KEYSWITCH);
    cc->Enable(LEVELEDSHE);
    
    // 3. Key generation
    auto keyPair = cc->KeyGen();
    cc->EvalMultKeyGen(keyPair.secretKey);
    cc->EvalRotateKeyGen(keyPair.secretKey, {1, 2, -1, -2});
    
    // 4. Encode and encrypt
    std::vector<double> input1 = {1.0, 2.0, 3.0, 4.0};
    std::vector<double> input2 = {0.5, 1.5, 2.5, 3.5};
    
    Plaintext ptxt1 = cc->MakeCKKSPackedPlaintext(input1);
    Plaintext ptxt2 = cc->MakeCKKSPackedPlaintext(input2);
    
    auto ct1 = cc->Encrypt(keyPair.publicKey, ptxt1);
    auto ct2 = cc->Encrypt(keyPair.publicKey, ptxt2);
    
    // 5. Homomorphic operations
    auto ctAdd = cc->EvalAdd(ct1, ct2);           // Addition
    auto ctMult = cc->EvalMult(ct1, ct2);         // Multiplication (auto-rescales)
    auto ctRotate = cc->EvalRotate(ctAdd, 1);    // Rotation
    auto ctSum = cc->EvalSum(ctMult, 4);         // Sum all slots
    
    // 6. Decrypt and decode
    Plaintext result;
    cc->Decrypt(keyPair.secretKey, ctSum, &result);
    result->SetLength(4);
    
    std::cout << "Result: " << result << std::endl;
    
    return 0;
}
```

### Key Points

1. **Automatic rescaling**: FLEXIBLEAUTO handles ModReduce automatically
2. **Evaluation keys**: Must generate before using multiplication or rotation
3. **Slot alignment**: Operations automatically align levels/depths
4. **Result extraction**: Use `SetLength()` to extract desired number of slots

**Example Files**:

* Simple example: [src/pke/examples/simple-real-numbers.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/simple-real-numbers.cpp)
* Advanced example: [src/pke/examples/advanced-real-numbers.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/advanced-real-numbers.cpp)
* Bootstrap example: [src/pke/examples/simple-ckks-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/simple-ckks-bootstrapping.cpp)

**Sources**: [src/pke/examples/README.md L77-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L77-L124)

 [src/pke/examples/simple-real-numbers.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/simple-real-numbers.cpp)

---

## Common Patterns and Best Practices

### Pattern 1: Circuit Depth Management

**Problem**: Running out of levels during computation.

**Solution**: Use bootstrapping to refresh ciphertext:

```
// Setup bootstrap before computation
std::vector<uint32_t> levelBudget = {4, 4};  // Encoding/decoding levels
std::vector<uint32_t> dim1 = {0, 0};          // Auto baby-step giant-step
cc->EvalBootstrapSetup(levelBudget, dim1);
auto evalKeys = cc->EvalBootstrapKeyGen(keyPair.secretKey, numSlots);

// During computation - refresh when levels run low
if (ct->GetLevel() > maxLevel - 2) {
    ct = cc->EvalBootstrap(ct);
}
```

### Pattern 2: Precision Management

**Problem**: Loss of precision after many operations.

**Solutions**:

1. **Use FLEXIBLEAUTOEXT**: Better precision for 64-bit
2. **Increase scaling factor**: Larger `scalingModSize` (at cost of levels)
3. **Iterative bootstrap**: Multiple bootstrap iterations to reduce error

```
// Iterative bootstrap for higher precision
auto ct_refined = cc->EvalBootstrap(ct, 2, precision);  // 2 iterations
```

### Pattern 3: Efficient Constant Multiplication

**Problem**: Multiplying by constants consumes depth.

**Solution**: Use `EvalMult(ct, constant)` instead of encoding constant as ciphertext:

```
// Efficient: Only multiplies ciphertext elements
auto result = cc->EvalMult(ct, 3.14159);

// Inefficient: Requires multiplication depth
auto ptxt_pi = cc->MakeCKKSPackedPlaintext(std::vector<double>(slots, 3.14159));
auto result = cc->EvalMult(ct, ptxt_pi);  // More expensive
```

### Pattern 4: Batch Processing with SIMD

**Problem**: Processing multiple values efficiently.

**Solution**: Pack values into slots for SIMD operations:

```
// Process 1024 values in parallel
std::vector<double> data(1024);  // Fill with data
auto ptxt = cc->MakeCKKSPackedPlaintext(data);
auto ct = cc->Encrypt(publicKey, ptxt);

// All 1024 values processed in parallel
auto result = cc->EvalMult(ct, ct);  // Element-wise square
```

**Sources**: [src/pke/examples/advanced-ckks-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/advanced-ckks-bootstrapping.cpp)

 [src/pke/examples/iterative-ckks-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/iterative-ckks-bootstrapping.cpp)

---

## Performance Considerations

### Computational Costs

| Operation | Relative Cost | Notes |
| --- | --- | --- |
| `EvalAdd` | 1× | Cheapest operation |
| `EvalMult(ct, const)` | 5-10× | Scalar multiplication |
| `EvalMult(ct, ct)` | 50-100× | Includes relinearization |
| `ModReduce` | 10-20× | Tower dropping and rescaling |
| `EvalRotate` | 50-100× | Similar to multiplication |
| `EvalBootstrap` | 1000-5000× | Most expensive operation |

### Memory Usage

* **Ciphertext size**: `2 × numTowers × ringDim × sizeof(NativeInteger)`
* **Evaluation keys**: `numTowers × ringDim × numKeys × sizeof(NativeInteger)`
* **Bootstrap keys**: Significantly larger, proportional to ring dimension and level budget

### Optimization Tips

1. **Minimize bootstrapping**: Design circuits to maximize depth before bootstrap
2. **Use HYBRID key switching**: Required for bootstrap, better noise management
3. **Batch operations**: Use full slot capacity for SIMD efficiency
4. **Precompute constants**: Use `EvalLinearTransformPrecompute()` for repeated matrix operations
5. **Choose appropriate ring dimension**: Balance security vs performance (typical: 8192-32768)

**Sources**: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L1-L804](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L1-L804)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L1-L550](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L1-L550)

---

## Related Topics

* **[CKKS Encoding and Basic Operations](/pfsongzw/openfhe-development/4.1-ckks-encoding-and-basic-operations)**: Detailed encoding/decoding with FFT
* **[CKKS Scaling and Rescaling](/pfsongzw/openfhe-development/4.2-ckks-scaling-and-rescaling)**: Deep dive into scaling techniques
* **[CKKS Bootstrapping](/pfsongzw/openfhe-development/4.3-ckks-bootstrapping)**: Complete bootstrapping implementation details
* **[CKKS Advanced Features](/pfsongzw/openfhe-development/4.4-ckks-advanced-features)**: Chebyshev approximation, function evaluation, noise flooding
* **[Leveled Homomorphic Operations](/pfsongzw/openfhe-development/8-leveled-homomorphic-operations)**: Shared leveled SHE operations across schemes
* **[Advanced Homomorphic Operations](/pfsongzw/openfhe-development/9-advanced-homomorphic-operations)**: Rotations, summations, inner products
* **[Key Switching Techniques](/pfsongzw/openfhe-development/10-key-switching-techniques)**: BV and HYBRID key switching in detail
* **[Parameter System](/pfsongzw/openfhe-development/3-parameter-system)**: Parameter generation and validation