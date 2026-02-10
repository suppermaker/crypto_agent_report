# System Architecture

> **Relevant source files**
> * [src/core/include/lattice/hal/default/ildcrtparams.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h)
> * [src/core/include/lattice/hal/default/ilparams.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h)
> * [src/pke/include/cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/schemebase/base-advancedshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-advancedshe.h)
> * [src/pke/include/schemebase/base-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h)
> * [src/pke/include/schemebase/base-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h)
> * [src/pke/include/schemebase/base-scheme.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h)
> * [src/pke/include/schemerns/rns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h)
> * [src/pke/lib/cryptocontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp)
> * [src/pke/lib/schemebase/base-advancedshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp)
> * [src/pke/lib/schemebase/base-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp)
> * [src/pke/lib/schemebase/base-scheme.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-scheme.cpp)

## Purpose and Scope

This document describes the high-level architecture of OpenFHE, explaining how the major components fit together to provide homomorphic encryption functionality. It covers the central role of `CryptoContextImpl`, the scheme abstraction hierarchy, parameter management, and the relationship between PKE-based schemes and Boolean FHE operations.

For detailed information about creating and configuring contexts, see [Context Creation and Configuration](/pfsongzw/openfhe-development/2.1-context-creation-and-configuration). For scheme-specific implementation details, see [CKKS Scheme](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic), [BFV Scheme](/pfsongzw/openfhe-development/5-bfv-scheme-exact-integer-arithmetic), and [BGV Scheme](/pfsongzw/openfhe-development/6-bgv-scheme-exact-integers-with-pre).

---

## Core Architectural Components

OpenFHE is organized around a facade pattern where `CryptoContextImpl` serves as the primary interface, delegating operations to underlying scheme implementations and managing shared resources like evaluation keys.

### Component Overview Diagram

```mermaid
flowchart TD

subgraph Boolean_FHE_System ["Boolean FHE System"]
end

subgraph Operational_Modules ["Operational Modules"]
end

subgraph PKE_Scheme_Implementations ["PKE Scheme Implementations"]
end

subgraph Abstraction_Layer ["Abstraction Layer"]
end

subgraph Central_Facade ["Central Facade"]
end

User["User Application"]
CC["CryptoContextImpl<Element>(cryptocontext.h)"]
KeyCache["Static Global Key Cachess_evalMultKeyMaps_evalAutomorphismKeyMap"]
SchemeBase["SchemeBase<Element>(base-scheme.h)"]
CryptoParams["CryptoParametersRNS(rns-cryptoparameters.h)"]
CKKS["CKKSRNS(ckksrns-scheme.h)"]
BFV["BFVRNS(bfvrns-scheme.h)"]
BGV["BGVRNS(bgvrns-scheme.h)"]
PKE["PKEBaseKeyGen, Encrypt, Decrypt"]
LeveledSHE["LeveledSHEBaseAdd, Mult, ModReduce"]
AdvancedSHE["AdvancedSHEBaseEvalSum, Rotation, Poly"]
KeySwitch["KeySwitchBaseBV, HYBRID techniques"]
Multiparty["MultipartyBaseThreshold operations"]
PRE["PREBaseProxy re-encryption"]
BinFHE["BinFHEContext(binfhecontext.h)"]
Gates["Boolean GatesAND, OR, XOR"]

    User --> CC
    CC --> SchemeBase
    CC --> CryptoParams
    CC --> KeyCache
    CC --> BinFHE
    SchemeBase --> CKKS
    SchemeBase --> BFV
    SchemeBase --> BGV
    SchemeBase --> PKE
    SchemeBase --> LeveledSHE
    SchemeBase --> AdvancedSHE
    SchemeBase --> KeySwitch
    SchemeBase --> Multiparty
    SchemeBase --> PRE
    BinFHE --> Gates
```

**Sources:**

* [src/pke/include/cryptocontext.h L72-L85](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L72-L85)
* [src/pke/include/schemebase/base-scheme.h L72-L83](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L72-L83)
* [src/pke/include/schemerns/rns-cryptoparameters.h L57-L58](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L57-L58)

---

## CryptoContextImpl: The Central Orchestrator

The `CryptoContextImpl<Element>` class is the main entry point for all cryptographic operations in OpenFHE. It acts as a facade that provides a unified API while delegating actual operations to scheme-specific implementations.

### CryptoContextImpl Structure

```mermaid
flowchart TD

subgraph Public_API_Methods ["Public API Methods"]
end

subgraph Static_Key_Storage ["Static Key Storage"]
end

subgraph Core_Members ["Core Members"]
end

CC["CryptoContextImpl<Element>"]
Params["m_paramsstd::shared_ptr<CryptoParametersBase>"]
Scheme["m_schemestd::shared_ptr<SchemeBase>"]
SchemeId["m_schemeIdSCHEME enum"]
KeyGenLevel["m_keyGenLeveluint32_t"]
MultKeyMap["s_evalMultKeyMapmap<string, vector<EvalKey>>"]
AutoKeyMap["s_evalAutomorphismKeyMapmap<string, map<uint32_t, EvalKey>>"]
KeyGen["KeyGen()Generate keypair"]
Encrypt["Encrypt()Plaintext to ciphertext"]
Decrypt["Decrypt()Ciphertext to plaintext"]
EvalAdd["EvalAdd()Homomorphic addition"]
EvalMult["EvalMult()Homomorphic multiplication"]
EvalRotate["EvalRotate()Cyclic rotation"]
EvalSum["EvalSum()Aggregation"]

    CC --> Params
    CC --> Scheme
    CC --> SchemeId
    CC --> KeyGenLevel
    CC --> MultKeyMap
    CC --> AutoKeyMap
    CC --> KeyGen
    CC --> Encrypt
    CC --> Decrypt
    CC --> EvalAdd
    CC --> EvalMult
    CC --> EvalRotate
    CC --> EvalSum
```

The `CryptoContextImpl` maintains:

* A pointer to `CryptoParametersBase` containing scheme parameters (ring dimension, moduli, security level, etc.)
* A pointer to `SchemeBase` that handles actual cryptographic operations
* A `SCHEME` enum identifier (CKKSRNS_SCHEME, BFVRNS_SCHEME, or BGVRNS_SCHEME)
* **Static global key caches** indexed by key tag strings, allowing key reuse across multiple contexts

**Key Delegation Pattern:**

All operations in `CryptoContextImpl` follow a delegation pattern:

1. Validate inputs (via `TypeCheck`, `ValidateKey`, `ValidateCiphertext`)
2. Retrieve evaluation keys from static caches if needed
3. Delegate to `m_scheme->Operation(...)`
4. Return result to user

**Sources:**

* [src/pke/include/cryptocontext.h L259-L271](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L259-L271)
* [src/pke/lib/cryptocontext.cpp L46-L49](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L46-L49)

---

## Scheme Hierarchy and Polymorphism

OpenFHE uses a polymorphic scheme hierarchy to support multiple FHE schemes with a common interface. The `SchemeBase` class defines the abstract interface, while concrete implementations provide scheme-specific logic.

### Scheme Class Hierarchy

```mermaid
flowchart TD

subgraph Concrete_PKE_Schemes ["Concrete PKE Schemes"]
end

subgraph RNS_Scheme_Layer ["RNS Scheme Layer"]
end

subgraph Capability_Interfaces ["Capability Interfaces"]
end

SchemeBase["SchemeBase<Element>(base-scheme.h)"]
PKE["m_PKE: PKEBase"]
KeySwitch["m_KeySwitch: KeySwitchBase"]
LeveledSHE["m_LeveledSHE: LeveledSHEBase"]
AdvancedSHE["m_AdvancedSHE: AdvancedSHEBase"]
Multiparty["m_Multiparty: MultipartyBase"]
PRE["m_PRE: PREBase"]
FHE["m_FHE: FHEBase"]
SchemeSwitch["m_SchemeSwitch: SchemeSwitchBase"]
SchemeRNS["SchemeRNS(rns-scheme.h)"]
CKKSRNS["CKKSRNSApproximate arithmeticComplex/real numbers"]
BFVRNS["BFVRNSExact arithmeticIntegers mod t"]
BGVRNS["BGVRNSExact arithmetic + PREIntegers mod t"]

    SchemeBase --> PKE
    SchemeBase --> KeySwitch
    SchemeBase --> LeveledSHE
    SchemeBase --> AdvancedSHE
    SchemeBase --> Multiparty
    SchemeBase --> PRE
    SchemeBase --> FHE
    SchemeBase --> SchemeSwitch
    SchemeBase --> SchemeRNS
    SchemeRNS --> CKKSRNS
    SchemeRNS --> BFVRNS
    SchemeRNS --> BGVRNS
```

### Feature Enablement Pattern

Each scheme capability is enabled through the `Enable(PKESchemeFeature)` method. Features are stored as member pointers that are null until explicitly enabled:

* `PKE`: Basic public-key encryption operations
* `KEYSWITCH`: Key switching for relinearization and rotation
* `LEVELEDSHE`: Homomorphic addition, subtraction, multiplication
* `ADVANCEDSHE`: Rotations, summations, polynomial evaluation
* `MULTIPARTY`: Threshold FHE operations
* `PRE`: Proxy re-encryption
* `FHE`: Bootstrapping operations
* `SCHEMESWITCH`: CKKS-to-FHEW scheme switching

This design allows fine-grained control over which capabilities are included, reducing overhead for applications that don't need all features.

**Sources:**

* [src/pke/include/schemebase/base-scheme.h L97-L134](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L97-L134)
* [src/pke/lib/schemebase/base-scheme.cpp L32-L55](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-scheme.cpp#L32-L55)

---

## Parameter System Architecture

The parameter system uses a three-tier hierarchy: base parameters, RLWE-specific parameters, and scheme-specific parameters.

### Parameter Class Hierarchy

```mermaid
flowchart TD

subgraph Core_Parameter_Data ["Core Parameter Data"]
end

subgraph SchemeSpecific_Parameters ["Scheme-Specific Parameters"]
end

Base["CryptoParametersBase<Element>(base-cryptoparameters.h)"]
RLWE["CryptoParametersRLWE<Element>(rlwe-cryptoparameters.h)"]
RNS["CryptoParametersRNS(rns-cryptoparameters.h)"]
CKKSParams["CryptoParametersCKKSRNS(ckksrns-cryptoparameters.h)"]
BFVParams["CryptoParametersBFVRNS(bfvrns-cryptoparameters.h)"]
BGVParams["CryptoParametersBGVRNS(bgvrns-cryptoparameters.h)"]
ElementParams["m_paramsILDCRTParams<BigInteger>RNS tower structure"]
EncodingParams["m_encodingParamsPlaintext modulus, batch size"]
SecurityParams["Security parametersstdLevel, distributionParameter"]
NoiseParams["Noise managementnoiseScale, noiseEstimate"]

    Base --> RLWE
    RLWE --> RNS
    RNS --> CKKSParams
    RNS --> BFVParams
    RNS --> BGVParams
    Base --> ElementParams
    Base --> EncodingParams
    RLWE --> SecurityParams
    RLWE --> NoiseParams
```

### Key Parameter Components

**ILDCRTParams (Double-CRT Parameters):**

The `ILDCRTParams<BigInteger>` class stores the RNS (Residue Number System) representation parameters:

* Ring dimension (must be a power of 2)
* Cyclotomic order (2 × ring dimension)
* Vector of component moduli `{q0, q1, ..., qn}` forming the modulus chain Q
* Root of unity for each modulus
* Precomputed CRT tables for performance

This structure enables the double-CRT representation where polynomials modulo Q are represented as vectors of polynomials modulo each qi, allowing efficient operations.

**CryptoParametersRNS:**

Extends RLWE parameters with RNS-specific features:

* Key switching technique (`KeySwitchTechnique`: BV or HYBRID)
* Scaling technique (`ScalingTechnique`: FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, etc.)
* Encryption technique (`EncryptionTechnique`: STANDARD or EXTENDED)
* Multiplication technique (`MultiplicationTechnique`: HPS, BEHZ, HPSPOVERQ, HPSPOVERQLEVELED)
* Precomputed tables for modulus reduction, key switching, and scaling

**Scheme-Specific Parameters:**

Each scheme adds its own specializations:

* **CKKS**: Scaling factor management, composite degree for bootstrapping
* **BFV**: Plaintext modulus constraints, multiplication technique selection
* **BGV**: PRE mode configuration, noise flooding parameters for HRA security

**Sources:**

* [src/pke/include/schemebase/base-cryptoparameters.h L52-L63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h#L52-L63)
* [src/pke/include/schemebase/rlwe-cryptoparameters.h L56-L57](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L56-L57)
* [src/pke/include/schemerns/rns-cryptoparameters.h L57-L120](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L57-L120)
* [src/core/include/lattice/hal/default/ildcrtparams.h L69-L75](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L69-L75)

---

## Context Creation and Parameter Flow

The creation of a `CryptoContext` follows a structured flow from user parameters to a fully configured context ready for operations.

### Context Generation Flow

```mermaid
flowchart TD

subgraph Context_Creation ["Context Creation"]
end

subgraph Scheme_Instantiation ["Scheme Instantiation"]
end

subgraph Parameter_Generation ["Parameter Generation"]
end

subgraph Parameter_Validation ["Parameter Validation"]
end

subgraph Context_Generation_Function ["Context Generation Function"]
end

subgraph Parameter_Configuration ["Parameter Configuration"]
end

User["User Code"]
CCParams["CCParams<CryptoContextCKKSRNS>CCParams<CryptoContextBFVRNS>CCParams<CryptoContextBGVRNS>"]
SetParams["Set parameters:- multiplicativeDepth- scalingModSize- batchSize- securityLevel- ringDim"]
GenContext["GenCryptoContext(parameters)(gen-cryptocontext.h)"]
Dispatch["Dispatch to scheme-specific:genCryptoContextCKKSRNSInternal()genCryptoContextBFVRNSInternal()genCryptoContextBGVRNSInternal()"]
Validate["validateParametersForCryptocontext()(gencryptocontextparamsvalidation.cpp)"]
Checks["Check constraints:- Ring dim power of 2- Security requirements- Scheme compatibility"]
ParamGen["scheme->ParamsGen*RNS()ComputeModuliComputeNoiseEstimates"]
CreateParams["Create CryptoParameters*RNSILDCRTParamsEncodingParams"]
PrecomputeTables["PrecomputeCRTTables()Performance optimization"]
CreateScheme["Instantiate scheme:std::make_shared<CKKSRNS>()std::make_shared<BFVRNS>()std::make_shared<BGVRNS>()"]
CreateContext["Create CryptoContextImplWith params and scheme"]
SetSchemeId["Set scheme identifierCKKSRNS_SCHEMEBFVRNS_SCHEMEBGVRNS_SCHEME"]
EnableFeatures["Enable features:cc->Enable(PKE | LEVELEDSHE)"]

    User --> CCParams
    CCParams --> SetParams
    SetParams --> GenContext
    GenContext --> Dispatch
    Dispatch --> Validate
    Validate --> Checks
    Checks --> ParamGen
    ParamGen --> CreateParams
    CreateParams --> PrecomputeTables
    PrecomputeTables --> CreateScheme
    CreateScheme --> CreateContext
    CreateContext --> SetSchemeId
    SetSchemeId --> EnableFeatures
    EnableFeatures --> User
```

### Parameter Validation

The `validateParametersForCryptocontext()` function performs comprehensive validation:

* Ring dimension must be a power of 2
* Multiplicative depth must be feasible for the security level
* Scheme-specific constraints (e.g., BGV's NOISE_FLOODING_HRA requires FIXEDMANUAL scaling)
* Batch size must not exceed ring dimension / 2

**Sources:**

* [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L54-L148](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L54-L148)
* [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h L53-L106](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h#L53-L106)
* [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L52-L109](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L52-L109)

---

## Operational Flow: From User Code to Execution

A typical homomorphic operation flows through multiple layers of the architecture.

### Example: Homomorphic Multiplication Flow

```mermaid
flowchart TD

subgraph Element_Operations ["Element Operations"]
end

subgraph SchemeSpecific_Layer ["Scheme-Specific Layer"]
end

subgraph LeveledSHEBase_Layer ["LeveledSHEBase Layer"]
end

subgraph SchemeBase_Layer ["SchemeBase Layer"]
end

subgraph CryptoContextImpl_Layer ["CryptoContextImpl Layer"]
end

UserCode["User: result = cc->EvalMult(ct1, ct2)"]
ValidateInputs["TypeCheck(ct1, ct2)Verify same context, key tag, encoding"]
GetEvalKey["GetEvalMultKeyVector(keyTag)From s_evalMultKeyMap"]
DelegateToScheme["GetScheme()->EvalMult(ct1, ct2, evalKey)"]
VerifyEnabled["VerifyLeveledSHEEnabled()"]
CallLeveledSHE["m_LeveledSHE->EvalMult(ct1, ct2, evalKey)"]
EvalMultCore["EvalMult(ct1, ct2)Tensor product c0c0', c0c1'+c1c0', c1c1'"]
SetFormat["Set elements to EVALUATION format"]
KeySwitchCore["KeySwitchCore(c2, evalKey)Reduce depth-3 to depth-2"]
Combine["Add key-switched result to c0, c1"]
SchemeEvalMult["Scheme-specific multiplicationHandle scaling, level adjustment"]
ModReduce["ModReduceInternal()Drop tower, rescale (CKKS)"]
DCRTPolyMult["DCRTPoly multiplicationComponent-wise modular arithmetic"]

    UserCode --> ValidateInputs
    ValidateInputs --> GetEvalKey
    GetEvalKey --> DelegateToScheme
    DelegateToScheme --> VerifyEnabled
    VerifyEnabled --> CallLeveledSHE
    CallLeveledSHE --> EvalMultCore
    EvalMultCore --> SetFormat
    SetFormat --> KeySwitchCore
    KeySwitchCore --> Combine
    Combine --> SchemeEvalMult
    SchemeEvalMult --> ModReduce
    ModReduce --> DCRTPolyMult
    DCRTPolyMult --> UserCode
```

### Key Management and Caching

The static key caches are critical for performance:

* `s_evalMultKeyMap`: Maps key tags to relinearization keys
* `s_evalAutomorphismKeyMap`: Maps key tags to rotation/automorphism keys indexed by rotation amount

Keys are generated once with `EvalMultKeyGen()` or `EvalAutomorphismKeyGen()` and stored globally. Multiple contexts with the same key tag can share keys, enabling serialization and distributed computation scenarios.

**Sources:**

* [src/pke/lib/cryptocontext.cpp L70-L87](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L70-L87)
* [src/pke/lib/schemebase/base-leveledshe.cpp L182-L199](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L182-L199)

---

## Dual Architecture: PKE Schemes vs Boolean FHE

OpenFHE provides two parallel systems for different use cases:

### PKE-Based Schemes vs BinFHE

```mermaid
flowchart TD

subgraph Scheme_Switching_Bridge ["Scheme Switching Bridge"]
end

subgraph Boolean_FHE_BitLevel_Operations ["Boolean FHE (Bit-Level Operations)"]
end

subgraph PKE_Schemes_PackedSIMD_Operations ["PKE Schemes (Packed/SIMD Operations)"]
end

PKEContext["CryptoContextImplMain homomorphic encryption"]
PKESchemes["CKKS, BFV, BGV"]
PKEData["Data: Vectors of numbersPacked into polynomial slots"]
PKEOps["Operations: ArithmeticAdd, Mult, Rotate, Sum"]
PKEParams["Parameters: Ring dimension,modulus chain, scaling"]
BinContext["BinFHEContext(binfhecontext.h)"]
BinSchemes["FHEW, GINX, AP, LMKCDEY"]
BinData["Data: Individual bitsEncrypted separately"]
BinOps["Operations: Boolean gatesAND, OR, XOR, NAND"]
BinParams["Parameters: 43 predefined setsTOY to STD256Q"]
CKKS2FHEW["EvalCKKStoFHEW()Transform from SIMD to bitwise"]
FHEW2CKKS["EvalFHEWtoCKKS()Transform from bitwise to SIMD"]
ApplicationLogic["Application Logic"]

    PKEContext --> PKESchemes
    PKESchemes --> PKEData
    PKEData --> PKEOps
    PKEContext --> PKEParams
    BinContext --> BinSchemes
    BinSchemes --> BinData
    BinData --> BinOps
    BinContext --> BinParams
    PKEOps --> CKKS2FHEW
    CKKS2FHEW --> BinOps
    BinOps --> FHEW2CKKS
    FHEW2CKKS --> PKEOps
    ApplicationLogic --> PKEContext
    ApplicationLogic --> BinContext
```

**PKE Schemes:**

* Encrypt vectors of numbers into polynomial coefficients (packed encoding)
* Operate on all slots in parallel (SIMD operations)
* Suitable for numerical computations, machine learning, data analytics
* Examples: Vector addition, matrix operations, polynomial evaluation

**BinFHE:**

* Encrypts individual bits (binary representation)
* Evaluates Boolean circuits gate-by-gate
* Suitable for control flow, comparison operations, Boolean logic
* Examples: If-then-else, sorting, comparison predicates

**Scheme Switching:**

* Allows hybrid computations combining both paradigms
* CKKS→FHEW: Extract bits from approximate values for comparison or thresholding
* FHEW→CKKS: Integrate Boolean circuit results back into arithmetic computations

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp L36-L88](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp#L36-L88)

---

## Component Interaction: Complete Operation Example

The following diagram shows how all components interact during a typical sequence of operations.

### Complete Workflow: Key Generation to Evaluation

```mermaid
sequenceDiagram
  participant User
  participant CC
  participant Scheme
  participant PKE
  participant LeveledSHE
  participant KeyCache

  User->CC: GenCryptoContext(params)
  CC-->User: Return context
  User->CC: KeyGen()
  CC->Scheme: KeyGen(cc, makeSparse)
  Scheme->PKE: KeyGenInternal()
  PKE-->Scheme: Return KeyPair
  Scheme-->CC: Return KeyPair
  CC-->User: Return KeyPair(pk, sk)
  User->CC: EvalMultKeyGen(sk)
  CC->Scheme: EvalMultKeyGen(sk)
  Scheme->LeveledSHE: EvalMultKeyGen(sk)
  LeveledSHE-->Scheme: Return EvalKey
  Scheme-->CC: Return EvalKey
  CC->KeyCache: Insert into s_evalMultKeyMap[keyTag]
  User->CC: Encrypt(plaintext, pk)
  CC->Scheme: Encrypt(element, pk)
  Scheme->PKE: Encrypt()
  PKE-->Scheme: Return Ciphertext
  Scheme-->CC: Return Ciphertext
  CC-->User: Return ct1
  User->CC: EvalMult(ct1, ct2)
  CC->KeyCache: TypeCheck(ct1, ct2)
  KeyCache-->CC: GetEvalMultKeyVector(keyTag)
  CC->Scheme: Return evalKey
  Scheme->LeveledSHE: EvalMult(ct1, ct2, evalKey)
  LeveledSHE->Scheme: EvalMult()
  Scheme-->LeveledSHE: Tensor product
  LeveledSHE-->Scheme: KeySwitchCore(c2, evalKey)
  Scheme-->CC: Return key-switched result
  CC-->User: Return result ciphertext
  User->CC: Return result ciphertext
  CC->Scheme: Return result
  Scheme->PKE: Decrypt(result, sk)
  PKE-->Scheme: Decrypt(result, sk, plaintext)
  Scheme-->CC: Decrypt()
  CC-->User: Return DecryptResult
```

**Sources:**

* [src/pke/lib/cryptocontext.cpp L70-L87](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L70-L87)
* [src/pke/lib/schemebase/base-scheme.cpp L58-L77](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-scheme.cpp#L58-L77)
* [src/pke/lib/schemebase/base-leveledshe.cpp L136-L163](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L136-L163)

---

## Summary

The OpenFHE architecture is built around several key design principles:

1. **Facade Pattern**: `CryptoContextImpl` provides a unified, type-safe interface while delegating to scheme-specific implementations
2. **Scheme Polymorphism**: `SchemeBase` abstracts common operations, with scheme-specific implementations in CKKS, BFV, and BGV
3. **Modular Capabilities**: Features are enabled on-demand (PKE, LEVELEDSHE, ADVANCEDSHE, etc.) to minimize overhead
4. **Static Key Management**: Global key caches enable key sharing across contexts and serialization scenarios
5. **Dual Systems**: PKE schemes for packed SIMD operations, BinFHE for Boolean circuits, with scheme switching bridging them
6. **Parameter Hierarchy**: Three-tier parameter system (Base → RLWE → RNS → Scheme-specific) with comprehensive validation
7. **RNS Representation**: Double-CRT structure via `ILDCRTParams` enables efficient large-modulus polynomial operations

This architecture supports the library's goals of flexibility (multiple schemes), performance (RNS representation, key caching), and usability (unified API, parameter validation).

**Sources:**

* [src/pke/include/cryptocontext.h L72-L585](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L72-L585)
* [src/pke/include/schemebase/base-scheme.h L72-L920](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L72-L920)
* [src/pke/include/schemerns/rns-cryptoparameters.h L57-L186](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L57-L186)