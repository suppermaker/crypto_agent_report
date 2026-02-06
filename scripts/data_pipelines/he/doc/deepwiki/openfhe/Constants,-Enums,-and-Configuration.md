# Constants, Enums, and Configuration

> **Relevant source files**
> * [src/core/include/lattice/stdlatticeparms.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h)
> * [src/core/lib/lattice/stdlatticeparms.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp)
> * [src/core/lib/math/dftransform.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/math/dftransform.cpp)
> * [src/pke/include/constants-defs.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h)
> * [src/pke/include/constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h)
> * [src/pke/include/scheme/gen-cryptocontext-params-defaults.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h)
> * [src/pke/include/scheme/gen-cryptocontext-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h)
> * [src/pke/include/scheme/scheme-swch-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h)
> * [src/pke/lib/constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp)
> * [src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp)
> * [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.csv](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.csv)
> * [src/pke/unittest/utckksrns/UnitTestInteractiveBootstrap.csv](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestInteractiveBootstrap.csv)

## Purpose and Scope

This page provides comprehensive reference documentation for all enumeration types and configuration constants used throughout OpenFHE. These enumerations define cryptographic techniques, security modes, feature flags, and operational parameters that control scheme behavior. Understanding these constants is essential for configuring cryptographic contexts and interpreting validation errors.

For information about using these enums to configure schemes, see [Parameter Configuration](/pfsongzw/openfhe-development/3.1-parameter-configuration). For scheme-specific parameter constraints, see [Parameter System](/pfsongzw/openfhe-development/3-parameter-system).

## Overview

OpenFHE defines its enumerations in two primary header files:

* [src/pke/include/constants-defs.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h)

 - Core PKE scheme enumerations
* [src/core/include/lattice/stdlatticeparms.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h)

 - Lattice security parameters

Each enumeration includes helper functions for string conversion and output streaming, implemented in [src/pke/lib/constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp)

 and [src/core/lib/lattice/stdlatticeparms.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp)

 The validation logic in [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp)

 enforces compatibility constraints between different enumeration values and schemes.

**Sources:** [src/pke/include/constants.h L1-L92](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L1-L92)

 [src/pke/include/constants-defs.h L1-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L1-L159)

## Constants and Enumerations Architecture

```mermaid
flowchart TD

User["User Application"]
ParamsConfig["CCParams Configuration"]
EnumGroups["Enumeration Categories"]
SchemeEnums["Scheme EnumsPKESchemeFeatureSCHEME"]
TechEnums["Technique EnumsScalingTechniqueKeySwitchTechniqueEncryptionTechniqueMultiplicationTechnique"]
SecurityEnums["Security EnumsSecurityLevelProxyReEncryptionModeMultipartyModeDecryptionNoiseMode"]
MiscEnums["Other EnumsExecutionModeCKKSDataTypeCOMPRESSION_LEVEL"]
Validation["validateParametersForCryptocontext"]
CompatCheck["Compatibility Checks"]
CKKSRules["CKKS Rules• No NORESCALE• No NOISE_FLOODING_HRA• firstModSize ≥ scalingModSize"]
BFVRules["BFV Rules• Requires ptModulus• No NOISE_FLOODING_HRA• MultiplicationTechnique"]
BGVRules["BGV Rules• Requires ptModulus• No NORESCALE• NOISE_FLOODING_HRA rules"]
SchemeInst["Scheme Instantiation"]
CryptoContext["CryptoContextImpl"]

    User --> ParamsConfig
    ParamsConfig --> EnumGroups
    EnumGroups --> SchemeEnums
    EnumGroups --> TechEnums
    EnumGroups --> SecurityEnums
    EnumGroups --> MiscEnums
    SchemeEnums --> Validation
    TechEnums --> Validation
    SecurityEnums --> Validation
    MiscEnums --> Validation
    Validation --> CompatCheck
    CompatCheck --> CKKSRules
    CompatCheck --> BFVRules
    CompatCheck --> BGVRules
    CKKSRules --> SchemeInst
    BFVRules --> SchemeInst
    BGVRules --> SchemeInst
    SchemeInst --> CryptoContext
```

**Diagram: Enumeration Flow from Configuration to Validation**

This diagram illustrates how user-provided enumeration values flow through configuration, validation, and scheme instantiation. Each scheme enforces specific compatibility rules between enumerations.

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L189](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L189)

 [src/pke/include/scheme/gen-cryptocontext-params.h L52-L466](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L52-L466)

## Feature and Scheme Enumerations

### PKESchemeFeature

The `PKESchemeFeature` enumeration defines feature flags that enable specific cryptographic capabilities. These are bitwise flags that can be combined using the `Enable()` method on `CryptoContextImpl`.

| Value | Hex | Description |
| --- | --- | --- |
| `PKE` | 0x01 | Basic public key encryption (encrypt/decrypt) |
| `KEYSWITCH` | 0x02 | Key switching operations |
| `PRE` | 0x04 | Proxy re-encryption support |
| `LEVELEDSHE` | 0x08 | Leveled SHE operations (multiplication, modulus reduction) |
| `ADVANCEDSHE` | 0x10 | Advanced SHE (rotations, summations, inner products) |
| `MULTIPARTY` | 0x20 | Multiparty/threshold FHE operations |
| `FHE` | 0x40 | Bootstrapping for full homomorphic encryption |
| `SCHEMESWITCH` | 0x80 | Scheme switching between CKKS and FHEW |

**Usage Example:**

```
cryptocontext->Enable(PKE);
cryptocontext->Enable(KEYSWITCH);
cryptocontext->Enable(LEVELEDSHE);
```

**Sources:** [src/pke/include/constants-defs.h L38-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L38-L50)

 [src/pke/lib/constants-impl.cpp L40-L71](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L40-L71)

### SCHEME Enumeration

The `SCHEME` enum identifies the cryptographic scheme type. It is defined in the scheme ID header and used throughout parameter configuration.

| Value | Description | Key Characteristics |
| --- | --- | --- |
| `CKKSRNS_SCHEME` | CKKS with RNS | Approximate arithmetic over real/complex numbers |
| `BFVRNS_SCHEME` | BFV with RNS | Exact integer arithmetic with plaintext modulus |
| `BGVRNS_SCHEME` | BGV with RNS | Exact integer arithmetic with PRE support |
| `INVALID_SCHEME` | Invalid/unset | Default/error value |

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params.h L56-L57](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L56-L57)

## Technique Enumerations

### ScalingTechnique

Controls the rescaling/modulus reduction approach used in CKKS and BGV schemes. Different techniques balance security, performance, and precision.

| Value | Schemes | Description |
| --- | --- | --- |
| `FIXEDMANUAL` | CKKS, BGV | Manual rescaling with fixed moduli - user controls when to rescale |
| `FIXEDAUTO` | CKKS, BGV | Automatic rescaling with fixed moduli - rescaling after each multiplication |
| `FLEXIBLEAUTO` | CKKS, BGV | Automatic rescaling with flexible moduli - optimized tower selection |
| `FLEXIBLEAUTOEXT` | CKKS, BGV | Extended flexible auto - includes extra modulus for key switching |
| `COMPOSITESCALINGAUTO` | CKKS | Composite scaling with automatic management - for high-precision CKKS |
| `COMPOSITESCALINGMANUAL` | CKKS | Composite scaling with manual control - compositeDegree ∈ {1,2,3,4} |
| `NORESCALE` | BFV | No rescaling - BFV default behavior |
| `INVALID_RS_TECHNIQUE` | None | Invalid/error value |

**Compatibility Rules:**

* CKKS: Cannot use `NORESCALE`
* BGV: Cannot use `NORESCALE`; `NOISE_FLOODING_HRA` requires `FIXEDMANUAL`
* BFV: Uses `NORESCALE` by default
* Composite scaling: `scalingModSize` must be in range [16, 59] for standard, [16, 28] for composite

**Validation Code:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L40-L76](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L40-L76)

**Sources:** [src/pke/include/constants-defs.h L52-L61](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L52-L61)

 [src/pke/lib/constants-impl.cpp L73-L142](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L73-L142)

### KeySwitchTechnique

Determines the key switching method used for evaluation key operations. This significantly impacts noise growth and performance.

| Value | Description | Characteristics |
| --- | --- | --- |
| `BV` | Brakerski-Vaikuntanathan | Uses digit decomposition with `digitSize` parameter; security depends on ciphertext modulus Q |
| `HYBRID` | Hybrid technique | Uses auxiliary modulus P; security depends on P×Q; better noise management |
| `INVALID_KS_TECH` | Invalid value | Error state |

**Parameter Dependencies:**

* **BV**: Requires `digitSize` ≤ ⌈MAX_MODULUS_SIZE/2⌉ (default MAX_MODULUS_SIZE = 60)
* **HYBRID**: Requires `numLargeDigits` parameter for digit decomposition

**Constraint:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L173-L179](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L173-L179)

**Sources:** [src/pke/include/constants-defs.h L86-L90](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L86-L90)

 [src/pke/lib/constants-impl.cpp L310-L346](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L310-L346)

### EncryptionTechnique

Specifies the encryption method for BFV scheme. Affects ciphertext modulus size and encryption performance.

| Value | Description | BFV Behavior |
| --- | --- | --- |
| `STANDARD` | Standard encryption | Default mode |
| `EXTENDED` | Extended encryption | Slightly reduces modulus size Q (by few bits) but slower encryption |

**Scheme Support:** BFV only (disabled for CKKS and BGV)

**Sources:** [src/pke/include/constants-defs.h L92-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L92-L95)

 [src/pke/lib/constants-impl.cpp L348-L383](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L348-L383)

### MultiplicationTechnique

Defines the multiplication algorithm for BFV scheme. Each technique offers different performance and precision characteristics.

| Value | Description | Key Features |
| --- | --- | --- |
| `BEHZ` | BEHZ algorithm | Standard RNS multiplication |
| `HPS` | Halevi-Polyakov-Shoup | Improved efficiency |
| `HPSPOVERQ` | HPS with P/Q | Uses auxiliary modulus |
| `HPSPOVERQLEVELED` | Leveled HPS P/Q | Dynamic level dropping for efficiency - default for BFV |

**Scheme Support:** BFV only (disabled for CKKS and BGV)

**Default Values:**

* BFV: `HPSPOVERQLEVELED`
* CKKS: `HPS` (not used, for completeness)
* BGV: `HPS` (not used, for completeness)

**Sources:** [src/pke/include/constants-defs.h L97-L102](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L97-L102)

 [src/pke/lib/constants-impl.cpp L385-L432](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L385-L432)

 [src/pke/include/scheme/gen-cryptocontext-params-defaults.h

112](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h#L112-L112)

## Security and Mode Enumerations

### SecurityLevel

Defines the security level according to the Homomorphic Encryption Standard (see [http://homomorphicencryption.org](http://homomorphicencryption.org)). Maps to maximum ciphertext modulus size for a given ring dimension.

| Value | Security Bits | Attack Model |
| --- | --- | --- |
| `HEStd_128_classic` | 128 | Classical adversary |
| `HEStd_192_classic` | 192 | Classical adversary |
| `HEStd_256_classic` | 256 | Classical adversary |
| `HEStd_128_quantum` | 128 | Quantum adversary |
| `HEStd_192_quantum` | 192 | Quantum adversary |
| `HEStd_256_quantum` | 256 | Quantum adversary |
| `HEStd_NotSet` | N/A | No security constraint |

**StdLatticeParm Lookup System:**

The `StdLatticeParm` class provides static lookup tables for standard parameter sets indexed by:

* **Distribution type:** `HEStd_uniform`, `HEStd_error`, `HEStd_ternary`
* **Security level:** All six levels above
* **Ring dimension:** Powers of 2 from 1024 to 131072

**Lookup Methods:**

```
// Find maximum log(Q) for given parameters
usint maxLogQ = StdLatticeParm::FindMaxQ(HEStd_ternary, HEStd_128_classic, 8192);

// Find minimum ring dimension for given log(Q)
usint ringDim = StdLatticeParm::FindRingDim(HEStd_ternary, HEStd_128_classic, 218);
```

**Example Standard Parameter Sets:**

| Ring Dim | Security Level | Distribution | Max log(Q) |
| --- | --- | --- | --- |
| 1024 | HEStd_128_classic | HEStd_ternary | 27 |
| 2048 | HEStd_128_classic | HEStd_ternary | 54 |
| 4096 | HEStd_128_classic | HEStd_ternary | 109 |
| 8192 | HEStd_128_classic | HEStd_ternary | 218 |
| 16384 | HEStd_128_classic | HEStd_ternary | 438 |
| 32768 | HEStd_128_classic | HEStd_ternary | 881 |

**Sources:** [src/core/include/lattice/stdlatticeparms.h L68-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L68-L80)

 [src/core/lib/lattice/stdlatticeparms.cpp L48-L114](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L48-L114)

 [src/core/lib/lattice/stdlatticeparms.cpp L124-L262](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L124-L262)

### ProxyReEncryptionMode

Controls the security mode for proxy re-encryption operations, primarily used in BGV scheme.

| Value | Description | Security Model |
| --- | --- | --- |
| `NOT_SET` | Default/unset | No PRE enabled |
| `INDCPA` | IND-CPA secure | Standard PRE security |
| `FIXED_NOISE_HRA` | Fixed noise HRA | Honest Re-encryption Attack resistance with fixed noise |
| `NOISE_FLOODING_HRA` | Noise flooding HRA | HRA resistance with noise flooding - highest security |

**NOISE_FLOODING_HRA Constraints (BGV only):**

* **Required:** `scalingTechnique = FIXEDMANUAL`
* **Required:** `PRENumHops > 0` (number of re-encryption hops)
* **Required:** `multiplicativeDepth = 0`
* **Required:** `ringDim > 0` (explicit ring dimension)
* **Forbidden:** `firstModSize ≠ 0` and `scalingModSize ≠ 0`
* **Statistical security:** Uses `statisticalSecurity` parameter (default 30)
* **Adversarial queries:** Uses `numAdversarialQueries` parameter (default 1)

**Scheme Support:**

* CKKS: `NOISE_FLOODING_HRA` not supported (throws error)
* BFV: `NOISE_FLOODING_HRA` not supported (throws error)
* BGV: All modes supported

**Validation Code:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L112-L156](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L112-L156)

**Sources:** [src/pke/include/constants-defs.h L63-L68](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L63-L68)

 [src/pke/lib/constants-impl.cpp L144-L191](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L144-L191)

### MultipartyMode

Defines the security mode for multiparty threshold FHE operations.

| Value | Description | Security Characteristics |
| --- | --- | --- |
| `INVALID_MULTIPARTY_MODE` | Invalid/unset | Default value |
| `FIXED_NOISE_MULTIPARTY` | Fixed noise | Standard noise; default mode |
| `NOISE_FLOODING_MULTIPARTY` | Noise flooding | Higher security with statistical noise flooding |

**NOISE_FLOODING_MULTIPARTY Constraints:**

* **CKKS:** Not supported - use `NOISE_FLOODING_DECRYPT` and `EXEC_EVALUATION` instead
* **Parameters:** When used, enables `statisticalSecurity` and `numAdversarialQueries` parameters
* **Additional Moduli:** Adds `NUM_MODULI_MULTIPARTY = 2` extra moduli of size `MULTIPARTY_MOD_SIZE`

**Scheme-Specific Defaults:**

* CKKS: `FIXED_NOISE_MULTIPARTY`
* BFV: `FIXED_NOISE_MULTIPARTY`
* BGV: `FIXED_NOISE_MULTIPARTY`

**Sources:** [src/pke/include/constants-defs.h L70-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L70-L74)

 [src/pke/lib/constants-impl.cpp L193-L234](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L193-L234)

 [src/pke/include/constants-defs.h L131-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L131-L144)

### ExecutionMode

Controls the execution mode for CKKS scheme, enabling noise estimation for secure computation.

| Value | Description | Purpose |
| --- | --- | --- |
| `EXEC_EVALUATION` | Evaluation mode | Perform actual encrypted computation (default) |
| `EXEC_NOISE_ESTIMATION` | Noise estimation mode | Estimate noise for noise flooding security analysis |

**Usage Pattern:**

1. Run computation in `EXEC_NOISE_ESTIMATION` mode to measure noise
2. Set `noiseEstimate` parameter based on measured noise
3. Run actual computation in `EXEC_EVALUATION` mode with noise flooding

**Constraint:** `EXEC_NOISE_ESTIMATION` mode is incompatible with `CKKSDataType = COMPLEX`

**Scheme Support:** CKKS only (disabled for BFV and BGV)

**Validation:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L87-L89](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L87-L89)

**Sources:** [src/pke/include/constants-defs.h L76-L79](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L76-L79)

 [src/pke/lib/constants-impl.cpp L236-L271](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L236-L271)

### DecryptionNoiseMode

Specifies the noise management mode during decryption for CKKS scheme.

| Value | Description | Security Trade-off |
| --- | --- | --- |
| `FIXED_NOISE_DECRYPT` | Fixed noise | Standard decryption; faster but lower security |
| `NOISE_FLOODING_DECRYPT` | Noise flooding | High security via statistical noise; requires running computation twice |

**NOISE_FLOODING_DECRYPT Requirements:**

* Must set `noiseEstimate` parameter (obtained from `EXEC_NOISE_ESTIMATION` mode)
* Must set `desiredPrecision` parameter (default 25.0 bits)
* Must set `statisticalSecurity` parameter (default 30, meaning adversary success probability ≤ 2^(-30))
* Must set `numAdversarialQueries` parameter (expected number of adversarial queries)

**Scheme Support:** CKKS only (disabled for BFV and BGV)

**Sources:** [src/pke/include/constants-defs.h L81-L84](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L81-L84)

 [src/pke/lib/constants-impl.cpp L273-L308](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L273-L308)

## Additional Configuration Enumerations

### PlaintextEncodings

Defines the encoding format for plaintext data.

| Value | Description | Typical Use |
| --- | --- | --- |
| `INVALID_ENCODING` | Invalid/unset | Error state |
| `COEF_PACKED_ENCODING` | Coefficient encoding | Polynomial coefficients |
| `PACKED_ENCODING` | Packed encoding | BFV/BGV batch encoding |
| `STRING_ENCODING` | String encoding | Character/string data |
| `CKKS_PACKED_ENCODING` | CKKS packed encoding | CKKS vector encoding with FFT |

**Sources:** [src/pke/include/constants-defs.h L104-L110](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L104-L110)

 [src/pke/lib/constants-impl.cpp L434-L454](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L434-L454)

### COMPRESSION_LEVEL

Controls the compression level for interactive multiparty bootstrapping in CKKS.

| Value | Integer | Description | Security vs Efficiency |
| --- | --- | --- | --- |
| `COMPACT` | 2 | Compact compression | More efficient; stronger security assumption |
| `SLACK` | 3 | Slack compression | Less efficient; weaker security assumption |

**Note:** Compression levels 0 and 1 are not supported.

**Usage:** Set via `interactiveBootCompressionLevel` parameter when using interactive bootstrapping in multiparty CKKS applications.

**Scheme Support:** CKKS only (disabled for BFV and BGV)

**Sources:** [src/pke/include/constants-defs.h L148-L154](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L148-L154)

 [src/pke/lib/constants-impl.cpp L456-L491](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L456-L491)

### CKKSDataType

Specifies whether CKKS operates on real or complex numbers.

| Value | Description | Noise Flooding Support |
| --- | --- | --- |
| `REAL` | Real numbers only | Full support including noise flooding |
| `COMPLEX` | Complex numbers | Limited support; no `EXEC_NOISE_ESTIMATION` mode |

**Constraint:** `EXEC_NOISE_ESTIMATION` mode requires `CKKSDataType = REAL`

**Scheme Support:** CKKS only (disabled for BFV and BGV)

**Validation:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L87-L89](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L87-L89)

**Sources:** [src/pke/include/constants-defs.h L117-L120](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L117-L120)

 [src/pke/lib/constants-impl.cpp L493-L529](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L493-L529)

## Noise Flooding and Security Constants

### NoiseFlooding Constants

OpenFHE defines several constants related to noise flooding for secure multiparty and PRE operations:

| Constant | Value | Description |
| --- | --- | --- |
| `MP_SD` | 1048576 | Standard deviation for noise flooding in threshold FHE distributed decryption |
| `PRE_SD` | 1048576 | Standard deviation for fixed 20-bit noise in multihop PRE |
| `NUM_MODULI_MULTIPARTY` | 2 | Number of additional moduli added in `NOISE_FLOODING_MULTIPARTY` mode |
| `MULTIPARTY_MOD_SIZE` | 60 (128-bit) or MAX_MODULUS_SIZE (64-bit) | Size of additional moduli in multiparty mode |

**Sources:** [src/pke/include/constants-defs.h L131-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L131-L144)

### Large Scaling Factor Constants

Constants for CKKS scaling factors:

| Constant | Value | Description |
| --- | --- | --- |
| `MAX_BITS_IN_WORD` | 61 | Maximum number of bits in a word for scaling |
| `MAX_LOG_STEP` | 60 | Maximum logarithm step size |

**Sources:** [src/pke/include/constants-defs.h L112-L115](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h#L112-L115)

### Composite Scaling Constants

For CKKS composite scaling techniques:

| Constant | Description |
| --- | --- |
| `COMPOSITESCALING_MAX_MODULUS_SIZE` | Maximum modulus size for composite scaling (backend-specific) |

**Constraint:** When using composite scaling, `scalingModSize` must satisfy: 15 < `scalingModSize` < `COMPOSITESCALING_MAX_MODULUS_SIZE`

**Validation:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L62-L66](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L62-L66)

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L62-L75](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L62-L75)

## Secret Key Distribution Types

### SecretKeyDist Enumeration

Defines the probability distribution for secret key generation. Different distributions offer trade-offs between security and efficiency.

| Value | Description | Key Characteristics |
| --- | --- | --- |
| `GAUSSIAN` | Gaussian distribution | Standard deviation controlled by `standardDeviation` parameter |
| `UNIFORM_TERNARY` | Uniform ternary {-1, 0, 1} | Each coefficient uniformly chosen from {-1, 0, 1}; default for most schemes |
| `SPARSE_TERNARY` | Sparse ternary | Subset of coefficients are non-zero ternary values; higher efficiency |
| `SPARSE_ENCAPSULATED` | Sparse encapsulated | Experimental sparse distribution with encapsulation |

**Compatibility Constraints:**

* CKKS with composite scaling: `SPARSE_ENCAPSULATED` not yet supported
* BFV: `SPARSE_ENCAPSULATED` not yet supported
* BGV: `SPARSE_ENCAPSULATED` not yet supported

**Default Values:**

* CKKS: `UNIFORM_TERNARY`
* BFV: `UNIFORM_TERNARY`
* BGV: `UNIFORM_TERNARY`

**Standard Deviation:** Default value is 3.19 for Gaussian distribution

**Validation:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L67-L69](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L67-L69)

 [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L101-L103](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L101-L103)

 [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L157-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L157-L159)

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params.h

69](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L69-L69)

 [src/pke/include/scheme/gen-cryptocontext-params-defaults.h

51](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h#L51-L51)

## Enumeration Compatibility Matrix

```mermaid
flowchart TD

subgraph BGV_Scheme ["BGV Scheme"]
end

subgraph BFV_Scheme ["BFV Scheme"]
end

subgraph CKKS_Scheme ["CKKS Scheme"]
end

BGV_Valid["Valid Combinations"]
BGV_Scaling["ScalingTechnique:FIXEDMANUAL, FIXEDAUTO,FLEXIBLEAUTO, FLEXIBLEAUTOEXT"]
BGV_KeySwitch["KeySwitchTechnique:BV, HYBRID"]
BGV_PRE["ProxyReEncryptionMode:INDCPA, FIXED_NOISE_HRA,NOISE_FLOODING_HRA"]
BGV_Multi["MultipartyMode:FIXED_NOISE_MULTIPARTY"]
BGV_Invalid["Invalid Combinations"]
BGV_No1["✗ NORESCALE"]
BGV_No2["✗ EncryptionTechnique"]
BGV_No3["✗ MultiplicationTechnique"]
BGV_No4["✗ ExecutionMode"]
BGV_No5["✗ DecryptionNoiseMode"]
BFV_Valid["Valid Combinations"]
BFV_Scaling["ScalingTechnique:NORESCALE"]
BFV_KeySwitch["KeySwitchTechnique:BV default"]
BFV_Encrypt["EncryptionTechnique:STANDARD, EXTENDED"]
BFV_Mult["MultiplicationTechnique:BEHZ, HPS, HPSPOVERQ,HPSPOVERQLEVELED"]
BFV_Invalid["Invalid Combinations"]
BFV_No1["✗ Other ScalingTechnique"]
BFV_No2["✗ NOISE_FLOODING_HRA"]
BFV_No3["✗ ExecutionMode"]
BFV_No4["✗ DecryptionNoiseMode"]
CKKS_Valid["Valid Combinations"]
CKKS_Scaling["ScalingTechnique:FIXEDMANUAL, FIXEDAUTO,FLEXIBLEAUTO, FLEXIBLEAUTOEXT,COMPOSITESCALINGAUTO,COMPOSITESCALINGMANUAL"]
CKKS_KeySwitch["KeySwitchTechnique:BV, HYBRID"]
CKKS_Exec["ExecutionMode:EXEC_EVALUATION,EXEC_NOISE_ESTIMATION"]
CKKS_Decrypt["DecryptionNoiseMode:FIXED_NOISE_DECRYPT,NOISE_FLOODING_DECRYPT"]
CKKS_Invalid["Invalid Combinations"]
CKKS_No1["✗ NORESCALE"]
CKKS_No2["✗ NOISE_FLOODING_HRA"]
CKKS_No3["✗ NOISE_FLOODING_MULTIPARTY"]
CKKS_No4["✗ EncryptionTechnique"]
CKKS_No5["✗ MultiplicationTechnique"]
```

**Diagram: Enumeration Compatibility by Scheme**

This diagram shows which enumerations are valid or invalid for each scheme type. The validation function enforces these constraints.

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L189](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L189)

## Parameter Defaults by Scheme

The following table summarizes default values for key enumerations across schemes. These defaults are defined in [src/pke/include/scheme/gen-cryptocontext-params-defaults.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h)

| Parameter | CKKS Default | BFV Default | BGV Default |
| --- | --- | --- | --- |
| `scalingTechnique` | FLEXIBLEAUTOEXT (64-bit)FIXEDAUTO (128-bit) | NORESCALE | FLEXIBLEAUTOEXT |
| `keySwitchTechnique` | HYBRID | BV | HYBRID |
| `firstModSize` | 60 (64-bit)89 (128-bit) | 0 | 0 |
| `scalingModSize` | 50 (64-bit)78 (128-bit) | 60 or 57 | 0 |
| `secretKeyDist` | UNIFORM_TERNARY | UNIFORM_TERNARY | UNIFORM_TERNARY |
| `standardDeviation` | 3.19 | 3.19 | 3.19 |
| `securityLevel` | HEStd_128_classic | HEStd_128_classic | HEStd_128_classic |
| `multiplicativeDepth` | 1 | 1 | 1 |
| `maxRelinSkDeg` | 2 | 2 | 2 |
| `encryptionTechnique` | STANDARD | STANDARD | STANDARD |
| `multiplicationTechnique` | HPS | HPSPOVERQLEVELED | HPS |
| `PREMode` | INDCPA | INDCPA | INDCPA |
| `multipartyMode` | FIXED_NOISE_MULTIPARTY | FIXED_NOISE_MULTIPARTY | FIXED_NOISE_MULTIPARTY |
| `executionMode` | EXEC_EVALUATION | EXEC_EVALUATION | EXEC_EVALUATION |
| `decryptionNoiseMode` | FIXED_NOISE_DECRYPT | FIXED_NOISE_DECRYPT | FIXED_NOISE_DECRYPT |
| `statisticalSecurity` | 30 | 0 | 30 |
| `numAdversarialQueries` | 1 | 0 | 1 |
| `interactiveBootCompressionLevel` | SLACK | SLACK | SLACK |
| `compositeDegree` | 1 | 1 | 1 |
| `ckksDataType` | REAL | REAL | REAL |
| `evalAddCount` | 0 | 0 | 5 |
| `keySwitchCount` | 0 | 0 | 3 |

**Backend-Specific Notes:**

* 128-bit backend (NATIVEINT == 128): Uses FIXEDAUTO scaling and larger modulus sizes
* 64-bit backend: Uses FLEXIBLEAUTOEXT scaling for better performance

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params-defaults.h L46-L163](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h#L46-L163)

## Validation Rules and Constraints

### General Validation Rules

The `validateParametersForCryptocontext` function enforces the following universal constraints:

1. **Ring Dimension:** Must be a power of 2 if explicitly set

* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L168-L172](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L168-L172)
2. **Multiplicative Depth:** Must not exceed 1000 (computational feasibility limit)

* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L181-L188](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L181-L188)
3. **BV digitSize:** When using `KeySwitchTechnique = BV`, digitSize ≤ ⌈MAX_MODULUS_SIZE/2⌉

* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L173-L179](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L173-L179)

### CKKS-Specific Validation Rules

1. **Scaling Technique:**

* ✗ `NORESCALE` not supported
* ✓ All other scaling techniques supported
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L40-L42](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L40-L42)
2. **Composite Scaling:**

* `COMPOSITESCALINGAUTO`: compositeDegree must equal 1
* `COMPOSITESCALINGMANUAL`: compositeDegree ∈ {1, 2, 3, 4}
* scalingModSize must satisfy: 15 < scalingModSize < COMPOSITESCALING_MAX_MODULUS_SIZE
* `SPARSE_ENCAPSULATED` secret key distribution not supported
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L43-L70](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L43-L70)
3. **Standard Scaling:**

* scalingModSize must satisfy: 15 < scalingModSize < MAX_MODULUS_SIZE
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L71-L76](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L71-L76)
4. **PRE Mode:**

* ✗ `NOISE_FLOODING_HRA` not supported
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L53-L55](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L53-L55)
5. **Multiparty Mode:**

* ✗ `NOISE_FLOODING_MULTIPARTY` not supported
* Alternative: Use `NOISE_FLOODING_DECRYPT` with `EXEC_EVALUATION`
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L56-L59](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L56-L59)
6. **Statistical Security Parameters:**

* statisticalSecurity ≠ 30: Only allowed with `NOISE_FLOODING_MULTIPARTY`
* numAdversarialQueries ≠ 1: Only allowed with `NOISE_FLOODING_MULTIPARTY`
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L77-L86](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L77-L86)
7. **Execution Mode:**

* `EXEC_NOISE_ESTIMATION` incompatible with `CKKSDataType = COMPLEX`
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L87-L89](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L87-L89)
8. **Modulus Sizes:**

* firstModSize ≥ scalingModSize required
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L90-L92](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L90-L92)

### BFV-Specific Validation Rules

1. **Plaintext Modulus:**

* ✓ Must be set to non-zero value
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L95-L97](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L95-L97)
2. **PRE Mode:**

* ✗ `NOISE_FLOODING_HRA` not supported
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L98-L100](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L98-L100)
3. **Secret Key Distribution:**

* ✗ `SPARSE_ENCAPSULATED` not supported
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L101-L103](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L101-L103)

### BGV-Specific Validation Rules

1. **Plaintext Modulus:**

* ✓ Must be set to non-zero value
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L106-L108](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L106-L108)
2. **Scaling Technique:**

* ✗ `NORESCALE` not supported
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L109-L111](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L109-L111)
3. **NOISE_FLOODING_HRA Mode Requirements:**

* ✓ scalingTechnique = FIXEDMANUAL required
* ✓ PRENumHops > 0 required
* ✓ multiplicativeDepth = 0 required
* ✓ ringDim > 0 required
* ✗ firstModSize must be 0
* ✗ scalingModSize must be 0
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L112-L131](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L112-L131)
4. **Parameter Restrictions:**

* firstModSize ≠ 0: Only allowed with `scalingTechnique = FIXEDMANUAL`
* scalingModSize ≠ 0: Only allowed with `scalingTechnique = FIXEDMANUAL`
* PRENumHops ≠ 0: Only allowed with `PREMode = NOISE_FLOODING_HRA`
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L132-L146](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L132-L146)
5. **Statistical Security:**

* statisticalSecurity ≠ 30: Only allowed with `PREMode = NOISE_FLOODING_HRA`
* numAdversarialQueries ≠ 1: Only allowed with `PREMode = NOISE_FLOODING_HRA`
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L147-L156](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L147-L156)
6. **Secret Key Distribution:**

* ✗ `SPARSE_ENCAPSULATED` not supported
* Validation: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L157-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L157-L159)

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L189](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L189)

## Conversion and Helper Functions

Each enumeration type provides helper functions for string conversion and stream output:

### Conversion Functions

| Function Pattern | Description | Example |
| --- | --- | --- |
| `convertToXXX(const std::string&)` | Convert string to enum | `convertToScalingTechnique("FLEXIBLEAUTO")` |
| `convertToXXX(uint32_t)` | Convert integer to enum | `convertToSecurityLevel(1)` |
| `operator<<(std::ostream&, XXX)` | Stream output | `std::cout << CKKSRNS_SCHEME;` |

### Usage Examples

```
// String to enum conversion
ScalingTechnique scalTech = convertToScalingTechnique("FIXEDMANUAL");
SecurityLevel secLevel = convertToSecurityLevel("HEStd_128_classic");

// Integer to enum conversion (for serialization)
KeySwitchTechnique ksTech = convertToKeySwitchTechnique(2); // HYBRID

// Stream output
std::cout << "Scaling: " << scalTech << std::endl;
std::cout << "Security: " << secLevel << std::endl;
```

### Error Handling

All conversion functions throw `OPENFHE_THROW` exceptions for invalid inputs:

```
// Throws exception with message: "Unknown ScalingTechnique INVALID"
ScalingTechnique invalid = convertToScalingTechnique("INVALID");

// Throws exception with message: "Unknown value for SecurityLevel 99"
SecurityLevel badValue = convertToSecurityLevel(99);
```

**Sources:** [src/pke/include/constants.h L44-L88](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L44-L88)

 [src/pke/lib/constants-impl.cpp L1-L531](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L1-L531)

 [src/core/lib/lattice/stdlatticeparms.cpp L48-L114](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L48-L114)

## Scheme-Specific Parameter Disabling

Each scheme can disable parameters that don't apply to it. This is implemented through the `DISABLED_FOR_XXX` macros in scheme-specific `CCParams` classes:

```
// Example: CKKS disables plaintext modulus
void SetPlaintextModulus(PlaintextModulus ptModulus0) override {
    DISABLED_FOR_CKKSRNS;  // Throws exception
}

// Example: BFV disables scaling technique
void SetScalingTechnique(ScalingTechnique scalTech0) override {
    DISABLED_FOR_BFVRNS;  // Throws exception
}
```

### Disabled Parameters by Scheme

**CKKS (`CCParams<CryptoContextCKKSRNS>`):**

* ✗ `SetPlaintextModulus()`
* ✗ `SetEvalAddCount()`
* ✗ `SetKeySwitchCount()`
* ✗ `SetEncryptionTechnique()`
* ✗ `SetMultiplicationTechnique()`
* ✗ `SetPRENumHops()`
* ✗ `SetMultipartyMode()`
* ✗ `SetThresholdNumOfParties()`

**BFV (`CCParams<CryptoContextBFVRNS>`):**

* ✗ `SetScalingTechnique()`
* ✗ `SetFirstModSize()`
* ✗ `SetPRENumHops()`
* ✗ `SetExecutionMode()`
* ✗ `SetDecryptionNoiseMode()`
* ✗ `SetNoiseEstimate()`
* ✗ `SetDesiredPrecision()`
* ✗ `SetStatisticalSecurity()`
* ✗ `SetNumAdversarialQueries()`
* ✗ `SetInteractiveBootCompressionLevel()`
* ✗ `SetCompositeDegree()`
* ✗ `SetRegisterWordSize()`
* ✗ `SetCKKSDataType()`

**BGV (`CCParams<CryptoContextBGVRNS>`):**

* ✗ `SetEncryptionTechnique()`
* ✗ `SetMultiplicationTechnique()`
* ✗ `SetExecutionMode()`
* ✗ `SetDecryptionNoiseMode()`
* ✗ `SetNoiseEstimate()`
* ✗ `SetDesiredPrecision()`
* ✗ `SetInteractiveBootCompressionLevel()`
* ✗ `SetCompositeDegree()`
* ✗ `SetRegisterWordSize()`
* ✗ `SetCKKSDataType()`

**Sources:** [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h L66-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h#L66-L96)

 [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h L67-L105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h#L67-L105)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h L66-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h#L66-L95)