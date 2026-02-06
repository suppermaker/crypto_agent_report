# BGV Scheme - Exact Integers with PRE

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/core/include/math/discretegaussiangenerator.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/math/discretegaussiangenerator.h)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
> * [src/pke/include/gen-cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/gen-cryptocontext.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h)
> * [src/pke/include/scheme/scheme-utils.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-utils.h)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp)
> * [src/pke/lib/schemebase/base-pre.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp)
> * [src/pke/lib/schemerns/rns-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-pke.cpp)
> * [src/pke/unittest/UnitTestMultihopPRE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp)

## Purpose and Scope

This document covers the **BGV (Brakerski-Gentry-Vaikuntanathan)** scheme implementation in OpenFHE, which provides exact integer arithmetic with special support for **Proxy Re-Encryption (PRE)**. BGV is one of three main PKE schemes in OpenFHE, distinguished by its exact integer operations modulo a plaintext modulus `t` and its unique capability to perform secure proxy re-encryption with provable HRA (Honest Re-encryption Attack) security through noise flooding.

For BGV parameter management details, see [BGV Parameter Management](/pfsongzw/openfhe-development/6.1-bgv-parameter-management). For in-depth coverage of proxy re-encryption, see [Proxy Re-Encryption in BGV](/pfsongzw/openfhe-development/6.2-proxy-re-encryption-in-bgv). For comparison with other schemes, see [BFV Scheme](/pfsongzw/openfhe-development/5-bfv-scheme-exact-integer-arithmetic) for alternative exact integer operations and [CKKS Scheme](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic) for approximate arithmetic.

**Implementation Reference:** BGV is implemented in [src/pke/lib/scheme/bgvrns/](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/)

 with RNS (Residue Number System) representation for efficient large modulus operations.

## BGV Overview

BGV performs **exact homomorphic encryption** over integers modulo plaintext modulus `t`, supporting addition, multiplication, and rotation operations without approximation error. Unlike BFV which focuses on multiplication efficiency, BGV is optimized for flexibility in scaling techniques and provides the only scheme in OpenFHE with **NOISE_FLOODING_HRA** mode for provably secure proxy re-encryption.

### Key Characteristics

| Feature | BGV | BFV | CKKS |
| --- | --- | --- | --- |
| **Arithmetic Type** | Exact integers mod t | Exact integers mod t | Approximate real/complex |
| **Scaling Techniques** | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT | NORESCALE (internal) | FIXEDMANUAL, FLEXIBLEAUTO, FLEXIBLEAUTOEXT |
| **Proxy Re-Encryption** | ✓ (with NOISE_FLOODING_HRA) | ✗ | ✗ |
| **Multiparty Support** | ✓ (with NOISE_FLOODING_MULTIPARTY) | ✓ | ✓ |
| **Bootstrapping** | ✗ | ✗ | ✓ |
| **Use Cases** | Secure computation with re-encryption, threshold FHE | General integer FHE | ML inference, signal processing |

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L1-L656](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L1-L656)
* [src/pke/examples/README.md L28-L49](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L28-L49)

## BGV Architecture and Components

The following diagram shows the core BGV components and their relationships:

```mermaid
flowchart TD

subgraph PRE_Security_Modes ["PRE Security Modes"]
end

subgraph Operational_Layers ["Operational Layers"]
end

subgraph BGV_Core_Components ["BGV Core Components"]
end

subgraph User_Interface ["User Interface"]
end

CCParams["CCParams<CryptoContextBGVRNS>Parameter Configuration"]
GenCC["GenCryptoContext()Context Creation"]
CryptoParamsBGV["CryptoParametersBGVRNSRing dimension, moduli,PRE mode, scaling technique"]
ParamGenBGV["ParameterGenerationBGVRNScomputeRingDimension()computeModuli()computeNoiseEstimates()InitializeFloodingDgg()"]
SchemeImpl["BGVRNS SchemeInherits from SchemeBaseExact integer operations"]
LeveledSHE["LeveledSHEBGVRNSEvalAdd, EvalMultModReduce, LevelReduce"]
AdvancedSHE["AdvancedSHEBGVRNSEvalRotate, EvalSumEvalAtIndex"]
PREBGV["PREBGVRNSReKeyGen()ReEncrypt()Noise flooding support"]
MultipartyBGV["MultipartyBGVRNSMultipartyKeyGenMultipartyDecryptFusionNOISE_FLOODING_MULTIPARTY"]
INDCPA["INDCPAIND-CPA secureNo noise flooding"]
FixedNoise["FIXED_NOISE_HRAFixed 20-bit noisePractical security"]
NoiseFlood["NOISE_FLOODING_HRAProvable HRA securityDynamic noise flooding"]

    CCParams --> GenCC
    GenCC --> CryptoParamsBGV
    CryptoParamsBGV --> ParamGenBGV
    ParamGenBGV --> SchemeImpl
    SchemeImpl --> LeveledSHE
    SchemeImpl --> AdvancedSHE
    SchemeImpl --> PREBGV
    SchemeImpl --> MultipartyBGV
    PREBGV --> INDCPA
    PREBGV --> FixedNoise
    PREBGV --> NoiseFlood
    CryptoParamsBGV --> INDCPA
    CryptoParamsBGV --> FixedNoise
    CryptoParamsBGV --> NoiseFlood
```

**Core Classes:**

* **`CryptoParametersBGVRNS`**: Stores all BGV-specific parameters including plaintext modulus, scaling technique, PRE mode, and noise flooding parameters
* **`ParameterGenerationBGVRNS`**: Handles parameter generation with methods for computing ring dimension, moduli chain, and noise estimates
* **`BGVRNS`**: Main scheme implementation inheriting from `SchemeBase`, providing exact integer homomorphic operations
* **`LeveledSHEBGVRNS`**: Implements basic homomorphic operations (add, multiply, modulus reduction)
* **`AdvancedSHEBGVRNS`**: Implements advanced operations (rotations, summations)
* **`PREBGVRNS`**: Implements proxy re-encryption with multiple security modes
* **`MultipartyBGVRNS`**: Implements threshold/multiparty protocols with noise flooding support

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L33-L656](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L33-L656)
* [src/pke/unittest/UnitTestMultihopPRE.cpp L36-L204](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L36-L204)

## Parameter Configuration

BGV parameters are configured using `CCParams<CryptoContextBGVRNS>` and validated before context creation. The key parameters are divided into common parameters (shared with other schemes) and BGV-specific parameters.

### Common Parameters

| Parameter | Type | Description | Set Method |
| --- | --- | --- | --- |
| `ringDim` | uint32_t | Ring dimension N (power of 2) | `SetRingDim()` |
| `multiplicativeDepth` | uint32_t | Number of multiplications supported | `SetMultiplicativeDepth()` |
| `securityLevel` | SecurityLevel | HE security level (128/192/256 bits) | `SetSecurityLevel()` |
| `batchSize` | uint32_t | Number of slots for batching | `SetBatchSize()` |

### BGV-Specific Parameters

| Parameter | Type | Description | Set Method |
| --- | --- | --- | --- |
| `ptModulus` | PlaintextModulus | Plaintext modulus t (required) | `SetPlaintextModulus()` |
| `scalTech` | ScalingTechnique | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT | `SetScalingTechnique()` |
| `firstModSize` | uint32_t | Size of first modulus q_0 (FIXEDMANUAL only) | `SetFirstModSize()` |
| `scalingModSize` | uint32_t | Size of intermediate moduli | `SetScalingModSize()` |
| `PREMode` | ProxyReEncryptionMode | INDCPA, FIXED_NOISE_HRA, NOISE_FLOODING_HRA | `SetPREMode()` |
| `PRENumHops` | uint32_t | Number of re-encryption hops (NOISE_FLOODING_HRA) | `SetPRENumHops()` |
| `multipartyMode` | MultipartyMode | FIXED_NOISE_MULTIPARTY, NOISE_FLOODING_MULTIPARTY | `SetMultipartyMode()` |
| `evalAddCount` | uint32_t | Maximum additions per level (for noise estimation) | `SetEvalAddCount()` |
| `keySwitchCount` | uint32_t | Maximum key switches per level | `SetKeySwitchCount()` |

### Parameter Constraints

The BGV parameter generation enforces several constraints based on the chosen PRE mode:

**For NOISE_FLOODING_HRA:**

* `scalTech` must be `FIXEDMANUAL` (line 389-390 in bgvrns-parametergeneration.cpp)
* `PRENumHops` must be > 0 (line 401)
* `multiplicativeDepth` must be 0 (no FHE operations supported in provable HRA mode)
* `firstModSize` and `scalingModSize` are automatically computed based on noise flooding parameters (lines 421-445)

**For other modes:**

* `scalTech` can be FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, or FLEXIBLEAUTOEXT
* Standard parameter selection applies

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L363-L447](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L363-L447)
* [src/pke/examples/README.md L132-L204](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L132-L204)

## Basic BGV Usage

```
#include "scheme/bgvrns/gen-cryptocontext-bgvrns.h"
#include "gen-cryptocontext.h"

// Configure parameters
CCParams<CryptoContextBGVRNS> parameters;
parameters.SetPlaintextModulus(65537);        // Required: plaintext modulus t
parameters.SetMultiplicativeDepth(2);         // Support 2 multiplications
parameters.SetScalingTechnique(FIXEDAUTO);    // Automatic scaling
parameters.SetSecurityLevel(HEStd_128_classic);
parameters.SetRingDim(8192);                  // Can be auto-determined
parameters.SetBatchSize(4096);                // Half of ring dimension

// Generate context
auto cc = GenCryptoContext(parameters);

// Enable features
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);
cc->Enable(ADVANCEDSHE);

// Generate keys
auto keyPair = cc->KeyGen();
cc->EvalMultKeyGen(keyPair.secretKey);
cc->EvalRotateKeyGen(keyPair.secretKey, {1, 2, -1, -2});

// Encrypt
std::vector<int64_t> x = {1, 2, 3, 4, 5, 6, 7, 8};
Plaintext ptxt = cc->MakePackedPlaintext(x);
auto ctxt = cc->Encrypt(keyPair.publicKey, ptxt);

// Homomorphic operations
auto ctxtSquare = cc->EvalMult(ctxt, ctxt);
auto ctxtRotated = cc->EvalRotate(ctxt, 1);
auto ctxtSum = cc->EvalAdd(ctxtSquare, ctxtRotated);

// Decrypt
Plaintext result;
cc->Decrypt(keyPair.secretKey, ctxtSum, &result);
```

**Sources:**

* [src/pke/examples/README.md L76-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L124)
* [src/pke/unittest/UnitTestMultihopPRE.cpp L51-L106](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L51-L106)

## Proxy Re-Encryption in BGV

BGV is the **only scheme in OpenFHE** that supports proxy re-encryption with provable HRA security through the `NOISE_FLOODING_HRA` mode. PRE allows a ciphertext encrypted under one public key to be transformed (re-encrypted) to be decryptable under a different public key, without revealing the plaintext.

### PRE Security Modes Comparison

```mermaid
flowchart TD

subgraph NOISE_FLOODING_HRA_Mode ["NOISE_FLOODING_HRA Mode"]
end

subgraph FIXED_NOISE_HRA_Mode ["FIXED_NOISE_HRA Mode"]
end

subgraph INDCPA_Mode ["INDCPA Mode"]
end

FLOOD_Input["Original CiphertextEncrypted under pk_A"]
FLOOD_ReEnc["ReEncrypt()+ Dynamic noise floodingBased on statisticalSecurity"]
FLOOD_ReKey["Re-encryption KeyGenerated from sk_A, pk_B"]
FLOOD_ModReduce["ModReduce()Drop modulus towerPrepare for next hop"]
FLOOD_Output["Re-encrypted CiphertextDecryptable by sk_B"]
FIXED_Input["Original CiphertextEncrypted under pk_A"]
FIXED_ReEnc["ReEncrypt()+ Fixed 20-bit noise"]
FIXED_ReKey["Re-encryption KeyGenerated from sk_A, pk_B"]
FIXED_Output["Re-encrypted CiphertextDecryptable by sk_B"]
INDCPA_Input["Original CiphertextEncrypted under pk_A"]
INDCPA_ReEnc["ReEncrypt()No noise addition"]
INDCPA_ReKey["Re-encryption KeyGenerated from sk_A, pk_B"]
INDCPA_Output["Re-encrypted CiphertextDecryptable by sk_B"]
```

**Security Mode Details:**

1. **INDCPA (IND-CPA secure)**: Basic re-encryption without additional noise. Vulnerable to chosen-ciphertext attacks.
2. **FIXED_NOISE_HRA**: Adds fixed 20-bit noise for practical security against honest re-encryption attacks. Not provably secure.
3. **NOISE_FLOODING_HRA**: Adds dynamically computed noise based on `statisticalSecurity` and `numAdversarialQueries` parameters. Provides **provable HRA security** with adversary success probability ≤ 2^(-statisticalSecurity).

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L51-L92](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L51-L92)
* [src/pke/lib/schemebase/base-pre.cpp L41-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L41-L74)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L286-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L286-L361)

## Noise Flooding Parameter Generation

The noise flooding distribution for NOISE_FLOODING_HRA mode is computed in `InitializeFloodingDgg()`, which calculates the noise parameter based on security requirements and key switching technique.

### Noise Flooding Computation Flow

```mermaid
flowchart TD

Input["Input ParametersstatisticalSecuritynumAdversarialQueriesnumPrimes (hops)ringDimensionksTech (BV or HYBRID)"]
ComputeBase["Compute Base Noise ValuesB_e = σ × sqrt(α)B_key = sqrt(thresholdParties) × B_eexpansionFactor = 2√nfreshEncryptionNoise"]
BVPath["Key Switching: BVnoise_param = sqrt(12 × numQueries)× 2^(statSec/2)× (2×freshNoise + numPrimes×(auxBits/r+1)×expansionFactor×(2^r-1)×B_e)"]
HybridPath["Key Switching: HYBRIDnoise_param = sqrt(12 × numQueries)× 2^(statSec)× (2×freshNoise + numPrimes×expansionFactor×B_e/2+ numPrimes×(1+expansionFactorMS×B_key)/2)"]
SetDgg["Set Flooding DGGdggFlooding.SetStd(noise_param)Store in CryptoParameters"]
UseInPRE["Use in ReEncrypt()Generate enf ~ DGG(noise_param)c[0] += noise_scale × enf"]

    Input --> ComputeBase
    ComputeBase --> BVPath
    ComputeBase --> HybridPath
    BVPath --> SetDgg
    HybridPath --> SetDgg
    SetDgg --> UseInPRE
```

**Key Formulas:**

For **BV key switching** (lines 326-334):

```
noise_param = √(12 × numQueries) × 2^(statSec/2) × 
              (2×V_fresh + L×⌈auxBits/r + 1⌉×Δ×(2^r - 1)×B_e)
```

For **HYBRID key switching** (lines 340-350):

```
noise_param = √(12 × numQueries) × 2^(statSec) × 
              (2×V_fresh + L×Δ×B_e/2 + L×(1 + Δ_MS×B_key)/2)
```

Where:

* `statSec` = `statisticalSecurity / 2` (for BV) or `statisticalSecurity` (for HYBRID)
* `numQueries` = `numAdversarialQueries`
* `L` = `numPrimes` (number of hops)
* `Δ` = `expansionFactor` = 2√n
* `V_fresh` = `freshEncryptionNoise` = B_e × (1 + 2Δ×B_key)

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L286-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L286-L361)
* [src/pke/lib/schemebase/base-pre.cpp L49-L73](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L49-L73)

## Multihop PRE Example

Multihop PRE allows a ciphertext to be re-encrypted through multiple intermediaries. In NOISE_FLOODING_HRA mode, each hop requires modulus reduction to maintain noise budget.

```
// Configure for NOISE_FLOODING_HRA with 5 hops
CCParams<CryptoContextBGVRNS> parameters;
parameters.SetPlaintextModulus(2);
parameters.SetRingDim(8192);
parameters.SetPREMode(NOISE_FLOODING_HRA);
parameters.SetKeySwitchTechnique(HYBRID);      // or BV
parameters.SetPRENumHops(5);                    // Support 5 hops
parameters.SetStatisticalSecurity(40);          // 2^-40 adversary success prob
parameters.SetNumAdversarialQueries(1048576);   // Expected attack queries
parameters.SetScalingTechnique(FIXEDMANUAL);    // Required for HRA mode
parameters.SetDigitSize(0);                     // Required for HYBRID

auto cc = GenCryptoContext(parameters);
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(PRE);

// Generate key pairs for parties
auto keyPair1 = cc->KeyGen();
auto keyPair2 = cc->KeyGen();
auto keyPair3 = cc->KeyGen();

// Encrypt under first key
std::vector<int64_t> plaintext = {1, 0, 1, 1, 0};
auto ptxt = cc->MakeCoefPackedPlaintext(plaintext);
auto ctxt = cc->Encrypt(keyPair1.publicKey, ptxt);

// Hop 1: Party 1 → Party 2
auto reKey1to2 = cc->ReKeyGen(keyPair1.secretKey, keyPair2.publicKey);
auto ctxt2 = cc->ReEncrypt(ctxt, reKey1to2, keyPair1.publicKey);
ctxt2 = cc->ModReduce(ctxt2);  // Drop modulus for next hop

// Hop 2: Party 2 → Party 3
auto reKey2to3 = cc->ReKeyGen(keyPair2.secretKey, keyPair3.publicKey);
auto ctxt3 = cc->ReEncrypt(ctxt2, reKey2to3, keyPair2.publicKey);
// No ModReduce after final hop

// Decrypt with final key
Plaintext result;
cc->Decrypt(keyPair3.secretKey, ctxt3, &result);
```

**Important Notes:**

* `ModReduce()` must be called after each hop except the last (lines 165-170 in UnitTestMultihopPRE.cpp)
* NOISE_FLOODING_HRA with HYBRID requires `digitSize = 0` (line 83)
* NOISE_FLOODING_HRA with BV requires `digitSize > 0` (line 74)
* The public key of the sender is passed to `ReEncrypt()` for noise flooding modes (lines 159-169)

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L51-L199](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L51-L199)
* [src/pke/examples/README.md

39](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L39-L39)

## Parameter Generation Details

The BGV parameter generation process involves computing ring dimension, moduli chain, and noise estimates. The flow differs significantly for NOISE_FLOODING_HRA mode versus standard modes.

### Standard Mode Parameter Generation Flow

```mermaid
flowchart TD

Input["User ParametersmultiplicativeDepthevalAddCountkeySwitchCountsecurityLevelscalTech"]
RingDim["computeRingDimension()Find n based on:- qBound estimate- Security level- Distribution type"]
Moduli["computeModuli()Generate prime chain:- q_0 (firstModSize)- q_1...q_L (scalingModSize)- q' (extraMod for *EXT)"]
Noise["computeNoiseEstimates()Calculate:- B_err, B_key- freshEncryptionNoise- keySwitchingNoise- modSwitchingNoise- noisePerLevel"]
Validate["Validate SecurityCheck actual logQ(P)against security standards"]
Precompute["PrecomputeCRTTables()CRT moduli tablesBasis extension params"]

    Input --> RingDim
    RingDim --> Moduli
    Moduli --> Noise
    Noise --> Validate
    Validate --> Precompute
```

### NOISE_FLOODING_HRA Mode Parameter Generation Flow

```mermaid
flowchart TD

InputHRA["User ParametersPRENumHopsstatisticalSecuritynumAdversarialQueriesksTech (BV or HYBRID)Must: scalTech=FIXEDMANUALMust: multiplicativeDepth=0"]
InitFlood["InitializeFloodingDgg()Compute noise_parambased on security model"]
ComputeFirst["Compute firstModSizefirstModLowerBound =2×ptm×floodingBound - ptmMay use 2 moduli if > 60 bits"]
ComputeDcrt["Compute dcrtBitsdcrtBitsNoise =floodingBound / freshNoiseMust be ≤ 60 bits"]
SelectModuli["Select ModuliUse LastPrime/PreviousPrimefor FIXEDMANUAL modenumPrimes = PRENumHops"]
ValidatePRE["Validate ParametersCheck moduli fit in 60 bitsCheck security compliance"]

    InputHRA --> InitFlood
    InitFlood --> ComputeFirst
    ComputeFirst --> ComputeDcrt
    ComputeDcrt --> SelectModuli
    SelectModuli --> ValidatePRE
```

**Key Differences:**

1. **NOISE_FLOODING_HRA** sets `numPrimes = PRENumHops` directly (line 402)
2. Moduli sizes are computed from flooding bounds, not from multiplicative depth
3. Each hop requires one modulus for re-encryption (lines 433-445)
4. No FHE operations (multiplication depth = 0) are supported in HRA mode

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L284](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L284)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L363-L653](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L363-L653)

## Noise Growth and Estimates

BGV tracks noise growth through operations to ensure correctness. The `computeNoiseEstimates()` function calculates noise bounds for different operations.

### Noise Bounds Structure

```
struct BGVNoiseEstimates {
    double Berr;                  // Bound on error polynomial: σ√α
    double Bkey;                  // Bound on key polynomial
    double expansionFactor;       // δ = 2√n for multiplication
    double freshEncryptionNoise;  // V_norm = B_e(1 + 2δB_key)
    double keySwitchingNoise;     // Noise added by key switching
    double modSwitchingNoise;     // V_ms = (1 + δ_MS×B_key)/2
    double noisePerLevel;         // V_c per level
};
```

**Noise Computations (lines 82-143):**

1. **Error bound**: `B_err = σ × √α`
2. **Key bound**: `B_key = √(thresholdParties) × B_err` (Gaussian) or `B_key = thresholdParties` (ternary)
3. **Expansion factor**: `δ = 2√n` (multiplication), `δ_MS = 4√n` (modulus switching)
4. **Fresh noise**: `V_norm = B_err × (1 + 2δ×B_key)`
5. **Key switching noise**:
* BV: `numWindows × numPrimes × δ × relinBase × B_err / 2`
* HYBRID: `numTowersPerDigit × numDigits × δ × B_err + auxTowers × (1 + δ_MS×B_key)`
6. **Modulus switching noise**: `V_ms = (1 + δ_MS×B_key) / 2`
7. **Noise per level**:
* FLEXIBLEAUTOEXT: `1 + δ_MS×B_key`
* Others: `(evalAddCount + 1)×V_fresh + (keySwitchCount + 1)×keySwitchingNoise`

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L143)

## Moduli Selection and Cyclic Order

BGV requires prime moduli that are congruent to 1 modulo the cyclotomic order. The `getCyclicOrder()` function computes the required LCM for moduli selection.

### Moduli Selection Rules

**For FIXEDAUTO scaling** (lines 151-165):

```
cyclicOrder = 2n
lcmCyclOrderPtm = LCM(cyclicOrder, plaintextModulus)
// This ensures moduli are 1 (mod 2n) and 1 (mod t)
```

**For other scaling techniques**:

```
cyclicOrder = 2n
lcmCyclOrderPtm = cyclicOrder
// Moduli only need to be 1 (mod 2n)
```

**Moduli Generation (FIXEDMANUAL mode, lines 514-545):**

```
// First modulus with specified size
moduliQ[0] = LastPrime<NativeInteger>(firstModSize, modulusOrder);

// Subsequent moduli of size dcrtBits
for (size_t i = 1; i < numPrimes; i++) {
    moduliQ[i] = PreviousPrime<NativeInteger>(moduliQ[i-1], modulusOrder);
}

// Each modulus must be distinct and not equal to plaintextModulus
```

**Moduli Generation (FIXEDAUTO/FLEXIBLEAUTO/FLEXIBLEAUTOEXT, lines 172-284):**

* Uses `computeModuli()` to automatically size moduli based on noise estimates
* First modulus sized to handle `freshEncryptionNoise` or `noisePerLevel`
* Extra modulus in FLEXIBLEAUTOEXT mode sized based on noise growth ratio
* Subsequent moduli sized to maintain correctness across levels

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L145-L284](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L145-L284)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L513-L546](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L513-L546)

## Multiparty BGV with Noise Flooding

BGV supports threshold/multiparty operations with the `NOISE_FLOODING_MULTIPARTY` mode, which adds extra moduli for enhanced security in multiparty decryption scenarios.

### Multiparty Moduli Addition

When `multipartyMode = NOISE_FLOODING_MULTIPARTY` (lines 547-567):

1. Additional moduli are added: `NUM_MODULI_MULTIPARTY` extra primes
2. Each extra modulus has size `MULTIPARTY_MOD_SIZE` bits
3. Extra moduli are inserted after the first modulus (not at the end)
4. This placement improves security in multiparty decryption

```
// Add extra moduli for multiparty noise flooding
if (multipartyMode == NOISE_FLOODING_MULTIPARTY) {
    NativeInteger extraModulus = LastPrime<NativeInteger>(
        NoiseFlooding::MULTIPARTY_MOD_SIZE, modulusOrder);
    
    // Insert after first modulus
    moduliQ.insert(moduliQ.begin() + 1, extraModuli.begin(), extraModuli.end());
}
```

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L547-L567](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L547-L567)

## Summary

The BGV scheme in OpenFHE provides:

1. **Exact integer arithmetic** modulo plaintext modulus `t` with multiple scaling techniques
2. **Unique PRE support** with three security modes:
* INDCPA for basic re-encryption
* FIXED_NOISE_HRA for practical security
* NOISE_FLOODING_HRA for provable HRA security
3. **Multihop re-encryption** supporting multiple intermediaries with modulus reduction between hops
4. **Flexible parameter generation** with automatic or manual moduli selection
5. **Multiparty threshold operations** with noise flooding for enhanced security
6. **Integration with OpenFHE architecture** sharing common interfaces with BFV and CKKS

BGV is the recommended choice when **proxy re-encryption with provable security** is required, or when exact integer arithmetic with flexible scaling is needed. For more details on parameter tuning, see [BGV Parameter Management](/pfsongzw/openfhe-development/6.1-bgv-parameter-management), and for PRE implementation details, see [Proxy Re-Encryption in BGV](/pfsongzw/openfhe-development/6.2-proxy-re-encryption-in-bgv).

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L1-L656](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L1-L656)
* [src/pke/unittest/UnitTestMultihopPRE.cpp L1-L204](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L1-L204)
* [src/pke/lib/schemebase/base-pre.cpp L31-L84](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L31-L84)
* [src/pke/examples/README.md L1-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L1-L212)