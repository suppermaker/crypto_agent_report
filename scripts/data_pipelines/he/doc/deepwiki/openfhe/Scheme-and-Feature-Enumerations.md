# Scheme and Feature Enumerations

> **Relevant source files**
> * [src/core/include/lattice/stdlatticeparms.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h)
> * [src/core/lib/lattice/stdlatticeparms.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp)
> * [src/core/lib/math/dftransform.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/math/dftransform.cpp)
> * [src/pke/include/constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h)
> * [src/pke/include/scheme/scheme-swch-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h)
> * [src/pke/lib/constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp)

## Purpose and Scope

This page documents the enumeration types that define which cryptographic schemes are available in OpenFHE and which features can be enabled for each scheme. These enumerations control the modular architecture of OpenFHE, where users explicitly enable features they need through the CryptoContext interface.

For technique-specific enumerations (scaling, key switching, encryption, multiplication), see [Technique Enumerations](/pfsongzw/openfhe-development/14.2-technique-enumerations). For security and operational mode enumerations, see [Security and Mode Enumerations](/pfsongzw/openfhe-development/14.3-security-and-mode-enumerations).

---

## PKESchemeFeature Enumeration

The `PKESchemeFeature` enum defines capabilities that can be independently enabled in a CryptoContext. Each feature corresponds to a set of operations that become available after enabling.

### Feature Values

| Feature | Description | Operations Enabled |
| --- | --- | --- |
| `PKE` | Basic public key encryption | `KeyGen`, `Encrypt`, `Decrypt` |
| `KEYSWITCH` | Key switching operations | `KeySwitchGen`, key switching internal operations |
| `PRE` | Proxy re-encryption | `ReKeyGen`, `ReEncrypt` (BGV only) |
| `LEVELEDSHE` | Leveled homomorphic operations | `EvalAdd`, `EvalSub`, `EvalMult`, `ModReduce`, `LevelReduce` |
| `ADVANCEDSHE` | Advanced homomorphic operations | `EvalRotate`, `EvalSum`, `EvalInnerProduct`, `EvalPoly` |
| `MULTIPARTY` | Threshold/multiparty protocols | `MultipartyKeyGen`, `MultipartyDecrypt`, threshold operations |
| `FHE` | Bootstrapping operations | `EvalBootstrap`, noise refresh |
| `SCHEMESWITCH` | Scheme switching between CKKS and FHEW | `EvalCKKStoFHEW`, `EvalFHEWtoCKKS` |

### Feature Dependencies

```mermaid
flowchart TD

PKE["PKE(Basic encryption)"]
KEYSWITCH["KEYSWITCH(Key switching)"]
LEVELEDSHE["LEVELEDSHE(Homomorphic ops)"]
ADVANCEDSHE["ADVANCEDSHE(Rotations, sums)"]
MULTIPARTY["MULTIPARTY(Threshold)"]
FHE["FHE(Bootstrapping)"]
PRE["PRE(Proxy re-encryption)"]
SCHEMESWITCH["SCHEMESWITCH(CKKS-FHEW)"]

    PKE --> LEVELEDSHE
    KEYSWITCH --> LEVELEDSHE
    LEVELEDSHE --> ADVANCEDSHE
    LEVELEDSHE --> MULTIPARTY
    LEVELEDSHE --> FHE
    KEYSWITCH --> PRE
    PKE --> PRE
    FHE --> SCHEMESWITCH
    ADVANCEDSHE --> SCHEMESWITCH
```

### Implementation and Usage

The `PKESchemeFeature` enum is used throughout the CryptoContext enable flow:

```mermaid
flowchart TD

User["User Code"]
Enable["CryptoContext::Enable(feature)"]
Check["Featurealready enabled?"]
GetAlgo["GetScheme()->Enable(feature, params)"]
Return["Return"]
EnableImpl["Scheme-specific Enable implementation"]
Store["Store in m_algorithmFeatures map"]
PKEImpl["Enable PKE:Create PKEBase instance"]
KEYSWITCHImpl["Enable KEYSWITCH:Create KeySwitchBase instance"]
LEVELEDSHEImpl["Enable LEVELEDSHE:Create LeveledSHEBase instance"]

    User --> Enable
    Enable --> Check
    Check --> GetAlgo
    Check --> Return
    GetAlgo --> EnableImpl
    EnableImpl --> Store
    Store --> Return
    EnableImpl --> PKEImpl
    EnableImpl --> KEYSWITCHImpl
    EnableImpl --> LEVELEDSHEImpl
```

Features are enabled via `CryptoContext::Enable()` which delegates to the underlying scheme implementation. Each scheme (CKKS, BFV, BGV) provides feature-specific algorithm implementations.

**Sources:** [src/pke/lib/constants-impl.cpp L40-L71](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L40-L71)

---

## Plaintext Encoding Types

The `PlaintextEncodings` enum specifies how data is encoded into plaintexts before encryption.

### Encoding Values

| Encoding | Description | Used By | Data Layout |
| --- | --- | --- | --- |
| `PACKED_ENCODING` | Batched integer encoding | BFV, BGV | Integers packed into polynomial slots |
| `COEF_PACKED_ENCODING` | Coefficient-based encoding | BFV, BGV | Direct coefficient representation |
| `CKKS_PACKED_ENCODING` | Complex/real number encoding | CKKS | Complex numbers via FFT transform |
| `STRING_ENCODING` | Character string encoding | Legacy | ASCII characters to integers |
| `INVALID_ENCODING` | Error/uninitialized state | N/A | N/A |

### Encoding Selection by Scheme

```mermaid
flowchart TD

subgraph Encoding_Properties ["Encoding Properties"]
end

subgraph Scheme_to_Encoding_Mapping ["Scheme to Encoding Mapping"]
end

CKKS["CKKS Scheme"]
CKKSEnc["CKKS_PACKED_ENCODINGFFT-based transformComplex/Real numbers"]
BFV["BFV Scheme"]
PackedEnc["PACKED_ENCODINGBatch slotsIntegers mod t"]
BGV["BGV Scheme"]
CoefEnc["COEF_PACKED_ENCODINGCoefficient formLower overhead"]
CKKSProps["• Approximate arithmetic• Scaling factor management• FFT forward/inverse"]
PackedProps["• Exact arithmetic• SIMD parallelism• CRT batching"]
CoefProps["• Direct polynomial• No batching• Lower latency"]

    CKKS --> CKKSEnc
    BFV --> PackedEnc
    BGV --> PackedEnc
    BFV --> CoefEnc
    BGV --> CoefEnc
    CKKSEnc --> CKKSProps
    PackedEnc --> PackedProps
    CoefEnc --> CoefProps
```

### Encoding Factory Pattern

The MakePlaintext factory method creates appropriate Plaintext objects based on encoding type:

* `MakePlaintext(PACKED_ENCODING, ...)` → Creates integer-batched plaintext
* `MakePlaintext(CKKS_PACKED_ENCODING, ...)` → Creates complex/real number plaintext with scaling
* Encoding type is stored in Plaintext object and used by Encrypt/Decrypt operations

**Sources:** [src/pke/lib/constants-impl.cpp L434-L454](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L434-L454)

---

## CKKS Data Type Specification

The `CKKSDataType` enum specifies whether CKKS operates on real or complex numbers.

### Data Type Values

| Type | Description | Slots Used | Conjugate Symmetry |
| --- | --- | --- | --- |
| `REAL` | Real numbers only | Half of ring dimension | Enforced (conjugate pairs) |
| `COMPLEX` | Complex numbers | Full ring dimension | Not enforced |

### Impact on Operations

```mermaid
flowchart TD

subgraph COMPLEX_Mode ["COMPLEX Mode"]
end

subgraph REAL_Mode ["REAL Mode"]
end

ComplexInput["Complex Vector[c0, c1, ..., cn]"]
ComplexEncode["Direct Encoding[c0, c1, ..., cn]"]
ComplexFFT["FFT Transform"]
ComplexCT["Ciphertextn slots"]
RealInput["Real Vector[r0, r1, ..., rn]"]
RealEncode["Enforce Conjugate Symmetry[r0, r1, ..., rn, r̄n, ..., r̄1]"]
RealFFT["FFT Transform"]
RealCT["Ciphertextn/2 slots"]

    ComplexInput --> ComplexEncode
    ComplexEncode --> ComplexFFT
    ComplexFFT --> ComplexCT
    RealInput --> RealEncode
    RealEncode --> RealFFT
    RealFFT --> RealCT
```

**Implications:**

* `REAL` mode: Uses N/2 slots where N is ring dimension, automatically maintains conjugate symmetry
* `COMPLEX` mode: Uses N slots, supports arbitrary complex arithmetic without restrictions
* Both modes use identical encryption/decryption algorithms, difference is in encoding layer

**Sources:** [src/pke/lib/constants-impl.cpp L493-L529](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L493-L529)

---

## Compression Level

The `COMPRESSION_LEVEL` enum controls ciphertext compression for storage and transmission.

### Compression Values

| Level | Description | Size | Computation Cost |
| --- | --- | --- | --- |
| `COMPACT` | Maximum compression | Smallest | High (requires relinearization) |
| `SLACK` | Minimal compression | Larger | Low (direct use) |

### Compression Trade-offs

```mermaid
flowchart TD

CT["Ciphertext(c0, c1, c2)"]
Decision["CompressionLevel?"]
Compress["Compress to 2 elements(c0, c1)"]
Keep["Keep all elements(c0, c1, c2)"]
CompactStore["Smaller storageFaster transmission"]
CompactUse["Requires relinearizationbefore operations"]
SlackStore["Larger storageSlower transmission"]
SlackUse["Direct operationsNo decompression"]
Relin["EvalMult requiresdecompression first"]
Direct["EvalMult worksimmediately"]

    CT --> Decision
    Decision --> Compress
    Decision --> Keep
    Compress --> CompactStore
    Compress --> CompactUse
    Keep --> SlackStore
    Keep --> SlackUse
    CompactUse --> Relin
    SlackUse --> Direct
```

**Usage Context:**

* Used in serialization when transmitting ciphertexts over network
* `COMPACT` reduces bandwidth at cost of additional computation on receiver side
* `SLACK` optimizes for computational efficiency over bandwidth

**Sources:** [src/pke/lib/constants-impl.cpp L456-L491](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L456-L491)

---

## Scheme Feature Compatibility Matrix

Different PKE schemes support different feature sets. This matrix shows which features are available for each scheme.

### Feature Availability by Scheme

| Feature | CKKS | BFV | BGV | BinFHE |
| --- | --- | --- | --- | --- |
| PKE | ✓ | ✓ | ✓ | ✓ |
| KEYSWITCH | ✓ | ✓ | ✓ | N/A |
| PRE | ✗ | ✗ | ✓ | ✗ |
| LEVELEDSHE | ✓ | ✓ | ✓ | N/A |
| ADVANCEDSHE | ✓ | ✓ | ✓ | N/A |
| MULTIPARTY | ✓ | ✓ | ✓ | ✗ |
| FHE | ✓ (Full bootstrapping) | ✗ | ✗ | ✓ (Gate bootstrapping) |
| SCHEMESWITCH | ✓ (with FHEW) | ✗ | ✗ | ✓ (with CKKS) |

### Notable Feature Restrictions

```mermaid
flowchart TD

subgraph SchemeSpecific_Features ["Scheme-Specific Features"]
end

BGV["BGV"]
PRE["PRE SupportOnly in BGVReKeyGen/ReEncrypt"]
CKKS["CKKS"]
Boot["Full BootstrappingEvalBootstrapNoise refresh"]
Switch["Scheme SwitchingTo/from FHEWHybrid computations"]
BinFHE["BinFHE"]
GateBoot["Gate BootstrappingAfter each gateGINX/AP/LMKCDEY"]
AllPKE["All PKE Schemes(CKKS, BFV, BGV)"]
Leveled["LEVELEDSHEDepth-limited ops"]
Advanced["ADVANCEDSHERotations, sums"]
Multi["MULTIPARTYThreshold protocols"]

    BGV --> PRE
    CKKS --> Boot
    CKKS --> Switch
    BinFHE --> GateBoot
    BinFHE --> Switch
    AllPKE --> Leveled
    AllPKE --> Advanced
    AllPKE --> Multi
```

**Key Differences:**

* **PRE (Proxy Re-Encryption):** Exclusive to BGV scheme, enables ciphertext re-encryption under different keys
* **FHE (Bootstrapping):** CKKS provides full bootstrapping for noise refresh; BinFHE provides gate-level bootstrapping
* **SCHEMESWITCH:** Only between CKKS and FHEW (BinFHE context), enables hybrid arithmetic/Boolean computation
* **MULTIPARTY:** Supported by all PKE schemes (CKKS/BFV/BGV) but not BinFHE

**Sources:** [src/pke/lib/constants-impl.cpp L40-L71](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L40-L71)

 high-level architecture diagrams

---

## Helper Functions and String Conversion

OpenFHE provides utility functions for converting between enum values and strings, useful for configuration files and serialization.

### Conversion Functions

Each enumeration type has associated helper functions defined in [src/pke/include/constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h)

:

```
std::ostream& operator<<(std::ostream& s, PKESchemeFeature f);
```

These stream operators enable printing enum values as human-readable strings:

* `PKE` → "PKE"
* `KEYSWITCH` → "KEYSWITCH"
* `LEVELEDSHE` → "LEVELEDSHE"
* etc.

### Implementation Pattern

All enum types follow a consistent implementation pattern in [src/pke/lib/constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp)

:

1. **Stream Output Operator:** Switch statement mapping enum values to strings
2. **String to Enum Converter:** String comparison returning enum value or throwing exception
3. **Integer to Enum Converter:** Static cast with validation

Example structure:

```
std::ostream& operator<<(std::ostream& s, PKESchemeFeature f) {
    switch (f) {
        case PKE: s << "PKE"; break;
        case KEYSWITCH: s << "KEYSWITCH"; break;
        // ... additional cases
        default: s << "UNKNOWN"; break;
    }
    return s;
}
```

**Sources:** [src/pke/include/constants.h L44-L89](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L44-L89)

 [src/pke/lib/constants-impl.cpp L40-L71](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L40-L71)

---

## Usage Examples in Context Creation

Features are typically enabled during or immediately after CryptoContext creation:

```mermaid
sequenceDiagram
  participant User
  participant CCParams
  participant GenContext
  participant CC

  User->CCParams: Create params object
  User->GenContext: GenCryptoContext(params)
  GenContext->CC: Create CryptoContextImpl
  GenContext-->User: Return CryptoContext
  User->CC: Enable(PKE)
  User->CC: Initialize PKE algorithms
  User->CC: Enable(KEYSWITCH)
  User->CC: Initialize key switching
  Note over CC: Features enabled incrementally
```

**Workflow:**

1. Create CCParams with scheme-specific parameters
2. Generate CryptoContext via `GenCryptoContext()`
3. Enable required features explicitly via `Enable(feature)`
4. Each `Enable()` call instantiates corresponding algorithm objects
5. Operations check that required features are enabled before executing

**Design Rationale:**

* **Modularity:** Users only pay for features they use
* **Explicit Control:** Clear visibility into which capabilities are active
* **Dependency Management:** System enforces feature dependencies (e.g., LEVELEDSHE requires PKE and KEYSWITCH)
* **Scheme Compatibility:** Enable calls validate feature availability for active scheme

**Sources:** High-level architecture diagrams (Diagram 2: CryptoContext as Central Orchestrator)