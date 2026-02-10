# BGV Parameter Management

> **Relevant source files**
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

This page documents the parameter management system for the BGV (Brakerski-Gentry-Vaikuntanathan) scheme, covering parameter generation, noise estimation, moduli chain construction, and level/depth adjustment logic. BGV provides exact integer arithmetic with support for proxy re-encryption.

For information about proxy re-encryption operations in BGV, see [Proxy Re-Encryption in BGV](/pfsongzw/openfhe-development/6.2-proxy-re-encryption-in-bgv). For general parameter system concepts applicable to all schemes, see [Parameter System](/pfsongzw/openfhe-development/3-parameter-system). For security level configuration, see [Security Levels and Standards](/pfsongzw/openfhe-development/3.4-security-levels-and-standards).

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L1-L656](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L1-L656)

## BGV-Specific Parameter Configuration

BGV parameters extend the base RNS parameters with scheme-specific settings that control scaling behavior, noise management, and PRE support.

### Key BGV Parameters

| Parameter | Type | Description |
| --- | --- | --- |
| `plaintextModulus` | `uint64_t` | Plaintext space modulus `t` (must be non-zero) |
| `scalingTechnique` | `ScalingTechnique` | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, or FLEXIBLEAUTOEXT |
| `PREMode` | `ProxyReEncryptionMode` | INDCPA, FIXED_NOISE_HRA, or NOISE_FLOODING_HRA |
| `multipartyMode` | `MultipartyMode` | NOISE_FLOODING_MULTIPARTY or NOT_SET |
| `firstModSize` | `uint32_t` | Size of first modulus in bits (for FIXEDMANUAL) |
| `dcrtBits` | `uint32_t` | Size of intermediate moduli in bits |
| `numPrimes` | `uint32_t` | Number of moduli in the chain |

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L369-L387](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L369-L387)

### Scaling Technique Selection

```mermaid
flowchart TD

User["User Specifies scalingTechnique"]
FIXEDMANUAL["FIXEDMANUAL"]
FIXEDAUTO["FIXEDAUTO"]
FLEXIBLEAUTO["FLEXIBLEAUTO"]
FLEXIBLEAUTOEXT["FLEXIBLEAUTOEXT"]
FM_Desc["User provides firstModSize and dcrtBitsModuli selected using LastPrime/PreviousPrime"]
FA_Desc["Automatically compute moduli sizesfrom noise estimates and operation counts"]
FLEX_Desc["Dynamic scaling factorsModuli computed to maintain scaling"]
FLEXEXT_Desc["FLEXIBLEAUTO with extra modulusfor extended operations"]
PRE_Check["PREMode =NOISE_FLOODING_HRA?"]
PRE_Logic["Special moduli sizing:firstModSize = ceil(log2(2tfloodingBound - t))dcrtBits = ceil(log2(floodingBound/freshNoise))"]
Normal_Logic["Standard moduli sizing:dcrtBits = 28 + GetMSB64(t) or user-specified"]

    User --> FIXEDMANUAL
    User --> FIXEDAUTO
    User --> FLEXIBLEAUTO
    User --> FLEXIBLEAUTOEXT
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L389-L446](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L389-L446)

## Parameter Generation Flow

The `ParamsGenBGVRNSInternal` function orchestrates the complete parameter generation process for BGV.

### Parameter Generation Pipeline

```mermaid
flowchart TD

Start["ParamsGenBGVRNSInternal"]
ValidatePRE["Validate PREMode:INDCPA, FIXED_NOISE_HRA,NOISE_FLOODING_HRA, or NOT_SET"]
InitFlooding["InitializeFloodingDgg:Compute flooding noise parameterbased on PREMode"]
SelectSizes["scalingTechnique?"]
Manual["User-specified moduli sizes:firstModSize, dcrtBits"]
Auto["Compute moduli sizes fromnoise estimates"]
CheckPRE["PREMode =NOISE_FLOODING_HRA?"]
PRELogic["Compute firstModSize and dcrtBitsfrom flooding distribution parameter"]
DefaultLogic["Use default or user-specified sizes"]
EstimateQ["Estimate qBound:firstModSize + (numPrimes-1)*dcrtBits + extraModSize"]
AddMultiparty["multipartyMode =NOISE_FLOODING?"]
AddExtra["Add EstimateMultipartyFloodingLogQ to qBound"]
ComputeN["computeRingDimension(qBound)"]
GenModuli["Generate moduli chain:computeModuli (FIXEDAUTO/FLEXIBLE*)or manual selection (FIXEDMANUAL)"]
IterateN["Refine n?"]
RefineLoop["Recompute n and moduliuntil qBound converges"]
CreateParams["Create ILDCRTParams withcyclOrder, moduliQ, rootsQ"]
ComputeCRT["ChineseRemainderTransformFTT::PreCompute"]
SetBatchSize["Set default batchSize if not specified"]
PrecomputeTables["PrecomputeCRTTables"]
ValidateSecurity["Validate ring dimension againstactual logQ(P) for security"]
End["Return true"]

    Start --> ValidatePRE
    ValidatePRE --> InitFlooding
    InitFlooding --> SelectSizes
    SelectSizes --> Manual
    SelectSizes --> Auto
    Manual --> CheckPRE
    CheckPRE --> PRELogic
    CheckPRE --> DefaultLogic
    PRELogic --> EstimateQ
    DefaultLogic --> EstimateQ
    Auto --> EstimateQ
    EstimateQ --> AddMultiparty
    AddMultiparty --> AddExtra
    AddMultiparty --> ComputeN
    AddExtra --> ComputeN
    ComputeN --> GenModuli
    GenModuli --> IterateN
    IterateN --> RefineLoop
    IterateN --> CreateParams
    RefineLoop --> IterateN
    CreateParams --> ComputeCRT
    ComputeCRT --> SetBatchSize
    SetBatchSize --> PrecomputeTables
    PrecomputeTables --> ValidateSecurity
    ValidateSecurity --> End
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L363-L653](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L363-L653)

## Ring Dimension Computation

The `computeRingDimension` function determines the ring dimension `n` based on security requirements and the modulus bound.

```mermaid
flowchart TD

Input["Input: qBound, cyclOrder"]
GetDist["Determine DistributionType:GAUSSIAN → HEStd_errorUNIFORM_TERNARY → HEStd_ternary"]
GetLevel["Get SecurityLevel from cryptoParams"]
CheckLevel["stdLevel =HEStd_NotSet?"]
CheckCycl["cyclOrder = 0?"]
FindRingDim["StdLatticeParm::FindRingDim(distType, stdLevel, qBound)Returns minimum n meeting security"]
ThrowError["Throw: Specify ring dimension or security level"]
UseUser["Use ringDimension = cyclOrder / 2"]
CheckUser["cyclOrder = 0?"]
UseStd["Use n from standards"]
ValidateUser["n < he_std_n?"]
ThrowNonCompliant["Throw: Ring dimension does not comply"]
Return["Return ringDimension"]

    Input --> GetDist
    GetDist --> GetLevel
    GetLevel --> CheckLevel
    CheckLevel --> CheckCycl
    CheckLevel --> FindRingDim
    CheckCycl --> ThrowError
    CheckCycl --> UseUser
    FindRingDim --> CheckUser
    CheckUser --> UseStd
    CheckUser --> ValidateUser
    ValidateUser --> ThrowNonCompliant
    ValidateUser --> Return
    UseStd --> Return
    UseUser --> Return
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L80)

## Noise Estimation

BGV maintains detailed noise estimates through the `BGVNoiseEstimates` structure returned by `computeNoiseEstimates`.

### Noise Components

```mermaid
flowchart TD

Input["Input: ringDimension, evalAddCount,keySwitchCount, auxTowers, numPrimes"]
ComputeBase["Compute base noise bounds:Berr = sigma * sqrt(alpha)Bkey = sqrt(thresholdParties)*Berr (GAUSSIAN)     or thresholdParties (UNIFORM_TERNARY)"]
ExpFactor["Compute expansion factors:expansionFactor = 2sqrt(n)expansionFactorMS = 4sqrt(n)"]
FreshNoise["freshEncryptionNoise:Berr * (1 + 2expansionFactorBkey)"]
KSNoise["Key SwitchingTechnique?"]
BVNoise["BV key switching:numWindows = (modSizeEstimate/digitSize) + 1noise = numWindows * numPrimes * expansionFactor * relinBase * Berr / 2"]
HybridNoise["HYBRID key switching:noise = numTowersPerDigit * numDigits * expansionFactor * Berr     + auxTowers * (1 + expansionFactorMS * Bkey)"]
MSNoise["modSwitchingNoise:(1 + expansionFactorMS * Bkey) / 2"]
PerLevel["scalTech =FLEXIBLEAUTOEXT?"]
ExtNoise["noisePerLevel:1 + expansionFactorMS * Bkey"]
StdNoise["noisePerLevel:(evalAddCount+1)*freshEncryptionNoise+ (keySwitchCount+1)*keySwitchingNoise"]
Return["Return BGVNoiseEstimates"]

    Input --> ComputeBase
    ComputeBase --> ExpFactor
    ExpFactor --> FreshNoise
    FreshNoise --> KSNoise
    KSNoise --> BVNoise
    KSNoise --> HybridNoise
    BVNoise --> MSNoise
    HybridNoise --> MSNoise
    MSNoise --> PerLevel
    PerLevel --> ExtNoise
    PerLevel --> StdNoise
    ExtNoise --> Return
    StdNoise --> Return
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L143)

### BGVNoiseEstimates Structure

| Field | Description | Formula |
| --- | --- | --- |
| `Berr` | Gaussian error bound | `sigma * sqrt(alpha)` |
| `Bkey` | Key polynomial bound | `sqrt(thresholdParties) * Berr` (GAUSSIAN) or `thresholdParties` (ternary) |
| `expansionFactor` | Multiplication expansion | `2 * sqrt(ringDimension)` |
| `freshEncryptionNoise` | Initial ciphertext noise | `Berr * (1 + 2 * expansionFactor * Bkey)` |
| `keySwitchingNoise` | Noise from key switching | Depends on technique (BV or HYBRID) |
| `modSwitchingNoise` | Noise from modulus switching | `(1 + expansionFactorMS * Bkey) / 2` |
| `noisePerLevel` | Noise budget per level | Computed based on operations and scaling technique |

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L143)

## Moduli Chain Generation

The `computeModuli` function generates the chain of RNS moduli based on noise estimates and scaling technique.

### Moduli Selection for FIXEDAUTO and FLEXIBLEAUTO*

```mermaid
flowchart TD

Start["computeModuli"]
CheckNum["numPrimes >= 1?"]
ThrowError["Throw: numPrimes must be at least 1"]
ComputeSize["Compute vecSize:FLEXIBLEAUTOEXT: numPrimes + 1Others: numPrimes"]
EstimateNoise["computeNoiseEstimates:Get noise bounds for moduli sizing"]
GetCyclOrder["getCyclicOrder(ringDimension, plainModulus, scalTech)"]
FirstMod["scalTech =FLEXIBLEAUTOEXT?"]
FirstExt["First modulus lower bound:2plainModulusfreshEncryptionNoise - plainModulus"]
FirstStd["First modulus lower bound:2plainModulusnoisePerLevel - plainModulus"]
ComputeFirst["firstModSize = ceil(log2(bound))Check <= MAX_SIZE"]
SelectFirst["moduliQ[0] = FirstPrime(firstModSize, cyclOrder)"]
ExtraMod["scalTech =FLEXIBLEAUTOEXT?"]
ComputeExtra["Compute extraModSize:Based on noise ratiomoduliQ[numPrimes] = FirstPrime(extraModSize, cyclOrder)Ensure uniqueness"]
IntermediateMod["Compute intermediate moduli"]
ComputeBound["numPrimes > 1?"]
CompositeQ["Compute composite Q = product of all moduliQ"]
CalcBound["Calculate modLowerBound:FLEXIBLEAUTOEXT: Complex formula with noisePerLevelOthers: Based on noise and key switching estimates"]
IntermediateSize["modSize = ceil(log2(modLowerBound))Check <= MAX_SIZE"]
SelectIntermediate["moduliQ[1] = FirstPrime(modSize, cyclOrder)"]
LoopMod["For i = 2 to numPrimes-1:moduliQ[i] = NextPrime(moduliQ[i-1], cyclOrder)Ensure uniqueness from moduliQ[0] and extraMod"]
Return["Return (moduliQ, composite.GetMSB())"]

    Start --> CheckNum
    CheckNum --> ThrowError
    CheckNum --> ComputeSize
    ComputeSize --> EstimateNoise
    EstimateNoise --> GetCyclOrder
    GetCyclOrder --> FirstMod
    FirstMod --> FirstExt
    FirstMod --> FirstStd
    FirstExt --> ComputeFirst
    FirstStd --> ComputeFirst
    ComputeFirst --> SelectFirst
    SelectFirst --> ExtraMod
    ExtraMod --> ComputeExtra
    ExtraMod --> IntermediateMod
    ComputeExtra --> IntermediateMod
    IntermediateMod --> ComputeBound
    ComputeBound --> CompositeQ
    ComputeBound --> CalcBound
    CalcBound --> IntermediateSize
    IntermediateSize --> SelectIntermediate
    SelectIntermediate --> LoopMod
    LoopMod --> CompositeQ
    CompositeQ --> Return
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L172-L284](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L172-L284)

### Moduli Selection for FIXEDMANUAL

For `FIXEDMANUAL`, moduli are selected directly based on user-specified sizes using `LastPrime` and `PreviousPrime`:

1. **Compute modulus order**: `lcmCyclOrderPtm = lcm(cyclOrder, plaintextModulus)` (considering power-of-2 factors)
2. **First modulus**: `moduliQ[0] = LastPrime(firstModSize, modulusOrder)`
3. **Subsequent moduli**: Use `PreviousPrime` to walk down from the previous modulus
4. **Special PRE case**: For `NOISE_FLOODING_HRA`, moduli sizes are computed from flooding bounds

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L514-L546](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L514-L546)

 [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L400-L446](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L400-L446)

## Cyclic Order Computation

The `getCyclicOrder` function determines the required cyclic order based on plaintext modulus and scaling technique.

```mermaid
flowchart TD

Input["Input: ringDimension, plainModulus, scalTech"]
BaseOrder["cyclOrder = 2 * ringDimension"]
CheckScaling["scalTech =FIXEDAUTO?"]
ReturnBase["Return cyclOrder"]
ExtractPow2["Extract largest power of 2 from plainModulus:pow2ptm = largest 2^k dividing plainModulusplaintextModulus = plainModulus / pow2ptm"]
ComparePow2["pow2ptm <cyclOrder?"]
UseCyclOrder["pow2ptm = cyclOrder"]
UsePow2["Keep pow2ptm as is"]
ComputeLCM["lcmCyclOrderPtm = pow2ptm * plaintextModulus"]
ReturnLCM["Return lcmCyclOrderPtm"]

    Input --> BaseOrder
    BaseOrder --> CheckScaling
    CheckScaling --> ReturnBase
    CheckScaling --> ExtractPow2
    ExtractPow2 --> ComparePow2
    ComparePow2 --> UseCyclOrder
    ComparePow2 --> UsePow2
    UseCyclOrder --> ComputeLCM
    UsePow2 --> ComputeLCM
    ComputeLCM --> ReturnLCM
```

In `FIXEDAUTO` mode, moduli must be congruent to `1 mod t` (plaintext modulus) in addition to `1 mod 2n` for efficient modulus switching. This requires computing the LCM of the cyclic order and the odd part of the plaintext modulus.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L145-L170](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L145-L170)

## Noise Flooding for Proxy Re-Encryption

The `InitializeFloodingDgg` function computes the noise flooding parameter for secure PRE operations.

### Flooding Parameter Computation

```mermaid
flowchart TD

Input["Input: numPrimes (used as numHops), ringDimension"]
GetParams["Get cryptoParams values:sigma, alpha, digitSize, thresholdParties"]
ComputeBase["Compute base bounds:B_e = sqrt(alpha) * sigmaBkey = B_e*sqrt(thresholdParties) (GAUSSIAN)     or thresholdParties (ternary)"]
GetSecurity["Get security parameters:stat_sec_half = statisticalSecurity / 2num_queries = numAdversarialQueries"]
GetDGG["Get floodingDiscreteGaussianGenerator"]
CheckMode["PREMode?"]
FixedNoise["noise_param = NoiseFlooding::PRE_SD(predefined constant)"]
ComputeFlooding["Compute noise flooding parameter"]
NoFlooding["noise_param = 1"]
ExpFactors["Compute expansion factors:expansionFactor = 2sqrt(ringDimension)expansionFactorMS = 4sqrt(ringDimension)freshEncryptionNoise = B_e*(1 + 2expansionFactorBkey)"]
KSTech["Key SwitchingTechnique?"]
BVFlooding["BV key switching:Requires digitSize > 0noise_param = sqrt(12num_queries) * 2^(stat_sec_half-1)  * (2freshEncryptionNoise     + numPrimes*(auxBits/r+1)expansionFactor(2^r-1)*B_e)"]
HybridFlooding["HYBRID key switching:Requires digitSize = 0noise_param = 2freshEncryptionNoise  + numPrimesexpansionFactorB_e/2  + numPrimes(1 + expansionFactorMS*Bkey)/2noise_param = sqrt(12num_queries) * 2^stat_sec_half"]
SetParam["Set flooding standard deviation:dggFlooding.SetStd(noise_param)cryptoParamsRNS->SetFloodingDistributionParameter(noise_param)"]

    Input --> GetParams
    GetParams --> ComputeBase
    ComputeBase --> GetSecurity
    GetSecurity --> GetDGG
    GetDGG --> CheckMode
    CheckMode --> FixedNoise
    CheckMode --> ComputeFlooding
    CheckMode --> NoFlooding
    ComputeFlooding --> ExpFactors
    ExpFactors --> KSTech
    KSTech --> BVFlooding
    KSTech --> HybridFlooding
    BVFlooding --> SetParam
    HybridFlooding --> SetParam
    FixedNoise --> SetParam
    NoFlooding --> SetParam
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L286-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L286-L361)

## Level vs Depth in BGV

BGV maintains two distinct counters for ciphertexts: **level** and **depth** (noise scale degree).

### Conceptual Distinction

| Concept | Meaning | Range | Modified By |
| --- | --- | --- | --- |
| **Level** | Current position in RNS tower | 0 to `sizeQ - sizeQl` | `ModReduce`, `LevelReduce` |
| **Depth** (noiseScaleDeg) | Number of multiplications performed | 1 to multiplicativeDepth + 1 | `EvalMult`, `ModReduce` |

* **Level** tracks which moduli have been dropped from the RNS representation
* **Depth** tracks noise accumulation from multiplications and determines when modulus reduction is needed
* At depth 2, `ModReduce` is typically applied to drop a tower and reduce depth back to 1
* `LevelReduce` drops towers without rescaling (no noise reduction)

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L44-L75](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L44-L75)

### Level and Depth Tracking

```mermaid
flowchart TD

FreshCT["Fresh Ciphertextlevel = 0depth = 1sizeQl = sizeQ"]
Mult["After EvalMultlevel = 0depth = 2sizeQl = sizeQ"]
ModRed["After ModReduce(1 tower)level = 1depth = 1sizeQl = sizeQ - 1"]
Mult2["After another EvalMultlevel = 1depth = 2sizeQl = sizeQ - 1"]
ModRed2["After ModReduce(1 tower)level = 2depth = 1sizeQl = sizeQ - 2"]

    FreshCT --> Mult
    Mult --> ModRed
    ModRed --> Mult2
    Mult2 --> ModRed2
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L44-L75](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L44-L75)

## Modulus Reduction Operations

BGV provides two distinct operations for reducing ciphertext size: `ModReduceInternalInPlace` (with rescaling) and `LevelReduceInternalInPlace` (without rescaling).

### ModReduceInternalInPlace

Performs modulus reduction with rescaling, dropping towers and reducing noise scale degree.

```mermaid
flowchart TD

Input["ModReduceInternalInPlace(ciphertext, levels)"]
GetParams["Get cryptoParams, plaintextModulus t"]
GetSize["sizeQl = current number of elements in ciphertext"]
CheckSize["sizeQl > levelsand sizeQl > 0?"]
ThrowError["Throw: Too few towers to support ModReduce"]
LoopTowers["For each tower i from sizeQl-1 down to sizeQl-levels:"]
ModReduceTower["For each ciphertext element c:c.ModReduce(t, tModqPrecon, NegtInvModq[i],  NegtInvModqPrecon[i], qlInvModq[i], qlInvModqPrecon[i])"]
UpdateLevel["ciphertext.SetLevel(level + levels)"]
UpdateDepth["ciphertext.SetNoiseScaleDeg(depth - levels)"]
CheckScaling["scalTech = FLEXIBLEAUTOor FLEXIBLEAUTOEXT?"]
UpdateScalingInt["For each dropped tower i:modReduceFactor = GetModReduceFactorInt(sizeQl-1-i)modReduceFactorInv = modReduceFactor.ModInverse(t)scalingFactorInt *= modReduceFactorInv mod t"]
Done["Done"]

    Input --> GetParams
    GetParams --> GetSize
    GetSize --> CheckSize
    CheckSize --> ThrowError
    CheckSize --> LoopTowers
    LoopTowers --> ModReduceTower
    ModReduceTower --> UpdateLevel
    UpdateLevel --> UpdateDepth
    UpdateDepth --> CheckScaling
    CheckScaling --> UpdateScalingInt
    CheckScaling --> Done
    UpdateScalingInt --> Done
```

**Key Operations:**

* **ModReduce**: Scales down by `t`, rounds, and drops last tower using precomputed values
* **Level increase**: Reflects dropped towers
* **Depth decrease**: Noise is reduced by rescaling
* **Scaling factor update**: For FLEXIBLEAUTO*, update integer scaling factor

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L44-L75](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L44-L75)

### LevelReduceInternalInPlace

Simply drops towers without rescaling, useful for bringing ciphertexts to the same level.

```mermaid
flowchart TD

Input["LevelReduceInternalInPlace(ciphertext, levels)"]
Drop["For each element e in ciphertext:e.DropLastElements(levels)"]
UpdateLevel["ciphertext.SetLevel(level + levels)"]
Done["DoneDepth unchangedNo rescaling"]

    Input --> Drop
    Drop --> UpdateLevel
    UpdateLevel --> Done
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L77-L81](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L77-L81)

## Level and Depth Adjustment Logic

The `AdjustLevelsAndDepthInPlace` function ensures two ciphertexts are at compatible levels and depths before homomorphic operations. This is one of the most complex pieces of BGV logic.

### Adjustment Decision Tree

```mermaid
flowchart TD

Start["AdjustLevelsAndDepthInPlace(ct1, ct2)"]
GetStates["Get: c1lvl, c2lvl, c1depth, c2depthsizeQl1, sizeQl2"]
Compare["Compare levels"]
AdjustC1["Adjust ct1 up to c2lvl"]
AdjustC2["Adjust ct2 up to c1lvl"]
SameLevel["Levels equal, check depths"]
C1Depth2["c1depth = 2?"]
C1D2_C2D2["c2depth = 2?"]
BothD2_L1["Multiply by scaling factor ratioModReduce ct1LevelReduce if needed"]
C1D2_C2D1["Check if c1lvl+1 = c2lvlIf yes: ModReduce ct1Else: Multiply, ModReduce, LevelReduce"]
C1D1_C2D2["c2depth = 2?"]
C1D1_C2D2_Adj["Multiply by scaling factor ratioLevelReduce ct1 to c2lvl"]
C1D1_C2D1_Adj["Multiply by scaling factor ratioLevelReduce if neededModReduce ct1"]
C2Depth2["c2depth = 2?"]
SymmetricC2["Similar logic as AdjustC1but adjusting ct2"]
CompareDepth["Compare depths"]
MultiplyC1["EvalMultCoreInPlace(ct1, scf1)"]
MultiplyC2["EvalMultCoreInPlace(ct2, scf2)"]
Done["No adjustment needed"]

    Start --> GetStates
    GetStates --> Compare
    Compare --> AdjustC1
    Compare --> AdjustC2
    Compare --> SameLevel
    AdjustC1 --> C1Depth2
    AdjustC2 --> C2Depth2
    C2Depth2 --> SymmetricC2
    SameLevel --> CompareDepth
    CompareDepth --> MultiplyC1
    CompareDepth --> MultiplyC2
    CompareDepth --> Done
    SymmetricC2 --> Done
    MultiplyC1 --> Done
    MultiplyC2 --> Done
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L83-L224](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L83-L224)

### Adjustment Operations

The adjustment logic uses several primitive operations:

1. **Multiply by scaling factor**: `EvalMultCoreInPlace(ct, scalar)` - Multiply all elements by a scalar to adjust scaling
2. **ModReduce**: Drop a tower with rescaling (depth 2 → depth 1)
3. **LevelReduce**: Drop towers without rescaling (to match levels)
4. **Scaling factor computation**: Compute ratio of scaling factors using modular inverse

### Example: Both at Depth 2, Different Levels (c1lvl < c2lvl)

```
// Compute scaling factor ratio
NativeInteger scf1    = ciphertext1->GetScalingFactorInt();
NativeInteger scf2    = ciphertext2->GetScalingFactorInt();
NativeInteger ql1Modt = cryptoParams->GetModReduceFactorInt(sizeQl1 - 1);
NativeInteger scf1Inv = scf1.ModInverse(t);

// Multiply ct1 by ratio to align scaling
EvalMultCoreInPlace(ciphertext1, scf2.ModMul(scf1Inv, t).ModMul(ql1Modt, t).ConvertToInt());

// ModReduce ct1 (depth 2 → 1, level increases by 1)
ModReduceInternalInPlace(ciphertext1, BASE_NUM_LEVELS_TO_DROP);

// LevelReduce if still not at same level
if (c1lvl + 1 < c2lvl) {
    LevelReduceInternalInPlace(ciphertext1, c2lvl - c1lvl - 1);
}

// Update scaling factor
ciphertext1->SetScalingFactorInt(ciphertext2->GetScalingFactorInt());
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L96-L129](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L96-L129)

## Scaling Factor Management in FLEXIBLEAUTO*

For `FLEXIBLEAUTO` and `FLEXIBLEAUTOEXT`, BGV maintains an integer scaling factor that tracks the cumulative scaling applied to the ciphertext.

### Scaling Factor Operations

| Operation | Effect on Scaling Factor |
| --- | --- |
| Fresh encryption | `scalingFactorInt = 1` |
| `EvalMult` (plaintext) | `scalingFactorInt *= scalingFactorInt mod t` |
| `EvalMultCoreInPlace(scalar)` | `scalingFactorInt *= scalar mod t` |
| `ModReduceInternalInPlace` | `scalingFactorInt *= modReduceFactorInv mod t` for each tower |

The scaling factor allows BGV to track the implicit scaling applied and adjust it during operations to maintain consistency.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L68-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L68-L74)

 [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L235-L247](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L235-L247)

 [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L249-L257](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L249-L257)

## Parameter Validation and Security Check

After parameter generation, BGV validates that the actual ring dimension meets security requirements.

```mermaid
flowchart TD

Start["After parameter generation"]
CheckStd["stdLevel !=HEStd_NotSet?"]
Done["No validation needed"]
GetActualQ["Get logActualQ:HYBRID: GetParamsQP()->GetModulus().GetMSB()Others: GetElementParams()->GetModulus().GetMSB()"]
GetDist["Determine DistributionType:GAUSSIAN → HEStd_errorUNIFORM_TERNARY → HEStd_ternary"]
FindRequired["nActual = StdLatticeParm::FindRingDim(  distType, stdLevel, logActualQ)"]
Compare["n < nActual?"]
ThrowError["Throw detailed error:Ring dimension does not meet securityReport to developersSuggest manual setting to nActual"]

    Start --> CheckStd
    CheckStd --> Done
    CheckStd --> GetActualQ
    GetActualQ --> GetDist
    GetDist --> FindRequired
    FindRequired --> Compare
    Compare --> ThrowError
    Compare --> Done
```

This validation ensures that the ring dimension computed using estimated modulus bounds is sufficient for the actual generated moduli. If not, users are instructed to manually set the ring dimension.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L628-L650](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L628-L650)

## Summary

BGV parameter management involves:

1. **Scaling technique selection** determines moduli generation strategy
2. **Noise estimation** computes bounds for all noise components
3. **Moduli chain generation** creates RNS towers based on noise budgets
4. **Level tracking** monitors which towers have been dropped
5. **Depth tracking** counts multiplications and determines when to rescale
6. **Complex adjustment logic** ensures ciphertexts are compatible for operations
7. **Scaling factor management** (FLEXIBLEAUTO*) tracks cumulative scaling
8. **Noise flooding** (PRE modes) adds extra noise for security guarantees

The interplay between these components enables BGV to provide exact integer arithmetic with flexible parameter choices and secure proxy re-encryption support.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L1-L656](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L1-L656)

 [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L1-L264](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L1-L264)