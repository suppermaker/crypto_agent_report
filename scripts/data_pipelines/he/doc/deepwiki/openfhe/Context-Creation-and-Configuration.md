# Context Creation and Configuration

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
> * [src/pke/include/constants-defs.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h)
> * [src/pke/include/cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h)
> * [src/pke/include/scheme/gen-cryptocontext-params-defaults.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h)
> * [src/pke/include/scheme/gen-cryptocontext-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h)
> * [src/pke/include/schemebase/base-advancedshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-advancedshe.h)
> * [src/pke/include/schemebase/base-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h)
> * [src/pke/include/schemebase/base-scheme.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h)
> * [src/pke/lib/cryptocontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp)
> * [src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp)
> * [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp)
> * [src/pke/lib/schemebase/base-advancedshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp)
> * [src/pke/lib/schemebase/base-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp)
> * [src/pke/lib/schemebase/base-scheme.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-scheme.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.csv](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.csv)
> * [src/pke/unittest/utckksrns/UnitTestInteractiveBootstrap.csv](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestInteractiveBootstrap.csv)

This document explains how to create and configure a `CryptoContext` instance in OpenFHE. The `CryptoContext` serves as the main entry point for all cryptographic operations and must be properly initialized with scheme-specific parameters before use.

For information about key generation and management within a context, see [Key Generation and Management](/pfsongzw/openfhe-development/2.2-key-generation-and-management). For details on the operations available after context creation, see [Basic Operations](/pfsongzw/openfhe-development/2.3-basic-operations).

## Overview

Creating a `CryptoContext` involves three steps:

1. **Parameter Configuration**: Create a `CCParams` object with scheme-specific parameters
2. **Context Generation**: Call `GenCryptoContext()` to create the context
3. **Feature Enablement**: Enable required cryptographic features (PKE, KEYSWITCH, LEVELEDSHE, etc.)

The process validates parameters, generates internal cryptographic structures, and instantiates the appropriate scheme implementation.

## Context Creation Workflow

```mermaid
flowchart TD

User["User Application"]
PickScheme["Select Scheme(CKKS, BFV, or BGV)"]
CreateParams["Create CCParams objectCCParams<CryptoContextCKKSRNS>CCParams<CryptoContextBFVRNS>CCParams<CryptoContextBGVRNS>"]
SetCommon["Set Common ParametersSetMultiplicativeDepth()SetSecurityLevel()SetRingDim()SetBatchSize()"]
SetScheme["Set Scheme-Specific Parameters"]
CKKS_Set["CKKS:SetScalingModSize()SetFirstModSize()SetScalingTechnique()"]
BFV_Set["BFV:SetPlaintextModulus()SetMultiplicationTechnique()SetEncryptionTechnique()"]
BGV_Set["BGV:SetPlaintextModulus()SetScalingTechnique()SetPREMode()"]
Validate["validateParametersForCryptocontext()"]
CheckRing["Ring DimensionPower of 2?"]
CheckDepth["Multiplicative DepthFeasible?"]
CheckScheme["Scheme-SpecificConstraints Met?"]
ValidationPass["Validation Passed"]
GenContext["GenCryptoContext(parameters)"]
CreateCryptoParams["Create CryptoParametersRNS"]
InstantiateScheme["Instantiate SchemeBase(CKKSRNS/BFVRNS/BGVRNS)"]
CreateContext["Create CryptoContextImpl"]
Enable["Enable FeaturesEnable(PKE)Enable(KEYSWITCH)Enable(LEVELEDSHE)Enable(ADVANCEDSHE)"]
Ready["CryptoContext Ready"]

    User --> PickScheme
    PickScheme --> CreateParams
    CreateParams --> SetCommon
    SetCommon --> SetScheme
    Validate --> CheckRing
    Validate --> CheckDepth
    Validate --> CheckScheme
    CheckRing --> ValidationPass
    CheckDepth --> ValidationPass
    CheckScheme --> ValidationPass
    ValidationPass --> GenContext
    GenContext --> CreateCryptoParams
    CreateCryptoParams --> InstantiateScheme
    InstantiateScheme --> CreateContext
    CreateContext --> Enable
    Enable --> Ready
```

**Sources:**

* [src/pke/examples/README.md L76-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L124)
* [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L189](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L189)

## CCParams Configuration Objects

Each scheme has a dedicated `CCParams` template specialization that provides type-safe parameter configuration. These classes inherit from the base `Params` class and expose scheme-appropriate setter methods.

### CCParams Class Hierarchy

```mermaid
classDiagram
    class Params {
        #SCHEME scheme
        #PlaintextModulus ptModulus
        #uint32_t digitSize
        #SecurityLevel securityLevel
        #uint32_t ringDim
        #uint32_t multiplicativeDepth
        #uint32_t batchSize
        +SetSecurityLevel()
        +SetRingDim()
        +SetMultiplicativeDepth()
        +SetBatchSize()
        +GetScheme()
        +GetSecurityLevel()
    }
    class CCParams_CKKSRNS {
        +SetScalingModSize()
        +SetFirstModSize()
        +SetScalingTechnique()
        +SetDecryptionNoiseMode()
        +SetExecutionMode()
        +SetCompositeDegree()
        +SetCKKSDataType()
        -DISABLED: SetPlaintextModulus()
        -DISABLED: SetMultiplicationTechnique()
    }
    class CCParams_BFVRNS {
        +SetPlaintextModulus()
        +SetMultiplicationTechnique()
        +SetEncryptionTechnique()
        -DISABLED: SetScalingTechnique()
        -DISABLED: SetFirstModSize()
        -DISABLED: SetPRENumHops()
    }
    class CCParams_BGVRNS {
        +SetPlaintextModulus()
        +SetScalingTechnique()
        +SetPREMode()
        +SetPRENumHops()
        +SetFirstModSize()
        +SetScalingModSize()
        -DISABLED: SetMultiplicationTechnique()
    }
    Params -- CCParams
    Params -- CCParams
    Params -- CCParams
```

**Sources:**

* [src/pke/include/scheme/gen-cryptocontext-params.h L52-L243](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L52-L243)
* [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h L46-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h#L46-L95)
* [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h L56-L101](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h#L56-L101)
* [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h L55-L100](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h#L55-L100)

## Common Parameters

Parameters available across all schemes:

| Parameter | Type | Set Method | Description |
| --- | --- | --- | --- |
| `scheme` | `SCHEME` | Constructor | Scheme identifier (CKKSRNS_SCHEME, BFVRNS_SCHEME, BGVRNS_SCHEME) |
| `ringDim` | `uint32_t` | `SetRingDim()` | Ring dimension N (must be power of 2) |
| `multiplicativeDepth` | `uint32_t` | `SetMultiplicativeDepth()` | Maximum multiplication depth |
| `securityLevel` | `SecurityLevel` | `SetSecurityLevel()` | Security level (HEStd_128, HEStd_192, HEStd_256, HEStd_NotSet) |
| `batchSize` | `uint32_t` | `SetBatchSize()` | Number of slots for batch encoding |
| `digitSize` | `uint32_t` | `SetDigitSize()` | Digit size for BV key switching |
| `standardDeviation` | `float` | `SetStandardDeviation()` | Standard deviation for Gaussian error |
| `secretKeyDist` | `SecretKeyDist` | `SetSecretKeyDist()` | Secret key distribution (GAUSSIAN, UNIFORM_TERNARY, SPARSE_TERNARY) |
| `maxRelinSkDeg` | `uint32_t` | `SetMaxRelinSkDeg()` | Maximum relinearization degree (for lazy relinearization) |
| `ksTech` | `KeySwitchTechnique` | `SetKeySwitchTechnique()` | Key switching technique (BV or HYBRID) |

**Sources:**

* [src/pke/include/scheme/gen-cryptocontext-params.h L52-L175](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L52-L175)
* [src/pke/examples/README.md L125-L198](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L125-L198)

## Scheme-Specific Parameters

### CKKS Parameters

```mermaid
flowchart TD

CKKS["CKKS Scheme"]
ScalingParams["Scaling Parameters"]
NoiseParams["Noise Parameters"]
CompositeParams["Composite Scaling"]
scalTech["scalingTechniqueFIXEDMANUALFIXEDAUTOFLEXIBLEAUTOFLEXIBLEAUTOEXTCOMPOSITESCALINGAUTOCOMPOSITESCALINGMANUAL"]
scalingModSize["scalingModSize(15-60 bits)"]
firstModSize["firstModSize(first prime size)"]
decryptionNoiseMode["decryptionNoiseModeFIXED_NOISE_DECRYPTNOISE_FLOODING_DECRYPT"]
executionMode["executionModeEXEC_EVALUATIONEXEC_NOISE_ESTIMATION"]
noiseEstimate["noiseEstimate(from noise estimation)"]
compositeDegree["compositeDegree(1, 2, 3, or 4)"]
registerWordSize["registerWordSize(20-64 bits)"]
ckksDataType["ckksDataTypeCOMPLEX or REAL"]

    CKKS --> ScalingParams
    CKKS --> NoiseParams
    CKKS --> CompositeParams
    ScalingParams --> scalTech
    ScalingParams --> scalingModSize
    ScalingParams --> firstModSize
    NoiseParams --> decryptionNoiseMode
    NoiseParams --> executionMode
    NoiseParams --> noiseEstimate
    CompositeParams --> compositeDegree
    CompositeParams --> registerWordSize
    CompositeParams --> ckksDataType
```

Key CKKS-specific parameters:

* **`scalingTechnique`**: Determines rescaling behavior after multiplication

* `FIXEDMANUAL`: Manual rescaling with fixed scaling factor
* `FIXEDAUTO`: Automatic rescaling with fixed scaling factor
* `FLEXIBLEAUTO`: Automatic rescaling with flexible scaling factor
* `FLEXIBLEAUTOEXT`: Extended version with additional modulus
* `COMPOSITESCALINGAUTO`/`COMPOSITESCALINGMANUAL`: Composite scaling for high precision
* **`scalingModSize`**: Size of scaling moduli (must be 15-60 bits for standard CKKS, 15-30 bits for composite scaling)
* **`firstModSize`**: Size of first prime in modulus chain (should be ≥ `scalingModSize`)
* **`decryptionNoiseMode`**: Security mode for decryption

* `FIXED_NOISE_DECRYPT`: Standard mode
* `NOISE_FLOODING_DECRYPT`: Higher security with noise flooding (requires two computation passes)

**Sources:**

* [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h L55-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h#L55-L95)
* [src/pke/examples/README.md L148-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L148-L212)
* [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L39-L93](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L39-L93)

### BFV Parameters

```mermaid
flowchart TD

BFV["BFV Scheme"]
Required["Required Parameters"]
Techniques["Technique Selection"]
ptModulus["plaintextModulus(must be non-zero)"]
multiplicationTechnique["multiplicationTechniqueBEHZHPSHPSPOVERQHPSPOVERQLEVELED"]
encryptionTechnique["encryptionTechniqueSTANDARDEXTENDED"]
evalAddCount["evalAddCount(noise budget planning)"]
keySwitchCount["keySwitchCount(noise budget planning)"]

    BFV --> Required
    BFV --> Techniques
    Required --> ptModulus
    Techniques --> multiplicationTechnique
    Techniques --> encryptionTechnique
    Techniques --> evalAddCount
    Techniques --> keySwitchCount
```

Key BFV-specific parameters:

* **`plaintextModulus`** (required): Plaintext modulus for integer arithmetic (must be > 0)
* **`multiplicationTechnique`**: Multiplication algorithm

* `BEHZ`: Standard BFV multiplication
* `HPS`: Hybrid multiplication
* `HPSPOVERQ`: HPS with different modulus handling
* `HPSPOVERQLEVELED`: HPS with level-based modulus dropping
* **`encryptionTechnique`**: Encryption mode

* `STANDARD`: Standard encryption
* `EXTENDED`: Extended mode (slightly smaller Q, slightly slower encryption)
* **`evalAddCount`**: Maximum number of additions (used for noise estimation)
* **`keySwitchCount`**: Maximum number of key switching operations (used for noise estimation)

**Sources:**

* [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h L56-L101](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h#L56-L101)
* [src/pke/examples/README.md L132-L198](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L132-L198)
* [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L94-L104](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L94-L104)

### BGV Parameters

```mermaid
flowchart TD

BGV["BGV Scheme"]
Required["Required Parameters"]
Scaling["Scaling Configuration"]
PRE["Proxy Re-Encryption"]
ptModulus["plaintextModulus(must be non-zero)"]
scalTech["scalingTechniqueFIXEDMANUALFIXEDAUTOFLEXIBLEAUTOFLEXIBLEAUTOEXT"]
firstModSize["firstModSize(FIXEDMANUAL only)"]
scalingModSize["scalingModSize(FIXEDMANUAL only)"]
PREMode["PREModeIND_CPAFIXED_NOISE_HRANOISE_FLOODING_HRA"]
PRENumHops["PRENumHops(NOISE_FLOODING_HRA only)"]
HRA_Constraints["HRA Constraints:- scalTech = FIXEDMANUAL- multiplicativeDepth = 0- ringDim > 0- no firstModSize/scalingModSize"]

    BGV --> Required
    BGV --> Scaling
    BGV --> PRE
    Required --> ptModulus
    Scaling --> scalTech
    Scaling --> firstModSize
    Scaling --> scalingModSize
    PRE --> PREMode
    PRE --> PRENumHops
```

Key BGV-specific parameters:

* **`plaintextModulus`** (required): Plaintext modulus for integer arithmetic (must be > 0)
* **`scalingTechnique`**: Rescaling method (similar to CKKS, but `NORESCALE` not supported)
* **`PREMode`**: Proxy re-encryption security mode

* `IND_CPA`: Standard indistinguishability
* `FIXED_NOISE_HRA`: Fixed noise for HRA security
* `NOISE_FLOODING_HRA`: Noise flooding for provable HRA security
* **`PRENumHops`**: Number of re-encryption hops supported (required for `NOISE_FLOODING_HRA`)
* **HRA Mode Constraints**: When using `NOISE_FLOODING_HRA`:

* Must use `FIXEDMANUAL` scaling technique
* Multiplicative depth must be 0
* Ring dimension must be explicitly set
* Cannot use `firstModSize` or `scalingModSize`

**Sources:**

* [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h L55-L100](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h#L55-L100)
* [src/pke/examples/README.md L132-L204](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L132-L204)
* [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L105-L160](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L105-L160)

## Parameter Validation

The `validateParametersForCryptocontext()` function performs comprehensive validation before context creation. Validation occurs automatically during `GenCryptoContext()`.

### Validation Flow

```mermaid
flowchart TD

Start["validateParametersForCryptocontext()"]
CheckScheme["Check Scheme Type"]
CKKS_Val["CKKS Validation"]
BFV_Val["BFV Validation"]
BGV_Val["BGV Validation"]
CKKS_Checks["Check:- scalingTechnique != NORESCALE- compositeDegree valid (1-4)- scalingModSize 15-60 bits- firstModSize >= scalingModSize- EXEC_NOISE_ESTIMATION not with COMPLEX"]
BFV_Checks["Check:- plaintextModulus != 0- PREMode != NOISE_FLOODING_HRA- secretKeyDist != SPARSE_ENCAPSULATED"]
BGV_Checks["Check:- plaintextModulus != 0- scalingTechnique != NORESCALE- secretKeyDist != SPARSE_ENCAPSULATED"]
BGV_HRA["PREMode =NOISE_FLOODING_HRA?"]
HRA_Checks["Check:- scalingTechnique = FIXEDMANUAL- PRENumHops > 0- multiplicativeDepth = 0- ringDim > 0- firstModSize = 0- scalingModSize = 0"]
CommonVal["Common Validation"]
RingDimCheck["Ring DimensionPower of 2?"]
DepthCheck["Multiplicative Depth< 1000?"]
DigitCheck["BV digitSize<= MAX/2?"]
Throw["OPENFHE_THROW()"]
Pass["Validation Passed"]

    Start --> CheckScheme
    CommonVal --> RingDimCheck
    CommonVal --> DepthCheck
    CommonVal --> DigitCheck
    RingDimCheck --> Throw
    DepthCheck --> Throw
    DigitCheck --> Throw
    RingDimCheck --> Pass
    DepthCheck --> Pass
    DigitCheck --> Pass
```

### Common Validation Rules

| Check | Constraint | Error Message |
| --- | --- | --- |
| Ring Dimension | Must be power of 2 | "Ring dimension must be a power of 2" |
| Multiplicative Depth | Must be ≤ 1000 | "The provided multiplicative depth [...] is not computationally feasible" |
| BV Digit Size | Must be ≤ MAX_MODULUS_SIZE/2 | "digitSize should not be greater than [maxDigitSize]" |

**Sources:**

* [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L189](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L189)

## GenCryptoContext Function

The `GenCryptoContext()` function is the primary entry point for creating a `CryptoContext`. It validates parameters, generates cryptographic parameters, and instantiates the appropriate scheme.

### GenCryptoContext Process

```mermaid
sequenceDiagram
  participant User
  participant GenCryptoContext
  participant Validation
  participant Factory
  participant Scheme
  participant Context

  User->GenCryptoContext: GenCryptoContext(parameters)
  GenCryptoContext->Validation: validateParametersForCryptocontext(parameters)
  Validation-->GenCryptoContext: validation passed
  GenCryptoContext->Factory: Create scheme-specific params
  Factory-->GenCryptoContext: ParamsGenCKKSRNS() or
  GenCryptoContext->Scheme: ParamsGenBFVRNS() or
  Scheme-->GenCryptoContext: ParamsGenBGVRNS()
  GenCryptoContext->Context: Create CryptoParametersRNS
  Context-->GenCryptoContext: Create ILDCRTParams (RNS tower)
  GenCryptoContext->Factory: CryptoParametersBase
  GenCryptoContext-->User: Instantiate scheme
```

### Parameter Object Lifecycle

```mermaid
flowchart TD

CCParams["CCParams<Scheme>User-facing parameter object"]
Validate["validateParametersForCryptocontext()"]
ParamsGen["ParamsGenXXXRNS()Scheme-specific generation"]
CryptoParamsRNS["CryptoParametersRNSInternal parameter object"]
ILDCRTParams["ILDCRTParamsRNS tower structureq0, q1, ..., qn"]
EncodingParams["EncodingParamsPlaintext configuration"]
Precompute["PrecomputeCRTTables()Performance optimization"]
SchemeInstance["Scheme Instance(CKKSRNS/BFVRNS/BGVRNS)"]
CryptoContext["CryptoContextImplReady for operations"]

    CCParams --> Params
    Params --> Validate
    Validate --> ParamsGen
    ParamsGen --> CryptoParamsRNS
    CryptoParamsRNS --> ILDCRTParams
    CryptoParamsRNS --> EncodingParams
    ILDCRTParams --> Precompute
    CryptoParamsRNS --> SchemeInstance
    SchemeInstance --> CryptoContext
```

**Sources:**

* [src/pke/examples/README.md L76-L98](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L98)
* [src/pke/include/cryptocontext.h L523-L552](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L523-L552)

## Feature Enablement

After creating a `CryptoContext`, you must enable the cryptographic features you plan to use. This is done by calling the `Enable()` method with feature flags.

### Available Features

```mermaid
flowchart TD

CryptoContext["CryptoContext(after GenCryptoContext)"]
Enable["Enable(feature_flags)"]
PKE["PKEBasic encryption/decryptionKeyGen()"]
KEYSWITCH["KEYSWITCHKey switching operationsKeySwitchGen()"]
LEVELEDSHE["LEVELEDSHELeveled homomorphic opsEvalAdd/EvalMultEvalNegate"]
ADVANCEDSHE["ADVANCEDSHEAdvanced operationsEvalRotate/EvalSumEvalInnerProduct"]
MULTIPARTY["MULTIPARTYThreshold FHEMultipartyKeyGenMultipartyDecrypt"]
FHE["FHEBootstrappingEvalBootstrap"]
SCHEMESWITCH["SCHEMESWITCHCKKS ↔ FHEW switchingEvalCKKStoFHEWEvalFHEWtoCKKS"]

    CryptoContext --> Enable
    Enable --> PKE
    Enable --> KEYSWITCH
    Enable --> LEVELEDSHE
    Enable --> ADVANCEDSHE
    Enable --> MULTIPARTY
    Enable --> FHE
    Enable --> SCHEMESWITCH
    PKE --> KEYSWITCH
    PKE --> LEVELEDSHE
    KEYSWITCH --> LEVELEDSHE
    LEVELEDSHE --> ADVANCEDSHE
    ADVANCEDSHE --> FHE
```

### Feature Dependencies

| Feature | Required Predecessors | Enables |
| --- | --- | --- |
| `PKE` | None | Basic encryption, decryption, key generation |
| `KEYSWITCH` | `PKE` | Key switching, evaluation key generation |
| `LEVELEDSHE` | `PKE`, `KEYSWITCH` | Homomorphic addition, multiplication, negation |
| `ADVANCEDSHE` | `LEVELEDSHE` | Rotations, summations, inner products, polynomial evaluation |
| `MULTIPARTY` | `PKE` | Threshold key generation, distributed decryption |
| `FHE` | `ADVANCEDSHE` | Bootstrapping (noise refresh) |
| `SCHEMESWITCH` | `PKE` | CKKS ↔ FHEW scheme switching |

### Enable Implementation

The `Enable()` method delegates to the scheme's `Enable()` implementation, which instantiates the appropriate algorithm objects:

```mermaid
flowchart TD

User["cc->Enable(flags)"]
Check["Check flag bits"]
PKE_Enable["PKE bit set?"]
KS_Enable["KEYSWITCH bit set?"]
LSHE_Enable["LEVELEDSHE bit set?"]
ASHE_Enable["ADVANCEDSHE bit set?"]
Create_PKE["m_PKE = new PKERNS"]
Create_KS["m_KeySwitch = new KeySwitchRNS"]
Create_LSHE["m_LeveledSHE = new LeveledSHERNS"]
Create_ASHE["m_AdvancedSHE = new AdvancedSHERNS"]
Done["Features Enabled"]

    User --> Check
```

**Sources:**

* [src/pke/include/schemebase/base-scheme.h L97-L135](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L97-L135)
* [src/pke/examples/README.md L99-L104](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L99-L104)
* [src/pke/include/constants-defs.h L38-L56](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L38-L56)

## Complete Example

Here is a complete example of context creation and configuration for CKKS:

```
#include "openfhe.h"

using namespace lbcrypto;

// Step 1: Create CCParams object for CKKS
CCParams<CryptoContextCKKSRNS> parameters;

// Step 2: Configure common parameters
parameters.SetMultiplicativeDepth(1);
parameters.SetScalingModSize(50);
parameters.SetBatchSize(8);
parameters.SetSecurityLevel(HEStd_NotSet);
parameters.SetRingDim(16);

// Step 3: Configure CKKS-specific parameters (optional, defaults provided)
parameters.SetScalingTechnique(FLEXIBLEAUTO);
parameters.SetKeySwitchTechnique(HYBRID);

// Step 4: Generate CryptoContext (validates parameters internally)
auto cryptoContext = GenCryptoContext(parameters);

// Step 5: Enable required features
cryptoContext->Enable(PKE);          // Basic encryption/decryption
cryptoContext->Enable(KEYSWITCH);    // Key switching
cryptoContext->Enable(LEVELEDSHE);   // Homomorphic operations

// Context is now ready for key generation and operations
```

### BFV Example

```
CCParams<CryptoContextBFVRNS> parameters;

// BFV requires plaintext modulus
parameters.SetPlaintextModulus(65537);
parameters.SetMultiplicativeDepth(2);
parameters.SetSecurityLevel(HEStd_128_classic);

// BFV-specific parameters
parameters.SetMultiplicationTechnique(HPSPOVERQLEVELED);
parameters.SetEncryptionTechnique(STANDARD);

auto cc = GenCryptoContext(parameters);
cc->Enable(PKE | KEYSWITCH | LEVELEDSHE);
```

### BGV with PRE Example

```
CCParams<CryptoContextBGVRNS> parameters;

// BGV with proxy re-encryption
parameters.SetPlaintextModulus(65537);
parameters.SetMultiplicativeDepth(0);  // Required for NOISE_FLOODING_HRA
parameters.SetRingDim(2048);           // Required for NOISE_FLOODING_HRA
parameters.SetScalingTechnique(FIXEDMANUAL);
parameters.SetPREMode(NOISE_FLOODING_HRA);
parameters.SetPRENumHops(3);

auto cc = GenCryptoContext(parameters);
cc->Enable(PKE | KEYSWITCH | PRE);
```

**Sources:**

* [src/pke/examples/README.md L106-L123](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L106-L123)

## Summary

Context creation in OpenFHE follows a builder pattern:

1. Create a scheme-specific `CCParams<SchemeType>` object
2. Configure parameters using `SetXXX()` methods
3. Call `GenCryptoContext(parameters)` to create and validate the context
4. Enable required features using `Enable()`

The system validates all parameters, generates optimized internal structures, and provides a type-safe interface for each scheme. Default values are provided for all parameters, but critical parameters (like `plaintextModulus` for BFV/BGV) must be explicitly set. The context is immutable after creation, ensuring consistent cryptographic behavior throughout its lifetime.

**Sources:**

* [src/pke/include/cryptocontext.h L72-L585](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L72-L585)
* [src/pke/examples/README.md L76-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L124)
* [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L189](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L189)
* [src/pke/include/scheme/gen-cryptocontext-params.h L52-L243](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L52-L243)