# Technique Enumerations

> **Relevant source files**
> * [src/core/include/lattice/stdlatticeparms.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h)
> * [src/core/lib/lattice/stdlatticeparms.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp)
> * [src/core/lib/math/dftransform.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/math/dftransform.cpp)
> * [src/pke/include/constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/scheme/scheme-swch-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h)
> * [src/pke/include/schemerns/rns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h)
> * [src/pke/lib/constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp)

This page documents the technique enumerations used throughout OpenFHE to configure cryptographic operations. These enumerations control key aspects of homomorphic encryption including scaling methods, key switching approaches, encryption modes, and multiplication techniques. For information about scheme and feature enumerations, see [Scheme and Feature Enumerations](/pfsongzw/openfhe-development/14.1-scheme-and-feature-enumerations). For security-related modes, see [Security and Mode Enumerations](/pfsongzw/openfhe-development/14.3-security-and-mode-enumerations).

## Overview

Technique enumerations are defined in `constants-defs.h` and provide type-safe configuration options for cryptographic parameters. Each enumeration represents a different dimension of customization:

* **ScalingTechnique**: Controls how ciphertexts are rescaled after multiplication in CKKS and BGV
* **KeySwitchTechnique**: Determines the method for key switching operations
* **EncryptionTechnique**: Specifies standard vs. extended encryption modes
* **MultiplicationTechnique**: Selects the algorithm for homomorphic multiplication in BFV

These enumerations are used when constructing `CryptoParametersRNS` objects and configuring `CCParams` for context generation.

**Sources:** [src/pke/include/constants.h L47-L77](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L47-L77)

 [src/pke/lib/constants-impl.cpp L73-L432](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L73-L432)

---

## ScalingTechnique Enumeration

The `ScalingTechnique` enum controls how ciphertexts are rescaled after homomorphic multiplication to manage noise growth and maintain precision. Different techniques offer tradeoffs between flexibility, automation, and performance.

### Enumeration Values

| Value | Description | Primary Use Case |
| --- | --- | --- |
| `FIXEDMANUAL` | Fixed scaling with manual level management | User has full control over depth planning |
| `FIXEDAUTO` | Fixed scaling with automatic level management | Simplified usage with fixed scaling factor |
| `FLEXIBLEAUTO` | Flexible scaling with automatic modulus selection | CKKS with varying precision requirements |
| `FLEXIBLEAUTOEXT` | Extended flexible scaling with extra modulus | CKKS with bootstrapping support |
| `COMPOSITESCALINGAUTO` | Composite scaling with automatic modulus computation | CKKS targeting specific register sizes |
| `COMPOSITESCALINGMANUAL` | Composite scaling with manual modulus specification | Advanced CKKS configurations |
| `NORESCALE` | No rescaling performed | BFV with HPSPOVERQLEVELED multiplication |
| `INVALID_RS_TECHNIQUE` | Invalid/unset value | Error detection |

### Technique Details

#### FIXEDMANUAL

* **How it works**: Scaling factor is a fixed power of 2 (typically 2^p where p is the plaintext modulus bit size)
* **Level management**: User must explicitly call `ModReduce()` after multiplications
* **Best for**: Maximum control, deterministic behavior, research implementations
* **Schemes**: CKKS, BGV

#### FIXEDAUTO

* **How it works**: Same fixed scaling factor, but automatic rescaling after multiplication
* **Level management**: Library automatically drops moduli and rescales
* **Best for**: Production applications with predictable depth
* **Schemes**: CKKS, BGV

#### FLEXIBLEAUTO

* **How it works**: Each level can have a different scaling factor; moduli are automatically selected
* **Level management**: Fully automatic with optimal modulus choices
* **Best for**: CKKS applications with varying precision needs
* **Schemes**: CKKS, BGV
* **Note**: Scaling factors vary by level: accessible via `GetScalingFactorReal(level)`

#### FLEXIBLEAUTOEXT

* **How it works**: Like FLEXIBLEAUTO but reserves an extra modulus for bootstrapping
* **Level management**: Automatic with special handling for bootstrap operations
* **Best for**: CKKS with bootstrapping enabled
* **Schemes**: CKKS
* **Requirement**: Must be used when calling `EvalBootstrap()`

#### COMPOSITESCALINGAUTO

* **How it works**: Uses composite degree scaling adapted to architecture register size
* **Level management**: Automatic with register-optimized moduli
* **Best for**: CKKS targeting specific hardware (32-bit, 48-bit, 64-bit registers)
* **Schemes**: CKKS
* **Parameters**: Set via `SetCompositeDegree()` and `SetRegisterWordSize()`

#### NORESCALE

* **How it works**: No rescaling after multiplication; uses dynamic level dropping instead
* **Level management**: Automatic level reduction without rescaling
* **Best for**: BFV with HPSPOVERQLEVELED multiplication technique
* **Schemes**: BFV only
* **Requirement**: Must be paired with `HPSPOVERQLEVELED` multiplication technique

### Code Usage

```
// In CCParams configuration
CCParams<CryptoContextCKKSRNS> parameters;
parameters.SetScalingTechnique(FLEXIBLEAUTO);

// Accessing in CryptoParameters
ScalingTechnique scalTech = cryptoParams->GetScalingTechnique();

// Getting level-specific scaling factors (FLEXIBLE* modes only)
double scalingFactor = cryptoParams->GetScalingFactorReal(level);
```

**Sources:** [src/pke/lib/constants-impl.cpp L73-L142](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L73-L142)

 [src/pke/include/schemerns/rns-cryptoparameters.h L64-L236](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L64-L236)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L58-L63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L58-L63)

---

## KeySwitchTechnique Enumeration

The `KeySwitchTechnique` enum determines the method used for key switching operations, which are essential for relinearization, rotation, and other advanced operations. The choice impacts performance, noise growth, and memory consumption.

### Enumeration Values

| Value | Description | Noise Growth | Memory Usage |
| --- | --- | --- | --- |
| `BV` | Brakerski-Vaikuntanathan key switching | Higher | Lower |
| `HYBRID` | Hybrid key switching with auxiliary modulus | Lower | Higher |
| `INVALID_KS_TECH` | Invalid/unset value | N/A | N/A |

### Technique Comparison

#### BV (Brakerski-Vaikuntanathan)

* **Method**: Uses digit decomposition with base determined by `digitSize` parameter
* **Noise**: Higher noise growth due to decomposition approximation error
* **Memory**: Lower evaluation key size (no auxiliary modulus needed)
* **Performance**: Faster key generation, slower key switching operations
* **Best for**: Applications with strict memory constraints or infrequent key switches
* **Parameter**: `digitSize` controls decomposition granularity (smaller = more digits = less noise but more computation)

#### HYBRID

* **Method**: Introduces auxiliary modulus P and performs basis extension
* **Noise**: Significantly lower noise growth due to exact digit decomposition in extended basis
* **Memory**: Higher evaluation key size (includes auxiliary modulus P components)
* **Performance**: Slower key generation, faster key switching operations
* **Best for**: Deep circuits, applications requiring many rotations, noise-sensitive computations
* **Parameters**:
* `numPartQ`: Number of digits/partitions of Q (automatically computed from multiplicative depth)
* `auxBits`: Bit size of auxiliary modulus P (automatically selected)

### Basis Extension in HYBRID

The HYBRID technique works with two modulus bases:

* **Q basis**: {q₀, q₁, ..., qₗ} - Standard ciphertext moduli
* **P basis**: {p₁, p₂, ..., pₖ} - Auxiliary moduli for key switching
* **QP basis**: Q ∪ P - Extended basis for evaluation keys

Key switching converts from QP basis back to Q basis with minimal error.

### Compatibility Notes

* Both techniques work with all schemes (CKKS, BFV, BGV)
* HYBRID is recommended for CKKS applications requiring bootstrapping
* BV is sufficient for shallow circuits (depth < 10)
* BGV NOISE_FLOODING_HRA mode requires careful noise budget management with BV

### Code Usage

```
// In CCParams configuration
CCParams<CryptoContextBGVRNS> parameters;
parameters.SetKeySwitchTechnique(HYBRID);
parameters.SetDigitSize(0);  // 0 = automatic selection

// Accessing in CryptoParameters
KeySwitchTechnique ksTech = cryptoParams->GetKeySwitchTechnique();
uint32_t numPartitions = cryptoParams->GetNumPartQ();  // HYBRID only
```

**Sources:** [src/pke/lib/constants-impl.cpp L310-L346](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L310-L346)

 [src/pke/include/schemerns/rns-cryptoparameters.h L63-L424](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L63-L424)

---

## EncryptionTechnique Enumeration

The `EncryptionTechnique` enum specifies the mode of encryption, affecting the structure of public keys and encryption algorithms. This primarily impacts BFV encryption performance and security properties.

### Enumeration Values

| Value | Description | Public Key Structure | Primary Scheme |
| --- | --- | --- | --- |
| `STANDARD` | Standard encryption mode | Single element public key | All schemes |
| `EXTENDED` | Extended encryption with auxiliary prime | Extended public key with extra modulus | BFV |

### Technique Details

#### STANDARD

* **How it works**: Standard two-element ciphertext encryption
* **Public key**: Single modulus Q basis
* **Noise**: Standard discrete Gaussian noise
* **Best for**: General purpose encryption, CKKS, BGV
* **Schemes**: CKKS, BFV, BGV

#### EXTENDED

* **How it works**: Encryption performed in extended modulus Qr = Q ∪ {r}
* **Public key**: Includes auxiliary prime r for improved encryption performance
* **Noise**: Slightly reduced noise growth in BFV encryption
* **Best for**: BFV with performance optimization
* **Schemes**: BFV only
* **Implementation**: Uses `m_paramsQr` for the extended parameter set

### Performance Impact

EXTENDED mode in BFV:

* Faster encryption due to larger working modulus
* Slightly larger public key size
* Reduced noise accumulation during encryption
* Extra basis conversion after encryption

### Code Usage

```
// In CCParams configuration  
CCParams<CryptoContextBFVRNS> parameters;
parameters.SetEncryptionTechnique(EXTENDED);

// Accessing in CryptoParameters
EncryptionTechnique encTech = cryptoParams->GetEncryptionTechnique();
auto paramsQr = cryptoParams->GetParamsQr();  // EXTENDED mode only
```

**Sources:** [src/pke/lib/constants-impl.cpp L348-L383](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L348-L383)

 [src/pke/include/schemerns/rns-cryptoparameters.h L65-L1030](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L65-L1030)

---

## MultiplicationTechnique Enumeration

The `MultiplicationTechnique` enum determines the algorithm used for homomorphic multiplication in BFV. Each technique represents a different approach to managing the computational and noise complexity of multiplication.

### Enumeration Values

| Value | Description | Basis Extension | Level Dropping |
| --- | --- | --- | --- |
| `HPS` | Halevi-Polyakov-Shoup multiplication | To R, then back to Q | No |
| `BEHZ` | Brakerski-Elkind-Hoffstein-Zamir | To S=QR, then to Q | No |
| `HPSPOVERQ` | HPS with modulus P over Q | Hybrid with P/Q | No |
| `HPSPOVERQLEVELED` | HPS with dynamic level dropping | Hybrid with P/Q | Yes |

### Technique Details

#### HPS (Halevi-Polyakov-Shoup)

* **Method**: Basis extension from Q to auxiliary basis R, multiply, then convert back
* **Auxiliary basis**: R = {r₁, r₂, ..., rₖ} with similar size to Q
* **Precision**: High precision, exact computation in extended basis
* **Performance**: Standard performance baseline
* **Best for**: General purpose BFV multiplication
* **Reference**: "Improved Homomorphic Discrete Fourier Transforms" by Halevi and Shoup

#### BEHZ (Brakerski-Elkind-Hoffstein-Zamir)

* **Method**: Basis extension to S = Q ∪ R (union), multiply, convert back
* **Auxiliary basis**: Uses combined QR basis for computation
* **Precision**: Similar to HPS
* **Performance**: May be faster for certain parameter sets
* **Best for**: Alternative to HPS with different performance characteristics
* **Reference**: "Homomorphic Encryption Standard" specification

#### HPSPOVERQ

* **Method**: Hybrid approach using special primes P and working modulus Q
* **Auxiliary basis**: Uses ratio P/Q for scaling
* **Precision**: Balanced precision with noise control
* **Performance**: Optimized for specific workloads
* **Best for**: Applications requiring balanced performance/precision
* **Scaling**: Works with FIXEDMANUAL or FIXEDAUTO scaling

#### HPSPOVERQLEVELED

* **Method**: Like HPSPOVERQ but with automatic level dropping instead of rescaling
* **Auxiliary basis**: Uses P/Q ratio with dynamic level management
* **Precision**: Adapts precision based on remaining depth
* **Performance**: Best for deep circuits with many multiplications
* **Best for**: Deep BFV circuits where automatic depth management is desired
* **Scaling**: **Must** use NORESCALE scaling technique
* **Feature**: Calls `FindLevelsToDrop()` automatically to optimize depth usage

### Auxiliary Basis Management

Each multiplication technique manages auxiliary primes differently:

```mermaid
flowchart TD

subgraph HPSPOVERQLEVELED ["HPSPOVERQLEVELED"]
end

subgraph HPSPOVERQ ["HPSPOVERQ"]
end

subgraph BEHZ ["BEHZ"]
end

subgraph HPS ["HPS"]
end

Q4["Q basisdynamic levels"]
Hybrid2["P/Q ratio+ level drop"]
P2["P primes"]
Q3["Q basis"]
Hybrid1["P/Q ratioscaling"]
P1["P primesspecial moduli"]
Q2["Q basis{q₀...qₗ}"]
S["S = Q ∪ Rcombined basis"]
R2["R basis{r₁...rₖ}"]
Q1["Q basis{q₀...qₗ}"]
R1["R basis{r₁...rₖ}"]

    Q4 --> Hybrid2
    P2 --> Hybrid2
    Hybrid2 --> Q4
    Q3 --> Hybrid1
    P1 --> Hybrid1
    Hybrid1 --> Q3
    Q2 --> S
    R2 --> S
    S --> Q2
    Q1 --> R1
    R1 --> Q1
```

**Sources:** [src/pke/lib/constants-impl.cpp L385-L432](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L385-L432)

 [src/pke/include/schemerns/rns-cryptoparameters.h L66-L897](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L66-L897)

---

## Scheme Compatibility Matrix

Different schemes support different combinations of techniques. This table shows which technique values are compatible with which schemes.

### ScalingTechnique by Scheme

| ScalingTechnique | CKKS | BFV | BGV | Notes |
| --- | --- | --- | --- | --- |
| `FIXEDMANUAL` | ✓ | ✗ | ✓ | Default for CKKS/BGV without auto-scaling |
| `FIXEDAUTO` | ✓ | ✗ | ✓ | Recommended for production CKKS/BGV |
| `FLEXIBLEAUTO` | ✓ | ✗ | ✓ | Best for CKKS with varying precision |
| `FLEXIBLEAUTOEXT` | ✓ | ✗ | ✓ | Required for CKKS/BGV bootstrapping |
| `COMPOSITESCALINGAUTO` | ✓ | ✗ | ✗ | CKKS only, hardware-optimized |
| `COMPOSITESCALINGMANUAL` | ✓ | ✗ | ✗ | CKKS only, manual composite setup |
| `NORESCALE` | ✗ | ✓ | ✗ | BFV only, requires HPSPOVERQLEVELED |

### MultiplicationTechnique by Scheme

| MultiplicationTechnique | CKKS | BFV | BGV | Notes |
| --- | --- | --- | --- | --- |
| `HPS` | ✓* | ✓ | ✓* | Default for all schemes |
| `BEHZ` | ✓* | ✓ | ✓* | Alternative for BFV |
| `HPSPOVERQ` | ✓* | ✓ | ✓* | Alternative for BFV |
| `HPSPOVERQLEVELED` | ✓* | ✓ | ✓* | BFV dynamic level dropping |

*For CKKS and BGV, MultiplicationTechnique primarily affects key switching and advanced operations rather than plaintext multiplication.

### KeySwitchTechnique Support

All schemes support both `BV` and `HYBRID` key switching:

| KeySwitchTechnique | CKKS | BFV | BGV |
| --- | --- | --- | --- |
| `BV` | ✓ | ✓ | ✓ |
| `HYBRID` | ✓ | ✓ | ✓ |

### EncryptionTechnique Support

| EncryptionTechnique | CKKS | BFV | BGV |
| --- | --- | --- | --- |
| `STANDARD` | ✓ | ✓ | ✓ |
| `EXTENDED` | ✗ | ✓ | ✗ |

**Sources:** [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L56-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L56-L143)

 [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h L52-L106](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h#L52-L106)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L51-L112](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L51-L112)

---

## Default Values and Scheme-Specific Behavior

Each scheme uses different default technique values, which are set in the `CryptoParametersRNS` base class constructor.

### Default Technique Values

```mermaid
flowchart TD

subgraph BGV_Overrides ["BGV Overrides"]
end

subgraph BFV_Overrides ["BFV Overrides"]
end

subgraph CKKS_Overrides ["CKKS Overrides"]
end

subgraph CryptoParametersRNS_Defaults ["CryptoParametersRNS Defaults"]
end

Default["Default Constructor"]
KS["KeySwitchTechnique = BV"]
Scal["ScalingTechnique = FIXEDMANUAL"]
Enc["EncryptionTechnique = STANDARD"]
Mult["MultiplicationTechnique = HPS"]
CKKS["CryptoParametersCKKSRNS"]
CKKSNote["Uses base defaultsScaling often changed toFLEXIBLEAUTO or FLEXIBLEAUTOEXT"]
BFV["CryptoParametersBFVRNS"]
BFVNote["Uses base defaultsNORESCALE + HPSPOVERQLEVELEDfor optimized multiplication"]
BGV["CryptoParametersBGVRNS"]
BGVNote["Uses base defaultsFIXEDMANUAL or FIXEDAUTOfor scaling"]

    Default --> KS
    Default --> Scal
    Default --> Enc
    Default --> Mult
    CKKS --> Default
    CKKS --> CKKSNote
    BFV --> Default
    BFV --> BFVNote
    BGV --> Default
    BGV --> BGVNote
```

### Scheme-Specific Defaults

#### CKKS

```
// Common CKKS configurations
KeySwitchTechnique: HYBRID        // For lower noise
ScalingTechnique: FLEXIBLEAUTO    // For automatic management
EncryptionTechnique: STANDARD     // Always standard for CKKS
MultiplicationTechnique: HPS      // Default, less relevant for CKKS
```

#### BFV

```
// Standard BFV configuration
KeySwitchTechnique: BV or HYBRID
ScalingTechnique: N/A             // BFV doesn't rescale plaintexts
EncryptionTechnique: STANDARD or EXTENDED
MultiplicationTechnique: HPS, BEHZ, or HPSPOVERQLEVELED

// Optimized BFV with dynamic level dropping
ScalingTechnique: NORESCALE
MultiplicationTechnique: HPSPOVERQLEVELED
```

#### BGV

```
// Common BGV configurations
KeySwitchTechnique: BV or HYBRID
ScalingTechnique: FIXEDMANUAL or FIXEDAUTO
EncryptionTechnique: STANDARD
MultiplicationTechnique: HPS

// BGV with PRE (Proxy Re-Encryption)
ScalingTechnique: FIXEDMANUAL     // Required for NOISE_FLOODING_HRA
```

### Validation Rules

Certain technique combinations are invalid and will cause errors during parameter validation:

1. **BFV NORESCALE Requirement**:

```
if (scalingTechnique == NORESCALE && multTechnique != HPSPOVERQLEVELED)
    throw error("NORESCALE requires HPSPOVERQLEVELED");
```
2. **BGV PRE Constraints**:

```
if (PREMode == NOISE_FLOODING_HRA && scalingTechnique != FIXEDMANUAL)
    throw error("NOISE_FLOODING_HRA requires FIXEDMANUAL");
```
3. **CKKS 128-bit Limitation**:

```
#if NATIVEINT == 128
if (scheme == CKKS && (scalingTechnique == FLEXIBLEAUTO || 
                       scalingTechnique == FLEXIBLEAUTOEXT))
    throw error("128-bit not supported for FLEXIBLE* modes");
#endif
```
4. **EXTENDED Encryption**:

```
if (encryptionTechnique == EXTENDED && scheme != BFV)
    throw error("EXTENDED encryption only supported for BFV");
```

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L61-L68](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L61-L68)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L57-L63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L57-L63)

 [src/pke/lib/scheme/gencryptocontextparamsvalidation.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gencryptocontextparamsvalidation.cpp)

---

## Conversion and String Functions

OpenFHE provides conversion utilities for all technique enumerations to support serialization, configuration files, and debugging.

### Conversion Functions

Each technique enumeration has three associated functions:

```
// Convert from string
ScalingTechnique convertToScalingTechnique(const std::string& str);
KeySwitchTechnique convertToKeySwitchTechnique(const std::string& str);
EncryptionTechnique convertToEncryptionTechnique(const std::string& str);
MultiplicationTechnique convertToMultiplicationTechnique(const std::string& str);

// Convert from integer (for deserialization)
ScalingTechnique convertToScalingTechnique(uint32_t num);
KeySwitchTechnique convertToKeySwitchTechnique(uint32_t num);
EncryptionTechnique convertToEncryptionTechnique(uint32_t num);
MultiplicationTechnique convertToMultiplicationTechnique(uint32_t num);

// Stream output (for printing/logging)
std::ostream& operator<<(std::ostream& s, ScalingTechnique t);
std::ostream& operator<<(std::ostream& s, KeySwitchTechnique t);
std::ostream& operator<<(std::ostream& s, EncryptionTechnique t);
std::ostream& operator<<(std::ostream& s, MultiplicationTechnique t);
```

### Usage Examples

```
// From string (case-sensitive)
auto scalTech = convertToScalingTechnique("FLEXIBLEAUTO");
auto ksTech = convertToKeySwitchTechnique("HYBRID");

// From configuration
std::string config = "HPSPOVERQLEVELED";
auto multTech = convertToMultiplicationTechnique(config);

// Printing for debugging
std::cout << "Using scaling: " << cryptoParams->GetScalingTechnique() << std::endl;
// Output: "Using scaling: FLEXIBLEAUTO"

// Error handling
try {
    auto invalid = convertToScalingTechnique("INVALID");
} catch (const std::exception& e) {
    // Throws: "Unknown ScalingTechnique INVALID"
}
```

### String Mappings

| Enum Type | Valid Strings |
| --- | --- |
| ScalingTechnique | `FIXEDMANUAL`, `FIXEDAUTO`, `FLEXIBLEAUTO`, `FLEXIBLEAUTOEXT`, `COMPOSITESCALINGAUTO`, `COMPOSITESCALINGMANUAL`, `NORESCALE` |
| KeySwitchTechnique | `BV`, `HYBRID` |
| EncryptionTechnique | `STANDARD`, `EXTENDED` |
| MultiplicationTechnique | `BEHZ`, `HPS`, `HPSPOVERQ`, `HPSPOVERQLEVELED` |

**Sources:** [src/pke/include/constants.h L47-L77](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L47-L77)

 [src/pke/lib/constants-impl.cpp L73-L432](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L73-L432)

---

## Performance and Memory Tradeoffs

Understanding the performance implications of different technique choices helps optimize OpenFHE applications.

### Key Switch Technique Impact

```mermaid
flowchart TD

subgraph HYBRID_Key_Switching ["HYBRID Key Switching"]
end

subgraph BV_Key_Switching ["BV Key Switching"]
end

BV_KeyGen["KeyGenFast"]
BV_Memory["MemoryLower"]
BV_KeySwitch["KeySwitch OpsSlower"]
BV_Noise["Noise GrowthHigher"]
HYB_KeyGen["KeyGenSlower"]
HYB_Memory["MemoryHigher+P basis"]
HYB_KeySwitch["KeySwitch OpsFaster"]
HYB_Noise["Noise GrowthLower"]
Trade1["Tradeoff"]
Trade2["Tradeoff"]
```

**Recommendation**: Use HYBRID for applications requiring:

* Many rotations (EvalRotate, EvalSum)
* Bootstrapping
* Deep circuits (multiplicative depth > 10)
* Noise-sensitive computations

Use BV for applications with:

* Memory constraints
* Infrequent key switching
* Shallow circuits
* One-time encryption/decryption workloads

### Scaling Technique Impact

| Technique | Setup Time | Flexibility | Memory | Automation | Best For |
| --- | --- | --- | --- | --- | --- |
| FIXEDMANUAL | Fast | Low | Low | None | Research, debugging |
| FIXEDAUTO | Fast | Low | Low | High | Production, fixed depth |
| FLEXIBLEAUTO | Medium | High | Medium | High | Varying precision |
| FLEXIBLEAUTOEXT | Medium | High | Higher | High | Bootstrapping |
| COMPOSITESCALINGAUTO | Slow | Medium | Medium | High | Hardware-specific |
| NORESCALE | Fast | Low | Lowest | High | BFV only |

### Multiplication Technique Impact (BFV)

| Technique | Computation | Auxiliary Basis Size | Depth Management | Use Case |
| --- | --- | --- | --- | --- |
| HPS | Standard | R ≈ Q | Static | General purpose |
| BEHZ | Higher | S = Q+R | Static | Alternative baseline |
| HPSPOVERQ | Medium | P smaller | Static | Balanced |
| HPSPOVERQLEVELED | Medium | P smaller | Dynamic | Deep circuits |

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L61-L915](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L61-L915)

---

## Practical Configuration Examples

### Example 1: CKKS with Bootstrapping

```
CCParams<CryptoContextCKKSRNS> parameters;
parameters.SetMultiplicativeDepth(10);
parameters.SetScalingModSize(50);
parameters.SetBatchSize(8192);

// Technique configuration for bootstrapping
parameters.SetScalingTechnique(FLEXIBLEAUTOEXT);  // Required for bootstrap
parameters.SetKeySwitchTechnique(HYBRID);         // Lower noise for many rotations
parameters.SetEncryptionTechnique(STANDARD);      // Default for CKKS
parameters.SetMultiplicationTechnique(HPS);       // Default is sufficient

auto cc = GenCryptoContext(parameters);
cc->Enable(FHE);  // Enables bootstrapping
```

### Example 2: BFV with Deep Circuit

```
CCParams<CryptoContextBFVRNS> parameters;
parameters.SetPlaintextModulus(65537);
parameters.SetMultiplicativeDepth(20);  // Deep circuit

// Optimized for depth with dynamic level dropping
parameters.SetScalingTechnique(NORESCALE);           // No rescaling
parameters.SetMultiplicationTechnique(HPSPOVERQLEVELED);  // Automatic level drop
parameters.SetKeySwitchTechnique(HYBRID);            // Lower noise
parameters.SetEncryptionTechnique(EXTENDED);         // Faster encryption

auto cc = GenCryptoContext(parameters);
```

### Example 3: BGV with Proxy Re-Encryption

```
CCParams<CryptoContextBGVRNS> parameters;
parameters.SetPlaintextModulus(65537);
parameters.SetMultiplicativeDepth(5);

// Configuration for PRE with noise flooding
parameters.SetScalingTechnique(FIXEDMANUAL);         // Required for HRA
parameters.SetKeySwitchTechnique(BV);                // Sufficient for PRE
parameters.SetPREMode(NOISE_FLOODING_HRA);           // HRA-secure PRE
parameters.SetPRENumHops(3);                         // Multi-hop support

auto cc = GenCryptoContext(parameters);
cc->Enable(PRE);
```

### Example 4: CKKS Production (No Bootstrap)

```
CCParams<CryptoContextCKKSRNS> parameters;
parameters.SetMultiplicativeDepth(15);
parameters.SetScalingModSize(50);
parameters.SetFirstModSize(60);

// Production configuration with automatic management
parameters.SetScalingTechnique(FIXEDAUTO);      // Automatic, predictable
parameters.SetKeySwitchTechnique(HYBRID);       // Lower noise
parameters.SetSecurityLevel(HEStd_128_classic); // Standard security

auto cc = GenCryptoContext(parameters);
cc->Enable(PKE | KEYSWITCH | LEVELEDSHE | ADVANCEDSHE);
```

**Sources:** [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L55-L148](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L55-L148)

 [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h L52-L106](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h#L52-L106)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L51-L112](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L51-L112)