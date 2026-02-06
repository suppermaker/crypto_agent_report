# Parameter Configuration

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
> * [src/pke/include/constants-defs.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h)
> * [src/pke/include/scheme/gen-cryptocontext-params-defaults.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h)
> * [src/pke/include/scheme/gen-cryptocontext-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h)
> * [src/pke/include/schemerns/rns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h)
> * [src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp)
> * [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.csv](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.csv)
> * [src/pke/unittest/utckksrns/UnitTestInteractiveBootstrap.csv](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestInteractiveBootstrap.csv)

## Purpose and Scope

This page documents the parameter configuration system in OpenFHE, which allows users to specify cryptographic parameters for generating a `CryptoContext`. Parameter configuration is the first step in using OpenFHE's schemes (CKKS, BFV, BGV).

The configuration system uses the `CCParams` template class to provide type-safe, scheme-specific parameter objects. For information about the actual parameter generation process that uses these configurations, see page 3.2. For details on the resulting crypto parameter objects, see page 3.3.

**Sources:** [src/pke/examples/README.md L76-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L124)

 [src/pke/include/scheme/gen-cryptocontext-params.h L1-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L1-L50)

---

## CCParams Template Class

### Class Hierarchy

The parameter configuration system uses a template class pattern where `CCParams<T>` is specialized for each scheme type.

**Diagram: CCParams Template Specializations**

```mermaid
flowchart TD

subgraph Disabled_Methods ["Disabled Methods"]
end

subgraph Template_Specializations ["Template Specializations"]
end

subgraph Base_Class ["Base Class"]
end

Params["ParamsBase parameter storagescheme: SCHEMEptModulus, digitSize, etc."]
CCParams_CKKS["CCParams<CryptoContextCKKSRNS>CKKS parameters"]
CCParams_BFV["CCParams<CryptoContextBFVRNS>BFV parameters"]
CCParams_BGV["CCParams<CryptoContextBGVRNS>BGV parameters"]
CKKS_Disabled["SetPlaintextModulus()SetEvalAddCount()SetKeySwitchCount()SetEncryptionTechnique()SetMultiplicationTechnique()SetPRENumHops()SetMultipartyMode()SetThresholdNumOfParties()"]
BFV_Disabled["SetScalingTechnique()SetFirstModSize()SetPRENumHops()SetExecutionMode()SetDecryptionNoiseMode()SetNoiseEstimate()SetDesiredPrecision()SetStatisticalSecurity()SetNumAdversarialQueries()SetInteractiveBootCompressionLevel()SetCompositeDegree()SetRegisterWordSize()SetCKKSDataType()"]
BGV_Disabled["SetEncryptionTechnique()SetMultiplicationTechnique()SetExecutionMode()SetDecryptionNoiseMode()SetNoiseEstimate()SetDesiredPrecision()SetInteractiveBootCompressionLevel()SetCompositeDegree()SetRegisterWordSize()SetCKKSDataType()"]
```

Each specialized `CCParams` class inherits from `Params` and disables parameters that are not applicable to its scheme by overriding setter methods to throw exceptions.

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params.h L52-L221](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L52-L221)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h L54-L98](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h#L54-L98)

 [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h L55-L106](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h#L55-L106)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h L54-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h#L54-L96)

---

## Common Parameters

### Core Cryptographic Parameters

The following parameters are common to all schemes and stored in the `Params` base class:

| Parameter | Type | Description | Applicable To |
| --- | --- | --- | --- |
| `scheme` | `SCHEME` | Scheme identifier (CKKSRNS_SCHEME, BFVRNS_SCHEME, BGVRNS_SCHEME) | All |
| `ringDim` | `uint32_t` | Ring dimension N (polynomial degree), must be power of 2 | All |
| `securityLevel` | `SecurityLevel` | Security level (HEStd_128_classic, HEStd_192, HEStd_256, etc.) | All |
| `multiplicativeDepth` | `uint32_t` | Maximum number of multiplications supported | All |
| `batchSize` | `uint32_t` | Number of slots for packing plaintexts | All |

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params.h L56-L146](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L56-L146)

 [src/pke/examples/README.md L125-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L125-L212)

### Key Management Parameters

| Parameter | Type | Description | Applicable To |
| --- | --- | --- | --- |
| `ksTech` | `KeySwitchTechnique` | BV or HYBRID key switching technique | All |
| `digitSize` | `uint32_t` | Digit size for BV key switching | BV only |
| `numLargeDigits` | `uint32_t` | Number of digits for HYBRID key switching | HYBRID only |
| `secretKeyDist` | `SecretKeyDist` | GAUSSIAN, UNIFORM_TERNARY, SPARSE_TERNARY, SPARSE_ENCAPSULATED | All |
| `maxRelinSkDeg` | `uint32_t` | Maximum relinearization degree (typically 2) | All |
| `standardDeviation` | `float` | Standard deviation for Gaussian error generation | All |

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params.h L62-L72](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L62-L72)

 [src/pke/examples/README.md L134-L147](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L134-L147)

---

## Scheme-Specific Parameters

### CKKS Parameters

**Diagram: CKKS-Specific Parameter Categories**

```mermaid
flowchart TD

subgraph Data_Type ["Data Type"]
end

subgraph Bootstrapping_Parameters ["Bootstrapping Parameters"]
end

subgraph Noise_Flooding_Parameters ["Noise Flooding Parameters"]
end

subgraph Scaling_Parameters ["Scaling Parameters"]
end

ckksDataType["ckksDataTypeCKKSDataType"]
interactiveBootCompressionLevel["interactiveBootCompressionLevelCOMPRESSION_LEVEL"]
executionMode["executionModeExecutionMode"]
decryptionNoiseMode["decryptionNoiseModeDecryptionNoiseMode"]
noiseEstimate["noiseEstimatedouble"]
desiredPrecision["desiredPrecisiondouble"]
statisticalSecurity["statisticalSecurityuint32_t"]
numAdversarialQueries["numAdversarialQueriesuint32_t"]
scalTech["scalTechScalingTechnique"]
scalingModSize["scalingModSizeuint32_t"]
firstModSize["firstModSizeuint32_t"]
compositeDegree["compositeDegreeuint32_t"]
registerWordSize["registerWordSizeuint32_t"]
```

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `scalTech` | `ScalingTechnique` | FLEXIBLEAUTOEXT (64-bit)FIXEDAUTO (128-bit) | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT, COMPOSITESCALINGAUTO, COMPOSITESCALINGMANUAL |
| `scalingModSize` | `uint32_t` | 50 (64-bit)78 (128-bit) | Bit size of scaling moduli qi |
| `firstModSize` | `uint32_t` | 60 (64-bit)89 (128-bit) | Bit size of first modulus q0 |
| `executionMode` | `ExecutionMode` | EXEC_EVALUATION | EXEC_EVALUATION or EXEC_NOISE_ESTIMATION |
| `decryptionNoiseMode` | `DecryptionNoiseMode` | FIXED_NOISE_DECRYPT | FIXED_NOISE_DECRYPT or NOISE_FLOODING_DECRYPT |
| `noiseEstimate` | `double` | 0.0 | Noise estimate from EXEC_NOISE_ESTIMATION mode |
| `desiredPrecision` | `double` | 25.0 | Desired precision for 128-bit CKKS |
| `statisticalSecurity` | `uint32_t` | 30 | Statistical security in bits |
| `numAdversarialQueries` | `uint32_t` | 1 | Expected number of adversarial queries |
| `interactiveBootCompressionLevel` | `COMPRESSION_LEVEL` | SLACK | SLACK or COMPACT for multiparty bootstrapping |
| `compositeDegree` | `uint32_t` | 1 | Composite degree for COMPOSITESCALING (1-4) |
| `registerWordSize` | `uint32_t` | NATIVEINT | Word size for COMPOSITESCALING mode (20-64) |
| `ckksDataType` | `CKKSDataType` | REAL | REAL or COMPLEX numbers |

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params-defaults.h L46-L87](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h#L46-L87)

 [src/pke/examples/README.md L148-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L148-L212)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h L66-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h#L66-L96)

### BFV Parameters

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `ptModulus` | `PlaintextModulus` | 0 (must be set) | Plaintext modulus t |
| `encryptionTechnique` | `EncryptionTechnique` | STANDARD | STANDARD or EXTENDED |
| `multiplicationTechnique` | `MultiplicationTechnique` | HPSPOVERQLEVELED | BEHZ, HPS, HPSPOVERQ, HPSPOVERQLEVELED |
| `scalingModSize` | `uint32_t` | 60 or 57 | Bit size of moduli |
| `evalAddCount` | `uint32_t` | 0 | Maximum number of additions for noise estimation |
| `keySwitchCount` | `uint32_t` | 0 | Maximum number of key switches for noise estimation |
| `multipartyMode` | `MultipartyMode` | FIXED_NOISE_MULTIPARTY | FIXED_NOISE_MULTIPARTY or NOISE_FLOODING_MULTIPARTY |
| `thresholdNumOfParties` | `uint32_t` | 1 | Number of parties for threshold FHE |

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params-defaults.h L89-L127](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h#L89-L127)

 [src/pke/examples/README.md L132-L198](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L132-L198)

 [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h L67-L105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h#L67-L105)

### BGV Parameters

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `ptModulus` | `PlaintextModulus` | 0 (must be set) | Plaintext modulus t |
| `scalTech` | `ScalingTechnique` | FLEXIBLEAUTOEXT | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT |
| `firstModSize` | `uint32_t` | 0 | Bit size of first modulus (FIXEDMANUAL only) |
| `scalingModSize` | `uint32_t` | 0 | Bit size of scaling moduli (FIXEDMANUAL only) |
| `evalAddCount` | `uint32_t` | 5 | Maximum number of additions |
| `keySwitchCount` | `uint32_t` | 3 | Maximum number of key switches |
| `PREMode` | `ProxyReEncryptionMode` | INDCPA | INDCPA, FIXED_NOISE_HRA, NOISE_FLOODING_HRA |
| `PRENumHops` | `uint32_t` | 0 | Number of hops for PRE (NOISE_FLOODING_HRA only) |
| `statisticalSecurity` | `uint32_t` | 30 | Statistical security for NOISE_FLOODING_HRA |
| `numAdversarialQueries` | `uint32_t` | 1 | Number of adversarial queries for NOISE_FLOODING_HRA |
| `multipartyMode` | `MultipartyMode` | FIXED_NOISE_MULTIPARTY | Multiparty security mode |
| `thresholdNumOfParties` | `uint32_t` | 1 | Number of parties for threshold FHE |

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params-defaults.h L129-L163](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h#L129-L163)

 [src/pke/examples/README.md L132-L204](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L132-L204)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h L66-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h#L66-L95)

---

## Default Values

### Scheme-Specific Defaults

**Diagram: Default Value Organization**

```mermaid
flowchart TD

subgraph Common_Defaults ["Common Defaults"]
end

subgraph BGVRNS_SCHEME_DEFAULTS ["BGVRNS_SCHEME_DEFAULTS"]
end

subgraph BFVRNS_SCHEME_DEFAULTS ["BFVRNS_SCHEME_DEFAULTS"]
end

subgraph CKKSRNS_SCHEME_DEFAULTS ["CKKSRNS_SCHEME_DEFAULTS"]
end

common_secretKeyDist["secretKeyDist: UNIFORM_TERNARY"]
common_standardDeviation["standardDeviation: 3.19f"]
common_maxRelinSkDeg["maxRelinSkDeg: 2"]
common_PREMode["PREMode: INDCPA"]
common_multipartyMode["multipartyMode: FIXED_NOISE_MULTIPARTY"]
BGV_scheme["scheme: BGVRNS_SCHEME"]
BGV_ksTech["ksTech: HYBRID"]
BGV_scalTech["scalTech: FLEXIBLEAUTOEXT"]
BGV_evalAddCount["evalAddCount: 5"]
BGV_keySwitchCount["keySwitchCount: 3"]
BGV_securityLevel["securityLevel: HEStd_128_classic"]
BGV_multiplicativeDepth["multiplicativeDepth: 1"]
BFV_scheme["scheme: BFVRNS_SCHEME"]
BFV_ksTech["ksTech: BV"]
BFV_scalTech["scalTech: NORESCALE"]
BFV_multTech["multiplicationTechnique: HPSPOVERQLEVELED"]
BFV_scalingModSize["scalingModSize: 60 or 57"]
BFV_securityLevel["securityLevel: HEStd_128_classic"]
BFV_multiplicativeDepth["multiplicativeDepth: 1"]
CKKS_scheme["scheme: CKKSRNS_SCHEME"]
CKKS_ksTech["ksTech: HYBRID"]
CKKS_scalTech["scalTech: FLEXIBLEAUTOEXT (64-bit)FIXEDAUTO (128-bit)"]
CKKS_firstModSize["firstModSize: 60 (64-bit)89 (128-bit)"]
CKKS_scalingModSize["scalingModSize: 50 (64-bit)78 (128-bit)"]
CKKS_securityLevel["securityLevel: HEStd_128_classic"]
CKKS_multiplicativeDepth["multiplicativeDepth: 1"]
```

The default values are defined in namespace constants `CKKSRNS_SCHEME_DEFAULTS`, `BFVRNS_SCHEME_DEFAULTS`, and `BGVRNS_SCHEME_DEFAULTS`. The `Params::SetToDefaults()` method initializes all parameters based on the scheme.

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params-defaults.h L46-L163](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h#L46-L163)

 [src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp L83-L99](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp#L83-L99)

---

## Parameter Validation

### Validation Flow

**Diagram: Parameter Validation Process**

```mermaid
flowchart TD

User["User creates CCParams<Scheme>"]
SetParams["Set parameter valuesusing Set* methods"]
GenContext["Call GenCryptoContext(parameters)"]
Validate["validateParametersForCryptocontext()[gen-cryptocontext-params-validation.cpp]"]
SchemeCheck["Check scheme type"]
ValidateCKKS["Validate CKKS constraints"]
ValidateBFV["Validate BFV constraints"]
ValidateBGV["Validate BGV constraints"]
GeneralValidate["General validations:- Ring dim power of 2- Mult depth feasible- Digit size constraints"]
Success["Valid?"]
CreateParams["Create CryptoParameters"]
Error["Throw OPENFHE_THROWwith error message"]
ParamGen["Parameter Generation(see page 3.2)"]

    User --> SetParams
    SetParams --> GenContext
    GenContext --> Validate
    Validate --> SchemeCheck
    SchemeCheck --> ValidateCKKS
    SchemeCheck --> ValidateBFV
    SchemeCheck --> ValidateBGV
    ValidateCKKS --> GeneralValidate
    ValidateBFV --> GeneralValidate
    ValidateBGV --> GeneralValidate
    GeneralValidate --> Success
    Success --> CreateParams
    Success --> Error
    CreateParams --> ParamGen
```

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L189](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L189)

### CKKS-Specific Validation Rules

The `validateParametersForCryptocontext()` function enforces the following constraints for CKKS:

```
// Lines 39-93 in gen-cryptocontext-params-validation.cpp
```

| Constraint | Rule | Error Message |
| --- | --- | --- |
| Scaling technique | NORESCALE not allowed | "NORESCALE is not supported in CKKSRNS" |
| Composite scaling auto | `compositeDegree` must be 1 | "Composite degree can be set for COMPOSITESCALINGMANUAL only" |
| Composite scaling manual | `compositeDegree` ∈ {1,2,3,4} | "Composite degree valid values: 1, 2, 3, and 4" |
| PRE mode | NOISE_FLOODING_HRA not allowed | "NOISE_FLOODING_HRA is not supported in CKKSRNS" |
| Multiparty mode | NOISE_FLOODING_MULTIPARTY not allowed | Use "NOISE_FLOODING_DECRYPT and EXEC_EVALUATION instead" |
| Scaling mod size | 15 < `scalingModSize` < MAX_MODULUS_SIZE | "scalingModSize should be greater than 15 and less than ..." |
| Statistical security | Only for NOISE_FLOODING_MULTIPARTY | "statisticalSecurity is allowed for multipartyMode == NOISE_FLOODING_MULTIPARTY only" |
| Adversarial queries | Only for NOISE_FLOODING_MULTIPARTY | "numAdversarialQueries is allowed for multipartyMode == NOISE_FLOODING_MULTIPARTY only" |
| Execution mode | Cannot use EXEC_NOISE_ESTIMATION with COMPLEX | "EXEC_NOISE_ESTIMATION mode is not compatible with complex data types" |
| First mod size | `firstModSize` ≥ `scalingModSize` | "firstModSize cannot be less than scalingModSize" |

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L39-L93](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L39-L93)

### BFV-Specific Validation Rules

```
// Lines 94-104 in gen-cryptocontext-params-validation.cpp
```

| Constraint | Rule | Error Message |
| --- | --- | --- |
| Plaintext modulus | `ptModulus` ≠ 0 | "PlaintextModulus is not set. It should be set to a non-zero value" |
| PRE mode | NOISE_FLOODING_HRA not allowed | "NOISE_FLOODING_HRA is not supported in BFVRNS" |
| Secret key distribution | SPARSE_ENCAPSULATED not allowed | "SPARSE_ENCAPSULATED not yet supported with BFVRNS" |

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L94-L104](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L94-L104)

### BGV-Specific Validation Rules

```
// Lines 105-160 in gen-cryptocontext-params-validation.cpp
```

| Constraint | Rule | Error Message |
| --- | --- | --- |
| Plaintext modulus | `ptModulus` ≠ 0 | "PlaintextModulus is not set. It should be set to a non-zero value" |
| Scaling technique | NORESCALE not allowed | "NORESCALE is not supported in BGVRNS" |
| NOISE_FLOODING_HRA constraints | `scalTech` = FIXEDMANUAL | "NOISE_FLOODING_HRA is allowed for scalingTechnique == FIXEDMANUAL only" |
|  | `PRENumHops` > 0 | "PRENumHops should be set to a value > 0" |
|  | `multiplicativeDepth` = 0 | "multiplicativeDepth should be set to 0" |
|  | `firstModSize` = 0 | "firstModSize is not supported" |
|  | `scalingModSize` = 0 | "scalingModSize is not supported" |
|  | `ringDim` > 0 | "ringDim should be set to a value > 0" |
| firstModSize | Only with FIXEDMANUAL | "firstModSize is allowed for scalingTechnique == FIXEDMANUAL only" |
| scalingModSize | Only with FIXEDMANUAL | "scalingModSize is allowed for scalingTechnique == FIXEDMANUAL only" |
| PRENumHops | Only with NOISE_FLOODING_HRA | "PRENumHops is allowed for PREMode == NOISE_FLOODING_HRA only" |
| statisticalSecurity | Only with NOISE_FLOODING_HRA | "statisticalSecurity is allowed for PREMode == NOISE_FLOODING_HRA only" |
| numAdversarialQueries | Only with NOISE_FLOODING_HRA | "numAdversarialQueries is allowed for PREMode == NOISE_FLOODING_HRA only" |
| Secret key distribution | SPARSE_ENCAPSULATED not allowed | "SPARSE_ENCAPSULATED not yet supported with BGVRNS" |

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L105-L160](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L105-L160)

### General Validation Rules

Applied to all schemes:

```
// Lines 166-188 in gen-cryptocontext-params-validation.cpp
```

| Constraint | Rule | Error Message |
| --- | --- | --- |
| Ring dimension | Must be power of 2 if set | "Invalid ringDim [value]. Ring dimension must be a power of 2" |
| Digit size (BV) | `digitSize` ≤ MAX_MODULUS_SIZE/2 | "digitSize should not be greater than ..." |
| Multiplicative depth | `multiplicativeDepth` ≤ 1000 | "The provided multiplicative depth [...] is not computationally feasible" |

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L166-L188](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L166-L188)

---

## Parameter Flow Architecture

**Diagram: From CCParams to CryptoContext**

```mermaid
flowchart TD

subgraph Parameter_Objects ["Parameter Objects"]
end

User["User Application"]
Create["Create CCParams<Scheme> objectCCParams<CryptoContextCKKSRNS> parameters"]
SetValues["Set parameter values:parameters.SetMultiplicativeDepth(1)parameters.SetScalingModSize(50)parameters.SetBatchSize(8)parameters.SetSecurityLevel(HEStd_NotSet)parameters.SetRingDim(16)"]
CallGen["GenCryptoContext(parameters)[gen-cryptocontext-ckksrns-internal.h]"]
Validate["validateParametersForCryptocontext()[gen-cryptocontext-params-validation.cpp:37]"]
CreateEP["Create EncodingParams[gen-cryptocontext-ckksrns-internal.h:95]"]
CreateCP["Create CryptoParametersCKKSRNS[gen-cryptocontext-ckksrns-internal.h:98-122]"]
SetNoise["Set noise parameters:SetNoiseScale(1)SetFloodingDistributionParameter()SetMultiplicativeDepth()[gen-cryptocontext-ckksrns-internal.h:125-128]"]
CreateScheme["Create scheme instance:PublicKeyEncryptionScheme[gen-cryptocontext-ckksrns-internal.h:133]"]
ParamGen["scheme->ParamsGenCKKSRNS()(see page 3.2)[gen-cryptocontext-ckksrns-internal.h:135-142]"]
CreateContext["Create CryptoContext:Factory::GetContext(params, scheme)[gen-cryptocontext-ckksrns-internal.h:145]"]
SetSchemeID["cc->setSchemeId(CKKSRNS_SCHEME)[gen-cryptocontext-ckksrns-internal.h:146]"]
ReturnCC["Return CryptoContext"]
CCParams_obj["CCParams<CryptoContextCKKSRNS>User-facing configuration"]
EncodingParams_obj["EncodingParamsPlaintext encoding settings"]
CryptoParams_obj["CryptoParametersCKKSRNSInternal crypto parameters"]

    User --> Create
    Create --> SetValues
    SetValues --> CallGen
    CallGen --> Validate
    Validate --> CreateEP
    CreateEP --> CreateCP
    CreateCP --> SetNoise
    SetNoise --> CreateScheme
    CreateScheme --> ParamGen
    ParamGen --> CreateContext
    CreateContext --> SetSchemeID
    SetSchemeID --> ReturnCC
```

**Sources:** [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L55-L148](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L55-L148)

 [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h L53-L106](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h#L53-L106)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L52-L112](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L52-L112)

---

## Practical Usage Examples

### Example 1: Basic CKKS Configuration

```
// Create parameter object
CCParams<CryptoContextCKKSRNS> parameters;

// Set required parameters
parameters.SetMultiplicativeDepth(1);
parameters.SetScalingModSize(50);
parameters.SetBatchSize(8);

// Optional: set security level (defaults to HEStd_128_classic)
parameters.SetSecurityLevel(HEStd_NotSet);
parameters.SetRingDim(16);

// Generate context
auto cryptoContext = GenCryptoContext(parameters);

// Enable features
cryptoContext->Enable(ENCRYPTION);
cryptoContext->Enable(KEYSWITCH);
cryptoContext->Enable(LEVELEDSHE);
```

**Sources:** [src/pke/examples/README.md L106-L123](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L106-L123)

### Example 2: BFV with Custom Parameters

```
// Create BFV parameter object
CCParams<CryptoContextBFVRNS> parameters;

// Required: set plaintext modulus
parameters.SetPlaintextModulus(65537);

// Set depth and batch size
parameters.SetMultiplicativeDepth(2);
parameters.SetBatchSize(16);

// Optional: customize multiplication technique
parameters.SetMultiplicationTechnique(HPSPOVERQLEVELED);
parameters.SetEvalAddCount(10);
parameters.SetKeySwitchCount(5);

// Generate context
auto cryptoContext = GenCryptoContext(parameters);
```

### Example 3: BGV with PRE

```
// Create BGV parameter object
CCParams<CryptoContextBGVRNS> parameters;

// Required: set plaintext modulus
parameters.SetPlaintextModulus(65537);

// Configure for PRE with noise flooding
parameters.SetPREMode(NOISE_FLOODING_HRA);
parameters.SetScalingTechnique(FIXEDMANUAL);
parameters.SetMultiplicativeDepth(0);  // Required for NOISE_FLOODING_HRA
parameters.SetPRENumHops(3);
parameters.SetRingDim(8192);

// Set security parameters
parameters.SetStatisticalSecurity(30);
parameters.SetNumAdversarialQueries(1);

// Generate context
auto cryptoContext = GenCryptoContext(parameters);
```

**Sources:** [src/pke/examples/README.md L125-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L125-L212)

 [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L112-L131](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L112-L131)

### Example 4: Viewing Default Values

```
// Create parameter object with defaults
CCParams<CryptoContextCKKSRNS> parameters;

// Print all parameters (includes defaults)
std::cout << parameters << std::endl;

// Access specific default values
std::cout << "Default security level: " << parameters.GetSecurityLevel() << std::endl;
std::cout << "Default key switch technique: " << parameters.GetKeySwitchTechnique() << std::endl;
```

The output shows all parameter values, populated from `CKKSRNS_SCHEME_DEFAULTS` namespace.

**Sources:** [src/pke/examples/README.md L86-L90](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L86-L90)

 [src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp L177-L202](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp#L177-L202)

---

## Parameter-to-CryptoParameters Mapping

The following table shows how `CCParams` fields map to `CryptoParametersRNS` and its derived classes:

| CCParams Field | CryptoParameters Field | Set Via |
| --- | --- | --- |
| `scheme` | Implicit in scheme type | Context type selection |
| `ptModulus` | `EncodingParams::plaintextModulus` | Constructor |
| `digitSize` | `m_digitSize` | Constructor |
| `standardDeviation` | `m_distributionParameter` | Constructor |
| `secretKeyDist` | `m_secretKeyDist` | Constructor |
| `maxRelinSkDeg` | `m_maxRelinSkDeg` | Constructor |
| `ksTech` | `m_ksTechnique` | Constructor |
| `scalTech` | `m_scalTechnique` | Constructor |
| `batchSize` | `EncodingParams::batchSize` | Constructor |
| `multiplicativeDepth` | `m_multiplicativeDepth` | `SetMultiplicativeDepth()` |
| `securityLevel` | `m_stdLevel` | Constructor |
| `ringDim` | `m_params->GetRingDimension()` | Via `ParamsGen*()` |
| `firstModSize` | Used in moduli generation | Via `ParamsGen*()` |
| `scalingModSize` | Used in moduli generation | Via `ParamsGen*()` |
| `PREMode` | `m_PREMode` | Constructor |
| `multipartyMode` | `m_multipartyMode` | Constructor |
| `executionMode` | `m_executionMode` | Constructor |
| `decryptionNoiseMode` | `m_decryptionNoiseMode` | Constructor |
| `statisticalSecurity` | `m_statisticalSecurity` | Constructor |
| `numAdversarialQueries` | `m_numAdversarialQueries` | Constructor |
| `thresholdNumOfParties` | `m_thresholdNumOfParties` | Constructor |

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L101-L147](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L101-L147)

 [src/pke/include/schemebase/rlwe-cryptoparameters.h L108-L132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L108-L132)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L98-L128](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L98-L128)

---

## Summary

The parameter configuration system provides a type-safe, scheme-specific interface through `CCParams<T>` template specializations. Each scheme (CKKS, BFV, BGV) has:

1. **Specialized CCParams class** with disabled methods for inapplicable parameters
2. **Default value namespace** defining sensible defaults
3. **Validation rules** enforced by `validateParametersForCryptocontext()`
4. **Internal mapping** to `CryptoParameters*` classes

The workflow is:

1. Create `CCParams<SchemeType>` object
2. Set desired parameters (unset parameters use defaults)
3. Call `GenCryptoContext(parameters)` which validates and generates the context
4. Enable required features on the returned `CryptoContext`

For parameter generation details, see page 3.2. For the resulting parameter objects, see page 3.3.

**Sources:** [src/pke/examples/README.md L76-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L212)

 [src/pke/include/scheme/gen-cryptocontext-params.h L52-L450](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L52-L450)

 [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L189](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L189)