# Noise Management and Security Modes

> **Relevant source files**
> * [src/core/include/math/discretegaussiangenerator.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/math/discretegaussiangenerator.h)
> * [src/pke/include/gen-cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/gen-cryptocontext.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/scheme/scheme-utils.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-utils.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h)
> * [src/pke/include/schemerns/rns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp)
> * [src/pke/lib/schemebase/base-pre.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp)
> * [src/pke/lib/schemerns/rns-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-pke.cpp)
> * [src/pke/unittest/UnitTestMultihopPRE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp)

## Purpose and Scope

This page provides a comprehensive guide to noise management and security modes in OpenFHE. It covers noise estimation formulas, noise growth tracking through homomorphic operations, noise flooding techniques for security-hardened operations, and the impact of different secret key distributions on noise bounds. This documentation is essential for understanding parameter selection, security guarantees, and the tradeoffs between different operational modes.

For parameter generation details, see [Parameter System](/pfsongzw/openfhe-development/3-parameter-system). For multiparty protocols that use noise flooding, see [Multiparty and Threshold FHE](/pfsongzw/openfhe-development/11-multiparty-and-threshold-fhe). For proxy re-encryption modes, see [Proxy Re-Encryption in BGV](/pfsongzw/openfhe-development/6.2-proxy-re-encryption-in-bgv).

---

## Noise Components and Estimation

### Core Noise Parameters

OpenFHE tracks several fundamental noise parameters that determine correctness and security:

| Parameter | Symbol | Description | Formula |
| --- | --- | --- | --- |
| **Error Bound** | `Berr` | Bound of Gaussian error polynomial | `σ · √α` |
| **Key Bound** | `Bkey` | Bound of secret key polynomial | `√t · Berr` (Gaussian) or `t` (ternary) |
| **Expansion Factor** | `δ` | Noise growth from polynomial multiplication | `2√n` |
| **Modulus Switch Factor** | `δ_MS` | Noise growth from modulus switching | `4√n` |
| **Fresh Noise** | `V_norm` | Noise in freshly encrypted ciphertext | `Berr(1 + 2δ · Bkey)` |

Where:

* `σ` = distribution parameter (standard deviation)
* `α` = assurance measure (typically 36.0)
* `t` = threshold number of parties
* `n` = ring dimension

```mermaid
flowchart TD

subgraph Operation_Noise ["Operation Noise"]
end

subgraph Derived_Noise_Bounds ["Derived Noise Bounds"]
end

subgraph Base_Parameters ["Base Parameters"]
end

Sigma["σ (distributionParameter)"]
Alpha["α (assuranceMeasure)"]
RingDim["n (ring dimension)"]
Threshold["t (thresholdNumOfParties)"]
SecKeyDist["SecretKeyDist(GAUSSIAN/UNIFORM_TERNARY)"]
Berr["Berr = σ · √α"]
Bkey["Bkey = √t · Berr (GAUSSIAN)or t (ternary)"]
Delta["δ = 2√n"]
DeltaMS["δ_MS = 4√n"]
Vnorm["V_norm (fresh encryption)= Berr(1 + 2δ · Bkey)"]
VnoiseKS["V_KS (key switching)BV: numWindows · w · δ · Berr/2HYBRID: numDigits · k · δ · Berr"]
VnoiseMS["V_MS (modulus switching)= (1 + δ_MS · Bkey)/2"]
NoisePerLevel["V_c (noise per level)= (evalAddCount+1) · V_norm+ (keySwitchCount+1) · V_KS"]

    Sigma --> Berr
    Alpha --> Berr
    Berr --> Bkey
    Threshold --> Bkey
    SecKeyDist --> Bkey
    RingDim --> Delta
    RingDim --> DeltaMS
    Berr --> Vnorm
    Bkey --> Vnorm
    Delta --> Vnorm
    Berr --> VnoiseKS
    Delta --> VnoiseKS
    Bkey --> VnoiseMS
    DeltaMS --> VnoiseMS
    Vnorm --> NoisePerLevel
    VnoiseKS --> NoisePerLevel
```

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L143)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L76-L120](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L76-L120)

### Noise Estimation Implementation

The noise estimation is computed during parameter generation and stored in the crypto parameters. Each scheme implements its own estimation logic.

#### BGV Noise Estimation

```mermaid
flowchart TD

ComputeNoiseEstimates["computeNoiseEstimates()"]
GetParams["Get Parameters:digitSize, ksTech,sigma, alpha,thresholdParties"]
CalcBerr["Calculate Berr= sigma · √alpha"]
CalcBkey["Calculate BkeyGAUSSIAN: √t · BerrUNIFORM_TERNARY: t"]
CalcExpansion["expansionFactor = 2√nexpansionFactorMS = 4√n"]
CalcVnorm["freshEncryptionNoise= Berr(1 + 2δ · Bkey)"]
CalcKSNoise["Key SwitchTechnique?"]
BVNoise["numWindows · numPrimes· δ · relinBase · Berr/2"]
HybridNoise["numTowersPerDigit · numDigits· δ · Berr+ auxTowers · (1 + δ_MS · Bkey)"]
CalcMSNoise["modSwitchingNoise= (1 + δ_MS · Bkey)/2"]
CalcPerLevel["ScalingTechnique?"]
FlexNoise["noisePerLevel= 1 + δ_MS · Bkey"]
StdNoise["noisePerLevel= (evalAddCount+1) · V_norm+ (keySwitchCount+1) · V_KS"]
Return["Return BGVNoiseEstimates"]

    ComputeNoiseEstimates --> GetParams
    GetParams --> CalcBerr
    GetParams --> CalcBkey
    CalcBerr --> CalcExpansion
    CalcBkey --> CalcVnorm
    CalcExpansion --> CalcVnorm
    CalcVnorm --> CalcKSNoise
    CalcKSNoise --> BVNoise
    CalcKSNoise --> HybridNoise
    BVNoise --> CalcMSNoise
    HybridNoise --> CalcMSNoise
    CalcMSNoise --> CalcPerLevel
    CalcPerLevel --> FlexNoise
    CalcPerLevel --> StdNoise
    FlexNoise --> Return
    StdNoise --> Return
```

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L143)

#### BFV Noise Estimation

BFV uses similar noise bounds but incorporates them into the `FindLevelsToDrop` function for the HPSPOVERQLEVELED technique:

```mermaid
flowchart TD

FindLevels["FindLevelsToDrop()"]
GetCtParams["Get ciphertext depthand modulus bits"]
CalcNoise["Calculate noise bounds:Berr, Bkey, δ, δ_MS"]
DefineVnorm["Vnorm(n):EXTENDED: (1+δ_MS·Bkey)/2STANDARD: Berr(1+2δ·Bkey)"]
DefineKS["noiseKS(n, logqPrev, w):BV: δ·numDigits·w·Berr/2HYBRID: numTowers·δ·Berr"]
DefineC1["C1(n) = δ · δ_MS · p · Bkey"]
DefineC2["C2(n, logqPrev)= δ·δ_MS·Bkey²/2 + noiseKS"]
MainConstraint["logqBFV = log(4p)+ (multDepth-1)·log(C1)+ log(C1·Vnorm + multDepth·C2)"]
Iterate["Iterate untillogq converges"]
EstError["loge = logq/log(2) - 2 - log2(p)"]
CalcLevels["levels = floor((loge - 3·multDepth- 16 - logExtra) / dcrtBits)"]
Return["Return number oflevels to drop"]

    FindLevels --> GetCtParams
    GetCtParams --> CalcNoise
    CalcNoise --> DefineVnorm
    DefineVnorm --> DefineKS
    DefineKS --> DefineC1
    DefineC1 --> DefineC2
    DefineC2 --> MainConstraint
    MainConstraint --> Iterate
    Iterate --> EstError
    EstError --> CalcLevels
    CalcLevels --> Return
```

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L96-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L96-L196)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L76-L316](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L76-L316)

---

## Security Modes

OpenFHE supports multiple security modes that provide different security guarantees through noise management techniques. These modes are controlled by enumerations defined in the crypto parameters.

### Security Mode Enumerations

```mermaid
flowchart TD

subgraph ExecutionMode ["ExecutionMode"]
end

subgraph DecryptionNoiseMode ["DecryptionNoiseMode"]
end

subgraph MultipartyMode ["MultipartyMode"]
end

subgraph ProxyReEncryptionMode ["ProxyReEncryptionMode"]
end

EXEC_EVAL["EXEC_EVALUATION(Standard evaluation)"]
EXEC_NOISE["EXEC_NOISE_ESTIMATION(For noise tracking)"]
FIXED_DEC["FIXED_NOISE_DECRYPT(Standard decryption)"]
FLOOD_DEC["NOISE_FLOODING_DECRYPT(Flooding at decryption)"]
FIXED_MP["FIXED_NOISE_MULTIPARTY(Fixed noise for multiparty)"]
FLOOD_MP["NOISE_FLOODING_MULTIPARTY(Flooding for threshold)"]
INDCPA["INDCPA(IND-CPA secure)"]
FIXED["FIXED_NOISE_HRA(Fixed 20-bit noise)"]
FLOOD["NOISE_FLOODING_HRA(Provable HRA security)"]
NOT_SET_PRE["NOT_SET"]
```

**Sources:**

* [src/pke/include/schemebase/rlwe-cryptoparameters.h L108-L133](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L108-L133)

### Security Mode Comparison

| Mode | Security Level | Noise Addition | Use Case | Schemes |
| --- | --- | --- | --- | --- |
| **INDCPA** | IND-CPA | Standard | Basic PRE without HRA | BGV |
| **FIXED_NOISE_HRA** | Practical HRA | Fixed ~20 bits | Fast HRA-secure PRE | BGV |
| **NOISE_FLOODING_HRA** | Provable HRA | Statistical security | Provably secure PRE | BGV |
| **FIXED_NOISE_MULTIPARTY** | Standard | None/Minimal | Basic multiparty | All |
| **NOISE_FLOODING_MULTIPARTY** | Threshold-secure | Extra moduli | Threshold decryption | BFV, BGV |
| **FIXED_NOISE_DECRYPT** | Standard | None | Normal decryption | All |
| **NOISE_FLOODING_DECRYPT** | CKKS hardened | Statistical | CKKS security mode | CKKS |

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L51-L92](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L51-L92)

---

## Noise Flooding for Proxy Re-Encryption

### Flooding Distribution Initialization

For HRA-secure proxy re-encryption, OpenFHE uses noise flooding to mask information leakage. The flooding distribution parameters are computed based on the security mode and stored in the crypto parameters.

```mermaid
flowchart TD

InitFlood["InitializeFloodingDgg()"]
GetSecParams["Get Security Parameters:statisticalSecurity,numAdversarialQueries,PREMode"]
CheckMode["PREMode?"]
FixedNoise["noise_param= PRE_SD (constant)"]
CalcFlood["Calculate flooding parameter"]
GetNoiseBounds["Compute:Berr, Bkey,δ, δ_MS,V_norm"]
CheckKS["KeySwitchTechnique?"]
BVFlood["noise_param = √(12·q)·2^(s/2)·(2·V_norm + numPrimes·(auxBits/r+1)·δ·(2^r-1)·Berr)"]
HybridFlood["noise_param = 2·V_norm+ numPrimes·δ·Berr/2+ numPrimes·(1+δ_MS·Bkey)/2"]
ApplyStat["Multiply by:√(12·numQueries)·2^(statSec/2)"]
SetDgg["Set flooding DGG:dggFlooding.SetStd(noise_param)"]
StoreParam["Store in CryptoParams:m_floodingDistributionParameter"]

    InitFlood --> GetSecParams
    GetSecParams --> CheckMode
    CheckMode --> FixedNoise
    CheckMode --> CalcFlood
    CalcFlood --> GetNoiseBounds
    GetNoiseBounds --> CheckKS
    CheckKS --> BVFlood
    CheckKS --> HybridFlood
    HybridFlood --> ApplyStat
    BVFlood --> SetDgg
    ApplyStat --> SetDgg
    FixedNoise --> SetDgg
    SetDgg --> StoreParam
```

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L286-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L286-L361)

### Noise Flooding in ReEncrypt

The noise flooding is applied during proxy re-encryption to add statistical hiding:

```mermaid
flowchart TD

ReEncrypt["ReEncrypt(ciphertext, evalKey, publicKey)"]
Clone["result = ciphertext->Clone()"]
CheckPubKey["publicKey!= nullptr?"]
AddEnc["Add encryption of zero:ba = EncryptZeroCore(publicKey)cv[0] += ba[0]cv[1] += ba[1]"]
SkipEnc["Skip encryption addition"]
CheckPREMode["PREMode?"]
ApplyFlood["Generate flooding noise:enf ~ DGG(floodingStd)cv[0] += noiseScale · enf"]
SkipFlood["Skip flooding"]
KeySwitch["KeySwitchInPlace(result, evalKey)"]
Return["Return re-encrypted ciphertext"]

    ReEncrypt --> Clone
    Clone --> CheckPubKey
    CheckPubKey --> AddEnc
    CheckPubKey --> SkipEnc
    AddEnc --> CheckPREMode
    SkipEnc --> CheckPREMode
    CheckPREMode --> ApplyFlood
    CheckPREMode --> SkipFlood
    ApplyFlood --> KeySwitch
    SkipFlood --> KeySwitch
    KeySwitch --> Return
```

The flooding noise element `enf` is sampled from a discrete Gaussian distribution with standard deviation computed by `InitializeFloodingDgg()`. The noise is scaled by `noiseScale` (typically the plaintext modulus for BGV) before adding to the first ciphertext component.

**Sources:**

* [src/pke/lib/schemebase/base-pre.cpp L48-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L48-L74)

---

## Multiparty Noise Flooding

### Extra Moduli for Threshold Security

For threshold FHE with `NOISE_FLOODING_MULTIPARTY` mode, OpenFHE adds extra RNS moduli to provide security against malicious parties. The number and size of extra moduli are determined by security requirements.

```mermaid
flowchart TD

ParamsGen["Parameter Generation(BFV/BGV)"]
CheckMP["multipartyMode ==NOISE_FLOODING_MULTIPARTY?"]
StdModuli["Generate standardmoduli chain Q"]
CalcExtra["Calculate extra moduli:NUM_MODULI_MULTIPARTY = 3MULTIPARTY_MOD_SIZE = 60 bits"]
EstimateQ["Estimate qBound:qBound += EstimateMultipartyFloodingLogQ()= 3 × 60 = 180 bits"]
FindRingDim["Adjust ring dimensionfor security with larger Q"]
GenBaseModuli["Generate base moduli:moduliQ[0] (first)moduliQ[index..sizeQ-1] (others)"]
GenExtraModuli["Generate 3 extra moduli:extraModulus = LastPrime(60, 2n)Ensure no duplicates"]
InsertExtra["Insert extra moduliAFTER first modulus:moduliQ = {q0, e1, e2, e3, q1, ...}"]
CreateParams["Create ILDCRTParamswith extended moduli chain"]

    ParamsGen --> CheckMP
    CheckMP --> StdModuli
    CheckMP --> CalcExtra
    CalcExtra --> EstimateQ
    EstimateQ --> FindRingDim
    FindRingDim --> GenBaseModuli
    GenBaseModuli --> GenExtraModuli
    GenExtraModuli --> InsertExtra
    InsertExtra --> CreateParams
    StdModuli --> CreateParams
```

The positioning of extra moduli after the first modulus improves security in multiparty decryption by ensuring the flooding noise is present throughout most of the computation.

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L326-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L326-L362)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L547-L567](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L547-L567)
* [src/pke/include/schemerns/rns-cryptoparameters.h L212-L214](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L212-L214)

---

## Secret Key Distributions

### Distribution Types and Impact

The secret key distribution significantly impacts noise bounds and security. OpenFHE supports multiple distributions through the `SecretKeyDist` enumeration:

```mermaid
flowchart TD

subgraph Security_Implications ["Security Implications"]
end

subgraph Impact_on_Operations ["Impact on Operations"]
end

subgraph Impact_on_Bkey ["Impact on Bkey"]
end

subgraph SecretKeyDist_Options ["SecretKeyDist Options"]
end

GAUSSIAN["GAUSSIAN(Discrete Gaussian)"]
TERNARY["UNIFORM_TERNARY(Uniform {-1,0,1})"]
SPARSE["SPARSE_TERNARY(Sparse ternary)"]
SPARSE_ENC["SPARSE_ENCAPSULATED(Sparse for BinFHE)"]
GaussianBkey["Bkey = √t · σ · √α(larger bound)"]
TernaryBkey["Bkey = t(smaller bound)"]
LargerNoise["Larger noise growthin operations"]
SmallerNoise["Smaller noise growthallows deeper circuits"]
GaussSec["Standard LWE/RLWEsecurity analysis"]
TernSec["May require largerring dimension"]

    GAUSSIAN --> GaussianBkey
    TERNARY --> TernaryBkey
    SPARSE --> TernaryBkey
    GaussianBkey --> LargerNoise
    TernaryBkey --> SmallerNoise
    GAUSSIAN --> GaussSec
    TERNARY --> TernSec
```

**Sources:**

* [src/pke/include/schemebase/rlwe-cryptoparameters.h L217-L219](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L217-L219)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L97-L101](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L97-L101)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L92-L102](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L92-L102)

### Distribution Selection Logic

```mermaid
flowchart TD

SelectDist["Select Secret Key Distribution"]
ConsiderSec["Security Requirements"]
CheckStd["Following HEstandards?"]
UseGaussian["SecretKeyDist = GAUSSIANdistType = HEStd_error"]
UseTernary["SecretKeyDist = UNIFORM_TERNARYdistType = HEStd_ternary"]
CalcBkeyG["Bkey = √(thresholdParties) · Berr"]
CalcBkeyT["Bkey = thresholdParties"]
FindRingDim["FindRingDim(distType,secLevel, qBound)"]
CompareN["Ring dimensionsufficient?"]
IncreaseN["Increase ring dimensionor reduce parameters"]
ValidParams["Parameters validated"]

    SelectDist --> ConsiderSec
    ConsiderSec --> CheckStd
    CheckStd --> UseGaussian
    CheckStd --> UseTernary
    UseGaussian --> CalcBkeyG
    UseTernary --> CalcBkeyT
    CalcBkeyG --> FindRingDim
    CalcBkeyT --> FindRingDim
    FindRingDim --> CompareN
    CompareN --> IncreaseN
    CompareN --> ValidParams
    IncreaseN --> FindRingDim
```

The choice between GAUSSIAN and UNIFORM_TERNARY affects:

1. **Noise Bound**: Bkey is larger for GAUSSIAN (factor of √t · Berr vs t)
2. **Noise Growth**: Operations accumulate more noise with GAUSSIAN keys
3. **Security**: Both distributions supported by HE standards with appropriate ring dimensions
4. **Performance**: TERNARY keys may enable smaller parameters for same security

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L79](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L79)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L89-L102](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L89-L102)
* [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L124-L126](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L124-L126)

---

## Discrete Gaussian Generator

### Generator Types

OpenFHE uses two discrete Gaussian generators for different purposes:

| Generator | Purpose | Standard Deviation | When Set |
| --- | --- | --- | --- |
| **m_dgg** | Standard noise | `m_distributionParameter` | At context creation |
| **m_dggFlooding** | Flooding noise | `m_floodingDistributionParameter` | During PRE/multiparty init |

```mermaid
flowchart TD

subgraph Usage ["Usage"]
end

subgraph CryptoParametersRLWE ["CryptoParametersRLWE"]
end

DistParam["m_distributionParameter(e.g., 3.19)"]
FloodParam["m_floodingDistributionParameter(computed from security params)"]
DGG["m_dggDiscreteGaussianGenerator"]
DGGFlood["m_dggFloodingDiscreteGaussianGenerator"]
EncryptZero["EncryptZeroCore():Generate error e ~ m_dgg"]
ReEncryptFlood["ReEncrypt() with flooding:Generate enf ~ m_dggFlooding"]
KeyGen["KeyGen():Generate secret s ~ distribution"]

    DistParam --> DGG
    FloodParam --> DGGFlood
    DGG --> EncryptZero
    DGGFlood --> ReEncryptFlood
    DGG --> KeyGen
```

**Sources:**

* [src/pke/include/schemebase/rlwe-cryptoparameters.h L69-L91](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L69-L91)
* [src/pke/include/schemebase/rlwe-cryptoparameters.h L272-L284](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L272-L284)
* [src/pke/lib/schemerns/rns-pke.cpp L110-L145](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-pke.cpp#L110-L145)

### Generator Configuration

The discrete Gaussian generators use Peikert's inversion method by default (for small standard deviations) or Karney's method (for large standard deviations above 300):

```mermaid
flowchart TD

SetStd["SetStd(std)"]
CheckThreshold["std < 300?"]
Peikert["Use Peikert's inversion:Precompute CDF tables"]
Karney["Use Karney's method:Algorithm D, no precomputation"]
Generate["GenerateInteger()"]
Sample["Sample fromdiscrete Gaussian"]

    SetStd --> CheckThreshold
    CheckThreshold --> Peikert
    CheckThreshold --> Karney
    Peikert --> Generate
    Karney --> Generate
    Generate --> Sample
```

The threshold constant `KARNEY_THRESHOLD = 300.0` determines the method selection.

**Sources:**

* [src/core/include/math/discretegaussiangenerator.h L79-L258](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/math/discretegaussiangenerator.h#L79-L258)

---

## Noise Management Workflow

### Complete Parameter-to-Operation Flow

```mermaid
flowchart TD

UserParams["User sets CCParams:multiplicativeDepth,securityLevel,secretKeyDist"]
ParamGen["Parameter Generation"]
ComputeNoise["computeNoiseEstimates():Calculate Berr, Bkey,V_norm, V_KS, V_MS"]
CheckPRE["PREMode ==NOISE_FLOODING_HRA?"]
InitFlood["InitializeFloodingDgg():Compute flooding std,set m_dggFlooding"]
SkipFlood["Standard initialization"]
CheckMP["multipartyMode ==NOISE_FLOODING_MULTIPARTY?"]
AddExtraModuli["Add extra moduli:NUM_MODULI_MULTIPARTY"]
StdModuli["Standard moduli chain"]
CreateContext["Create CryptoContext"]
KeyGenOp["KeyGen():s ~ secretKeyDist"]
EncryptOp["Encrypt():e ~ m_dggnoise = V_norm"]
HomOp["Homomorphic Operations:Accumulate noisebased on estimates"]
CheckPREOp["ReEncryptneeded?"]
ReEncryptOp["ReEncrypt():Add flooding if HRA mode"]
DecryptOp["Decrypt():Check noise < q/2t"]

    UserParams --> ParamGen
    ParamGen --> ComputeNoise
    ComputeNoise --> CheckPRE
    CheckPRE --> InitFlood
    CheckPRE --> SkipFlood
    InitFlood --> CheckMP
    SkipFlood --> CheckMP
    CheckMP --> AddExtraModuli
    CheckMP --> StdModuli
    AddExtraModuli --> CreateContext
    StdModuli --> CreateContext
    CreateContext --> KeyGenOp
    KeyGenOp --> EncryptOp
    EncryptOp --> HomOp
    HomOp --> CheckPREOp
    CheckPREOp --> ReEncryptOp
    CheckPREOp --> DecryptOp
    ReEncryptOp --> DecryptOp
```

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L363-L653](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L363-L653)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412)
* [src/pke/lib/schemebase/base-pre.cpp L42-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L42-L74)

---

## Security Parameter Configuration

### Statistical Security Parameters

For noise flooding modes, users must configure statistical security parameters:

| Parameter | Default | Description | Impact |
| --- | --- | --- | --- |
| **statisticalSecurity** | 30 | Bits of statistical security | Affects flooding std: `2^(s/2)` |
| **numAdversarialQueries** | 1 | Expected number of queries | Affects flooding: `√(12·q)` |
| **thresholdNumOfParties** | 1 | Number of parties in threshold | Multiplies Bkey |

```mermaid
flowchart TD

SetParams["Set Security Parameters"]
SetStatSec["statisticalSecurity = s(e.g., 40 bits)"]
SetQueries["numAdversarialQueries = q(e.g., 2^20)"]
SetThreshold["thresholdNumOfParties = t(e.g., 3 for 3-party)"]
CalcFactor1["Factor: 2^(s/2)"]
CalcFactor2["Factor: √(12·q)"]
CalcBkey["Bkey multiplied by tor √t (if GAUSSIAN)"]
FloodFormula["Flooding std =√(12·q) · 2^(s/2) · (noise terms)"]
SecurityGuarantee["Statistical security guarantee:Pr[adversary learns info] < 2^-s"]

    SetParams --> SetStatSec
    SetParams --> SetQueries
    SetParams --> SetThreshold
    SetStatSec --> CalcFactor1
    SetQueries --> CalcFactor2
    SetThreshold --> CalcBkey
    CalcFactor1 --> FloodFormula
    CalcFactor2 --> FloodFormula
    CalcBkey --> FloodFormula
    FloodFormula --> SecurityGuarantee
```

**Example Configuration** (from unit tests):

```
parameters.SetPREMode(NOISE_FLOODING_HRA);
parameters.SetStatisticalSecurity(40);
parameters.SetNumAdversarialQueries(1048576);  // 2^20
parameters.SetThresholdNumOfParties(3);
```

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L72-L89](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L72-L89)
* [src/pke/include/schemebase/rlwe-cryptoparameters.h L287-L311](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L287-L311)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L309-L356](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L309-L356)

---

## Practical Recommendations

### Choosing Security Modes

| Scenario | Recommended Mode | Key Parameters |
| --- | --- | --- |
| **Standard HE** | INDCPA (implicit) | Default noise |
| **Fast PRE** | FIXED_NOISE_HRA | digitSize = 16, firstModSize = 54 |
| **Provably secure PRE** | NOISE_FLOODING_HRA | statisticalSecurity = 40, BV or HYBRID |
| **Threshold FHE** | NOISE_FLOODING_MULTIPARTY | Extra 3×60-bit moduli |
| **CKKS hardening** | NOISE_FLOODING_DECRYPT | noiseEstimate set, EXEC_EVALUATION |

### Performance vs Security Tradeoffs

```mermaid
flowchart TD

subgraph Parameters ["Parameters"]
end

subgraph Performance ["Performance"]
end

subgraph Security_Level ["Security Level"]
end

Low["Low(INDCPA)"]
Medium["Medium(FIXED_NOISE_HRA)"]
High["High(NOISE_FLOODING_HRA)"]
Fast["Fast(No flooding)"]
Moderate["Moderate(Fixed noise)"]
Slower["Slower(Statistical flooding)"]
Small["Smaller moduli"]
Larger["Larger moduli"]
Largest["Largest moduli+ extra primes"]

    Low --> Fast
    Medium --> Moderate
    High --> Slower
    Fast --> Small
    Moderate --> Larger
    Slower --> Largest
```

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L51-L92](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L51-L92)
* [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L73-L94](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L73-L94)