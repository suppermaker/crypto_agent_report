# BFV Scheme - Exact Integer Arithmetic

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
> * [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)
> * [src/pke/include/schemerns/rns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp)
> * [src/pke/lib/schemerns/rns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp)

## Purpose and Scope

This document describes the **BFV** (Brakerski-Fan-Vercauteren) scheme implementation in OpenFHE, which provides **exact homomorphic arithmetic over integers modulo a plaintext modulus t**. Unlike CKKS which performs approximate arithmetic on real/complex numbers (see [CKKS Scheme - Approximate Arithmetic](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic)), BFV maintains exact integer values throughout computation, making it suitable for applications requiring precise integer operations such as database queries, statistical analysis on categorical data, and privacy-preserving machine learning on discrete features.

The BFV implementation supports:

* **Exact integer arithmetic**: Addition, subtraction, and multiplication of encrypted integers with no approximation error
* **Multiple multiplication techniques**: HPS, BEHZ, HPSPOVERQ, and HPSPOVERQLEVELED, each with different performance and noise characteristics
* **Plaintext packing**: Batch multiple integers into a single ciphertext using Chinese Remainder Theorem (CRT) slots
* **Threshold FHE and multiparty computation**: Support for collaborative encrypted computation

For parameter system details, see [Parameter System](/pfsongzw/openfhe-development/3-parameter-system). For basic usage examples, see [Example Programs](/pfsongzw/openfhe-development/16.2-example-programs).

**Sources**: [src/pke/examples/README.md L26-L28](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L26-L28)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L32-L34](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L32-L34)

---

## Core Concepts and Architecture

### BFV vs Other Schemes

BFV differs fundamentally from other schemes in OpenFHE:

| Aspect | BFV | CKKS | BGV |
| --- | --- | --- | --- |
| **Arithmetic Type** | Exact integers mod t | Approximate real/complex | Exact integers mod t |
| **Scaling Technique** | NORESCALE (internal) | FIXEDMANUAL/FLEXIBLEAUTO/etc | FIXEDMANUAL/FIXEDAUTO/FLEXIBLEAUTO |
| **Plaintext Modulus** | Required (user-specified) | Not used | Required (user-specified) |
| **Noise After Mult** | Scaled by t/Q | Scaled by scaling factor | Scaled by t |
| **Typical Use Case** | Database queries, ML on integers | Signal processing, ML on reals | Exact arithmetic with PRE |

The key distinguishing feature of BFV is its **noise scaling by t/Q during multiplication**, where `t` is the plaintext modulus and `Q` is the ciphertext modulus. This requires careful parameter selection to balance noise growth with security.

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412)

 [src/pke/examples/README.md L26-L28](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L26-L28)

---

## BFV Class Hierarchy

```mermaid
flowchart TD

SchemeBase["SchemeBaseAbstract Base"]
LeveledSHEBase["LeveledSHEBaseAbstract Leveled Operations"]
LeveledSHERNS["LeveledSHERNSRNS Common Operationssrc/pke/lib/schemerns/rns-leveledshe.cpp"]
LeveledSHEBFVRNS["LeveledSHEBFVRNSBFV Leveled Operationssrc/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp"]
ParameterGenerationBFVRNS["ParameterGenerationBFVRNSParameter Generationsrc/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp"]
CryptoParametersBFVRNS["CryptoParametersBFVRNSBFV-Specific Parameterssrc/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h"]
EvalMult["EvalMultMultiplication with technique selection"]
EvalAddInPlace["EvalAddInPlaceAddition with plaintext"]
EvalSubInPlace["EvalSubInPlaceSubtraction with plaintext"]
FindLevelsToDrop["FindLevelsToDropNoise budget calculation"]
ParamsGen["ParamsGenBFVRNSInternalGenerate ring dimension and moduli"]
MultTechnique["MultiplicationTechniqueHPS/BEHZ/HPSPOVERQ/HPSPOVERQLEVELED"]
EncTechnique["EncryptionTechniqueSTANDARD/EXTENDED"]
PlaintextMod["PlaintextModulus tRequired parameter"]

    SchemeBase --> LeveledSHEBase
    LeveledSHEBase --> LeveledSHERNS
    LeveledSHERNS --> LeveledSHEBFVRNS
    SchemeBase --> ParameterGenerationBFVRNS
    SchemeBase --> CryptoParametersBFVRNS
    LeveledSHEBFVRNS --> EvalMult
    LeveledSHEBFVRNS --> EvalAddInPlace
    LeveledSHEBFVRNS --> EvalSubInPlace
    LeveledSHEBFVRNS --> FindLevelsToDrop
    ParameterGenerationBFVRNS --> ParamsGen
    CryptoParametersBFVRNS --> MultTechnique
    CryptoParametersBFVRNS --> EncTechnique
    CryptoParametersBFVRNS --> PlaintextMod
```

**Sources**: [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h L1-L172](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h#L1-L172)

 [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L1-L953](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L1-L953)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L1-L415](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L1-L415)

---

## Parameter Configuration

### Creating a BFV CryptoContext

BFV requires the **plaintext modulus `t`** to be explicitly specified, as it determines the range of integer values that can be encrypted.

```
// Example parameter configuration for BFV
CCParams<CryptoContextBFVRNS> parameters;

// Required: Set plaintext modulus
parameters.SetPlaintextModulus(65537);  // Prime number for best performance

// Optional: Set multiplicative depth
parameters.SetMultiplicativeDepth(2);

// Optional: Set multiplication technique
parameters.SetMultiplicationTechnique(HPSPOVERQLEVELED);

// Optional: Set encryption technique
parameters.SetEncryptionTechnique(EXTENDED);  // Slightly reduces Q size

// Optional: Set security level
parameters.SetSecurityLevel(HEStd_128_classic);

// Optional: Set ring dimension (or let it be auto-calculated)
parameters.SetRingDim(0);  // 0 means auto-calculate based on security

// Optional: Set batch size
parameters.SetBatchSize(8);  // Number of integers to pack

auto cryptoContext = GenCryptoContext(parameters);
cryptoContext->Enable(PKE);
cryptoContext->Enable(KEYSWITCH);
cryptoContext->Enable(LEVELEDSHE);
```

### Key Parameters

| Parameter | Type | Description | Constraints |
| --- | --- | --- | --- |
| **plaintextModulus** | `uint64_t` | Modulus for plaintext space (t) | Must be set by user; prime recommended |
| **multiplicativeDepth** | `uint32_t` | Maximum multiplication depth | Used for parameter estimation |
| **multiplicationTechnique** | `MultiplicationTechnique` | HPS/BEHZ/HPSPOVERQ/HPSPOVERQLEVELED | See multiplication techniques below |
| **encryptionTechnique** | `EncryptionTechnique` | STANDARD/EXTENDED | EXTENDED reduces Q size slightly |
| **digitSize** | `uint32_t` | Digit size for BV key switching | Only for BV technique |
| **evalAddCount** | `uint32_t` | Max additions at any level | Used for noise estimation |
| **keySwitchCount** | `uint32_t` | Max key switching operations | Used for noise estimation |
| **dcrtBits** | `uint32_t` | Bits per CRT modulus | Default 60, range [30, 60] |

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412)

 [src/pke/examples/README.md L132-L198](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L132-L198)

---

## Parameter Generation Flow

```mermaid
flowchart TD

UserParams["User ParametersCCParams<CryptoContextBFVRNS>"]
Validate["Parameter ValidationvalidateParametersForCryptocontext"]
CheckPtm["ptModulus != 0?"]
Error1["OPENFHE_THROW'plaintextModulus cannot be zero'"]
CheckDcrt["dcrtBits in [30,60]?"]
Error2["OPENFHE_THROW'dcrtBits out of range'"]
ParamsGen["ParamsGenBFVRNSInternalsrc/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp:49"]
NoiseCalc["Noise EstimationBerr = sigma * sqrt(alpha)Bkey = sqrt(thresholdParties)*Berr or thresholdParties"]
DepthCheck["Which operationsare supported?"]
LogqAdd["logqBFV = log2(p*(4*((evalAddCount+1)*Vnorm(n) + evalAddCount) + p))"]
LogqKS["logqBFV = log2(p*(4*(Vnorm(n) + keySwitchCount*noiseKS(n,logqPrev,w)) + p))"]
LogqMult["logqBFV = log2(4*p) + (multDepth-1)*log2(C1(n))+ log2(C1(n)Vnorm(n) + multDepthC2(n,logqPrev))"]
SecurityCheck["Security ChecknRLWE(logq) from StdLatticeParm"]
IterateN["nRLWE(logq) > n?"]
DoubleN["n = 2*nRecalculate logq"]
Converge["Iterate until|logq - logqPrev| < log(1.001)"]
DiscretizeQ["Discretize to dcrtBitsk = ceil(ceil(logq)/dcrtBits)logqCeil = k*dcrtBits"]
GenerateModuli["Generate RNS ModulimoduliQ[0] = LastPrime(dcrtBits, 2n)moduliQ[i] = PreviousPrime(moduliQ[i-1], 2n)"]
Multiparty["multipartyMode ==NOISE_FLOODING_MULTIPARTY?"]
AddExtra["Add NUM_MODULI_MULTIPARTYextra moduli after first"]
CreateParams["Create ILDCRTParamswith moduliQ and rootsQ"]
PrecomputeCRT["PrecomputeCRTTablesStore precomputed values for efficiency"]
FinalCheck["Validate actual logQ(P)against security requirement"]
Ready["CryptoContext Ready"]

    UserParams --> Validate
    Validate --> CheckPtm
    CheckPtm --> Error1
    CheckPtm --> CheckDcrt
    CheckDcrt --> Error2
    CheckDcrt --> ParamsGen
    ParamsGen --> NoiseCalc
    NoiseCalc --> DepthCheck
    DepthCheck --> LogqAdd
    DepthCheck --> LogqKS
    DepthCheck --> LogqMult
    LogqAdd --> SecurityCheck
    LogqKS --> SecurityCheck
    LogqMult --> SecurityCheck
    SecurityCheck --> IterateN
    IterateN --> DoubleN
    DoubleN --> IterateN
    IterateN --> Converge
    Converge --> DiscretizeQ
    DiscretizeQ --> GenerateModuli
    GenerateModuli --> Multiparty
    Multiparty --> AddExtra
    Multiparty --> CreateParams
    AddExtra --> CreateParams
    CreateParams --> PrecomputeCRT
    PrecomputeCRT --> FinalCheck
    FinalCheck --> Ready
```

**Key Functions**:

* **`delta(n)`**: Expansion factor for Gaussian * random polynomial = `2*sqrt(n)` [line 105-107](https://github.com/pfsongzw/openfhe-development/blob/d8676598/line 105-107)
* **`deltaMS(n)`**: Expansion factor for modulus switching = `4*sqrt(n)` [line 110-112](https://github.com/pfsongzw/openfhe-development/blob/d8676598/line 110-112)
* **`Vnorm(n)`**: Fresh encryption noise = `Berr*(1 + 2*delta(n)*Bkey)` for STANDARD, `(1 + deltaMS(n)*Bkey)/2` for EXTENDED [line 115-120](https://github.com/pfsongzw/openfhe-development/blob/d8676598/line 115-120)
* **`noiseKS(n, logqPrev, w)`**: Key switching noise, depends on technique (HYBRID or BV) [line 146-162](https://github.com/pfsongzw/openfhe-development/blob/d8676598/line 146-162)
* **`C1(n)`**: Used in multiplication constraint = `delta(n)*deltaMS(n)*p*Bkey` [line 256-258](https://github.com/pfsongzw/openfhe-development/blob/d8676598/line 256-258)
* **`C2(n, logqPrev)`**: Used in multiplication constraint = `delta(n)*deltaMS(n)*Bkey*Bkey/2 + noiseKS(n,logqPrev,w)` [line 261-263](https://github.com/pfsongzw/openfhe-development/blob/d8676598/line 261-263)

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412)

---

## Multiplication Techniques

BFV supports four multiplication techniques, each with different trade-offs between performance, noise growth, and parameter size:

```mermaid
flowchart TD

subgraph HPSPOVERQLEVELED_Leveled_HPS ["HPSPOVERQLEVELED: Leveled HPS"]
end

subgraph HPSPOVERQ_HPS_Over_Q ["HPSPOVERQ: HPS Over Q"]
end

subgraph BEHZ_Behz_et_al_Method ["BEHZ: Behz et al Method"]
end

subgraph HPS_Hybrid_RNSDigit_Decomposition ["HPS: Hybrid RNS-Digit Decomposition"]
end

subgraph Multiplication_Technique_Selection ["Multiplication Technique Selection"]
end

Input["Ciphertext c1, c2at level/depth"]
CheckTech["MultiplicationTechnique?"]
HPSFlow["HPS Techniquesrc/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp:222-236"]
BEHZFlow["BEHZ Techniquesrc/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp:303-325"]
HPSOVERQFlow["HPSPOVERQ Techniquesrc/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp:237-262"]
HPSLeveledFlow["HPSPOVERQLEVELED Techniquesrc/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp:263-302"]
HPSExpand["Expand c1, c2 to Q*R basisExpandCRTBasis(ParamsQlRl, ParamsRl)"]
HPSMult["Polynomial Multiplicationcv_mult[i+j] = cv1[i]*cv2[j]"]
HPSScale["Scale and RoundScaleAndRound(ParamsRl, tRSHat...)"]
HPSSwitch["Switch basis R to QSwitchCRTBasis(ElementParams, RlHat...)"]
BEHZConv["Convert Q to Bsk basisFastBaseConvqToBskMontgomery"]
BEHZMult["Polynomial Multiplicationin Bsk basis"]
BEHZFloor["FastRNSFloorqScale by t/Q"]
BEHZBack["Convert Bsk back to QFastBaseConvSK"]
QPExpand["Expand c1 from Q to P*QExpandCRTBasis"]
QPSwitch["Fast switch c2 from Q to PFastExpandCRTBasisPloverQ"]
QPMult["Polynomial Multiplication"]
QPScale["ScaleAndRound to Q basis"]
FindLevels["FindLevelsToDropBased on noise budgetsrc/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp:96"]
DropCheck["levelsDropped > 0?"]
DropLevels["Drop towers from c1, c2ScaleAndRound to Q_l"]
SkipDrop["Keep full Q"]
LeveledExpand["Expand to P_l*Q_l"]
LeveledMult["Polynomial Multiplication"]
LeveledScale["ScaleAndRound to Q_l"]
ExpandBack["l < sizeQ-1?"]
ExpandFull["Expand back to full QExpandCRTBasisQlHat"]
Done["Result ready"]

    Input --> CheckTech
    CheckTech --> HPSFlow
    CheckTech --> BEHZFlow
    CheckTech --> HPSOVERQFlow
    CheckTech --> HPSLeveledFlow
    HPSFlow --> HPSExpand
    HPSExpand --> HPSMult
    HPSMult --> HPSScale
    HPSScale --> HPSSwitch
    BEHZFlow --> BEHZConv
    BEHZConv --> BEHZMult
    BEHZMult --> BEHZFloor
    BEHZFloor --> BEHZBack
    HPSOVERQFlow --> QPExpand
    QPExpand --> QPSwitch
    QPSwitch --> QPMult
    QPMult --> QPScale
    HPSLeveledFlow --> FindLevels
    FindLevels --> DropCheck
    DropCheck --> DropLevels
    DropCheck --> SkipDrop
    DropLevels --> LeveledExpand
    SkipDrop --> LeveledExpand
    LeveledExpand --> LeveledMult
    LeveledMult --> LeveledScale
    LeveledScale --> ExpandBack
    ExpandBack --> ExpandFull
    ExpandBack --> Done
    ExpandFull --> Done
```

### Technique Comparison

| Technique | Basis Used | Tower Drops | Performance | Noise Growth | Use Case |
| --- | --- | --- | --- | --- | --- |
| **HPS** | Q → Q*R → R → Q | No | Moderate | Moderate | Balanced performance |
| **BEHZ** | Q → Bsk → Q | No | Fastest for small depths | Higher | Low depth, high throughput |
| **HPSPOVERQ** | Q → P*Q → Q | No | Good | Low | Better noise management |
| **HPSPOVERQLEVELED** | Q → Q_l → P_l*Q_l → Q_l → Q | Yes | Best for deep circuits | Lowest | Deep multiplicative depth |

**HPSPOVERQLEVELED** is recommended for most applications as it dynamically drops unnecessary towers to minimize noise growth.

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L198-L439](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L198-L439)

 [src/pke/examples/README.md L195-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L195-L196)

---

## FindLevelsToDrop: Noise Budget Management

The `FindLevelsToDrop` function is critical for **HPSPOVERQLEVELED** multiplication. It calculates how many RNS towers can be safely dropped before multiplication to minimize noise accumulation:

```mermaid
flowchart TD

Input["Input: multiplicativeDepthcryptoParamsdcrtBitskeySwitch flag"]
GetParams["Extract Parameterssigma, alpha, p, nrelinWindow, scalTech, encTechk, numPartQ, thresholdParties"]
CalcNoise["Calculate Noise BoundsBerr = sigmasqrt(alpha)Bkey = sqrt(thresholdParties)Berr or thresholdPartiesdelta(n) = 2sqrt(n)deltaMS(n) = 4sqrt(n)"]
CalcVnorm["Vnorm(n) = Fresh encryption noiseEXTENDED: (1+deltaMS(n)Bkey)/2STANDARD: Berr(1+2*delta(n)*Bkey)"]
CalcNoiseKS["noiseKS(n, logqPrev, w)HYBRID: k*(numPartQ*delta(n)*Berr + deltaMS(n)*Bkey + 1)BV: delta(n)numDigitsPerTowerfloor(logqPrev/dcrtBits)wBerr/2"]
DefineC1C2["C1(n) = delta(n)*deltaMS(n)pBkeyC2(n, logqPrev) = delta(n)*deltaMS(n)*Bkey^2/2 + noiseKS"]
CorrectnessConstraint["logqBFV(n, logqPrev) =multDepth>0:  log(4p) + (multDepth-1)log(C1(n))  + log(C1(n)Vnorm(n) + multDepthC2(n,logqPrev))else:  log(p(4Vnorm(n)))"]
Iterate["Iterate until convergencelogqPrev = logqlogq = logqBFV(n, logqPrev)while |logq - logqPrev| > log(1.001)"]
EstimateError["Estimate error q/(4t)loge = logq/log(2) - 2 - log2(p)"]
AddCushion["Add cushion for safetylogExtra = keySwitch ? log2(noiseKS) : log2(deltaMS)levels = floor((loge - 3*multDepth - 16 - logExtra)/dcrtBits)"]
Clamp["Clamp to valid rangeif levels < 0: levels = 0if levels > sizeQ-1: levels = sizeQ-1"]
Return["Return: levels to drop"]

    Input --> GetParams
    GetParams --> CalcNoise
    CalcNoise --> CalcVnorm
    CalcVnorm --> CalcNoiseKS
    CalcNoiseKS --> DefineC1C2
    DefineC1C2 --> CorrectnessConstraint
    CorrectnessConstraint --> Iterate
    Iterate --> EstimateError
    EstimateError --> AddCushion
    AddCushion --> Clamp
    Clamp --> Return
```

**Key Insight**: The function uses the **correctness constraint** from Section 3.5 of [https](https://github.com/pfsongzw/openfhe-development/blob/d8676598/https#LNaN-LNaN)

 with optimizations from Section 3.1 of [https](https://github.com/pfsongzw/openfhe-development/blob/d8676598/https#LNaN-LNaN)

 The cushion value (16 bits in the current implementation, empirically adjusted for threshold scenarios) ensures sufficient noise margin.

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L96-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L96-L196)

---

## Homomorphic Operations

### Addition and Subtraction Operations

BFV addition and subtraction with plaintexts require special handling to match the ciphertext's representation:

```mermaid
flowchart TD

subgraph TimesQovert_Scale_Plaintext_to_Ciphertext_Space ["TimesQovert: Scale Plaintext to Ciphertext Space"]
end

subgraph EvalAddInPlace_with_Plaintext ["EvalAddInPlace with Plaintext"]
end

TimesQovertInput["Input: plaintext in coefficient formmodulus t"]
MultQ["For each CRT tower qi:pt_i = pt_i * (Q/t) mod qi"]
SubMod["Apply precomputed values:- tInvModq: t^(-1) mod qi- NegQModt: -(Q mod t) mod qi"]
Result["Result: plaintext scaled tociphertext modulus space"]
AddStart["ciphertext, plaintext"]
GetPt["pt = plaintext.GetElement<DCRTPoly>()pt.SetFormat(COEFFICIENT)"]
CheckLevel["Get level differencesizeQ = cryptoParams.ElementParams.sizesizeP = pt.GetParams.sizelevel = sizeQ - sizeP"]
Transform["TimesQovert operationpt.TimesQovert(  ElementParams,  tInvModq,  t,  NegQModt[level],  NegQModtPrecon[level])"]
SetEval["pt.SetFormat(EVALUATION)"]
Add["ciphertext[0] += pt"]

    TimesQovertInput --> MultQ
    MultQ --> SubMod
    SubMod --> Result
    AddStart --> GetPt
    GetPt --> CheckLevel
    CheckLevel --> Transform
    Transform --> SetEval
    SetEval --> Add
```

**Key Operations**:

* **`EvalAddInPlace(ciphertext, plaintext)`**: [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L54-L73](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L54-L73)
* **`EvalSubInPlace(ciphertext, plaintext)`**: [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L75-L94](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L75-L94)
* **`TimesQovert`**: Scales plaintext from modulus `t` to modulus `Q` using precomputed tables

The operation `pt * (Q/t) mod Q` ensures the plaintext is in the same scale as the ciphertext before addition/subtraction.

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L54-L94](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L54-L94)

### Multiplication Operation Flow

```mermaid
flowchart TD

MultInput["EvalMult(ciphertext1, ciphertext2)"]
CheckParams["Same cryptoparameters?"]
Error["OPENFHE_THROW'crypto parameters are not the same'"]
GetVectors["Extract cv1 = ciphertext1.elementsExtract cv2 = ciphertext2.elements"]
SelectTechnique["MultiplicationTechnique?"]
HPSBasis["Expand cv1, cv2 to Q*RExpandCRTBasis(...ParamsQlRl, ParamsRl...)"]
QPBasis["Expand cv1 to P*QFastExpandCRTBasisPloverQ for cv2"]
LeveledBasis["Check depth, FindLevelsToDropDrop towers if neededExpand to P_l*Q_l"]
BEHZBasis["Convert to Bsk basisFastBaseConvqToBskMontgomery"]
PolyMult["Polynomial MultiplicationcvMult[i+j] = cv1[i]*cv2[j]Using Karatsuba if size==2"]
ScaleDown["Technique?"]
HPSScale["Set to COEFFICIENTScaleAndRound(ParamsRl, tRSHat...)SwitchCRTBasis(ElementParams, RlHat...)"]
QPScale["Set to COEFFICIENTScaleAndRound(ParamsQl, tQlSlHat...)"]
LeveledScale["Set to COEFFICIENTScaleAndRound(ParamsQl[l], tQlSlHat[l]...)ExpandCRTBasisQlHat if l < sizeQ-1"]
BEHZScale["Set to COEFFICIENTFastRNSFloorq(t, moduliQ, moduliBsk...)FastBaseConvSK back to Q"]
CreateResult["Create result ciphertextSet elements to cvMult"]
SetDepth["Set NoiseScaleDeg =max(c1.depth, c2.depth) + 1"]
Return["Return result ciphertext"]

    MultInput --> CheckParams
    CheckParams --> Error
    CheckParams --> GetVectors
    GetVectors --> SelectTechnique
    SelectTechnique --> HPSBasis
    SelectTechnique --> QPBasis
    SelectTechnique --> LeveledBasis
    SelectTechnique --> BEHZBasis
    HPSBasis --> PolyMult
    QPBasis --> PolyMult
    LeveledBasis --> PolyMult
    BEHZBasis --> PolyMult
    PolyMult --> ScaleDown
    ScaleDown --> HPSScale
    ScaleDown --> QPScale
    ScaleDown --> LeveledScale
    ScaleDown --> BEHZScale
    HPSScale --> CreateResult
    QPScale --> CreateResult
    LeveledScale --> CreateResult
    BEHZScale --> CreateResult
    CreateResult --> SetDepth
    SetDepth --> Return
```

**Critical Steps**:

1. **Basis Extension**: Expand ciphertexts to larger basis (Q→P*Q or Q→Bsk) to avoid modulo reduction during multiplication
2. **Polynomial Multiplication**: Compute tensor product `cv_mult[i+j] = cv1[i] * cv2[j]`
3. **Scaling by t/Q**: Apply `ScaleAndRound` or `FastRNSFloorq` to scale result by `t/Q` and round
4. **Basis Switch**: Convert back to original basis Q

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L198-L439](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L198-L439)

---

## Encoding and Batch Operations

BFV uses **PackedEncoding** to batch multiple integers into a single ciphertext via the Chinese Remainder Theorem (CRT):

```mermaid
flowchart TD

subgraph Decoding_Process ["Decoding Process"]
end

subgraph Encoding_Process ["Encoding Process"]
end

CiphertextResult["Decrypted DCRTPolyin COEFFICIENT format"]
ScaleToT["Scale from mod Q to mod tRound to nearest"]
ForwardNTT["Forward NTTMap coefficients to slots"]
ExtractSlots["Extract first batchSize values"]
ResultVec["Vector of integers[x0, x1, ..., xn-1]each mod t"]
PlaintextVec["Vector of integers[x0, x1, ..., xn-1]each mod t"]
CheckBatch["batchSize set?"]
AutoBatch["batchSize = n(full packing)"]
UseBatch["Use specified batchSize"]
CRTSlots["Map to CRT slots usingcyclotomic polynomial factorization"]
InverseNTT["Inverse NTTMap slots to coefficient form"]
ScaleToQ["Scale from mod t to mod Qfor each CRT tower"]
PlaintextPoly["DCRTPoly plaintextin COEFFICIENT format"]

    CiphertextResult --> ScaleToT
    ScaleToT --> ForwardNTT
    ForwardNTT --> ExtractSlots
    ExtractSlots --> ResultVec
    PlaintextVec --> CheckBatch
    CheckBatch --> AutoBatch
    CheckBatch --> UseBatch
    AutoBatch --> CRTSlots
    UseBatch --> CRTSlots
    CRTSlots --> InverseNTT
    InverseNTT --> ScaleToQ
    ScaleToQ --> PlaintextPoly
```

**Key Properties**:

* **Batch Size**: Must be 0 (full packing) or a power of 2
* **Slot Count**: Determined by `n / order(t mod 2n)` where `n` is ring dimension
* **Packing Efficiency**: Can pack up to `n/2` integers in a single ciphertext for most plaintext moduli
* **SIMD Operations**: Homomorphic operations on one ciphertext apply to all packed integers simultaneously

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L370-L384](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L370-L384)

 [src/pke/examples/README.md

150](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L150-L150)

---

## Noise Growth and Correctness

### Noise Budget Tracking

The BFV noise budget decreases with each operation according to well-defined rules:

| Operation | Noise Growth |
| --- | --- |
| **Fresh Encryption** | `Vnorm(n) = Berr*(1 + 2*delta(n)*Bkey)` (STANDARD) or `(1 + deltaMS(n)*Bkey)/2` (EXTENDED) |
| **Addition** | `noise(c1+c2) = noise(c1) + noise(c2)` |
| **Multiplication** | `noise(c1*c2) ≈ delta(n)*deltaMS(n)*p*Bkey*noise(c1)*noise(c2) + noiseKS` |
| **Relinearization** | Adds `noiseKS` (depends on technique: BV or HYBRID) |

**Correctness Condition**: For correct decryption, the noise must satisfy:

```
noise < Q / (2*t)
```

When this condition is violated, decryption returns incorrect results. The parameter generation ensures sufficient noise budget for the specified `multiplicativeDepth`.

### Noise Flooding for Security

BFV supports **NOISE_FLOODING_MULTIPARTY** mode for enhanced security in threshold applications:

* Adds extra RNS moduli (controlled by `NoiseFlooding::NUM_MODULI_MULTIPARTY`)
* Extra noise prevents leakage of secret key information
* Moduli are inserted after the first prime to improve security

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L105-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L105-L196)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L326-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L326-L362)

---

## Complete BFV Example Flow

```mermaid
flowchart TD

Start["Application Start"]
Config["Configure ParametersCCParams<CryptoContextBFVRNS> paramsparams.SetPlaintextModulus(65537)params.SetMultiplicativeDepth(2)params.SetMultiplicationTechnique(HPSPOVERQLEVELED)"]
GenCC["Generate CryptoContextauto cc = GenCryptoContext(params)"]
Enable["Enable Featurescc->Enable(PKE)cc->Enable(KEYSWITCH)cc->Enable(LEVELEDSHE)"]
KeyGen["Generate Keysauto keyPair = cc->KeyGen()cc->EvalMultKeyGen(keyPair.secretKey)cc->EvalAtIndexKeyGen(keyPair.secretKey, indexList)"]
MakeData["Create Plaintext Datavector<int64_t> x = {1, 2, 3, 4}auto ptxt1 = cc->MakePackedPlaintext(x)"]
Encrypt["Encryptauto ct1 = cc->Encrypt(keyPair.publicKey, ptxt1)auto ct2 = cc->Encrypt(keyPair.publicKey, ptxt2)"]
Operations["Homomorphic Operations"]
Add["Additionauto ctAdd = cc->EvalAdd(ct1, ct2)"]
Mult["Multiplicationauto ctMult = cc->EvalMult(ct1, ct2)"]
Rot["Rotationauto ctRot = cc->EvalAtIndex(ct1, 1)"]
NeedRelin["After mult,depth == 2?"]
Decrypt["DecryptPlaintext resultcc->Decrypt(keyPair.secretKey, ctResult, &result)"]
GetVec["Extract Vectorvector<int64_t> finalResult = result->GetPackedValue()"]
Done["Computation Complete"]

    Start --> Config
    Config --> GenCC
    GenCC --> Enable
    Enable --> KeyGen
    KeyGen --> MakeData
    MakeData --> Encrypt
    Encrypt --> Operations
    Operations --> Add
    Operations --> Mult
    Operations --> Rot
    Add --> NeedRelin
    Mult --> NeedRelin
    Rot --> Decrypt
    NeedRelin --> Relin
    NeedRelin --> Decrypt
    Relin --> Decrypt
    Decrypt --> GetVec
    GetVec --> Done
```

**Example Code Reference**: [src/pke/examples/simple-integers.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/simple-integers.cpp)

 demonstrates complete BFV workflow including parameter setup, key generation, encryption, homomorphic operations, and decryption.

**Sources**: [src/pke/examples/README.md L46-L47](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L46-L47)

 [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L198-L439](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L198-L439)

---

## Performance Considerations

### Multiplication Technique Selection

| Scenario | Recommended Technique | Rationale |
| --- | --- | --- |
| **Shallow circuits (depth 1-2)** | BEHZ | Fastest for low depths |
| **Medium circuits (depth 3-5)** | HPSPOVERQ | Good balance |
| **Deep circuits (depth > 5)** | HPSPOVERQLEVELED | Best noise management via dynamic tower drops |
| **Minimal parameter size** | HPSPOVERQLEVELED | Can use smaller Q due to tower drops |

### Encryption Technique Impact

* **STANDARD**: Default mode, slightly larger Q required
* **EXTENDED**: Reduces fresh encryption noise to modulus switching noise level, allowing smaller Q (saves ~few bits), but encryption is slightly slower

### Key Switching Technique

* **BV**: Uses digit decomposition, noise depends on `digitSize` parameter
* **HYBRID**: Uses auxiliary modulus P, generally better noise properties but larger key sizes

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412)

 [src/pke/examples/README.md L193-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L193-L196)

---

## Advanced Features

### Compress Operation

BFV supports ciphertext compression via the `Compress` operation, which reduces the number of towers while maintaining correctness:

```
auto compressedCt = cc->Compress(ciphertext, towersLeft, noiseScaleDeg);
```

This is useful when transmitting ciphertexts or when preparing for operations that will expand the ciphertext again.

### Threshold FHE Support

BFV supports multiparty operations with the `NOISE_FLOODING_MULTIPARTY` mode:

* Joint key generation: Multiple parties contribute to secret key
* Threshold decryption: Requires threshold number of parties to decrypt
* Enhanced security through noise flooding

See [Multiparty and Threshold FHE](/pfsongzw/openfhe-development/11-multiparty-and-threshold-fhe) for details on multiparty operations.

### Fast Rotation

BFV implements fast rotation using precomputation:

```
auto digits = cc->EvalFastRotationPrecompute(ciphertext);
auto rotated = cc->EvalFastRotation(ciphertext, index, m, digits);
```

The `EvalFastRotationPrecompute` function precomputes digit decomposition, which can be reused for multiple rotations of the same ciphertext.

**Sources**: [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h L145-L147](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h#L145-L147)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L326-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L326-L362)

---

## Comparison with BGV

Both BFV and BGV provide exact integer arithmetic, but with important differences:

| Aspect | BFV | BGV |
| --- | --- | --- |
| **Noise scaling in multiplication** | `t/Q` (before relinearization) | `t` (independent of Q) |
| **Modulus reduction** | Not used (NORESCALE) | Used (ModReduce after operations) |
| **Parameter flexibility** | Less flexible scaling | FIXEDMANUAL/FIXEDAUTO/FLEXIBLEAUTO/FLEXIBLEAUTOEXT |
| **Proxy Re-Encryption** | Not supported | Supported (including NOISE_FLOODING_HRA) |
| **Typical use case** | Simpler parameter management | More advanced features like PRE |

For applications requiring proxy re-encryption, see [BGV Scheme - Exact Integers with PRE](/pfsongzw/openfhe-development/6-bgv-scheme-exact-integers-with-pre).

**Sources**: [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412)

 [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L653](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L653)

---

## Related Resources

* **[Parameter System](/pfsongzw/openfhe-development/3-parameter-system)**: Details on CCParams configuration and parameter generation
* **[CKKS Scheme - Approximate Arithmetic](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic)**: Comparison with approximate arithmetic schemes
* **[BGV Scheme - Exact Integers with PRE](/pfsongzw/openfhe-development/6-bgv-scheme-exact-integers-with-pre)**: Alternative exact arithmetic scheme with PRE support
* **[Leveled Homomorphic Operations](/pfsongzw/openfhe-development/8-leveled-homomorphic-operations)**: Details on ModReduce and level management
* **[Key Switching Techniques](/pfsongzw/openfhe-development/10-key-switching-techniques)**: BV vs HYBRID key switching methods
* **[Multiparty and Threshold FHE](/pfsongzw/openfhe-development/11-multiparty-and-threshold-fhe)**: Threshold decryption and noise flooding
* **[Example Programs](/pfsongzw/openfhe-development/16.2-example-programs)**: `simple-integers.cpp`, `depth-bfvrns.cpp`, `depth-bfvrns-behz.cpp`

**Sources**: [src/pke/examples/README.md L1-L205](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L1-L205)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L1-L415](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L1-L415)

 [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L1-L953](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L1-L953)