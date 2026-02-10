# CKKS Encoding and Basic Operations

> **Relevant source files**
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

This page explains the CKKS encoding mechanism and basic homomorphic operations in OpenFHE. It covers:

* **CKKSPackedEncoding**: The encoding class that transforms complex/real vectors into polynomial representations
* **FFT Transforms**: How discrete Fourier transforms enable slot-based encoding
* **Scaling Factors**: Management of precision and noise during encoding and operations
* **Basic Operations**: Homomorphic addition, subtraction, and multiplication on encrypted data

For information about rescaling and modulus reduction, see [CKKS Scaling and Rescaling](/pfsongzw/openfhe-development/4.2-ckks-scaling-and-rescaling). For bootstrapping details, see [CKKS Bootstrapping](/pfsongzw/openfhe-development/4.3-ckks-bootstrapping).

---

## CKKSPackedEncoding Overview

The `CKKSPackedEncoding` class in [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp)

 provides the encoding/decoding interface between complex number vectors and polynomial representations suitable for CKKS encryption.

### Key Characteristics

| Property | Description |
| --- | --- |
| **Data Type** | `std::vector<std::complex<double>>` input values |
| **Slots** | Number of values that can be encoded (typically N/2 where N is ring dimension) |
| **Scaling Factor** | Controls precision vs noise tradeoff |
| **Noise Scale Degree** | Tracks multiplicative depth (starts at 1, increases with multiplications) |
| **Format** | Uses DCRT (Double-CRT) representation for RNS operations |

The encoding uses **FFT-based transforms** to map slot values to polynomial coefficients, enabling efficient SIMD-style operations on encrypted data.

**Sources:** [src/pke/lib/encoding/ckkspackedencoding.cpp L115-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L115-L334)

---

## Encoding Process Flow

The encoding process transforms complex vectors into polynomial form suitable for encryption.

### Encoding Workflow

```mermaid
flowchart TD

Input["Input Vectorstd::vector<std::complex<double>>size ≤ slots"]
Resize["Resize to slotsPad with zeros if needed"]
IFFT["Inverse FFTDiscreteFourierTransform::FFTSpecialInv()"]
ScaleCalc["Calculate ScalingBased on noiseScaleDeg"]
Convert["Convert to CRT RepresentationSplit real/imaginary parts"]
ApplyScale["Apply Scaling FactorMultiply by 2^p or scalingFactor^d"]
Output["DCRTPolyEncoded plaintext"]

    Input --> Resize
    Resize --> IFFT
    IFFT --> ScaleCalc
    ScaleCalc --> Convert
    Convert --> ApplyScale
    ApplyScale --> Output
```

**Sources:** [src/pke/lib/encoding/ckkspackedencoding.cpp L115-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L115-L334)

### FFT Transform Details

The inverse FFT operation in [src/pke/lib/encoding/ckkspackedencoding.cpp

132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L132-L132)

 converts slot values from **evaluation domain** to **coefficient domain**:

```
inverse[i] ← (1/N) * Σ(k=0 to N-1) value[k] * exp(-j*2π*i*k/N)
```

After FFT:

* Real parts of `inverse[i]` map to coefficients at positions `i`
* Imaginary parts map to coefficients at positions `i + slots`

This split representation is visible in [src/pke/lib/encoding/ckkspackedencoding.cpp L282-L283](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L282-L283)

:

```
temp[i]         = (re < 0) ? MaxBitValue + re : re;
temp[i + slots] = (im < 0) ? MaxBitValue + im : im;
```

### Scaling Factor Application

The encoding applies scaling in two stages:

1. **Initial Scaling**: Multiply by `scalingFactor` (or `2^p` for 128-bit) to preserve precision
2. **Depth Scaling**: For `noiseScaleDeg > 1`, multiply by `scalingFactor^(noiseScaleDeg-1)`

This is implemented in [src/pke/lib/encoding/ckkspackedencoding.cpp L303-L309](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L303-L309)

:

```
std::vector<DCRTPoly::Integer> crtPowP(numTowers, intPowP);
auto currPowP = crtPowP;
for (size_t i = 2; i < noiseScaleDeg; ++i)
    currPowP = CKKSPackedEncoding::CRTMult(currPowP, crtPowP, moduli);

if (noiseScaleDeg > 1)
    encodedVectorDCRT = encodedVectorDCRT.Times(currPowP);
```

**Scaling Techniques:**

| Technique | Description | Scaling Factor |
| --- | --- | --- |
| `FIXEDMANUAL` | User manually manages scaling | `2^p` where p is plaintext modulus bits |
| `FIXEDAUTO` | Automatic but fixed scaling | `2^p` |
| `FLEXIBLEAUTO` | Dynamic scaling factor per level | Varies by level, typically closest to modulus |
| `FLEXIBLEAUTOEXT` | Extended flexible with extra precision | Similar to FLEXIBLEAUTO but level 0 handled specially |

**Sources:** [src/pke/lib/encoding/ckkspackedencoding.cpp L115-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L115-L334)

 [src/pke/include/constants-lattice.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-lattice.h)

---

## Decoding Process

Decoding reverses the encoding transformation to extract plaintext values from a polynomial.

### Decoding Workflow

```mermaid
flowchart TD

Input["DCRTPolyEncoded polynomial"]
Extract["Extract CoefficientsReal from [0..slots)Imaginary from [slots..2*slots)"]
Descale["Descale ValuesDivide by 2^p or scalingFactor"]
FFT["Forward FFTDiscreteFourierTransform::FFTSpecial()"]
Output["std::vector<std::complex<double>>Decoded values"]

    Input --> Extract
    Extract --> Descale
    Descale --> FFT
    FFT --> Output
```

The extraction step in [src/pke/lib/encoding/ckkspackedencoding.cpp L356-L366](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L356-L366)

 reads coefficients modulo q and converts them to signed values:

```
if (GetElement<NativePoly>()[idx] > qHalf)
    cur.real(-((q - GetElement<NativePoly>()[idx])).ConvertToDouble());
else
    cur.real((GetElement<NativePoly>()[idx]).ConvertToDouble());
```

The descaling factor depends on the scaling technique [src/pke/lib/encoding/ckkspackedencoding.cpp L346-L383](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L346-L383)

:

* **FLEXIBLEAUTO/FLEXIBLEAUTOEXT**: `powP = pow(scalingFactor, -1)`
* **FIXEDMANUAL/FIXEDAUTO**: `powP = pow(2, -p * (noiseScaleDeg - 1))`

**Sources:** [src/pke/lib/encoding/ckkspackedencoding.cpp L336-L436](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L336-L436)

---

## Basic Homomorphic Operations

The `LeveledSHECKKSRNS` class implements basic homomorphic operations on CKKS ciphertexts.

### Operation Architecture

```mermaid
flowchart TD

subgraph Internal_Processing ["Internal Processing"]
end

subgraph Multiplication_Operations ["Multiplication Operations"]
end

subgraph Subtraction_Operations ["Subtraction Operations"]
end

subgraph Addition_Operations ["Addition Operations"]
end

EvalAdd["EvalAdd()ct + ct"]
EvalAddConst["EvalAdd()ct + constant"]
EvalAddPt["EvalAdd()ct + plaintext"]
EvalAddInPlace["EvalAddInPlace()In-place variants"]
EvalSub["EvalSub()ct - ct"]
EvalSubConst["EvalSub()ct - constant"]
EvalSubPt["EvalSub()ct - plaintext"]
EvalSubInPlace["EvalSubInPlace()In-place variants"]
EvalMult["EvalMult()ct * ct"]
EvalMultConst["EvalMult()ct * constant"]
EvalMultPt["EvalMult()ct * plaintext"]
EvalMultInPlace["EvalMultInPlace()In-place variants"]
AdjustLevels["AdjustForAddOrSubInPlace()Level/depth alignment"]
GetElement["GetElementForEvalAddOrSub()Convert constant to CRT"]
ModReduce["ModReduceInternalInPlace()Drop towers + rescale"]
EvalMultCore["EvalMultCoreInPlace()Core multiplication"]

    EvalAdd --> AdjustLevels
    EvalAddConst --> GetElement
    EvalSub --> AdjustLevels
    EvalMult --> ModReduce
    EvalMultConst --> GetElement
    EvalMultConst --> EvalMultCore
```

**Sources:** [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h L48-L199](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h#L48-L199)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L50-L153](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L50-L153)

### Addition: EvalAdd / EvalAddInPlace

Addition operations preserve the noise scale degree and scaling factor. The main challenge is ensuring operands are at compatible levels.

**Key Implementation:**

* [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L54-L63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L54-L63)

 - Main `EvalAdd` function
* [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L60-L63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L60-L63)

 - In-place variant

**Algorithm:**

1. Clone first ciphertext if needed
2. Adjust levels/depths if operands differ (via inherited `AdjustForAddOrSubInPlace`)
3. Perform element-wise polynomial addition
4. Result maintains same `noiseScaleDeg` and `scalingFactor`

**Adding Constants:**

When adding a constant (double or complex) in [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L54-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L54-L95)

 the constant must be:

1. Scaled by the ciphertext's scaling factor
2. Multiplied by scaling factor raised to `(noiseScaleDeg - 1)` power
3. Converted to CRT representation for each tower

For complex constants, real and imaginary parts are encoded at positions 0 and N/2 respectively [src/pke/lib/encoding/ckkspackedencoding.cpp L82-L94](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L82-L94)

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L50-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L50-L95)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L46-L108](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L46-L108)

### Subtraction: EvalSub / EvalSubInPlace

Subtraction is analogous to addition but performs element-wise polynomial subtraction.

**Key Implementation:**

* [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L101-L109](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L101-L109)

 - Constant subtraction

Subtraction with constants follows the same scaling rules as addition.

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L101-L109](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L101-L109)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L114-L176](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L114-L176)

### Multiplication: EvalMult / EvalMultInPlace

Multiplication is more complex as it affects the noise scale degree and may require rescaling.

**Operation Flow:**

```mermaid
flowchart TD

Input["Input CiphertextnoiseScaleDeg = d"]
CheckDepth["Check noiseScaleDeg"]
ModReduce["ModReduceInternalInPlace()if d = 2 and not FIXEDMANUAL"]
MultCore["EvalMultCoreInPlace()Multiply by constant/plaintext"]
UpdateScale["Update scalingFactorscalingFactor *= operand_scale"]
Result["ResultscalingFactor updated"]

    Input --> CheckDepth
    CheckDepth --> ModReduce
    CheckDepth --> MultCore
    ModReduce --> MultCore
    MultCore --> UpdateScale
    UpdateScale --> Result
```

**Key Implementation Points:**

1. **Pre-Multiplication Rescaling** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L122-L128](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L122-L128)

:

```
if (cryptoParams->GetScalingTechnique() != FIXEDMANUAL) {
    if (ciphertext->GetNoiseScaleDeg() == 2)
        ModReduceInternalInPlace(ciphertext, cryptoParams->GetCompositeDegree());
}
```

This prevents depth from growing beyond 2.
2. **Constant Multiplication** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L444-L520](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L444-L520)

:

* Convert constant to CRT representation across all towers
* Handle large constants via `approxFactor` to avoid overflow
* Apply scaling factor based on current level
3. **Scaling Factor Update** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L147-L152](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L147-L152)

:

```
if (cryptoParams->GetScalingTechnique() != NORESCALE)
    ciphertext->SetScalingFactor(ciphertext->GetScalingFactor() * 
                                 ciphertext->GetScalingFactor());
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L116-L153](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L116-L153)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L396-L520](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L396-L520)

---

## Scaling Factor Management

Scaling factors are critical for maintaining precision in CKKS operations. The system tracks both the scaling factor value and the noise scale degree.

### Noise Scale Degree

The `noiseScaleDeg` field tracks the multiplicative depth:

* **Initial encoding**: `noiseScaleDeg = 1`
* **After multiplication**: `noiseScaleDeg = 2` (before rescaling)
* **After modulus reduction**: `noiseScaleDeg` decreases back to 1

### GetElementForEvalAddOrSub

This helper function [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L261-L393](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L261-L393)

 converts a double constant to CRT representation suitable for addition:

**Algorithm:**

1. **Calculate effective scaling**: `scFactor = cryptoParams->GetScalingFactorReal(level)`
2. **Detect overflow risk**: Compute `logApprox` if `operand * scFactor` exceeds 60 bits
3. **Initial CRT constant**: `scConstant = (uint64_t)(operand * scFactor / approxFactor + 0.5)`
4. **Iterative scaling**: Multiply by `approxFactor` in steps via CRT multiplication
5. **Depth adjustment**: Multiply by `scFactor^(noiseScaleDeg-1)` for proper depth

**Scaling Techniques Impact:**

| Technique | Level 0 Handling | Depth Scaling |
| --- | --- | --- |
| `FIXEDMANUAL/FIXEDAUTO` | Standard 2^p | Multiply by 2^p for each depth |
| `FLEXIBLEAUTO` | Modulus-dependent | Multiply by actual scaling factor |
| `FLEXIBLEAUTOEXT` | Special: `GetScalingFactorRealBig()` | Similar to FLEXIBLEAUTO |
| `COMPOSITESCALING*` | Support 128-bit scaling | Complex multi-step scaling |

**Example from [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L384-L390](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L384-L390)

:**

```
DCRTPoly::Integer intScFactor = static_cast<uint64_t>(scFactor + 0.5);
std::vector<DCRTPoly::Integer> crtScFactor(sizeQl, intScFactor);

for (uint32_t i = 1; i < ciphertext->GetNoiseScaleDeg(); i++) {
    crtConstant = CKKSPackedEncoding::CRTMult(crtConstant, crtScFactor, moduli);
}
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L261-L393](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L261-L393)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L396-L520](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L396-L520)

### GetElementForEvalMult

Similar to `GetElementForEvalAddOrSub`, but tailored for multiplication constants [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L444-L520](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L444-L520)

**Differences:**

* No depth-based scaling (multiplication changes depth inherently)
* Uses current level's scaling factor directly
* Handles 128-bit integers for NATIVEINT=128 builds

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L444-L520](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L444-L520)

---

## Code Organization

### Class Hierarchy

```mermaid
flowchart TD

LeveledSHEBase["LeveledSHEBase<DCRTPoly>schemebase/base-leveledshe.h"]
LeveledSHERNS["LeveledSHERNSschemerns/rns-leveledshe.hCommon RNS operations"]
LeveledSHECKKSRNS["LeveledSHECKKSRNSscheme/ckksrns/ckksrns-leveledshe.hCKKS-specific operations"]
CKKSPackedEncoding["CKKSPackedEncodingencoding/ckkspackedencoding.cppEncoding/Decoding logic"]
PlaintextEncoding["PlaintextEncodingBase encoding interface"]

    LeveledSHEBase --> LeveledSHERNS
    LeveledSHERNS --> LeveledSHECKKSRNS
    PlaintextEncoding --> CKKSPackedEncoding
    LeveledSHECKKSRNS --> CKKSPackedEncoding
```

**Key Files:**

| File | Purpose |
| --- | --- |
| [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp) | Encode/decode implementation with FFT |
| [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp) | CKKS-specific Add/Sub/Mult operations |
| [src/pke/lib/schemerns/rns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp) | Common RNS-based operations (adjustment, morphing) |
| [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h) | CKKS operation interfaces |

**Sources:** [src/pke/lib/encoding/ckkspackedencoding.cpp L1-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L1-L50)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L1-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L1-L50)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L1-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L1-L50)

---

## Testing and Validation

The test suite in [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)

 validates encoding and operations across parameter combinations.

### Test Coverage

**Test Types:**

| Test Case | Description | File Location |
| --- | --- | --- |
| `ADD_PACKED` | Addition of two ciphertexts | [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp <br> 54](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L54-L54) |
| `MULT_PACKED` | Multiplication of two ciphertexts | [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp <br> 55](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L55-L55) |
| `ADD_PACKED_PRECISION` | Precision comparison for additions | [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp <br> 66](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L66-L66) |
| `MULT_PACKED_PRECISION` | Precision comparison for multiplications | [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp <br> 67](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L67-L67) |

**Parameter Variations:**

Tests are parameterized across:

* **Scaling Techniques**: FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT
* **Key Switching**: BV vs HYBRID
* **Slot Configurations**: Full slots (N/2), partial slots (32), sparse (8)
* **Security Distributions**: UNIFORM_TERNARY, SPARSE_TERNARY, SPARSE_ENCAPSULATED

**Example Test Definition** [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp L185-L193](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L185-L193)

:

```
{ ADD_PACKED, "01", {CKKSRNS_SCHEME, RING_DIM, 7, DFLT, DSIZE, BATCH, 
                     DFLT, DFLT, DFLT, HEStd_NotSet, BV, FIXEDMANUAL, 
                     DFLT, DFLT, DFLT, DFLT, DFLT, DFLT, DFLT, DFLT}, 0},
```

**Sources:** [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp L52-L330](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L52-L330)

---

## Summary

The CKKS encoding and basic operations system provides:

1. **Flexible Encoding**: `CKKSPackedEncoding` transforms complex vectors to polynomials via FFT with configurable scaling
2. **Precision Management**: Scaling factors and noise scale degrees track computational depth
3. **SIMD Operations**: Slot-based encoding enables parallel operations on multiple values
4. **Automatic Rescaling**: Operations handle scaling factor adjustments based on technique (FIXED* vs FLEXIBLE*)
5. **CRT Representation**: DCRTPoly enables efficient modular arithmetic across RNS towers

**Next Steps:**

* For modulus reduction and rescaling details, see [CKKS Scaling and Rescaling](/pfsongzw/openfhe-development/4.2-ckks-scaling-and-rescaling)
* For noise refresh and bootstrapping, see [CKKS Bootstrapping](/pfsongzw/openfhe-development/4.3-ckks-bootstrapping)
* For advanced operations like rotations and polynomial evaluation, see [CKKS Advanced Features](/pfsongzw/openfhe-development/4.4-ckks-advanced-features)

**Sources:** [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)

 [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)