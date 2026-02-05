# Noise Flooding Modes

> **Relevant source files**
> * [src/core/include/math/discretegaussiangenerator.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/math/discretegaussiangenerator.h)
> * [src/pke/include/gen-cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/gen-cryptocontext.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/scheme/scheme-utils.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-utils.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h)
> * [src/pke/include/schemerns/rns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h)
> * [src/pke/lib/schemebase/base-pre.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp)
> * [src/pke/lib/schemerns/rns-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-pke.cpp)
> * [src/pke/unittest/UnitTestMultihopPRE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp)

## Purpose and Scope

This page documents the noise flooding techniques used in OpenFHE to achieve provable security in specific cryptographic operations. Noise flooding deliberately adds carefully calibrated noise to ciphertexts to mask sensitive information, preventing certain types of attacks.

For information about basic noise estimation and tracking during operations, see [Noise Estimation and Growth](/pfsongzw/openfhe-development/12.1-noise-estimation-and-growth). For information about how secret key distributions affect noise, see [Secret Key Distributions](/pfsongzw/openfhe-development/12.3-secret-key-distributions). For implementation details of noise flooding in proxy re-encryption, see [Proxy Re-Encryption in BGV](/pfsongzw/openfhe-development/6.2-proxy-re-encryption-in-bgv).

---

## Overview

Noise flooding is a security technique that adds statistically large noise to ciphertexts to hide information that could otherwise be exploited by adversaries. OpenFHE implements three distinct noise flooding modes for different security contexts:

| Mode | Context | Purpose | Schemes Supported |
| --- | --- | --- | --- |
| `NOISE_FLOODING_HRA` | Proxy Re-Encryption | Prevents Honest Re-encryption Attacks | BGV, BFV |
| `NOISE_FLOODING_MULTIPARTY` | Threshold Decryption | Protects partial decryption shares | BGV, BFV, CKKS |
| `NOISE_FLOODING_DECRYPT` | CKKS Decryption | Prevents information leakage during decryption | CKKS |

Each mode is controlled by specific enum values and requires configuration of statistical security parameters.

**Sources:** [src/pke/include/schemebase/rlwe-cryptoparameters.h L542-L562](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L542-L562)

 [src/pke/include/constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h)

---

## Noise Flooding Architecture

```mermaid
flowchart TD

subgraph Application_Points ["Application Points"]
end

subgraph Discrete_Gaussian_Generator ["Discrete Gaussian Generator"]
end

subgraph Flooding_Parameter_Calculation ["Flooding Parameter Calculation"]
end

subgraph Mode_Selection ["Mode Selection"]
end

subgraph Configuration_Parameters ["Configuration Parameters"]
end

StatSec["Statistical Securitym_statisticalSecurity(default: 30 bits)"]
NumQueries["Number of Adversarial Queriesm_numAdversarialQueries(default: 1)"]
NoiseScale["Noise Scalem_noiseScale"]
PREMode["ProxyReEncryptionModeNOISE_FLOODING_HRA"]
MultiMode["MultipartyModeNOISE_FLOODING_MULTIPARTY"]
DecryptMode["DecryptionNoiseModeNOISE_FLOODING_DECRYPT"]
CalcStd["Calculate Flooding Standard DeviationSetFloodingDistributionParameter()"]
PRECalc["PRE: Fixed 20-bit or computed fromstatistical security + queries"]
MultiCalc["Multiparty: EstimateMultipartyFloodingLogQ()MULTIPARTY_MOD_SIZE × NUM_MODULI_MULTIPARTY"]
CKKSCalc["CKKS: statisticalSecurity/2 + log2(sqrt(12×queries))+ noiseEstimate"]
DGG["m_dggFloodingDiscreteGaussianGenerator"]
FloodStd["Flooding Standard Deviationm_floodingDistributionParameter"]
ReEncrypt["ReEncrypt()Add noise to ciphertext[0]"]
MultiDecrypt["MultipartyDecryptMain()Add noise to partial shares"]
CKKSDecrypt["Decrypt() in CKKSAutomatic noise addition"]

    DGG --> FloodStd
    StatSec --> PRECalc
    NumQueries --> PRECalc
    StatSec --> MultiCalc
    StatSec --> CKKSCalc
    NumQueries --> CKKSCalc
    PREMode --> PRECalc
    MultiMode --> MultiCalc
    DecryptMode --> CKKSCalc
    PRECalc --> CalcStd
    MultiCalc --> CalcStd
    CKKSCalc --> CalcStd
    CalcStd --> FloodStd
    FloodStd --> DGG
    DGG --> ReEncrypt
    DGG --> MultiDecrypt
    DGG --> CKKSDecrypt
    NoiseScale --> ReEncrypt
```

**Sources:** [src/pke/include/schemebase/rlwe-cryptoparameters.h L512-L562](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L512-L562)

 [src/pke/lib/schemebase/base-pre.cpp L63-L70](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L63-L70)

---

## NOISE_FLOODING_HRA Mode

### Purpose and Security Model

The `NOISE_FLOODING_HRA` mode provides provable security against Honest Re-encryption Attacks (HRA) in proxy re-encryption scenarios. When a proxy re-encrypts a ciphertext from one user to another, the proxy learns information about the encrypted value through the re-encryption process. Noise flooding masks this information by adding statistically large noise that overwhelms any leaked information.

### Configuration

```mermaid
flowchart TD

CCParams["CCParams<CryptoContextBGVRNS>"]
SetMode["SetPREMode(NOISE_FLOODING_HRA)"]
SetKS["SetKeySwitchTechnique(BV or HYBRID)"]
SetHops["SetPRENumHops(numHops)"]
SetStat["SetStatisticalSecurity(40)"]
SetQueries["SetNumAdversarialQueries(1048576)"]
GenContext["GenCryptoContext()"]
ReKeyGen["ReKeyGen(oldSK, newPK)"]
ReEncrypt["ReEncrypt(ct, rkEval, oldPK)"]
AddNoise["Noise flooding applied to ct[0]enf ~ DGG(floodingStd)ct[0] += noiseScale × enf"]

    CCParams --> SetMode
    CCParams --> SetKS
    CCParams --> SetHops
    CCParams --> SetStat
    CCParams --> SetQueries
    SetMode --> GenContext
    SetKS --> GenContext
    SetHops --> GenContext
    SetStat --> GenContext
    SetQueries --> GenContext
    GenContext --> Context
    Context --> ReKeyGen
    Context --> ReEncrypt
    ReEncrypt --> AddNoise
```

### Implementation Details

The noise flooding in `NOISE_FLOODING_HRA` mode is applied during the `ReEncrypt()` operation:

```
// From base-pre.cpp lines 63-70
if ((cryptoParams->GetPREMode() == FIXED_NOISE_HRA) || 
    (cryptoParams->GetPREMode() == NOISE_FLOODING_HRA)) {
    Element enf(cryptoParams->GetFloodingDiscreteGaussianGenerator(), 
                cryptoParams->GetElementParams(), Format::EVALUATION);
    auto noise_scale = cryptoParams->GetNoiseScale();
    cv[0] += noise_scale * enf;
}
```

The flooding noise standard deviation must be large enough to statistically hide the information leaked during re-encryption. For BGV/BFV schemes, the noise scale is set to the plaintext modulus.

### Usage Example Pattern

| Parameter | Value | Purpose |
| --- | --- | --- |
| `PREMode` | `NOISE_FLOODING_HRA` | Enable noise flooding |
| `KeySwitchTechnique` | `BV` or `HYBRID` | Works with both techniques |
| `PRENumHops` | 1-5+ | Number of re-encryption hops |
| `StatisticalSecurity` | 40 bits (typical) | Probability of attack success ≤ 2^-40 |
| `NumAdversarialQueries` | 1048576 (typical) | Expected number of re-encryption queries |
| `RingDim` | 8192+ | Must be large enough for security |

**Sources:** [src/pke/unittest/UnitTestMultihopPRE.cpp L72-L89](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L72-L89)

 [src/pke/lib/schemebase/base-pre.cpp L49-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L49-L74)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L75-L82](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L75-L82)

---

## NOISE_FLOODING_MULTIPARTY Mode

### Purpose and Security Model

The `NOISE_FLOODING_MULTIPARTY` mode protects partial decryption shares in threshold FHE protocols. During multiparty decryption, each party computes and shares a partial decryption. Without noise flooding, these partial shares can leak information about individual secret keys. Flooding noise ensures that partial shares reveal no information about the underlying secret key beyond what is necessary for correct decryption.

### Modulus Extension for Noise Flooding

Multiparty noise flooding requires additional modulus bits to accommodate the large flooding noise without causing decryption errors. The required additional modulus is computed as:

```
// From rns-cryptoparameters.h lines 212-214
static constexpr double EstimateMultipartyFloodingLogQ() {
    return static_cast<double>(NoiseFlooding::MULTIPARTY_MOD_SIZE * 
                               NoiseFlooding::NUM_MODULI_MULTIPARTY);
}
```

This adds extra RNS towers to the ciphertext modulus to ensure the flooding noise doesn't overflow the modulus during computation.

### Configuration Flow

```mermaid
flowchart TD

subgraph Decryption_Phase ["Decryption Phase"]
end

subgraph Key_Generation_Phase ["Key Generation Phase"]
end

subgraph Modulus_Calculation ["Modulus Calculation"]
end

subgraph Parameter_Setup ["Parameter Setup"]
end

Params["CCParams"]
SetMulti["SetMultipartyMode(NOISE_FLOODING_MULTIPARTY)"]
SetThresh["SetThresholdNumOfParties(N)"]
SetStat["SetStatisticalSecurity(30-40)"]
EstFlood["EstimateMultipartyFloodingLogQ()"]
ExtraBits["Additional Modulus Bits"]
ModGen["computeModuli()"]
Context["CryptoContext"]
MultiKeyGen["MultipartyKeyGen()"]
PartialKeys["Partial Secret Keyssk_1, sk_2, ..., sk_N"]
CT["Ciphertext"]
Lead["MultipartyDecryptLead(ct, sk_1)"]
PartialCT["Partial Ciphertext"]
Main["MultipartyDecryptMain(partialCT, sk_i)"]
AddFlood["Add Flooding Noisenoise ~ DGG(floodingStd)"]
PartialShare["Partial Decryption Share(with flooding noise)"]
Fusion["MultipartyDecryptFusion(shares)"]
Plaintext["Plaintext"]

    Params --> SetMulti
    Params --> SetThresh
    Params --> SetStat
    SetMulti --> EstFlood
    EstFlood --> ExtraBits
    ExtraBits --> ModGen
    ModGen --> Context
    Context --> MultiKeyGen
    MultiKeyGen --> PartialKeys
    CT --> Lead
    Lead --> PartialCT
    PartialCT --> Main
    Main --> AddFlood
    AddFlood --> PartialShare
    PartialShare --> Fusion
    Fusion --> Plaintext
    SetStat --> AddFlood
```

### Implementation Characteristics

* **Schemes:** BGV, BFV, CKKS all support multiparty noise flooding
* **Mode Setting:** Set via `parameters.SetMultipartyMode(NOISE_FLOODING_MULTIPARTY)`
* **Default Alternative:** `FIXED_NOISE_MULTIPARTY` uses fixed noise without statistical guarantees
* **Overhead:** Requires additional modulus space (extra RNS towers)
* **Security Guarantee:** Partial shares leak no information about individual secret keys beyond what's needed for decryption

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L207-L214](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L207-L214)

 [src/pke/include/schemebase/rlwe-cryptoparameters.h L236-L238](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L236-L238)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L76-L82](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L76-L82)

---

## NOISE_FLOODING_DECRYPT Mode

### Purpose and Security Model

The `NOISE_FLOODING_DECRYPT` mode is specific to the CKKS scheme and provides protection during decryption operations. In CKKS, the decryption process can leak information about the secret key through the decrypted plaintext values. This mode adds carefully calibrated noise during decryption to ensure that the adversary cannot learn anything about the secret key from the decrypted results, even after many decryption queries.

### Statistical Security Calculation

The flooding noise standard deviation for CKKS decryption is computed based on statistical security requirements:

```mermaid
flowchart TD

subgraph Application ["Application"]
end

subgraph Modulus_Adjustment ["Modulus Adjustment"]
end

subgraph Calculation_Steps ["Calculation Steps"]
end

subgraph Input_Parameters ["Input Parameters"]
end

SS["statisticalSecurity(λ = 30-40 bits typical)"]
NAQ["numAdversarialQueries(Q = expected decrypt queries)"]
NE["noiseEstimate(log₂ of inherent noise)"]
Step1["logstd = statisticalSecurity / 2+ log₂(√(12 × numAdversarialQueries))"]
Step2["floodingNoiseStd = 2^(logstd + noiseEstimate)"]
ModCalc["Adjust Scaling Modulus Size"]
Mod64["scalingModSize = MAX_MODULUS_SIZE - 1firstModSize = MAX_MODULUS_SIZE"]
Mod128["scalingModSize = desiredPrecision+ noiseEstimate + logstd+ 0.5 × log₂(ringDim)"]
SetFlood["SetFloodingDistributionParameter(floodingNoiseStd)"]
DGG["m_dggFlooding"]
Decrypt["Automatic applicationduring Decrypt()"]

    SS --> Step1
    NAQ --> Step1
    Step1 --> Step2
    NE --> Step2
    Step2 --> ModCalc
    ModCalc --> Mod64
    ModCalc --> Mod128
    Mod64 --> SetFlood
    Mod128 --> SetFlood
    SetFlood --> DGG
    DGG --> Decrypt
```

### Configuration Requirements

To use `NOISE_FLOODING_DECRYPT` mode in CKKS:

| Parameter | Requirement | Description |
| --- | --- | --- |
| `DecryptionNoiseMode` | `NOISE_FLOODING_DECRYPT` | Enable the flooding mode |
| `ExecutionMode` | `EXEC_EVALUATION` | Must be in evaluation mode (not `EXEC_NOISE_ESTIMATION`) |
| `NoiseEstimate` | Must be set (> 0) | Estimate of inherent ciphertext noise |
| `StatisticalSecurity` | 30-40 typical | Bits of statistical security (λ) |
| `NumAdversarialQueries` | ≥ 1 | Expected number of decryption queries |
| `ScalingModSize` | Auto-adjusted | Modified based on flooding requirements |
| `FirstModSize` | Auto-adjusted | Modified based on flooding requirements |

### Implementation in Context Generation

```
// From gen-cryptocontext-ckksrns-internal.h lines 73-94
if (parameters.GetDecryptionNoiseMode() == NOISE_FLOODING_DECRYPT &&
    parameters.GetExecutionMode() == EXEC_EVALUATION) {
    if (parameters.GetNoiseEstimate() == 0) {
        OPENFHE_THROW("Noise estimate must be set in the combination of "
                      "NOISE_FLOODING_DECRYPT and EXEC_EVALUATION modes.");
    }
    double logstd = parameters.GetStatisticalSecurity() / 2 + 
                    log2(sqrt(12 * parameters.GetNumAdversarialQueries()));
    floodingNoiseStd = pow(2, logstd + parameters.GetNoiseEstimate());
    
    #if NATIVEINT == 128
        scalingModSize = parameters.GetDesiredPrecision() + 
                        parameters.GetNoiseEstimate() + logstd +
                        0.5 * log2(parameters.GetRingDim());
        firstModSize = scalingModSize + 11;
    #else
        scalingModSize = MAX_MODULUS_SIZE - 1;
        firstModSize = MAX_MODULUS_SIZE;
    #endif
}
```

### Security Guarantees

The `NOISE_FLOODING_DECRYPT` mode ensures that:

1. **Statistical Hiding:** The probability that an adversary can extract secret key information from decrypted values is at most 2^(-λ), where λ is the statistical security parameter
2. **Query Resistance:** Security holds even after Q adversarial decryption queries, where Q is `numAdversarialQueries`
3. **Automatic Application:** The flooding noise is automatically applied during decryption; no explicit API calls are needed

### Precision Trade-off

Adding flooding noise reduces the effective precision of CKKS computations:

* **Native 64-bit:** Maximum modulus size is used (60-61 bits), giving precision of approximately 56-60 bits minus the flooding noise overhead
* **128-bit:** Precision can be tuned but must account for flooding noise overhead
* **Practical Impact:** Users should expect to lose approximately `logstd` bits of precision due to flooding

**Sources:** [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L73-L94](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L73-L94)

 [src/pke/include/schemebase/rlwe-cryptoparameters.h L548-L552](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L548-L552)

---

## Comparison of Flooding Modes

```mermaid
flowchart TD

subgraph Common_Parameters ["Common Parameters"]
end

subgraph NOISE_FLOODING_DECRYPT ["NOISE_FLOODING_DECRYPT"]
end

subgraph NOISE_FLOODING_MULTIPARTY ["NOISE_FLOODING_MULTIPARTY"]
end

subgraph NOISE_FLOODING_HRA ["NOISE_FLOODING_HRA"]
end

HRA_When["When: Proxy Re-Encryption"]
HRA_Who["Who Adds: ReEncrypt() function"]
HRA_Where["Where: First ciphertext element ct[0]"]
HRA_Why["Why: Hide info leaked to proxy"]
HRA_Schemes["Schemes: BGV, BFV"]
MP_When["When: Threshold Decryption"]
MP_Who["Who Adds: Each party in MultipartyDecryptMain()"]
MP_Where["Where: Partial decryption shares"]
MP_Why["Why: Protect individual secret keys"]
MP_Schemes["Schemes: BGV, BFV, CKKS"]
Dec_When["When: Every Decryption"]
Dec_Who["Who Adds: Decrypt() automatically"]
Dec_Where["Where: During decryption process"]
Dec_Why["Why: Prevent key recovery from plaintexts"]
Dec_Schemes["Schemes: CKKS only"]
Stat["Statistical Security λ(30-40 bits)"]
Queries["Number of Queries Q"]
NoiseGen["Discrete Gaussian Generatorm_dggFlooding"]
```

| Aspect | NOISE_FLOODING_HRA | NOISE_FLOODING_MULTIPARTY | NOISE_FLOODING_DECRYPT |
| --- | --- | --- | --- |
| **Trigger** | `ReEncrypt()` call | `MultipartyDecryptMain()` | Every `Decrypt()` |
| **Controlled By** | `ProxyReEncryptionMode` | `MultipartyMode` | `DecryptionNoiseMode` |
| **Noise Location** | Ciphertext element [0] | Partial decrypt shares | Internal to decrypt |
| **Modulus Impact** | None (fits in existing) | Requires extra RNS towers | Reduces scaling modulus |
| **Performance** | One-time per re-encryption | Per partial decryption | Every decryption |
| **Typical λ** | 40 bits | 30 bits | 30-40 bits |
| **Manual API** | Explicit `ReEncrypt(ct, rk, pk)` | Explicit `MultipartyDecryptMain()` | Automatic in `Decrypt()` |

**Sources:** [src/pke/include/schemebase/rlwe-cryptoparameters.h L542-L562](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L542-L562)

 [src/pke/lib/schemebase/base-pre.cpp L49-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L49-L74)

---

## Parameter Configuration API

### Setting Flooding Mode Parameters

```mermaid
flowchart TD

subgraph Runtime_Access ["Runtime Access"]
end

subgraph CryptoContext_Creation ["CryptoContext Creation"]
end

subgraph CCParams_Configuration ["CCParams Configuration"]
end

CCParams["CCParams<Scheme>"]
PREMode["SetPREMode(NOISE_FLOODING_HRA)"]
MultiMode["SetMultipartyMode(NOISE_FLOODING_MULTIPARTY)"]
DecMode["SetDecryptionNoiseMode(NOISE_FLOODING_DECRYPT)"]
StatSec["SetStatisticalSecurity(λ)"]
NumQ["SetNumAdversarialQueries(Q)"]
Hops["SetPRENumHops(n)"]
Parties["SetThresholdNumOfParties(N)"]
NoiseEst["SetNoiseEstimate(log₂(noise))"]
GenCC["GenCryptoContext(params)"]
GetParams["cryptoParams->GetPREMode()"]
GetMulti["cryptoParams->GetMultipartyMode()"]
GetDec["cryptoParams->GetDecryptionNoiseMode()"]
GetDGG["cryptoParams->GetFloodingDiscreteGaussianGenerator()"]
GetStd["cryptoParams->GetFloodingDistributionParameter()"]

    CCParams --> PREMode
    CCParams --> MultiMode
    CCParams --> DecMode
    CCParams --> StatSec
    CCParams --> NumQ
    CCParams --> Hops
    CCParams --> Parties
    CCParams --> NoiseEst
    PREMode --> GenCC
    MultiMode --> GenCC
    DecMode --> GenCC
    StatSec --> GenCC
    NumQ --> GenCC
    Hops --> GenCC
    Parties --> GenCC
    NoiseEst --> GenCC
    GenCC --> CC
    CC --> GetParams
    CC --> GetMulti
    CC --> GetDec
    CC --> GetDGG
    CC --> GetStd
```

### Key Methods in CryptoParametersRLWE

| Method | Purpose | Default Value |
| --- | --- | --- |
| `SetFloodingDistributionParameter(double std)` | Set flooding noise standard deviation | 0 |
| `GetFloodingDistributionParameter()` | Retrieve flooding std dev | 0 |
| `GetFloodingDiscreteGaussianGenerator()` | Get DGG instance for flooding | m_dggFlooding |
| `SetStatisticalSecurity(uint32_t λ)` | Set statistical security bits | 30 |
| `GetStatisticalSecurity()` | Retrieve statistical security | 30 |
| `SetNumAdversarialQueries(uint32_t Q)` | Set expected query count | 1 |
| `GetNumAdversarialQueries()` | Retrieve query count | 1 |
| `SetThresholdNumOfParties(uint32_t N)` | Set number of parties for threshold | 1 |
| `GetThresholdNumOfParties()` | Retrieve party count | 1 |

### CryptoParametersRNS Extensions

| Method | Purpose | Schemes |
| --- | --- | --- |
| `EstimateMultipartyFloodingLogQ()` | Calculate additional modulus bits for multiparty flooding | BGV, BFV |
| `SetNoiseScale(PlaintextModulus scale)` | Set the noise scaling factor (= plaintext modulus for BGV/BFV, = 1 for CKKS) | All |
| `GetNoiseScale()` | Retrieve noise scaling factor | All |

**Sources:** [src/pke/include/schemebase/rlwe-cryptoparameters.h L313-L452](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L313-L452)

 [src/pke/include/schemerns/rns-cryptoparameters.h L101-L146](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L101-L146)

---

## Implementation Details

### Discrete Gaussian Generator for Flooding

The flooding noise is generated using the `DiscreteGaussianGenerator` class with a specialized standard deviation:

```mermaid
flowchart TD

subgraph Element_Construction ["Element Construction"]
end

subgraph Application_Points ["Application Points"]
end

subgraph Noise_Generation_Methods ["Noise Generation Methods"]
end

subgraph Generator_Initialization ["Generator Initialization"]
end

StdDev["Flooding Standard Deviationm_floodingDistributionParameter"]
SetStd["m_dggFlooding.SetStd(std)"]
DGG["DiscreteGaussianGeneratorImplm_dggFlooding"]
GenInt["GenerateInteger(modulus)"]
GenVec["GenerateVector(size, modulus)"]
GenIntVec["GenerateIntVector(size)"]
PRE["ReEncrypt():Element enf(dggFlooding, params, EVAL)"]
Multi["MultipartyDecryptMain():Add to partial shares"]
CKKS["Decrypt() [CKKS]:Internal application"]
Element["DCRTPoly(dgg, params, format)"]
Scale["noiseScale × enf"]
Add["cv[0] += scaled_noise"]

    StdDev --> SetStd
    SetStd --> DGG
    DGG --> GenInt
    DGG --> GenVec
    DGG --> GenIntVec
    GenInt --> PRE
    GenVec --> Multi
    GenInt --> CKKS
    PRE --> Element
    Element --> Scale
    Scale --> Add
```

### Noise Scale Factor

The noise scale (`m_noiseScale`) determines the magnitude of the flooding noise relative to the base distribution:

* **BGV/BFV:** `noiseScale = plaintextModulus` (set in parameter generation)
* **CKKS:** `noiseScale = 1` (always)
* **Effect:** Final noise = `noiseScale × sample_from_DGG(floodingStd)`

This ensures the flooding noise is appropriately scaled relative to the plaintext space.

### Parameter Validation

```
// CKKS validation example from gen-cryptocontext-ckksrns-internal.h
if (parameters.GetDecryptionNoiseMode() == NOISE_FLOODING_DECRYPT &&
    parameters.GetExecutionMode() == EXEC_EVALUATION) {
    if (parameters.GetNoiseEstimate() == 0) {
        OPENFHE_THROW("Noise estimate must be set in the combination of "
                      "NOISE_FLOODING_DECRYPT and EXEC_EVALUATION modes.");
    }
    // ... proceed with flooding calculation
}
```

Validation ensures:

1. Required parameters are set (e.g., `noiseEstimate` for CKKS flooding)
2. Compatible mode combinations (e.g., `EXEC_EVALUATION` with `NOISE_FLOODING_DECRYPT`)
3. Sufficient modulus space for flooding noise

**Sources:** [src/pke/lib/schemebase/base-pre.cpp L63-L70](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L63-L70)

 [src/pke/include/schemebase/rlwe-cryptoparameters.h L512-L540](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L512-L540)

 [src/core/include/math/discretegaussiangenerator.h L84-L154](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/math/discretegaussiangenerator.h#L84-L154)

---

## Security Considerations

### Statistical Security Interpretation

The statistical security parameter λ provides the following guarantee:

* **Probability of Attack Success:** ≤ 2^(-λ)
* **Typical Values:** λ = 30 bits (1 in a billion success rate), λ = 40 bits (1 in a trillion)
* **Query Amplification:** With Q adversarial queries, effective security becomes 2^(-λ) × Q

The flooding noise standard deviation must grow with both λ and Q to maintain security.

### Trade-offs

| Aspect | Higher Flooding Noise | Lower Flooding Noise |
| --- | --- | --- |
| **Security** | Stronger statistical guarantees | Weaker security |
| **Performance** | Slower (larger noise samples) | Faster |
| **Precision** | Reduced (CKKS only) | Better precision |
| **Modulus** | Requires more bits (multiparty) | Smaller modulus |
| **Correctness** | May need careful parameter tuning | Easier to configure |

### Best Practices

1. **Use Standard Values:** Default λ = 30-40 bits provides strong security for most applications
2. **Set Realistic Query Counts:** `numAdversarialQueries` should reflect expected usage patterns
3. **Test Parameters:** Verify decryption correctness after enabling flooding
4. **BGV PRE with NOISE_FLOODING_HRA:** Requires `FIXEDMANUAL` scaling technique
5. **CKKS Precision:** Budget extra bits for flooding when planning multiplicative depth

**Sources:** [src/pke/unittest/UnitTestMultihopPRE.cpp L72-L89](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L72-L89)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L73-L94](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L73-L94)