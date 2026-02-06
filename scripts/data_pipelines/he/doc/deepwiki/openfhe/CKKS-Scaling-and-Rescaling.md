# CKKS Scaling and Rescaling

> **Relevant source files**
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h)
> * [src/pke/include/schemerns/rns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h)
> * [src/pke/include/schemerns/rns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h)
> * [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/lib/schemerns/rns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp)

## Purpose and Scope

This document explains the scaling and rescaling mechanisms in the CKKS scheme as implemented in OpenFHE. CKKS is an approximate arithmetic scheme that requires careful management of scaling factors to maintain precision and control noise growth during homomorphic operations. This page covers:

* The different scaling techniques available (FIXEDMANUAL, FLEXIBLEAUTO, etc.)
* The rescaling (ModReduce) operation that manages noise and scaling factors
* Level reduction operations
* Automatic vs manual scaling factor management
* Composite scaling for large scaling factors

For general CKKS encoding and basic operations, see [CKKS Encoding and Basic Operations](/pfsongzw/openfhe-development/4.1-ckks-encoding-and-basic-operations). For CKKS bootstrapping, see [CKKS Bootstrapping](/pfsongzw/openfhe-development/4.3-ckks-bootstrapping). For parameter configuration, see [Parameter Configuration](/pfsongzw/openfhe-development/3.1-parameter-configuration).

---

## Overview of Scaling in CKKS

CKKS represents plaintext values with an implicit scaling factor. When encoding a real number `x`, it is multiplied by a scaling factor `Δ` and rounded to the nearest integer. During decryption, the result is divided by the scaling factor to recover the approximate plaintext.

### Why Scaling Matters

```mermaid
flowchart TD

Plaintext["Plaintext x"]
Encode["Encode: round(x·Δ)"]
Encrypted["Ciphertext (mod q)"]
Operations["Homomorphic Ops"]
EncryptedResult["Result Ciphertext"]
Decrypt["Decrypt"]
Divide["Divide by Δ"]

    Plaintext --> Encode
    Encode --> Encrypted
    Encrypted --> Operations
    Operations --> EncryptedResult
    EncryptedResult --> Decrypt
    Decrypt --> Divide
    Divide --> Result
```

**Key challenges:**

1. **Multiplication increases scaling factor**: `Enc(x·Δ) × Enc(y·Δ) = Enc(xy·Δ²)`
2. **Noise grows with scaling factor**: Larger `Δ²` means more noise
3. **Modulus consumption**: Each multiplication consumes modulus space

**Solution**: The `ModReduce` operation (rescaling) divides the ciphertext by the last modulus in the chain, reducing both the scaling factor and noise back to manageable levels.

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L185)

---

## Scaling Techniques

OpenFHE supports multiple scaling techniques, each with different trade-offs between automation and control.

| Scaling Technique | Description | Scaling Factor Behavior | Use Case |
| --- | --- | --- | --- |
| `FIXEDMANUAL` | User manually calls `ModReduce` | Fixed: 2^p where p is plaintext modulus | Maximum control, legacy compatibility |
| `FIXEDAUTO` | Not implemented in CKKS | - | - |
| `FLEXIBLEAUTO` | Automatic rescaling, flexible moduli | Varies per level: q_i | Ease of use, exact moduli |
| `FLEXIBLEAUTOEXT` | FLEXIBLEAUTO with extended first modulus | Varies, larger first modulus | Deep circuits, more precision |
| `COMPOSITESCALINGAUTO` | Automatic, composite degree > 1 | Product of d consecutive moduli | Large scaling factors (>64 bits) |
| `COMPOSITESCALINGMANUAL` | Manual control with composite degree | Product of d consecutive moduli | Large scaling factors with control |
| `NORESCALE` | No rescaling (not typical for CKKS) | Not applicable | Special debugging scenarios |

```mermaid
flowchart TD

ScalingTechnique["ScalingTechnique Enum"]
FIXEDMANUAL["FIXEDMANUALUser calls ModReduceSF = 2^p"]
FLEXIBLEAUTO["FLEXIBLEAUTOAuto rescalingSF = q_i"]
FLEXIBLEAUTOEXT["FLEXIBLEAUTOEXTAuto + large first modSF varies"]
COMPOSITESCALINGAUTO["COMPOSITESCALINGAUTOAuto + compositeSF = q_i...q_(i+d-1)"]
COMPOSITESCALINGMANUAL["COMPOSITESCALINGMANUALManual + compositeSF = q_i...q_(i+d-1)"]
UseCaseManual["Max controlLegacy support"]
UseCaseAuto["Ease of useStandard depths"]
UseCaseExt["Deep circuitsHigh precision"]
UseCaseComp["128+ bit SFVery deep circuits"]

    ScalingTechnique --> FIXEDMANUAL
    ScalingTechnique --> FLEXIBLEAUTO
    ScalingTechnique --> FLEXIBLEAUTOEXT
    ScalingTechnique --> COMPOSITESCALINGAUTO
    ScalingTechnique --> COMPOSITESCALINGMANUAL
    FIXEDMANUAL --> UseCaseManual
    FLEXIBLEAUTO --> UseCaseAuto
    FLEXIBLEAUTOEXT --> UseCaseExt
    COMPOSITESCALINGAUTO --> UseCaseComp
```

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h

64](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L64-L64)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L58-L63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L58-L63)

---

## Scaling Factor Management

### Scaling Factor Storage

CKKS ciphertexts track two key pieces of state related to scaling:

```mermaid
flowchart TD

Ciphertext["Ciphertext"]
ScalingFactor["m_scalingFactor(double)"]
NoiseScaleDeg["m_noiseScaleDeg(uint32_t)"]
Level["m_level(uint32_t)"]
Deg1["1: Normal stateReady for mult"]
Deg2["2: After multNeeds rescale"]

    Ciphertext --> ScalingFactor
    Ciphertext --> NoiseScaleDeg
    Ciphertext --> Level
    NoiseScaleDeg --> Deg1
    NoiseScaleDeg --> Deg2
```

* **`m_scalingFactor`**: Current scaling factor (stored as `double`)
* **`m_noiseScaleDeg`**: Noise scale degree (1 = normal, 2 = after multiplication)
* **`m_level`**: Current level in modulus chain (increases as towers drop)

### Computing Scaling Factors

The `CryptoParametersRNS` class computes scaling factors based on the technique:

**FIXEDMANUAL:**

```
// Always returns 2^p
double GetScalingFactorReal(uint32_t l = 0) const {
    return m_approxSF;  // = pow(2, plaintextModulus)
}
```

**FLEXIBLEAUTO/FLEXIBLEAUTOEXT:**

```
// Returns pre-computed scaling factor for level l
double GetScalingFactorReal(uint32_t l = 0) const {
    if (l >= m_scalingFactorsReal.size()) {
        return m_approxSF;
    }
    return m_scalingFactorsReal[l];  // = q_l (modulus at level l)
}
```

**COMPOSITESCALING:**

```
// Returns product of compositeDegree moduli
// m_scalingFactorsReal[l] = q_l * q_(l+1) * ... * q_(l+d-1)
```

### Modulus Reduction Factors

During rescaling, the ciphertext is divided by a modulus. The reduction factor is retrieved via:

```
double GetModReduceFactor(uint32_t l = 0) const {
    if (m_scalTechnique == FLEXIBLEAUTO || 
        m_scalTechnique == FLEXIBLEAUTOEXT ||
        m_scalTechnique == COMPOSITESCALINGAUTO || 
        m_scalTechnique == COMPOSITESCALINGMANUAL) {
        return m_dmoduliQ[l];  // The modulus being dropped
    }
    return m_approxSF;  // For FIXEDMANUAL
}
```

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L618-L659](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L618-L659)

---

## Rescaling (ModReduce) Operation

### The ModReduceInternalInPlace Algorithm

The core rescaling operation is implemented in `ModReduceInternalInPlace`:

```mermaid
flowchart TD

Start["Input: Ciphertext ctnoiseScaleDeg = 2scalingFactor = Δ²"]
GetParams["Get crypto parameterssizeQ, sizeQl"]
LoopLevels["For each level to drop(usually 1 or d)"]
DropAndScale["For each element in ct:DropLastElementAndScale()"]
PrecomputedTables["Uses precomputed:QlQlInvModqlDivqlModqqlInvModq"]
UpdateNoise["noiseScaleDeg -= levels/d"]
UpdateLevel["level += levels"]
UpdateSF["For each dropped level:scalingFactor /= modReduceFactor"]
End["Output: Rescaled ciphertextnoiseScaleDeg = 1scalingFactor = Δ"]

    Start --> GetParams
    GetParams --> LoopLevels
    LoopLevels --> DropAndScale
    DropAndScale --> PrecomputedTables
    PrecomputedTables --> UpdateNoise
    UpdateNoise --> UpdateLevel
    UpdateLevel --> UpdateSF
    UpdateSF --> End
```

**Implementation details:**

[src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L185)

```
void LeveledSHECKKSRNS::ModReduceInternalInPlace(
    Ciphertext<DCRTPoly>& ciphertext, size_t levels) const {
    
    const auto cryptoParams = std::dynamic_pointer_cast<CryptoParametersCKKSRNS>(
        ciphertext->GetCryptoParameters());
    auto& cv = ciphertext->GetElements();
    
    size_t sizeQ  = cryptoParams->GetElementParams()->GetParams().size();
    size_t sizeQl = cv[0].GetNumOfElements();
    size_t diffQl = sizeQ - sizeQl;
    
    // Drop towers and rescale
    for (size_t l = 0; l < levels; ++l) {
        for (size_t i = 0; i < cv.size(); ++i) {
            cv[i].DropLastElementAndScale(
                cryptoParams->GetQlQlInvModqlDivqlModq(diffQl + l),
                cryptoParams->GetqlInvModq(diffQl + l));
        }
    }
    
    // Update state
    ciphertext->SetNoiseScaleDeg(
        ciphertext->GetNoiseScaleDeg() - levels / cryptoParams->GetCompositeDegree());
    ciphertext->SetLevel(ciphertext->GetLevel() + levels);
    
    // Update scaling factor
    for (size_t i = 0; i < levels; ++i) {
        double modReduceFactor = cryptoParams->GetModReduceFactor(sizeQl - 1 - i);
        ciphertext->SetScalingFactor(
            ciphertext->GetScalingFactor() / modReduceFactor);
    }
}
```

### DropLastElementAndScale Operation

This RNS-level operation performs the actual rescaling:

1. **Drop the last RNS tower**: Remove the component modulo `q_l`
2. **Scale remaining towers**: Multiply by `[Q^(l) * [Q^(l)^(-1)]_{q_l} / q_l]_{q_i}` for each remaining tower `i`
3. **Apply inverse**: Multiply by `[q_l^(-1)]_{q_i}` to complete the rescaling

The precomputed tables `QlQlInvModqlDivqlModq` and `qlInvModq` enable efficient implementation of this operation in RNS representation.

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L185)

 [src/pke/include/schemerns/rns-cryptoparameters.h L313-L343](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L313-L343)

---

## Level Reduction vs Modulus Reduction

OpenFHE distinguishes between two types of tower dropping operations:

### ModReduce (Modulus Reduction with Rescaling)

**Purpose**: Reduce noise AND adjust scaling factor after multiplication

```mermaid
flowchart TD

Before["Before ModReduceTowers: q0,q1,q2,q3SF = Δ²noiseScaleDeg = 2"]
ModReduce["ModReduce"]
After["After ModReduceTowers: q0,q1,q2SF = ΔnoiseScaleDeg = 1"]

    Before --> ModReduce
    ModReduce --> After
```

**When used**: After multiplication or when `noiseScaleDeg == 2`

### LevelReduce (Level Reduction without Rescaling)

**Purpose**: Drop towers without changing scaling factor (plaintext unchanged)

```mermaid
flowchart TD

Before2["Before LevelReduceTowers: q0,q1,q2,q3SF = ΔnoiseScaleDeg = 1"]
LevelReduce["LevelReduce"]
After2["After LevelReduceTowers: q0,q1,q2SF = ΔnoiseScaleDeg = 1"]

    Before2 --> LevelReduce
    LevelReduce --> After2
```

**When used**: To align levels between ciphertexts for addition/subtraction

[src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L191-L195](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L191-L195)

```
void LeveledSHECKKSRNS::LevelReduceInternalInPlace(
    Ciphertext<DCRTPoly>& ciphertext, size_t levels) const {
    for (auto& element : ciphertext->GetElements())
        element.DropLastElements(levels);
    ciphertext->SetLevel(ciphertext->GetLevel() + levels);
    // Note: No change to scalingFactor or noiseScaleDeg
}
```

### Comparison Table

| Aspect | ModReduce | LevelReduce |
| --- | --- | --- |
| **Drops towers** | ✓ | ✓ |
| **Updates level** | ✓ | ✓ |
| **Changes scaling factor** | ✓ | ✗ |
| **Updates noiseScaleDeg** | ✓ (2→1) | ✗ |
| **Changes plaintext** | ✗ (approximately) | ✗ (exactly) |
| **Typical use** | After multiplication | Aligning levels for add/sub |

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L195](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L195)

---

## Automatic Rescaling in Operations

### Multiplication with Automatic Rescaling

For non-FIXEDMANUAL techniques, multiplication automatically rescales when `noiseScaleDeg == 2`:

```
#mermaid-aotmznimte9{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;fill:#333;}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#mermaid-aotmznimte9 .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#mermaid-aotmznimte9 .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#mermaid-aotmznimte9 .error-icon{fill:#dddddd;}#mermaid-aotmznimte9 .error-text{fill:#222222;stroke:#222222;}#mermaid-aotmznimte9 .edge-thickness-normal{stroke-width:1px;}#mermaid-aotmznimte9 .edge-thickness-thick{stroke-width:3.5px;}#mermaid-aotmznimte9 .edge-pattern-solid{stroke-dasharray:0;}#mermaid-aotmznimte9 .edge-thickness-invisible{stroke-width:0;fill:none;}#mermaid-aotmznimte9 .edge-pattern-dashed{stroke-dasharray:3;}#mermaid-aotmznimte9 .edge-pattern-dotted{stroke-dasharray:2;}#mermaid-aotmznimte9 .marker{fill:#999;stroke:#999;}#mermaid-aotmznimte9 .marker.cross{stroke:#999;}#mermaid-aotmznimte9 svg{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;}#mermaid-aotmznimte9 p{margin:0;}#mermaid-aotmznimte9 defs #statediagram-barbEnd{fill:#999;stroke:#999;}#mermaid-aotmznimte9 g.stateGroup text{fill:#dddddd;stroke:none;font-size:10px;}#mermaid-aotmznimte9 g.stateGroup text{fill:#333;stroke:none;font-size:10px;}#mermaid-aotmznimte9 g.stateGroup .state-title{font-weight:bolder;fill:#333;}#mermaid-aotmznimte9 g.stateGroup rect{fill:#ffffff;stroke:#dddddd;}#mermaid-aotmznimte9 g.stateGroup line{stroke:#999;stroke-width:1;}#mermaid-aotmznimte9 .transition{stroke:#999;stroke-width:1;fill:none;}#mermaid-aotmznimte9 .stateGroup .composit{fill:#f4f4f4;border-bottom:1px;}#mermaid-aotmznimte9 .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#mermaid-aotmznimte9 .state-note{stroke:#e6d280;fill:#fff5ad;}#mermaid-aotmznimte9 .state-note text{fill:#333;stroke:none;font-size:10px;}#mermaid-aotmznimte9 .stateLabel .box{stroke:none;stroke-width:0;fill:#ffffff;opacity:0.5;}#mermaid-aotmznimte9 .edgeLabel .label rect{fill:#ffffff;opacity:0.5;}#mermaid-aotmznimte9 .edgeLabel{background-color:#ffffff;text-align:center;}#mermaid-aotmznimte9 .edgeLabel p{background-color:#ffffff;}#mermaid-aotmznimte9 .edgeLabel rect{opacity:0.5;background-color:#ffffff;fill:#ffffff;}#mermaid-aotmznimte9 .edgeLabel .label text{fill:#333;}#mermaid-aotmznimte9 .label div .edgeLabel{color:#333;}#mermaid-aotmznimte9 .stateLabel text{fill:#333;font-size:10px;font-weight:bold;}#mermaid-aotmznimte9 .node circle.state-start{fill:#999;stroke:#999;}#mermaid-aotmznimte9 .node .fork-join{fill:#999;stroke:#999;}#mermaid-aotmznimte9 .node circle.state-end{fill:#dddddd;stroke:#f4f4f4;stroke-width:1.5;}#mermaid-aotmznimte9 .end-state-inner{fill:#f4f4f4;stroke-width:1.5;}#mermaid-aotmznimte9 .node rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-aotmznimte9 .node polygon{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-aotmznimte9 #statediagram-barbEnd{fill:#999;}#mermaid-aotmznimte9 .statediagram-cluster rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-aotmznimte9 .cluster-label,#mermaid-aotmznimte9 .nodeLabel{color:#333;}#mermaid-aotmznimte9 .statediagram-cluster rect.outer{rx:5px;ry:5px;}#mermaid-aotmznimte9 .statediagram-state .divider{stroke:#dddddd;}#mermaid-aotmznimte9 .statediagram-state .title-state{rx:5px;ry:5px;}#mermaid-aotmznimte9 .statediagram-cluster.statediagram-cluster .inner{fill:#f4f4f4;}#mermaid-aotmznimte9 .statediagram-cluster.statediagram-cluster-alt .inner{fill:#f8f8f8;}#mermaid-aotmznimte9 .statediagram-cluster .inner{rx:0;ry:0;}#mermaid-aotmznimte9 .statediagram-state rect.basic{rx:5px;ry:5px;}#mermaid-aotmznimte9 .statediagram-state rect.divider{stroke-dasharray:10,10;fill:#f8f8f8;}#mermaid-aotmznimte9 .note-edge{stroke-dasharray:5;}#mermaid-aotmznimte9 .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-aotmznimte9 .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-aotmznimte9 .statediagram-note text{fill:#333;}#mermaid-aotmznimte9 .statediagram-note .nodeLabel{color:#333;}#mermaid-aotmznimte9 .statediagram .edgeLabel{color:red;}#mermaid-aotmznimte9 #dependencyStart,#mermaid-aotmznimte9 #dependencyEnd{fill:#999;stroke:#999;stroke-width:1;}#mermaid-aotmznimte9 .statediagramTitleText{text-anchor:middle;font-size:18px;fill:#333;}#mermaid-aotmznimte9 :root{--mermaid-font-family:"trebuchet ms",verdana,arial,sans-serif;}EncryptnoiseScaleDeg=1EvalMultIs FIXEDMANUAL?YesNoUser must callModReducecc.ModReduce(ct)Is noiseScaleDeg=2?YesNoModReduceInternal(automatic)Next EvalMultFreshDeg1Deg2CheckTechniqueManualPathAutoPathDeg2WaitCheckDegAutoRescale
```

**Code flow for automatic rescaling:**

[src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L122-L129](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L122-L129)

```
void LeveledSHECKKSRNS::EvalMultInPlace(
    Ciphertext<DCRTPoly>& ciphertext, double operand) const {
    
    const auto cryptoParams = std::dynamic_pointer_cast<CryptoParametersCKKSRNS>(
        ciphertext->GetCryptoParameters());
    
    // Automatic rescaling for non-FIXEDMANUAL techniques
    if (cryptoParams->GetScalingTechnique() != FIXEDMANUAL) {
        if (ciphertext->GetNoiseScaleDeg() == 2)
            ModReduceInternalInPlace(ciphertext, 
                cryptoParams->GetCompositeDegree());
    }
    
    EvalMultCoreInPlace(ciphertext, operand);
}
```

### Automatic Level Adjustment for Add/Sub

When adding or subtracting ciphertexts at different levels, the library automatically adjusts them:

```mermaid
flowchart TD

Input["EvalAdd(ct1, ct2)"]
CheckTechnique["Is NORESCALE?"]
DirectAdd["EvalAddCoreInPlace"]
Adjust["AdjustForAddOrSubInPlace"]
CompareDepth["Compare noiseScaleDeg"]
CompareLevel["Compare level"]
ScenarioA["ct1.depth < ct2.depthMultiply ct1 by SF"]
ScenarioB["ct1.level < ct2.levelModReduce/LevelReduce ct1"]
ScenarioC["Levels matchDepths match"]
Result["Result ciphertext"]

    Input --> CheckTechnique
    CheckTechnique --> DirectAdd
    CheckTechnique --> Adjust
    Adjust --> CompareDepth
    CompareDepth --> CompareLevel
    CompareLevel --> ScenarioA
    CompareLevel --> ScenarioB
    CompareLevel --> ScenarioC
    ScenarioA --> DirectAdd
    ScenarioB --> DirectAdd
    ScenarioC --> DirectAdd
    DirectAdd --> Result
```

[src/pke/lib/schemerns/rns-leveledshe.cpp L53-L63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L53-L63)

```
void LeveledSHERNS::EvalAddInPlace(
    Ciphertext<DCRTPoly>& ciphertext1, 
    ConstCiphertext<DCRTPoly>& ciphertext2) const {
    
    auto st = std::dynamic_pointer_cast<CryptoParametersRNS>(
        ciphertext1->GetCryptoParameters())->GetScalingTechnique();
    
    if (st == NORESCALE) {
        EvalAddCoreInPlace(ciphertext1, ciphertext2);
    }
    else {
        auto c2 = ciphertext2->Clone();
        AdjustForAddOrSubInPlace(ciphertext1, c2);  // Automatic adjustment
        EvalAddCoreInPlace(ciphertext1, c2);
    }
}
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L122-L145](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L122-L145)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L46-L63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L46-L63)

---

## Composite Scaling

### Motivation

Standard 64-bit arithmetic limits scaling factors to approximately 2^60 before overflow issues arise. For deeper circuits or higher precision requirements, larger scaling factors are needed.

**Composite scaling** uses products of multiple moduli as the scaling factor, enabling 128-bit or larger scaling factors.

### Composite Degree Parameter

The `compositeDegree` parameter (denoted `d`) specifies how many consecutive moduli to use:

* **`d = 1`** (default): Traditional scaling, `SF = q_i`
* **`d = 2`**: Composite scaling, `SF = q_i × q_(i+1)`
* **`d ≥ 3`**: Higher composite degrees for even larger scaling factors

```mermaid
flowchart TD

Start["Configure Context"]
CheckSF["Check scalingModSize"]
Small["< 60 bits"]
Large[""]
Degree1["compositeDegree = 1(BASE_NUM_LEVELS_TO_DROP)"]
CalculateDegree["Calculate d based onscalingModSize andregisterWordSize"]
Degree2Plus["compositeDegree = d ≥ 2"]
TowerDrop1["Drop 1 tower perModReduce"]
TowerDropD["Drop d towers perModReduce"]

    Start --> CheckSF
    CheckSF --> Small
    CheckSF --> Large
    Small --> Degree1
    Large --> CalculateDegree
    CalculateDegree --> Degree2Plus
    Degree1 --> TowerDrop1
    Degree2Plus --> TowerDropD
```

### Automatic Configuration

[src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp)

 (referenced in crypto parameters)

The composite degree is automatically configured during parameter generation based on:

1. **`scalingModSize`**: Bit size of scaling factor
2. **`registerWordSize`**: Architecture word size (32, 48, or 64 bits)

**Example:**

* 60-bit scaling factor with 64-bit registers → `d = 1`
* 120-bit scaling factor with 64-bit registers → `d = 2`
* 180-bit scaling factor with 64-bit registers → `d = 3`

### Impact on Operations

**ModReduce with composite degree:**

```
// Drop d towers at once
ModReduceInternalInPlace(ciphertext, compositeDegree);

// Noise scale degree updates
noiseScaleDeg -= levels / compositeDegree;
// Example: levels=2, d=2 → noiseScaleDeg decreases by 1
```

**Multiplication with composite degree:**

```
if (ciphertext->GetNoiseScaleDeg() == 2) {
    // Automatically drop d towers
    ModReduceInternalInPlace(ciphertext, 
        cryptoParams->GetCompositeDegree());
}
```

### Composite Scaling Factor Computation

For `COMPOSITESCALINGAUTO` or `COMPOSITESCALINGMANUAL`:

```
SF_level_l = q_l × q_(l+1) × ... × q_(l+d-1)
```

The implementation handles 128-bit arithmetic when necessary:

[src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L296-L382](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L296-L382)

```
// Composite scaling support to 128-bit scaling factor
if (cryptoParams->GetScalingTechnique() == COMPOSITESCALINGAUTO ||
    cryptoParams->GetScalingTechnique() == COMPOSITESCALINGMANUAL) {
    
    // Check if scaling factor exceeds 64 bits
    int32_t logSF_cp = static_cast<int32_t>(std::ceil(std::log2(res)));
    if (logSF_cp < 64) {
        // Standard 64-bit path
        DCRTPoly::Integer intScFactor = static_cast<uint64_t>(scFactor + 0.5);
        // ...
    }
    else {
        // 128-bit path: split into smaller multiplications
        // Multiply scFactor in two steps to avoid overflow
        // ...
    }
}
```

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L672-L685](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L672-L685)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L343-L381](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L343-L381)

---

## Integration with Level and Depth Adjustment

### AdjustLevelsAndDepthInPlace

This method harmonizes two ciphertexts for operations by adjusting both levels and noise scale degrees:

```mermaid
flowchart TD

Start["Input: ct1, ct2"]
CompareLevels["Compare levels:c1lvl vs c2lvl"]
C1Lower["c1lvl < c2lvl"]
C2Lower["c1lvl > c2lvl"]
LevelsMatch["c1lvl == c2lvl"]
CheckC1Depth["Check ct1.depth"]
C1Depth2["depth = 2"]
C1Depth1["depth = 1"]
CheckC2Depth["Check ct2.depth"]
BothDepth2["ct2.depth = 2Rescale ct1 with adjustment"]
C2Depth1["ct2.depth = 1Rescale ct1, maybe LevelReduce"]
C2Depth2Scenario["Check ct2.depth = 2"]
MultAndLevel["Multiply ct1 by SFLevelReduce to match"]
JustLevel["ct2.depth = 1Just adjust levels"]
ModReduceAndLevel["ModReduce ct1+LevelReduce if needed"]
ModReduceAndLevel2["ModReduce ct1+LevelReduce if needed"]
Aligned["Ciphertexts aligned"]
SymmetricProcess["Symmetric processfor ct2"]
CheckDepthMatch["Compare depths"]
RaiseDepth["If depth mismatch:Multiply by SF"]

    Start --> CompareLevels
    CompareLevels --> C1Lower
    CompareLevels --> C2Lower
    CompareLevels --> LevelsMatch
    C1Lower --> CheckC1Depth
    CheckC1Depth --> C1Depth2
    CheckC1Depth --> C1Depth1
    C1Depth2 --> CheckC2Depth
    CheckC2Depth --> BothDepth2
    CheckC2Depth --> C2Depth1
    C1Depth1 --> C2Depth2Scenario
    C2Depth2Scenario --> MultAndLevel
    C2Depth2Scenario --> JustLevel
    BothDepth2 --> ModReduceAndLevel
    C2Depth1 --> ModReduceAndLevel2
    ModReduceAndLevel --> Aligned
    ModReduceAndLevel2 --> Aligned
    MultAndLevel --> Aligned
    JustLevel --> Aligned
    C2Lower --> SymmetricProcess
    LevelsMatch --> CheckDepthMatch
    CheckDepthMatch --> RaiseDepth
    RaiseDepth --> Aligned
```

[src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L612-L759](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L612-L759)

The algorithm handles complex scenarios:

1. **Level mismatch + both depth 2**: Rescale one with scaling factor adjustment
2. **Level mismatch + one depth 2, one depth 1**: Rescale depth-2, maybe level-reduce
3. **Level mismatch + both depth 1**: Multiply by scaling factor, level-reduce
4. **Level match + depth mismatch**: Multiply by scaling factor to equalize depths

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L612-L759](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L612-L759)

---

## Configuration Parameters

### CCParams for Scaling Configuration

When creating a CKKS context, scaling-related parameters are set through `CCParams`:

```
CCParams<CryptoContextCKKSRNS> parameters;

// Choose scaling technique
parameters.SetScalingTechnique(FLEXIBLEAUTO);  // or FIXEDMANUAL, etc.

// Set scaling modulus size (bits in scaling factor)
parameters.SetScalingModSize(59);

// Set first modulus size (typically larger for extended precision)
parameters.SetFirstModSize(60);

// For composite scaling (optional)
parameters.SetCompositeDegree(2);  // Drop 2 towers at a time

// For composite scaling, set register word size (32, 48, or 64)
parameters.SetRegisterWordSize(64);
```

### Parameter Validation

The validation logic ensures scaling technique compatibility:

[src/pke/lib/scheme/gencryptocontextparamsvalidation.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gencryptocontextparamsvalidation.cpp)

 (validation)

**Constraints:**

* **128-bit builds**: FLEXIBLEAUTO, FLEXIBLEAUTOEXT, COMPOSITESCALING not supported
* **FIXEDMANUAL**: Compatible with all key switching techniques
* **FLEXIBLE* and COMPOSITESCALING**: Require careful modulus chain configuration
* **Composite degree**: Must divide multiplicative depth evenly

**Sources:** [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L56-L147](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L56-L147)

 [src/pke/include/schemerns/rns-cryptoparameters.h L101-L146](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L101-L146)

---

## Practical Example: Scaling Through a Circuit

### Example Circuit Flow

```mermaid
sequenceDiagram
  participant User
  participant ct1
  participant ct2
  participant Lib

  Note over ct1: SF=2^40, depth=1, level=0
  Note over ct2: SF=2^40, depth=1, level=0
  User->Lib: EvalMult(ct1, ct2)
  Note over Lib: Result depth=2
  Lib-->User: result (depth=2)
  Note over User: SF=2^80, depth=2, level=0
  User->Lib: ModReduce(result)
  Lib-->User: result (depth=1)
  Note over User: SF=2^40, depth=1, level=1
  Note over Lib: Auto-detect depth=2
  Note over Lib: ModReduceInternal(1 tower)
  Lib-->User: result (depth=1)
  Note over User: SF≈q_0, depth=1, level=1
  Note over Lib: Auto-detect depth=2
  Note over Lib: ModReduceInternal(2 towers)
  Lib-->User: result (depth=1)
  Note over User,ct1: SF≈q_0×q_1, depth=1, level=2
  User->Lib: EvalAdd(ct1, result)
  Note over Lib: Auto-adjust levels
  Lib-->User: sum (same level)
  Note over Lib: LevelReduce ct1
  Lib-->User: sum (aligned level)
```

### Code Example

```
// Setup with FLEXIBLEAUTO
CCParams<CryptoContextCKKSRNS> parameters;
parameters.SetScalingModSize(59);
parameters.SetScalingTechnique(FLEXIBLEAUTO);
parameters.SetMultiplicativeDepth(3);

auto cc = GenCryptoContext(parameters);
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);

auto keys = cc->KeyGen();
cc->EvalMultKeyGen(keys.secretKey);

// Encrypt
std::vector<double> x = {1.0, 2.0, 3.0, 4.0};
std::vector<double> y = {2.0, 3.0, 4.0, 5.0};

auto ptxt1 = cc->MakeCKKSPackedPlaintext(x);
auto ptxt2 = cc->MakeCKKSPackedPlaintext(y);

auto ct1 = cc->Encrypt(keys.publicKey, ptxt1);  // depth=1, level=0
auto ct2 = cc->Encrypt(keys.publicKey, ptxt2);  // depth=1, level=0

// Multiply - automatic rescaling happens
auto ctMult = cc->EvalMult(ct1, ct2);  // depth=1, level=1 (auto-rescaled)

// Add - automatic level adjustment happens
auto ctSum = cc->EvalAdd(ct1, ctMult);  // depth=1, level=1 (ct1 auto-adjusted)

// Decrypt
Plaintext result;
cc->Decrypt(keys.secretKey, ctSum, &result);
```

**Sources:** Examples from conceptual understanding of CKKS workflow

---

## Summary

**Key Points:**

1. **Scaling Techniques**: CKKS supports multiple techniques from manual (FIXEDMANUAL) to fully automatic (FLEXIBLEAUTO, COMPOSITESCALINGAUTO)
2. **ModReduce**: The core operation that rescales ciphertexts after multiplication, reducing noise scale degree from 2 to 1
3. **LevelReduce**: Drops towers without rescaling, used for aligning ciphertext levels
4. **Automatic Management**: Non-FIXEDMANUAL techniques automatically handle rescaling in `EvalMult` and level adjustment in `EvalAdd/EvalSub`
5. **Composite Scaling**: Enables 128+ bit scaling factors by using products of multiple moduli
6. **Noise Scale Degree**: State machine (1 → 2 → 1) tracks when rescaling is needed
7. **Precomputed Tables**: RNS representation uses precomputed tables (`QlQlInvModqlDivqlModq`, `qlInvModq`) for efficient rescaling

**Implementation Classes:**

* `LeveledSHECKKSRNS`: Core rescaling operations
* `CryptoParametersRNS`: Scaling factor management
* `CryptoParametersCKKSRNS`: CKKS-specific parameters
* `DCRTPoly`: RNS polynomial operations including `DropLastElementAndScale`

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L1-L759](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L1-L759)

 [src/pke/include/schemerns/rns-cryptoparameters.h L1-L1062](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L1-L1062)

 [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h L1-L152](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h#L1-L152)