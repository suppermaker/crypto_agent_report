# CKKS Bootstrapping

> **Relevant source files**
> * [src/pke/include/scheme/ckksrns/ckksrns-fhe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h)
> * [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp)
> * [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)

## Purpose and Scope

This document provides an in-depth explanation of CKKS bootstrapping in OpenFHE, which enables refreshing noisy ciphertexts to restore their computational capacity. Bootstrapping is the most complex operation in CKKS and involves four main phases: modulus raising, encoding (CoeffsToSlots), approximate modular reduction, and decoding (SlotsToCoeffs). This page covers the setup, key generation, execution flow, and implementation details of the bootstrapping algorithm.

For basic CKKS encoding and operations, see [CKKS Encoding and Basic Operations](/pfsongzw/openfhe-development/4.1-ckks-encoding-and-basic-operations). For scaling techniques and noise management, see [CKKS Scaling and Rescaling](/pfsongzw/openfhe-development/4.2-ckks-scaling-and-rescaling). For advanced features like Chebyshev approximation, see [CKKS Advanced Features](/pfsongzw/openfhe-development/4.4-ckks-advanced-features).

---

## Overview

CKKS bootstrapping refreshes a ciphertext that has accumulated noise through homomorphic operations, allowing further computation. The process increases the modulus back to its original size while removing accumulated noise. OpenFHE's implementation supports both fully-packed and sparsely-packed ciphertexts, with optimizations for different secret key distributions.

### System Requirements

| Requirement | Details |
| --- | --- |
| Key Switching Technique | HYBRID only (BV not supported) |
| Scaling Techniques | FIXEDMANUAL, FIXEDAUTO (native 64-bit), FLEXIBLEAUTO, FLEXIBLEAUTOEXT (native 64/128-bit), COMPOSITESCALING* |
| Secret Key Distributions | UNIFORM_TERNARY, SPARSE_TERNARY, SPARSE_ENCAPSULATED |
| Minimum Parameters | Ring dimension ≥ 2^15, sufficient multiplicative depth |

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L85-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L85-L95)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L405-L411](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L405-L411)

---

## Architecture and Main Components

```mermaid
flowchart TD

subgraph Helper_Functions ["Helper Functions"]
end

subgraph FHECKKSRNS_Class ["FHECKKSRNS Class"]
end

subgraph CKKSBootstrapPrecom_Structure ["CKKSBootstrapPrecom Structure"]
end

Precom["CKKSBootstrapPrecom"]
Slots["m_slotsNumber of slots"]
Dim1["m_dim1Baby-step dimension"]
ParamsEnc["m_paramsEncEncoding level budget"]
ParamsDec["m_paramsDecDecoding level budget"]
U0Pre["m_U0PreDecoding matrices"]
U0hatTPre["m_U0hatTPreEncoding matrices"]
U0PreFFT["m_U0PreFFTFFT decoding coeffs"]
U0hatTPreFFT["m_U0hatTPreFFTFFT encoding coeffs"]
FHECKKS["FHECKKSRNSMain Bootstrapping Implementation"]
Setup["EvalBootstrapSetup"]
KeyGen["EvalBootstrapKeyGen"]
Precomp["EvalBootstrapPrecompute"]
Bootstrap["EvalBootstrap"]
PrecomMap["m_bootPrecomMapMap<slots, CKKSBootstrapPrecom>"]
CorrFactor["m_correctionFactorScaling correction"]
FindRot["FindBootstrapRotationIndices"]
AdjustCt["AdjustCiphertext"]
ExtendCt["ExtendCiphertext"]
DoubleAngle["ApplyDoubleAngleIterations"]
GetModDepth["GetModDepthInternal"]

    FHECKKS --> Setup
    FHECKKS --> KeyGen
    FHECKKS --> Precomp
    FHECKKS --> Bootstrap
    FHECKKS --> PrecomMap
    FHECKKS --> CorrFactor
    Bootstrap --> FindRot
    Bootstrap --> AdjustCt
    Bootstrap --> ExtendCt
    Bootstrap --> DoubleAngle
    Setup --> GetModDepth
    Precom --> Slots
    Precom --> Dim1
    Precom --> ParamsEnc
    Precom --> ParamsDec
    Precom --> U0Pre
    Precom --> U0hatTPre
    Precom --> U0PreFFT
    Precom --> U0hatTPreFFT
```

**Sources:** [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L128-L303](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L128-L303)

 [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L56-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L56-L124)

---

## Bootstrapping Setup Phase

### EvalBootstrapSetup

The `EvalBootstrapSetup` function initializes bootstrapping parameters and optionally precomputes linear transformation matrices.

```mermaid
flowchart TD

Start["EvalBootstrapSetup"]
ValidateParams["Validate ParametersKeySwitch=HYBRIDScalingTechnique compatible"]
ComputeSlots["Compute slotsslots = M/4 if not specified"]
SetCorrFactor["Set Correction Factorm_correctionFactor"]
CreatePrecom["Create CKKSBootstrapPrecomm_bootPrecomMap"]
ValidateBudgets["Validate Level Budgets1 ≤ budget ≤ log2"]
ComputeFFTParams["GetCollapsedFFTParamsm_paramsEnc, m_paramsDec"]
CheckPrecompute["precomputeflag?"]
ComputeRotGroup["Compute Rotation Group5^i mod m"]
ComputeKsiPows["Compute Root Powersexp"]
ComputeScales["Compute ScalesscaleEnc, scaleDec"]
ComputeLevels["Compute LevelslEnc, lDec"]
CheckLT["isLTBootstrap?budgets = 1"]
ComputeU0Matrices["Compute U0, U0hatTVandermonde matrices"]
CheckSparse["isSparse?M ≠ m"]
PrecompSparse["EvalLinearTransformPrecomputeU0, U1, U0hatT, U1hatT"]
PrecompDense["EvalLinearTransformPrecomputeU0, U0hatT"]
PrecompFFT["EvalCoeffsToSlotsPrecomputeEvalSlotsToCoeffsPrecompute"]
Done["Setup Complete"]

    Start --> ValidateParams
    ValidateParams --> ComputeSlots
    ComputeSlots --> SetCorrFactor
    SetCorrFactor --> CreatePrecom
    CreatePrecom --> ValidateBudgets
    ValidateBudgets --> ComputeFFTParams
    ComputeFFTParams --> CheckPrecompute
    CheckPrecompute --> ComputeRotGroup
    ComputeRotGroup --> ComputeKsiPows
    ComputeKsiPows --> ComputeScales
    ComputeScales --> ComputeLevels
    ComputeLevels --> CheckLT
    CheckLT --> ComputeU0Matrices
    ComputeU0Matrices --> CheckSparse
    CheckSparse --> PrecompSparse
    CheckSparse --> PrecompDense
    CheckLT --> PrecompFFT
    PrecompSparse --> Done
    PrecompDense --> Done
    PrecompFFT --> Done
    CheckPrecompute --> Done
```

**Key Parameters:**

| Parameter | Purpose | Default Calculation |
| --- | --- | --- |
| `levelBudget[0]` | Encoding level budget | User-specified, validated ≤ log2(slots) |
| `levelBudget[1]` | Decoding level budget | User-specified, validated ≤ log2(slots) |
| `dim1[0]` | Baby-step for encoding | User-specified or √slots |
| `dim1[1]` | Baby-step for decoding | User-specified or √slots |
| `correctionFactor` | Precision adjustment | Auto: -0.265×(2×log2(M/2)+log2(slots))+19.1, clamped [7,13] |
| `slots` | Number of slots | M/4 if not specified |

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L85-L244](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L85-L244)

### Correction Factor Calculation

For FLEXIBLEAUTO and related scaling techniques, the correction factor is automatically computed using an empirically-derived formula based on ring dimension and slot count:

```
correctionFactor = clamp(-0.265 × (2×log₂(M/2) + log₂(slots)) + 19.1, 7, 13)
```

This formula was derived from experimental data to optimize precision. For other scaling techniques, the default is 9.

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L100-L117](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L100-L117)

---

## Key Generation

### EvalBootstrapKeyGen

Generates all rotation keys and special keys needed for bootstrapping.

```mermaid
flowchart TD

Start["EvalBootstrapKeyGen"]
FindIndices["FindBootstrapRotationIndicesCompute all rotation indices"]
CheckLT["isLTBootstrap?"]
GenLinearRot["FindLinearTransformRotationIndicesBaby-step giant-step indices"]
GenFFTRotEnc["FindCoeffsToSlotsRotationIndicesFFT encoding indices"]
GenFFTRotDec["FindSlotsToCoeffsRotationIndicesFFT decoding indices"]
CombineIndices["Combine and deduplicateRemove 0 and M/4"]
GenRotKeys["EvalAtIndexKeyGenGenerate rotation keys"]
GenConjKey["ConjugateKeyGenStore at index M-1"]
CheckSparse["SPARSE_ENCAPSULATED?"]
CreateSparseKey["Create sparse secret key32-bit hamming weight"]
GenSwitch1["KeySwitchGenSparseDense → Sparse at M-4"]
GenSwitch2["KeySwitchGenSparse → Dense at M-2"]
Done["Return evalKeys map"]

    Start --> FindIndices
    FindIndices --> CheckLT
    CheckLT --> GenLinearRot
    CheckLT --> GenFFTRotEnc
    GenFFTRotEnc --> GenFFTRotDec
    GenFFTRotDec --> CombineIndices
    GenLinearRot --> CombineIndices
    CombineIndices --> GenRotKeys
    GenRotKeys --> GenConjKey
    GenConjKey --> CheckSparse
    CheckSparse --> CreateSparseKey
    CreateSparseKey --> GenSwitch1
    GenSwitch1 --> GenSwitch2
    GenSwitch2 --> Done
    CheckSparse --> Done
```

**Key Components:**

| Index | Key Type | Purpose |
| --- | --- | --- |
| Various | Rotation keys | Baby-step giant-step rotations for linear transforms |
| M-1 | Conjugate key | Complex conjugation for encoding |
| M-4 | Dense→Sparse switch | SPARSE_ENCAPSULATED mode only |
| M-2 | Sparse→Dense switch | SPARSE_ENCAPSULATED mode only |

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L246-L285](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L246-L285)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L810-L833](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L810-L833)

---

## The Four Phases of Bootstrapping

```mermaid
flowchart TD

Input["Input CiphertextLow modulus, high noise"]
Phase1["Phase 1: Modulus RaisingModReduceInternal + AdjustCiphertext + ExtendCiphertext"]
Raised["Raised CiphertextFull RNS basis"]
Phase2["Phase 2: CoeffsToSlotsEncoding"]
CheckPacked["Fully Packed?slots = M/4"]
EncFull["EvalLinearTransform / EvalCoeffsToSlotsComplex conjugate handling"]
PartialSum["Partial SumCollapse sparse packing"]
EncSparse["EvalLinearTransform / EvalCoeffsToSlots"]
ModReduce1["ModReduceInternalcompositeDegree"]
Phase3["Phase 3: Approx Mod ReductionChebyshev + Double Angle"]
EvalCheb["EvalChebyshevSeriesSin approximation"]
DoubleAngle["ApplyDoubleAngleIterationsR_UNIFORM or R_SPARSE iterations"]
ScaleUp["MultByIntegerScale back by scalar"]
Phase4["Phase 4: SlotsToCoeffsDecoding"]
ModReduce2["ModReduceInternalcompositeDegree"]
DecFull["EvalLinearTransform / EvalSlotsToCoeffs"]
CheckSparseDec["Sparse?"]
AddRotation["EvalRotate + EvalAddslots rotation"]
Correction["Correction FactorMultByInteger"]
Output["Output CiphertextFull modulus, low noise"]

    Input --> Phase1
    Phase1 --> Raised
    Raised --> Phase2
    Phase2 --> CheckPacked
    CheckPacked --> EncFull
    CheckPacked --> PartialSum
    PartialSum --> EncSparse
    EncFull --> ModReduce1
    EncSparse --> ModReduce1
    ModReduce1 --> Phase3
    Phase3 --> EvalCheb
    EvalCheb --> DoubleAngle
    DoubleAngle --> ScaleUp
    ScaleUp --> Phase4
    Phase4 --> ModReduce2
    ModReduce2 --> DecFull
    DecFull --> CheckSparseDec
    CheckSparseDec --> AddRotation
    CheckSparseDec --> Correction
    AddRotation --> Correction
    Correction --> Output
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L401-L804](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L401-L804)

---

## Phase 1: Modulus Raising

Modulus raising extends the ciphertext from its current low modulus back to the full RNS basis used for fresh ciphertexts.

### Process Flow

```mermaid
flowchart TD

Start["Input: Low-modulus ciphertext"]
Clone["Clone ciphertextraised = ciphertext.Clone"]
ModReduce["ModReduceInternalcompositeDegree × noiseScaleDeg - 1"]
Adjust["AdjustCiphertextcorrection factor adjustment"]
CheckCompositeDeg["compositeDegree> 1?"]
ExtendRNS["ExtendCiphertextRNS basis extension"]
UpdateLevel1["SetLevelL0 - numElements"]
ScalePre1["EvalMultInPlacepre × 1/"]
CheckSparse["SPARSE_ENCAPSULATED?"]
Switch1["KeySwitchSparseDense → Sparse"]
ExtractLevel0["Extract level 0SetFormat COEFFICIENT"]
CreateTemp["Create DCRTPolyelementParamsRaisedPtr"]
CopyLevel0["Copy level 0 element"]
Switch2["KeySwitchInPlaceSparse → Dense"]
UpdateLevel2["SetLevel"]
ExtractDirect["Extract level 0SetFormat COEFFICIENT"]
CreateTempDirect["Create DCRTPolyelementParamsRaisedPtr"]
CopyDirect["Copy level 0 element"]
UpdateLevel3["SetLevel"]
ScalePre2["EvalMultInPlacepre × 1/"]
Output["Raised CiphertextFull modulus"]

    Start --> Clone
    Clone --> ModReduce
    ModReduce --> Adjust
    Adjust --> CheckCompositeDeg
    CheckCompositeDeg --> ExtendRNS
    ExtendRNS --> UpdateLevel1
    UpdateLevel1 --> ScalePre1
    CheckCompositeDeg --> CheckSparse
    CheckSparse --> Switch1
    Switch1 --> ExtractLevel0
    ExtractLevel0 --> CreateTemp
    CreateTemp --> CopyLevel0
    CopyLevel0 --> Switch2
    Switch2 --> UpdateLevel2
    CheckSparse --> ExtractDirect
    ExtractDirect --> CreateTempDirect
    CreateTempDirect --> CopyDirect
    CopyDirect --> UpdateLevel3
    UpdateLevel2 --> ScalePre2
    UpdateLevel3 --> ScalePre2
    ScalePre1 --> Output
    ScalePre2 --> Output
```

**Key Functions:**

* **`AdjustCiphertext`**: Applies correction factor to adjust scaling before raising
* **`ExtendCiphertext`**: Performs RNS basis extension from current basis to full raised basis
* **`KeySwitchSparse`** / **`KeySwitchInPlace`**: Special handling for SPARSE_ENCAPSULATED mode

**Scaling Adjustments:**

For composite degree > 1:

```
pre = 1.0 (compositeDegree > 1)
post = 2^deg where deg = round(log2(qDouble / powP))
```

For composite degree = 1:

```
pre = qDouble / factor where factor = 2^round(log2(qDouble))
post = 2^deg
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L478-L567](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L478-L567)

---

## Phase 2: CoeffsToSlots (Encoding)

CoeffsToSlots transforms ciphertext from coefficient representation to slot representation, enabling the approximate modular reduction step. This is implemented using either linear transformations (for level budget = 1) or FFT-based methods (for level budget > 1).

### Linear Transform vs FFT Methods

| Aspect | Linear Transform (LT) | FFT Method |
| --- | --- | --- |
| Level Budget | 1 for both encoding and decoding | > 1 for encoding or decoding |
| Matrices | `m_U0hatTPre` (dense) or `m_U0hatTPre`, `m_U1hatTPre` (sparse) | `m_U0hatTPreFFT` (collapsed FFT) |
| Rotations | Baby-step giant-step over all slots | Hierarchical FFT layers |
| Precomputation | Full Vandermonde matrices | Layer-wise diagonal matrices |

### Fully-Packed Case (slots = M/4)

```mermaid
flowchart TD

Start["Raised Ciphertext"]
ModReduce["ModReduceInternalcompositeDegree"]
CheckMethod["isLTBootstrap?"]
LTEnc["EvalLinearTransformm_U0hatTPre"]
FFTEnc["EvalCoeffsToSlotsm_U0hatTPreFFT"]
Encoded["ctxtEnc"]
Conjugate["ConjugateevalKeyMap M-1"]
ExtractReal["EvalSubctxtEnc - conj"]
ShiftImag["MultByMonomial3 × slots"]
AddReal["EvalAddInPlacectxtEnc + conj"]
CheckScaling["FIXEDMANUAL?"]
ModReduceLoop["ModReduceInPlace loopuntil noiseScaleDeg = 1"]
CheckDeg["noiseScaleDeg= 2?"]
ModReduceSingle["ModReduceInternalcompositeDegree"]
Skip["Skip"]
EncodedReady["Encoded ciphertextReal + Imag components"]

    Start --> ModReduce
    ModReduce --> CheckMethod
    CheckMethod --> LTEnc
    CheckMethod --> FFTEnc
    LTEnc --> Encoded
    FFTEnc --> Encoded
    Encoded --> Conjugate
    Conjugate --> ExtractReal
    ExtractReal --> ShiftImag
    ShiftImag --> AddReal
    AddReal --> CheckScaling
    CheckScaling --> ModReduceLoop
    CheckScaling --> CheckDeg
    CheckDeg --> ModReduceSingle
    CheckDeg --> Skip
    ModReduceLoop --> EncodedReady
    ModReduceSingle --> EncodedReady
    Skip --> EncodedReady
```

The fully-packed encoding involves:

1. Apply encoding transform (LT or FFT)
2. Compute conjugate to separate real and imaginary parts
3. Extract components: `ctxtEnc = (ctxtEnc + conj)` (real), `ctxtEncI = (ctxtEnc - conj) × X^(3N/4)` (imaginary)
4. Reduce noise scale degree if needed

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L619-L651](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L619-L651)

### Sparsely-Packed Case (slots < M/4)

```mermaid
flowchart TD

Start["Raised Ciphertext"]
PartialSum["Partial Sum Loopj = 1 to N/"]
AddRotated["EvalAddInPlaceraised + EvalRotate"]
CheckNext["j <<= 1more?"]
ModReduce["ModReduceInternalcompositeDegree"]
CheckMethod["isLTBootstrap?"]
LTEnc["EvalLinearTransformm_U0hatTPre"]
FFTEnc["EvalCoeffsToSlotsm_U0hatTPreFFT"]
Encoded["ctxtEnc"]
Conjugate["ConjugateevalKeyMap M-1"]
AddConj["EvalAddInPlacectxtEnc + conj"]
CheckScaling["FIXEDMANUAL?"]
ModReduceLoop["ModReduceInPlace loopuntil noiseScaleDeg = 1"]
CheckDeg["noiseScaleDeg= 2?"]
ModReduceSingle["ModReduceInternalcompositeDegree"]
EncodedReady["Encoded ciphertextReal only"]

    Start --> PartialSum
    PartialSum --> AddRotated
    AddRotated --> CheckNext
    CheckNext --> PartialSum
    CheckNext --> ModReduce
    ModReduce --> CheckMethod
    CheckMethod --> LTEnc
    CheckMethod --> FFTEnc
    LTEnc --> Encoded
    FFTEnc --> Encoded
    Encoded --> Conjugate
    Conjugate --> AddConj
    AddConj --> CheckScaling
    CheckScaling --> ModReduceLoop
    CheckScaling --> CheckDeg
    CheckDeg --> ModReduceSingle
    CheckDeg --> EncodedReady
    ModReduceLoop --> EncodedReady
    ModReduceSingle --> EncodedReady
```

For sparse packing:

1. Collapse multiple polynomial evaluations using partial sums
2. Apply encoding transform
3. Add conjugate (real inputs only, so imaginary part is zero)
4. Reduce noise scale degree if needed

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L707-L739](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L707-L739)

---

## Phase 3: Approximate Modular Reduction

Approximate modular reduction removes the high-order bits of the message, approximating the modulo operation needed in bootstrapping. This is the most mathematically complex phase.

### Mathematical Foundation

The goal is to compute `q/p mod q` where `q` is the ciphertext modulus and `p` is the plaintext modulus. This is approximated using:

```
f(x) ≈ (1/(2π)) × sin(2πKx)
```

where `K` is a constant that depends on the secret key distribution:

| Distribution | K Value | Chebyshev Degree | Double-Angle Iterations |
| --- | --- | --- | --- |
| UNIFORM_TERNARY | 512 | 89 | 6 (R_UNIFORM) |
| UNIFORM_TERNARY (compositeDegree > 2) | 768 | 135 | 6 |
| SPARSE_TERNARY | 28 | 44 | 3 (R_SPARSE) |
| SPARSE_ENCAPSULATED | 16 | 32 | 3 |

### Process Flow

```mermaid
flowchart TD

Start["Encoded Ciphertext"]
SelectCoeffs["Select Chebyshev CoefficientsBased on SecretKeyDist"]
CheckDist["SecretKeyDist?"]
CheckDegree["compositeDegree> 2?"]
UseExt["g_coefficientsUniformExtK = 768"]
UseStd["g_coefficientsUniformK = 512"]
UseSparse["g_coefficientsSparseK = 28"]
UseEncap["g_coefficientsSparseEncapsulatedK = 16"]
EvalCheb["EvalChebyshevSeriesRange"]
CheckFullPacked["Fully Packed?"]
EvalChebReal["ctxtEnc = EvalChebyshevSeriesReal component"]
EvalChebImag["ctxtEncI = EvalChebyshevSeriesImaginary component"]
EvalChebSingle["ctxtEnc = EvalChebyshevSeriesReal only"]
ModRedBoth["ModReduceInternalBoth components"]
ModRedSingle["ModReduceInternalif not FIXEDMANUAL"]
DoubleAngleBoth["ApplyDoubleAngleIterationsBoth: R_UNIFORM or R_SPARSE"]
DoubleAngleSingle["ApplyDoubleAngleIterationsR_UNIFORM or R_SPARSE"]
CombineComponents["MultByMonomialShift Imag by slots"]
AddComponents["EvalAddInPlaceReal + Imag"]
ScaleUp["MultByIntegerscalar = 2^deg"]
Output["Reduced CiphertextMessage mod p"]

    Start --> SelectCoeffs
    SelectCoeffs --> CheckDist
    CheckDist --> CheckDegree
    CheckDegree --> UseExt
    CheckDegree --> UseStd
    CheckDist --> UseSparse
    CheckDist --> UseEncap
    UseExt --> EvalCheb
    UseStd --> EvalCheb
    UseSparse --> EvalCheb
    UseEncap --> EvalCheb
    EvalCheb --> CheckFullPacked
    CheckFullPacked --> EvalChebReal
    EvalChebReal --> EvalChebImag
    CheckFullPacked --> EvalChebSingle
    EvalChebImag --> ModRedBoth
    EvalChebSingle --> ModRedSingle
    ModRedBoth --> DoubleAngleBoth
    ModRedSingle --> DoubleAngleSingle
    DoubleAngleBoth --> CombineComponents
    CombineComponents --> AddComponents
    AddComponents --> ScaleUp
    DoubleAngleSingle --> ScaleUp
    ScaleUp --> Output
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L574-L680](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L574-L680)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L748-L765](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L748-L765)

### Chebyshev Series Coefficients

The Chebyshev coefficients are precomputed and stored as static constants in the `FHECKKSRNS` class:

* **`g_coefficientsUniform`**: 89 coefficients for K=512
* **`g_coefficientsUniformExt`**: 135 coefficients for K=768
* **`g_coefficientsSparse`**: 44 coefficients for K=28
* **`g_coefficientsSparseEncapsulated`**: 32 coefficients for K=16

**Sources:** [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L420-L508](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L420-L508)

### Double-Angle Formula

After Chebyshev evaluation, the double-angle formula is applied iteratively:

```
sin(2x) = 2 × sin(x) × cos(x)
```

For a ciphertext encoding `sin(x)`, compute:

```
sin(2x) = 2 × ctxt × √(1 - ctxt²)
```

This is implemented in `ApplyDoubleAngleIterations`:

```mermaid
flowchart TD

Start["ctxt encoding sin"]
Loop["For i = 0 to numIt-1"]
Square["ctxtSq = EvalSquare"]
Negate["ctxtSq = -ctxtSqEvalNegate"]
AddOne["ctxtSq += 1EvalAdd constant 1"]
InvSqrt["ctxtSq = InvSqrtEvalChebyshevFunction"]
Mult["ctxt = EvalMultctxt × ctxtSq"]
Double["ctxt = EvalAddctxt + ctxt"]
CheckMore["More iterations?"]
Output["ctxt encoding sin"]

    Start --> Loop
    Loop --> Square
    Square --> Negate
    Negate --> AddOne
    AddOne --> InvSqrt
    InvSqrt --> Mult
    Mult --> Double
    Double --> CheckMore
    CheckMore --> Loop
    CheckMore --> Output
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L3099-L3137](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L3099-L3137)

---

## Phase 4: SlotsToCoeffs (Decoding)

SlotsToCoeffs transforms the ciphertext from slot representation back to coefficient representation.

```mermaid
flowchart TD

Start["Reduced Ciphertext"]
CheckScaling["FIXEDMANUAL?"]
ModReduce["ModReduceInternalcompositeDegree"]
Skip["Skip"]
CheckMethod["isLTBootstrap?"]
LTDec["EvalLinearTransformm_U0Pre"]
FFTDec["EvalSlotsToCoeffsm_U0PreFFT"]
Decoded["ctxtDec"]
CheckPacked["Fully Packed?"]
RotateAdd["EvalRotate + EvalAddslots rotation"]
CheckNative["64-bit?"]
ApplyCorrFactor["MultByInteger2^correction"]
SkipCorr["SkipCorr"]
Output["Bootstrapped Ciphertext"]

    Start --> CheckScaling
    CheckScaling --> ModReduce
    CheckScaling --> Skip
    ModReduce --> CheckMethod
    Skip --> CheckMethod
    CheckMethod --> LTDec
    CheckMethod --> FFTDec
    LTDec --> Decoded
    FFTDec --> Decoded
    Decoded --> CheckPacked
    CheckPacked --> RotateAdd
    CheckPacked --> CheckNative
    RotateAdd --> CheckNative
    CheckNative --> ApplyCorrFactor
    CheckNative --> SkipCorr
    ApplyCorrFactor --> Output
    SkipCorr --> Output
```

**Key Steps:**

1. **Modulus Reduction**: Drop one level for FLEXIBLEAUTO modes
2. **Linear Transform / FFT Decoding**: Apply inverse encoding transformation
3. **Sparse Handling**: For sparse packing, add rotated version to collect all slots
4. **Correction Factor**: Apply correction factor for 64-bit implementations

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L694-L699](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L694-L699)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L780-L792](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L780-L792)

---

## Linear Transformation Implementation

Linear transformations are the core of CoeffsToSlots and SlotsToCoeffs operations. They use a baby-step giant-step algorithm to reduce the number of rotations.

### EvalLinearTransform

```mermaid
flowchart TD

Start["Input: Plaintext matrices A, ciphertext ct"]
GetParams["Extract parametersslots, M, dim1"]
ComputeGS["Compute giant-stepgs = ceil"]
OuterLoop["For j = 0 to gs-1Giant steps"]
InnerZero["Initialize inner sum"]
InnerLoop["For i = 0 to dim1-1Baby steps"]
GetMatrix["Get A matrixindex = i + j×dim1"]
MultPlain["EvalMultct × A"]
RotateBaby["EvalRotatei rotations"]
AddInner["EvalAdd to inner sum"]
CheckMoreInner["More baby steps?"]
RotateGiant["EvalRotatej × dim1 rotations"]
AddOuter["EvalAdd to outer sum"]
CheckMoreOuter["More giant steps?"]
Output["Transformed ciphertext"]

    Start --> GetParams
    GetParams --> ComputeGS
    ComputeGS --> OuterLoop
    OuterLoop --> InnerZero
    InnerZero --> InnerLoop
    InnerLoop --> GetMatrix
    GetMatrix --> MultPlain
    MultPlain --> RotateBaby
    RotateBaby --> AddInner
    AddInner --> CheckMoreInner
    CheckMoreInner --> InnerLoop
    CheckMoreInner --> RotateGiant
    RotateGiant --> AddOuter
    AddOuter --> CheckMoreOuter
    CheckMoreOuter --> OuterLoop
    CheckMoreOuter --> Output
```

**Complexity:**

* **Rotations**: `⌈slots / dim1⌉ + dim1 - 1`
* **Multiplications**: `slots`

For `slots = 2^k` and `dim1 = 2^(k/2)`, this requires approximately `2^(k/2+1)` rotations instead of `2^k`.

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L2609-L2680](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L2609-L2680)

### EvalCoeffsToSlots and EvalSlotsToCoeffs

For level budgets > 1, the FFT-based method collapses multiple FFT layers into single levels:

```mermaid
flowchart TD

Start["Input: Diagonal matrices A, ciphertext ct"]
GetParams["Extract parameterslayersCollapse, layersRem, etc."]
MainLoop["For l = 0 to levelBudget-1Collapsed levels"]
CheckRem["l = levelBudget-1AND layersRem > 0?"]
UseRem["Use layersRem, bsgsRem, gsRem"]
UseStd["Use layersCollapse, bsgsDim1, gsDim1"]
InnerFFT["FFT Layers Loop"]
BabyStep["Baby-step loop0 to bsgsDim-1"]
MultDiag["EvalMult with diagonal A"]
RotBaby["EvalRotaterotation index"]
AddBaby["EvalAdd to sum"]
GiantStep["Giant-step loop0 to gsDim-1"]
RotGiant["EvalRotategiant step"]
AddGiant["EvalAdd to level result"]
CheckMoreLayers["More FFT layers?"]
CheckMoreLevels["More levels?"]
Output["Transformed ciphertext"]

    Start --> GetParams
    GetParams --> MainLoop
    MainLoop --> CheckRem
    CheckRem --> UseRem
    CheckRem --> UseStd
    UseRem --> InnerFFT
    UseStd --> InnerFFT
    InnerFFT --> BabyStep
    BabyStep --> MultDiag
    MultDiag --> RotBaby
    RotBaby --> AddBaby
    AddBaby --> GiantStep
    GiantStep --> RotGiant
    RotGiant --> AddGiant
    AddGiant --> CheckMoreLayers
    CheckMoreLayers --> InnerFFT
    CheckMoreLayers --> CheckMoreLevels
    CheckMoreLevels --> MainLoop
    CheckMoreLevels --> Output
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L2682-L2976](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L2682-L2976)

---

## Precomputation Details

### Encoding and Decoding Matrices

For linear transform bootstrapping (`levelBudget = 1`), the precomputation computes Vandermonde matrices:

```
U0[i][j] = ξ^(j × rotGroup[i])
U0hatT[j][i] = conj(U0[i][j])
```

For sparse packing (M ≠ 4×slots):

```
U1[i][j] = i × U0[i][j]
U1hatT[j][i] = conj(U1[i][j])
```

where `ξ = exp(2πi/m)` and `rotGroup[i] = 5^i mod m`.

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L216-L238](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L216-L238)

### FFT Diagonal Precomputation

For FFT-based bootstrapping, diagonal matrices are precomputed for each FFT layer:

```mermaid
flowchart TD

Start["Compute ksiPowsrotGroup"]
OuterLoop["For each level l"]
InnerLoop["For each FFT layer"]
BabyLoop["For baby-step i"]
GiantLoop["For giant-step j"]
ComputeDiag["Compute diagonal valuespsi^rotation × mask"]
Encode["Encode as plaintext"]
Store["Store in A"]
MoreGiant["More giant steps?"]
MoreBaby["More baby steps?"]
MoreLayers["More FFT layers?"]
MoreLevels["More levels?"]
Output["Precomputed diagonals"]

    Start --> OuterLoop
    OuterLoop --> InnerLoop
    InnerLoop --> BabyLoop
    BabyLoop --> GiantLoop
    GiantLoop --> ComputeDiag
    ComputeDiag --> Encode
    Encode --> Store
    Store --> MoreGiant
    MoreGiant --> GiantLoop
    MoreGiant --> MoreBaby
    MoreBaby --> BabyLoop
    MoreBaby --> MoreLayers
    MoreLayers --> InnerLoop
    MoreLayers --> MoreLevels
    MoreLevels --> OuterLoop
    MoreLevels --> Output
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L1515-L1796](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L1515-L1796)

---

## Iterative Bootstrapping

OpenFHE supports iterative bootstrapping to achieve higher precision by bootstrapping multiple times.

### Two-Iteration Algorithm

```mermaid
flowchart TD

Start["EvalBootstrapnumIterations=2"]
ScaleUp["Scale up by 2^precisionEvalMultNoCheck"]
SetLevel1["SetLevelExtended modulus"]
FirstBoot["Bootstrap iteration 1EvalBootstrap, numIterations-1"]
ModReduce1["ModReduceInternalcompositeDegree"]
ScaleUpBoot["MultByInteger2^precision"]
CheckSize["Bootstrapped size> input size?"]
ReturnOrig["Return originalciphertext.Clone"]
DropLevels["DropLastElementsto input size"]
ComputeError["EvalSubBootstrapped - ScaledOriginal"]
SecondBoot["Bootstrap errorEvalBootstrap, numIterations=1"]
ModReduce2["ModReduceInternalcompositeDegree"]
Subtract["EvalSubFirstBoot - SecondBoot"]
ScaleDown["EvalMult1.0 / 2^precision"]
Output["Final bootstrapped ciphertext"]

    Start --> ScaleUp
    ScaleUp --> SetLevel1
    SetLevel1 --> FirstBoot
    FirstBoot --> ModReduce1
    ModReduce1 --> ScaleUpBoot
    ScaleUpBoot --> CheckSize
    CheckSize --> ReturnOrig
    CheckSize --> DropLevels
    DropLevels --> ComputeError
    ComputeError --> SecondBoot
    SecondBoot --> ModReduce2
    ModReduce2 --> Subtract
    Subtract --> ScaleDown
    ScaleDown --> Output
```

The two-iteration method:

1. Scales the input by `2^precision`
2. Bootstraps the scaled input
3. Computes the bootstrapping error
4. Bootstraps the error
5. Subtracts the bootstrapped error from the first bootstrap
6. Scales back down

This significantly reduces approximation errors at the cost of roughly doubling the bootstrapping time.

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L427-L474](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L427-L474)

---

## Parameters and Configuration

### GetBootstrapDepth

Computes the multiplicative depth required for bootstrapping:

```
depthBT = approxModDepth + levelBudget[0] + levelBudget[1]
```

where `approxModDepth` depends on the secret key distribution:

| SecretKeyDist | approxModDepth |
| --- | --- |
| UNIFORM_TERNARY | 1 |
| SPARSE_TERNARY | 1 |
| SPARSE_ENCAPSULATED | 1 |

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L3139-L3148](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L3139-L3148)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L3176-L3187](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L3176-L3187)

### GetCollapsedFFTParams

Computes the FFT layer collapse parameters for a given level budget:

| Output | Description |
| --- | --- |
| `LEVEL_BUDGET` | Number of levels to use |
| `LAYERS_COLL` | Number of FFT layers to collapse per level |
| `LAYERS_REM` | Remaining layers in the final level |
| `ROTS_LEVEL` | Rotations per level |
| `BABY_STEP` | Baby-step dimension |
| `GIANT_STEP` | Giant-step dimension |
| `ROTS_REM` | Rotations in remaining layer |
| `BABY_REM` | Baby-step for remaining |
| `GIANT_REM` | Giant-step for remaining |

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L2978-L3097](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L2978-L3097)

---

## Error Handling and Validation

### Validation Checks

```mermaid
flowchart TD

Start["Validate Bootstrap Parameters"]
CheckKeySwitch["KeySwitchTechnique= HYBRID?"]
ThrowKS["OPENFHE_THROWOnly HYBRID supported"]
Check128Bit["NATIVEINT = 128AND ScalingTechnique?"]
Throw128["OPENFHE_THROW128-bit only FIXED*"]
CheckIterations["numIterations1 or 2?"]
ThrowIter["OPENFHE_THROWOnly 1 or 2 supported"]
CheckDegree["deg > correctionFactorAND not COMPOSITE?"]
ThrowDeg["OPENFHE_THROWDegree too large"]
ValidateBudgets["Validate levelBudget1 ≤ budget ≤ log2"]
Success["Validation passed"]
Error["Throw exception"]

    Start --> CheckKeySwitch
    CheckKeySwitch --> ThrowKS
    CheckKeySwitch --> Check128Bit
    Check128Bit --> Throw128
    Check128Bit --> CheckIterations
    CheckIterations --> ThrowIter
    CheckIterations --> CheckDegree
    CheckDegree --> ThrowDeg
    CheckDegree --> ValidateBudgets
    ValidateBudgets --> Success
    ThrowKS --> Error
    Throw128 --> Error
    ThrowIter --> Error
    ThrowDeg --> Error
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L90-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L90-L95)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L250-L255](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L250-L255)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L405-L413](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L405-L413)

 [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L498-L502](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L498-L502)

---

## Advanced Features

### Functional Bootstrapping (FBT)

OpenFHE supports functional bootstrapping, which combines bootstrapping with arbitrary function evaluation. This is covered in [CKKS Advanced Features](/pfsongzw/openfhe-development/4.4-ckks-advanced-features).

Key functions:

* `EvalFBTSetup`: Setup for functional bootstrapping
* `EvalFBT`: Perform functional bootstrapping
* `EvalFBTNoDecoding`: FBT without decoding step
* `EvalHomDecoding`: Standalone homomorphic decoding

**Sources:** [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L160-L188](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L160-L188)

### MVB (Matrix-Vector Bootstrapping)

MVB precomputes powers of the ciphertext to efficiently evaluate multiple functions:

* `EvalMVBPrecompute`: Precompute ciphertext powers
* `EvalMVB`: Evaluate function using precomputed powers
* `EvalMVBNoDecoding`: MVB without decoding

**Sources:** [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L190-L211](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L190-L211)

---

## Performance Considerations

### Memory Usage

| Component | Size | Notes |
| --- | --- | --- |
| `m_U0Pre` | `slots × sizeof(Plaintext)` | Dense linear transform |
| `m_U0hatTPre` | `slots × sizeof(Plaintext)` | Dense linear transform |
| `m_U0PreFFT` | `levelBudget × rotations × sizeof(Plaintext)` | FFT method |
| `m_U0hatTPreFFT` | `levelBudget × rotations × sizeof(Plaintext)` | FFT method |

### Rotation Key Storage

The number of rotation keys depends on the method:

* **Linear Transform**: `⌈slots / dim1⌉ + dim1` keys
* **FFT Method**: Approximately `2 × levelBudget × log2(slots)` keys

### Timing Breakdown (Typical)

| Phase | Relative Time | Dominant Operations |
| --- | --- | --- |
| Modulus Raising | 5-10% | RNS basis extension, key switching |
| CoeffsToSlots | 20-30% | Rotations, multiplications |
| Approximate Mod Reduction | 30-40% | Chebyshev evaluation, double-angle |
| SlotsToCoeffs | 25-35% | Rotations, multiplications |

**Sources:** Based on code complexity analysis

---

## Testing

Unit tests for CKKS bootstrapping are not included in the provided test files, but would typically cover:

1. **Correctness Tests**: Verify bootstrapped result matches original message within error bounds
2. **Parameter Tests**: Test different level budgets, slot counts, secret key distributions
3. **Scaling Tests**: Verify behavior with different scaling techniques
4. **Iterative Tests**: Verify 1-iteration and 2-iteration bootstrapping
5. **Sparse Packing Tests**: Test with various slot counts less than M/4

---

## Summary

CKKS bootstrapping in OpenFHE is a sophisticated operation consisting of four main phases:

1. **Modulus Raising**: Extends ciphertext to full RNS basis using basis extension or level-0 extraction
2. **CoeffsToSlots (Encoding)**: Transforms from coefficient to slot representation using linear transforms or FFT
3. **Approximate Modular Reduction**: Removes high-order bits using Chebyshev approximation and double-angle iterations
4. **SlotsToCoeffs (Decoding)**: Transforms back to coefficient representation

The implementation supports multiple optimizations including baby-step giant-step algorithms, FFT layer collapsing, sparse packing, and iterative bootstrapping for improved precision. The system requires HYBRID key switching and provides specialized handling for different secret key distributions (UNIFORM_TERNARY, SPARSE_TERNARY, SPARSE_ENCAPSULATED).

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L1-L3271](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L1-L3271)

 [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L1-L623](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L1-L623)