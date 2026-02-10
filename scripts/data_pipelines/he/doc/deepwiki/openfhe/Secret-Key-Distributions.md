# Secret Key Distributions

> **Relevant source files**
> * [src/core/include/lattice/constants-lattice.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h)
> * [src/core/include/math/discretegaussiangenerator.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/math/discretegaussiangenerator.h)
> * [src/core/lib/lattice/constants-lattice-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/constants-lattice-impl.cpp)
> * [src/pke/include/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md)
> * [src/pke/include/gen-cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/gen-cryptocontext.h)
> * [src/pke/include/scheme/scheme-utils.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-utils.h)
> * [src/pke/lib/keyswitch/keyswitch-bv.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp)
> * [src/pke/lib/keyswitch/keyswitch-hybrid.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp)
> * [src/pke/lib/schemebase/base-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp)
> * [src/pke/lib/schemebase/base-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp)
> * [src/pke/lib/schemebase/base-pre.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp)
> * [src/pke/lib/schemerns/rns-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp)
> * [src/pke/lib/schemerns/rns-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-pke.cpp)
> * [src/pke/unittest/UnitTestMultihopPRE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp)

This page documents the secret key distribution options available in OpenFHE and their impact on cryptographic operations. Secret key distributions determine how random coefficients in secret keys are sampled, affecting both security guarantees and computational efficiency.

For information about noise distributions used in encryption and evaluation, see [Noise Estimation and Growth](/pfsongzw/openfhe-development/12.1-noise-estimation-and-growth). For details on how distributions affect security levels, see [Security Levels and Standards](/pfsongzw/openfhe-development/3.4-security-levels-and-standards).

---

## Overview

Secret key distributions control the sampling method for generating secret key polynomials in RLWE-based schemes. OpenFHE supports four distribution types, each offering different tradeoffs between security, performance, and memory efficiency. The distribution is specified via the `SecretKeyDist` enumeration and can be configured through `CCParams` when creating a `CryptoContext`.

The selected distribution affects:

* Secret key generation in `KeyGen()`
* Ephemeral secret generation in public-key encryption
* Performance of homomorphic operations
* Memory requirements for bootstrapping
* Security assumptions and guarantees

**Sources:**

* [src/core/include/lattice/constants-lattice.h L44-L51](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h#L44-L51)
* [src/pke/include/README.md L27-L31](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L27-L31)

---

## Distribution Types

### Distribution Enumeration

```mermaid
flowchart TD

SecretKeyDist["SecretKeyDist Enum"]
GAUSSIAN["GAUSSIAN = 0Ring-LWE Error Distribution"]
UNIFORM_TERNARY["UNIFORM_TERNARY = 1Default - All Schemes"]
SPARSE_TERNARY["SPARSE_TERNARY = 2Hamming Weight 192"]
SPARSE_ENCAPSULATED["SPARSE_ENCAPSULATED = 3Efficient Bootstrapping"]
DggType["Uses DggTypeDiscreteGaussianGenerator"]
TugType["Uses TugTypeTernaryUniformGenerator"]
TugTypeSparse["Uses TugType192-bit Hamming Weight"]
TugTypeMixed["Uses TugType32 for bootstrap keys192 for other keys"]

    SecretKeyDist --> GAUSSIAN
    GAUSSIAN --> DggType
```

**Distribution Properties**

| Distribution | Enum Value | Hamming Weight | Generator Type | Default |
| --- | --- | --- | --- | --- |
| `GAUSSIAN` | 0 | Full (≈ N/2) | `DggType` | No |
| `UNIFORM_TERNARY` | 1 | Full (≈ N/2) | `TugType` | **Yes** |
| `SPARSE_TERNARY` | 2 | 192 | `TugType` | No |
| `SPARSE_ENCAPSULATED` | 3 | 32 (bootstrap) / 192 (other) | `TugType` | No |

**Sources:**

* [src/core/include/lattice/constants-lattice.h L44-L51](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h#L44-L51)
* [src/pke/include/README.md L27-L31](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L27-L31)

---

### GAUSSIAN Distribution

Samples secret key coefficients from a discrete Gaussian distribution with the same standard deviation used for error terms. This is the classical Ring-LWE distribution.

**Characteristics:**

* Coefficients are sampled from the discrete Gaussian generator (`DggType`)
* Provides standard Ring-LWE security assumptions
* Higher memory and computational cost compared to ternary distributions
* Used primarily for compatibility with certain security proofs

**Code Implementation:**

```
// From base-pke.cpp:61-62
case GAUSSIAN:
    s = Element(dgg, paramsPK, Format::EVALUATION);
    break;
```

**Sources:**

* [src/pke/lib/schemebase/base-pke.cpp L61-L62](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp#L61-L62)
* [src/core/include/math/discretegaussiangenerator.h L84-L258](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/math/discretegaussiangenerator.h#L84-L258)

---

### UNIFORM_TERNARY Distribution

Samples coefficients uniformly from the set {-1, 0, 1} with approximately equal probability. This is the **default distribution** for all schemes.

**Characteristics:**

* Coefficients are ternary values: -1, 0, or 1
* Uses ternary uniform generator (`TugType`)
* Supported by all schemes (CKKS, BFV, BGV, BinFHE)
* Faster key generation and smaller key representations
* Approximately half the coefficients are non-zero (Hamming weight ≈ N/2)

**Code Implementation:**

```
// From base-pke.cpp:64-65
case UNIFORM_TERNARY:
    s = Element(tug, paramsPK, Format::EVALUATION);
    break;
```

**Sources:**

* [src/pke/lib/schemebase/base-pke.cpp L64-L65](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp#L64-L65)
* [src/core/include/lattice/constants-lattice.h

46](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h#L46-L46)

---

### SPARSE_TERNARY Distribution

Samples coefficients from {-1, 0, 1} with a fixed Hamming weight of 192, meaning exactly 192 non-zero coefficients.

**Characteristics:**

* Fixed Hamming weight of 192 non-zero coefficients
* Provides additional security margin against certain attacks
* Faster operations due to sparsity
* Specified in initialization: `Element(tug, paramsPK, Format::EVALUATION, 192)`

**Code Implementation:**

```
// From base-pke.cpp:67-70
case SPARSE_TERNARY:
case SPARSE_ENCAPSULATED:
    // https://github.com/openfheorg/openfhe-development/issues/311
    s = Element(tug, paramsPK, Format::EVALUATION, 192);
    break;
```

**Usage Note:** Both `SPARSE_TERNARY` and `SPARSE_ENCAPSULATED` generate the same 192-weight key in the standard key generation path. The distinction becomes important in bootstrapping contexts.

**Sources:**

* [src/pke/lib/schemebase/base-pke.cpp L67-L70](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp#L67-L70)
* [src/pke/include/README.md

30](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L30-L30)

---

### SPARSE_ENCAPSULATED Distribution

A hybrid distribution optimized for efficient bootstrapping in SIMD schemes (CKKS and BFV). Uses different Hamming weights for different key types.

**Characteristics:**

* Hamming weight 32 for bootstrap-specific keys (very sparse)
* Hamming weight 192 for regular evaluation keys
* Optimizes bootstrapping performance while maintaining security
* Used in literature for CKKS and BFV bootstrapping

**Implementation Detail:** The standard key generation code generates a 192-weight key. Bootstrap key generation (in CKKS bootstrapping implementations) uses the encapsulated variant with weight 32.

**Sources:**

* [src/pke/lib/schemebase/base-pke.cpp L67-L70](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp#L67-L70)
* [src/pke/include/README.md

31](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L31-L31)
* [src/core/include/lattice/constants-lattice.h L48-L49](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h#L48-L49)

---

## Usage in Key Generation

### Secret Key Generation Flow

```mermaid
flowchart TD

subgraph Secret_Key_Output ["Secret Key Output"]
end

subgraph Generator_Types ["Generator Types"]
end

subgraph Key_Generation_Paths ["Key Generation Paths"]
end

subgraph Distribution_Selection ["Distribution Selection"]
end

subgraph Key_Generation_Entry_Points ["Key Generation Entry Points"]
end

KeyGenCall["CryptoContext::KeyGen()"]
MultiKeyGenCall["MultipartyKeyGen()"]
GetDist["cryptoParams->GetSecretKeyDist()"]
Switch["Switch Statement"]
PathGaussian["GAUSSIAN Branch"]
PathUniform["UNIFORM_TERNARY Branch"]
PathSparse["SPARSE_TERNARY/SPARSE_ENCAPSULATED Branch"]
GenGaussian["Element(dgg, paramsPK, EVALUATION)"]
GenTernary["Element(tug, paramsPK, EVALUATION)"]
GenSparse["Element(tug, paramsPK, EVALUATION, 192)"]
DggGen["DggType dggDiscreteGaussianGenerator"]
TugGen["TugType tugTernaryUniformGenerator"]
SecretKey["PrivateKey->SetPrivateElement(s)"]

    GetDist --> Switch
    Switch --> PathGaussian
    Switch --> PathUniform
    Switch --> PathSparse
    PathGaussian --> GenGaussian
    PathUniform --> GenTernary
    PathSparse --> GenSparse
    GenGaussian --> DggGen
    GenTernary --> TugGen
    GenSparse --> TugGen
    DggGen --> SecretKey
    TugGen --> SecretKey
    KeyGenCall --> GetDist
    MultiKeyGenCall --> GetDist
```

**Key Generation Code:**

```
// From PKEBase::KeyGenInternal
const DggType& dgg = cryptoParams->GetDiscreteGaussianGenerator();
TugType tug;

Element s;
switch (cryptoParams->GetSecretKeyDist()) {
    case GAUSSIAN:
        s = Element(dgg, paramsPK, Format::EVALUATION);
        break;
    case UNIFORM_TERNARY:
        s = Element(tug, paramsPK, Format::EVALUATION);
        break;
    case SPARSE_TERNARY:
    case SPARSE_ENCAPSULATED:
        s = Element(tug, paramsPK, Format::EVALUATION, 192);
        break;
    default:
        OPENFHE_THROW("Unknown SecretKeyDist.");
}
```

**Sources:**

* [src/pke/lib/schemebase/base-pke.cpp L47-L98](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp#L47-L98)
* [src/pke/lib/schemebase/base-multiparty.cpp L52-L132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L52-L132)

---

### Distribution Impact on Encryption

The secret key distribution also affects public-key encryption through the ephemeral secret `v`:

```mermaid
flowchart TD

subgraph Public_Key_Encryption ["Public Key Encryption"]
end

CheckDist["Check GetSecretKeyDist()"]
GenV_Gaussian["v = DCRTPoly(dgg, params, EVALUATION)"]
GenV_Ternary["v = DCRTPoly(tug, params, EVALUATION)"]
Encrypt["Ciphertext:c0 = p0v + nse0c1 = p1v + nse1"]
```

**Encryption Code:**

```
// From PKERNS::EncryptZeroCore (public key variant)
DCRTPoly v = cryptoParams->GetSecretKeyDist() == GAUSSIAN ? 
             DCRTPoly(dgg, elementParams, Format::EVALUATION) :
             DCRTPoly(tug, elementParams, Format::EVALUATION);

// Error terms always use Gaussian
DCRTPoly e0(dgg, elementParams, Format::EVALUATION);
DCRTPoly e1(dgg, elementParams, Format::EVALUATION);

c0 = p0 * v + ns * e0;
c1 = p1 * v + ns * e1;
```

**Sources:**

* [src/pke/lib/schemerns/rns-pke.cpp L147-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-pke.cpp#L147-L196)
* [src/pke/lib/schemebase/base-pke.cpp L143-L182](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp#L143-L182)

---

### Distribution in Key Switching

Key switching operations (including relinearization and rotation) also respect the secret key distribution when generating evaluation keys:

```mermaid
flowchart TD

subgraph BV_Key_Switching ["BV Key Switching"]
end

subgraph HYBRID_Key_Switching ["HYBRID Key Switching"]
end

BVReKey["KeySwitchGenInternal"]
BVCheck["GetSecretKeyDist()"]
BVU_Gauss["u = DCRTPoly(dgg, elementParams, EVALUATION)"]
BVU_Tern["u = DCRTPoly(tug, elementParams, EVALUATION)"]
HybridReKey["KeySwitchGenInternal"]
HybridCheck["GetSecretKeyDist()"]
HybridU_Gauss["u = DCRTPoly(dgg, paramsQP, EVALUATION)"]
HybridU_Tern["u = DCRTPoly(tug, paramsQP, EVALUATION)"]

    BVReKey --> BVCheck
    HybridReKey --> HybridCheck
```

**HYBRID Key Switching Code:**

```
// From KeySwitchHYBRID::KeySwitchGenInternal (PRE variant)
DCRTPoly u = (cryptoParams->GetSecretKeyDist() == GAUSSIAN) ? 
             DCRTPoly(dgg, paramsQP, Format::EVALUATION) :
             DCRTPoly(tug, paramsQP, Format::EVALUATION);
```

**BV Key Switching Code:**

```
// From KeySwitchBV::KeySwitchGenInternal (PRE variant)
DCRTPoly u = (cryptoParams->GetSecretKeyDist() == GAUSSIAN) ?
             DCRTPoly(dgg, elementParams, Format::EVALUATION) :
             DCRTPoly(tug, elementParams, Format::EVALUATION);
```

**Sources:**

* [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L137-L209](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L137-L209)
* [src/pke/lib/keyswitch/keyswitch-bv.cpp L209-L277](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L209-L277)

---

### Distribution in Multiparty Operations

Interactive bootstrapping respects the secret key distribution when generating ephemeral secrets:

```
// From MultipartyRNS::IntBootEncrypt
DCRTPoly v = (cryptoParams->GetSecretKeyDist() == GAUSSIAN) ? 
             DCRTPoly(dgg, ptxtParams, Format::EVALUATION) :
             DCRTPoly(tug, ptxtParams, Format::EVALUATION);
```

**Sources:**

* [src/pke/lib/schemerns/rns-multiparty.cpp L405-L481](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L405-L481)

---

## Security and Performance Tradeoffs

### Distribution Comparison

| Aspect | GAUSSIAN | UNIFORM_TERNARY | SPARSE_TERNARY | SPARSE_ENCAPSULATED |
| --- | --- | --- | --- | --- |
| **Security Basis** | Ring-LWE | Module-LWE | Module-LWE | Module-LWE |
| **Key Gen Speed** | Slower | Fast | Fast | Fast |
| **Key Size** | Larger | Smaller | Smallest | Smallest |
| **Mult Performance** | Standard | Standard | Faster | Faster (bootstrap) |
| **Memory Usage** | Higher | Lower | Lower | Lowest (bootstrap) |
| **Bootstrap Efficiency** | Standard | Standard | Good | **Optimal** |

### Security Considerations

**GAUSSIAN Distribution:**

* Provides standard Ring-LWE security assumptions
* Well-studied in cryptographic literature
* Required for certain theoretical security proofs
* Higher noise variance requires larger moduli for equivalent security

**Ternary Distributions (UNIFORM_TERNARY, SPARSE_TERNARY, SPARSE_ENCAPSULATED):**

* Based on Module-LWE hardness assumptions
* Widely accepted in practice (used in standards like Kyber, Dilithium)
* Sparse variants provide additional security margins
* More efficient implementations possible due to sparsity

**Sparse Distributions:**

* Fixed Hamming weight 192 prevents certain timing attacks
* Sparse structure enables optimized multiplication routines
* `SPARSE_ENCAPSULATED` with weight 32 optimized for bootstrapping-specific keys while maintaining 192 for general operations

**Sources:**

* [src/core/include/lattice/constants-lattice.h L44-L51](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h#L44-L51)
* [src/pke/include/README.md L27-L31](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L27-L31)

---

## Configuration

### Setting the Distribution

The secret key distribution is configured through `CCParams` when generating a `CryptoContext`:

```
// Example: Using UNIFORM_TERNARY (default)
CCParams<CryptoContextBGVRNS> parameters;
parameters.SetSecretKeyDist(UNIFORM_TERNARY);
auto cc = GenCryptoContext(parameters);

// Example: Using SPARSE_TERNARY for improved performance
CCParams<CryptoContextCKKSRNS> parameters;
parameters.SetSecretKeyDist(SPARSE_TERNARY);
auto cc = GenCryptoContext(parameters);

// Example: Using SPARSE_ENCAPSULATED for bootstrapping
CCParams<CryptoContextCKKSRNS> parameters;
parameters.SetSecretKeyDist(SPARSE_ENCAPSULATED);
parameters.SetMultiplicativeDepth(10);  // Enable bootstrapping
auto cc = GenCryptoContext(parameters);
cc->Enable(FHE);  // Enable bootstrapping operations
```

### Distribution Validation

The distribution is validated during context creation. No additional validation is required as the enum type ensures only valid values can be set.

**Conversion Functions:**

```
// String to enum conversion
SecretKeyDist convertToSecretKeyDist(const std::string& str);

// Numeric to enum conversion
SecretKeyDist convertToSecretKeyDist(uint32_t num);

// Output operator for debugging
std::ostream& operator<<(std::ostream& s, SecretKeyDist m);
```

**Sources:**

* [src/core/lib/lattice/constants-lattice-impl.cpp L40-L92](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/constants-lattice-impl.cpp#L40-L92)
* [src/core/include/lattice/constants-lattice.h L53-L56](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h#L53-L56)

---

## Distribution Usage Across Schemes

### Scheme Compatibility

All secret key distributions are compatible with all PKE schemes:

| Distribution | CKKS | BFV | BGV | BinFHE |
| --- | --- | --- | --- | --- |
| `GAUSSIAN` | ✓ | ✓ | ✓ | ✓ |
| `UNIFORM_TERNARY` | ✓ | ✓ | ✓ | ✓ |
| `SPARSE_TERNARY` | ✓ | ✓ | ✓ | ✓ |
| `SPARSE_ENCAPSULATED` | ✓ (recommended) | ✓ (recommended) | ✓ | ✓ |

**Recommended Distributions by Use Case:**

* **Standard operations (default):** `UNIFORM_TERNARY`
* **Bootstrapping in CKKS/BFV:** `SPARSE_ENCAPSULATED`
* **Maximum performance (non-bootstrap):** `SPARSE_TERNARY`
* **Theoretical security proofs requiring Ring-LWE:** `GAUSSIAN`

**Sources:**

* [src/core/include/lattice/constants-lattice.h

46](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h#L46-L46)
* [src/pke/include/README.md L27-L31](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L27-L31)

---

## Implementation Details

### Generator Initialization

The discrete Gaussian generator and ternary uniform generator are initialized during crypto parameter creation:

```mermaid
flowchart TD

CreateParams["CryptoParameters Creation"]
InitDgg["Initialize DggTypewith standard deviation"]
StoreDistribution["Store SecretKeyDist enum"]
ParamsReady["CryptoParameters Ready"]
KeyGen["KeyGen() called"]
GetDist["GetSecretKeyDist()"]
SelectGen["Select dgg or tugbased on distribution"]
GenKey["Generate secret key s"]

    CreateParams --> InitDgg
    CreateParams --> StoreDistribution
    InitDgg --> ParamsReady
    StoreDistribution --> ParamsReady
    ParamsReady --> KeyGen
    KeyGen --> GetDist
    GetDist --> SelectGen
    SelectGen --> GenKey
```

The `TugType` generator doesn't require explicit initialization and is instantiated on-the-fly when needed. The `DggType` generator is pre-configured with the system's standard deviation.

**Sources:**

* [src/pke/lib/schemebase/base-pke.cpp L56-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp#L56-L74)

---

## Best Practices

### When to Use Each Distribution

1. **Use `UNIFORM_TERNARY` (default) when:**

* Standard operations are sufficient
* Bootstrapping is not required
* Compatibility with all schemes is needed
* No specific performance optimization is required
2. **Use `SPARSE_TERNARY` when:**

* Optimizing performance for non-bootstrap operations
* Memory efficiency is important
* Additional security margin is desired
3. **Use `SPARSE_ENCAPSULATED` when:**

* Implementing CKKS or BFV bootstrapping
* Optimizing bootstrapping performance
* Using the `FHE` feature extensively
4. **Use `GAUSSIAN` when:**

* Specific security proofs require Ring-LWE assumptions
* Theoretical research requiring standard distributions
* Compatibility with Ring-LWE-based protocols

### Performance Optimization

For applications heavily using bootstrapping (CKKS with `FHE` enabled):

```
CCParams<CryptoContextCKKSRNS> parameters;
parameters.SetSecretKeyDist(SPARSE_ENCAPSULATED);
parameters.SetMultiplicativeDepth(20);
auto cc = GenCryptoContext(parameters);
cc->Enable(FHE);
```

For applications with many rotations and sums but no bootstrapping:

```
CCParams<CryptoContextCKKSRNS> parameters;
parameters.SetSecretKeyDist(SPARSE_TERNARY);
parameters.SetMultiplicativeDepth(10);
auto cc = GenCryptoContext(parameters);
cc->Enable(LEVELEDSHE);
cc->Enable(ADVANCEDSHE);
```

**Sources:**

* [src/pke/include/README.md L27-L31](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L27-L31)
* [src/core/include/lattice/constants-lattice.h L48-L49](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h#L48-L49)