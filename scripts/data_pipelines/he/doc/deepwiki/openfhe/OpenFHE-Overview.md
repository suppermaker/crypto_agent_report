# OpenFHE Overview

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/core/include/lattice/stdlatticeparms.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h)
> * [src/core/lib/lattice/stdlatticeparms.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp)
> * [src/core/lib/math/dftransform.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/math/dftransform.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
> * [src/pke/include/constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h)
> * [src/pke/include/cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h)
> * [src/pke/include/scheme/scheme-swch-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h)
> * [src/pke/include/schemebase/base-advancedshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-advancedshe.h)
> * [src/pke/include/schemebase/base-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h)
> * [src/pke/include/schemebase/base-scheme.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h)
> * [src/pke/lib/constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp)
> * [src/pke/lib/cryptocontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp)
> * [src/pke/lib/schemebase/base-advancedshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp)
> * [src/pke/lib/schemebase/base-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp)
> * [src/pke/lib/schemebase/base-scheme.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-scheme.cpp)

## Purpose and Scope

OpenFHE is an open-source lattice cryptography library that implements **Fully Homomorphic Encryption (FHE)** schemes. It enables computation on encrypted data without requiring decryption, supporting both **approximate arithmetic** (real/complex numbers via CKKS) and **exact arithmetic** (integers via BFV/BGV), as well as **Boolean circuit evaluation** (via BinFHE/FHEW).

This page provides a high-level overview of the OpenFHE architecture, core components, and basic usage patterns. For detailed information on specific subsystems:

* CryptoContext API and lifecycle: see [CryptoContext - The Central Orchestrator](/pfsongzw/openfhe-development/2-cryptocontext-the-central-orchestrator)
* Parameter configuration and validation: see [Parameter System](/pfsongzw/openfhe-development/3-parameter-system)
* Individual scheme details: [CKKS](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic), [BFV](/pfsongzw/openfhe-development/5-bfv-scheme-exact-integer-arithmetic), [BGV](/pfsongzw/openfhe-development/6-bgv-scheme-exact-integers-with-pre), [BinFHE](/pfsongzw/openfhe-development/7-binfhe-boolean-circuit-evaluation)
* Advanced operations: [Leveled Homomorphic Operations](/pfsongzw/openfhe-development/8-leveled-homomorphic-operations), [Advanced Homomorphic Operations](/pfsongzw/openfhe-development/9-advanced-homomorphic-operations)
* Security features: [Multiparty and Threshold FHE](/pfsongzw/openfhe-development/11-multiparty-and-threshold-fhe), [Noise Management and Security Modes](/pfsongzw/openfhe-development/12-noise-management-and-security-modes)

**Sources:** [src/pke/examples/README.md L1-L57](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L1-L57)

 [src/pke/include/cryptocontext.h L70-L84](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L70-L84)

---

## Core System Architecture

OpenFHE is organized around a central **CryptoContextImpl** class that orchestrates all cryptographic operations. The architecture consists of three main layers: a user-facing configuration layer, a central orchestration layer, and a scheme implementation layer.

### System Component Hierarchy

```mermaid
flowchart TD

subgraph Parameter_System ["Parameter System"]
end

subgraph Boolean_FHE_System ["Boolean FHE System"]
end

subgraph Scheme_Implementation_Layer ["Scheme Implementation Layer"]
end

subgraph Central_Orchestration_Layer ["Central Orchestration Layer"]
end

subgraph User_Configuration_Layer ["User Configuration Layer"]
end

User["User Application"]
CCParams["CCParams<Scheme>Parameter Objects"]
GenCC["GenCryptoContext()"]
CryptoContext["CryptoContextImplCentral Facade- m_params: CryptoParametersBase- m_scheme: SchemeBase- m_schemeId: SCHEME"]
Enable["Enable() Feature FlagsPKE | KEYSWITCH | LEVELEDSHEADVANCEDSHE | MULTIPARTYFHE | SCHEMESWITCH"]
KeyCache["Static Key Cachess_evalMultKeyMaps_evalAutomorphismKeyMap"]
SchemeBase["SchemeBasePolymorphic Interface- m_PKE- m_KeySwitch- m_LeveledSHE- m_AdvancedSHE- m_Multiparty- m_PRE- m_FHE"]
CKKS["CKKSRNSApproximate NumbersFFT-based Encoding"]
BFV["BFVRNSExact IntegersBEHZ/HPS/HPSPOVERQ"]
BGV["BGVRNSExact IntegersPRE Support"]
BinFHE["BinFHEContextBoolean GatesGINX/AP/LMKCDEY"]
CryptoParams["CryptoParametersRNS- ILDCRTParams- EncodingParams- Security Settings"]
ParamGen["Parameter GenerationcomputeRingDimension()computeModuli()computeNoiseEstimates()"]
Validation["validateParametersForCryptocontext()"]

    User --> CCParams
    CCParams --> GenCC
    GenCC --> Validation
    Validation --> ParamGen
    ParamGen --> CryptoParams
    CryptoParams --> CryptoContext
    CryptoContext --> SchemeBase
    CryptoContext --> Enable
    Enable --> KeyCache
    SchemeBase --> CKKS
    SchemeBase --> BFV
    SchemeBase --> BGV
    CCParams --> BinFHE
```

**Sources:** [src/pke/include/cryptocontext.h L84-L269](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L84-L269)

 [src/pke/include/schemebase/base-scheme.h L72-L164](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L72-L164)

### CryptoContextImpl: The Central Orchestrator

The `CryptoContextImpl` class serves as the primary entry point for all FHE operations. It is a facade that manages scheme instantiation, parameter storage, key caching, and delegates operations to underlying scheme implementations.

```mermaid
flowchart TD

subgraph Core_Operations ["Core Operations"]
end

subgraph Static_Key_Storage ["Static Key Storage"]
end

subgraph CryptoContextImpl_Members ["CryptoContextImpl Members"]
end

App["Application Code"]
Params["m_paramsCryptoParametersBase*Stores parameter configuration"]
Scheme["m_schemeSchemeBase*Delegates to PKE/KeySwitch/SHE"]
SchemeID["m_schemeIdSCHEME enumCKKSRNS_SCHEME | BFVRNS_SCHEME | BGVRNS_SCHEME"]
KeyGenLevel["m_keyGenLeveluint32_tLevel for key generation"]
MultKeyMap["s_evalMultKeyMapmap<string keyTag, vector<EvalKey>>Relinearization keys"]
AutoKeyMap["s_evalAutomorphismKeyMapmap<string keyTag, map<uint32_t index, EvalKey>>Rotation/summation keys"]
KeyGen["KeyGen()Generate keypair"]
Encrypt["Encrypt()plaintext → ciphertext"]
Decrypt["Decrypt()ciphertext → plaintext"]
EvalAdd["EvalAdd()ct1 + ct2"]
EvalMult["EvalMult()ct1 × ct2"]
EvalRotate["EvalRotate()Cyclic shift"]
EvalSum["EvalSum()Summation tree"]

    App --> KeyGen
    App --> Encrypt
    App --> Decrypt
    App --> EvalAdd
    App --> EvalMult
    App --> EvalRotate
    App --> EvalSum
    KeyGen --> Params
    KeyGen --> Scheme
    KeyGen --> MultKeyMap
    EvalRotate --> AutoKeyMap
    EvalMult --> MultKeyMap
    Encrypt --> Params
    Encrypt --> Scheme
```

**Key Design Patterns:**

1. **Static Key Caching:** Evaluation keys are stored in static maps indexed by `keyTag` (a unique identifier for each secret key). This enables key reuse across multiple `CryptoContext` instances with the same key identifier. See [src/pke/include/cryptocontext.h L259-L261](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L259-L261)
2. **Scheme Delegation:** Operations like `EvalAdd()`, `EvalMult()`, and `EvalRotate()` delegate to `m_scheme->EvalAdd()`, `m_scheme->EvalMult()`, etc. The `SchemeBase` class maintains pointers to feature-specific implementations (`m_LeveledSHE`, `m_AdvancedSHE`, etc.). See [src/pke/include/schemebase/base-scheme.h L360-L405](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L360-L405)
3. **Type Checking:** Before executing operations, the context validates that ciphertexts were created in the same context, encrypted with the same keys, and have matching encoding types. See [src/pke/include/cryptocontext.h L279-L304](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L279-L304)

**Sources:** [src/pke/include/cryptocontext.h L84-L127](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L84-L127)

 [src/pke/lib/cryptocontext.cpp L45-L112](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L45-L112)

 [src/pke/include/schemebase/base-scheme.h L73-L164](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L73-L164)

---

## Cryptographic Schemes

OpenFHE implements two distinct paradigms of homomorphic encryption: **PKE schemes** for packed arithmetic operations on vectors, and **BinFHE** for Boolean circuit evaluation.

### PKE Schemes for Packed Operations

```mermaid
flowchart TD

subgraph Common_RNS_Infrastructure ["Common RNS Infrastructure"]
end

subgraph BGV_Scheme ["BGV Scheme"]
end

subgraph BFV_Scheme ["BFV Scheme"]
end

subgraph CKKS_Scheme ["CKKS Scheme"]
end

CKKS["CKKSRNSSchemeRNS Implementation"]
CKKSEnc["CKKSPackedEncodingFFT TransformComplex/Real Numbers"]
CKKSScale["Scaling TechniquesFIXEDMANUAL | FIXEDAUTOFLEXIBLEAUTO | FLEXIBLEAUTOEXTCOMPOSITESCALINGAUTO"]
CKKSBoot["CKKS BootstrappingCoeffsToSlots()EvalMod() ChebyshevSlotsToCoeffs()"]
CKKSNoise["Noise ModesFIXED_NOISE_DECRYPTNOISE_FLOODING_DECRYPT"]
BFV["BFVRNSSchemeRNS Implementation"]
BFVEnc["PackedEncodingInteger mod t"]
BFVMult["Multiplication TechniquesBEHZ | HPSHPSPOVERQ | HPSPOVERQLEVELED"]
BFVEncrTech["Encryption TechniqueSTANDARD | EXTENDED"]
BFVScale["ScalingNORESCALE internally"]
BGV["BGVRNSSchemeRNS Implementation"]
BGVEnc["PackedEncodingInteger mod t"]
BGVScale["Scaling TechniquesFIXEDMANUAL | FIXEDAUTOFLEXIBLEAUTO | FLEXIBLEAUTOEXT"]
BGVPRE["Proxy Re-EncryptionINDCPA | FIXED_NOISE_HRANOISE_FLOODING_HRA"]
BGVMulti["Multiparty ModeFIXED_NOISE_MULTIPARTYNOISE_FLOODING_MULTIPARTY"]
RNS["RNS RepresentationILDCRTParamsDCRTPoly"]
ModChain["Modulus Chain Qq0 × q1 × ... × qL"]
ModReduce["ModReduceInternal()Drop towers + rescale"]
KeySwitch["Key SwitchingBV | HYBRID"]

    CKKS --> CKKSEnc
    CKKS --> CKKSScale
    CKKS --> CKKSBoot
    CKKS --> CKKSNoise
    BFV --> BFVEnc
    BFV --> BFVMult
    BFV --> BFVEncrTech
    BFV --> BFVScale
    BGV --> BGVEnc
    BGV --> BGVScale
    BGV --> BGVPRE
    BGV --> BGVMulti
    CKKS --> RNS
    BFV --> RNS
    BGV --> RNS
    RNS --> ModChain
    CKKS --> ModReduce
    BGV --> ModReduce
    CKKS --> KeySwitch
    BFV --> KeySwitch
    BGV --> KeySwitch
```

**Scheme Comparison:**

| Feature | CKKS | BFV | BGV |
| --- | --- | --- | --- |
| **Data Type** | Real/Complex (approximate) | Integer mod t (exact) | Integer mod t (exact) |
| **Encoding** | FFT-based `CKKSPackedEncoding` | `PackedEncoding` | `PackedEncoding` |
| **Scaling** | FIXED/FLEXIBLE/COMPOSITE | NORESCALE | FIXED/FLEXIBLE |
| **Bootstrapping** | Yes (4-phase process) | Limited | Limited |
| **PRE Support** | No | No | Yes (HRA-secure) |
| **Noise Flooding** | NOISE_FLOODING_DECRYPT | NOISE_FLOODING_MULTIPARTY | NOISE_FLOODING_HRA/MULTIPARTY |
| **Mult Techniques** | Tensor product | BEHZ/HPS/HPSPOVERQ* | Tensor product |
| **Primary Use Case** | ML inference, signal processing | Private databases, voting | Secure computation, PRE applications |

**Sources:** [src/pke/examples/README.md L22-L56](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L22-L56)

 [src/pke/include/constants.h L1-L93](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L1-L93)

 [src/pke/lib/constants-impl.cpp L73-L142](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L73-L142)

### BinFHE System for Boolean Operations

The `BinFHEContext` provides a separate system for homomorphic evaluation of Boolean circuits on encrypted bits. It operates independently from PKE schemes but can interoperate via **scheme switching**.

```mermaid
flowchart TD

subgraph BinFHE_System ["BinFHE System"]
end

BinCtx["BinFHEContextBoolean FHE Context"]
KeyGenBin["KeyGen()LWE Secret Key"]
BTKeyGen["BTKeyGen()Bootstrapping Keys"]
Encrypt["Encrypt(sk, bit)LWE Ciphertext"]
Gates["Binary Gate EvaluationEvalBinGate(gate, ct1, ct2)"]
Decrypt["Decrypt(sk, ct)bit"]
GateTypes["Supported GatesAND | OR | XORNAND | NOR | XNORMAJORITY | CMUX"]
Bootstrap["Bootstrap MethodsGINX | AP | LMKCDEY"]
ParamSets["43 Parameter SetsTOY | MEDIUMSTD128 | STD192 | STD256STD128Q | STD192Q | STD256Q"]

    BinCtx --> KeyGenBin
    BinCtx --> BTKeyGen
    BinCtx --> Encrypt
    BinCtx --> Gates
    BinCtx --> Decrypt
    Gates --> GateTypes
    Gates --> Bootstrap
    BinCtx --> ParamSets
```

**Key Features:**

1. **Fast Bootstrapping:** BinFHE uses specialized bootstrapping methods (GINX, AP, LMKCDEY) optimized for Boolean operations. Each gate evaluation automatically bootstraps to refresh noise. See [src/binfhe/examples/boolean-truth-tables.cpp L40-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L40-L96)
2. **Predefined Parameter Sets:** 43 preconfigured parameter sets ranging from `TOY` (for testing) to `STD256Q` (256-bit quantum security). See parameter selection in scheme switching configuration.
3. **Scheme Switching:** Enables hybrid computations by switching between CKKS (arithmetic) and FHEW (Boolean). Useful for functional bootstrapping and comparison operations. See [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp L32-L34](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp#L32-L34)

**Sources:** [src/binfhe/examples/boolean-truth-tables.cpp L1-L128](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L1-L128)

 [src/pke/examples/README.md L41-L42](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L41-L42)

 [src/pke/include/scheme/scheme-swch-params.h L43-L117](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L43-L117)

---

## Getting Started: Context Creation and Basic Operations

### The GenCryptoContext Workflow

Creating a functional `CryptoContext` involves four steps: (1) parameter configuration, (2) validation, (3) context generation, and (4) feature enablement.

```mermaid
flowchart TD

subgraph Step_6_Operations ["Step 6: Operations"]
end

subgraph Step_5_Key_Generation ["Step 5: Key Generation"]
end

subgraph Step_4_Enable_Features ["Step 4: Enable Features"]
end

subgraph Step_3_Context_Generation ["Step 3: Context Generation"]
end

subgraph Step_2_Validation ["Step 2: Validation"]
end

subgraph Step_1_Configure_Parameters ["Step 1: Configure Parameters"]
end

Start["User Application"]
CCParams["CCParams<CryptoContextCKKS> parametersor CCParams<CryptoContextBFVRNS>or CCParams<CryptoContextBGVRNS>"]
SetParams["Set ParametersSetMultiplicativeDepth(d)SetScalingModSize(bits)SetSecurityLevel(level)SetRingDim(N)SetBatchSize(slots)"]
Validate["validateParametersForCryptocontext()Check consistency:- Ring dim power of 2- Mult depth feasible- Security standards met"]
CheckOK["Valid?"]
GenContext["GenCryptoContext(parameters)Returns CryptoContext<Element>"]
CreateParams["Create CryptoParametersRNS- ILDCRTParams (modulus chain)- EncodingParams- Precompute CRT tables"]
InstantiateScheme["Instantiate Schemenew CKKSRNS() ornew BFVRNS() ornew BGVRNS()"]
Enable["cc->Enable(features)Bitmask of:PKE | KEYSWITCHLEVELEDSHE | ADVANCEDSHEMULTIPARTY | FHESCHEMESWITCH"]
Ready["CryptoContext Ready"]
KeyPair["auto keys = cc->KeyGen()"]
EvalKeys["cc->EvalMultKeyGen(keys.secretKey)cc->EvalRotateKeyGen(keys.secretKey, indices)cc->EvalSumKeyGen(keys.secretKey)"]
Ops["Encrypt/DecryptEvalAdd/EvalMultEvalRotate/EvalSumBootstrap"]
Error["OPENFHE_THROW exception"]

    Start --> CCParams
    CCParams --> SetParams
    SetParams --> Validate
    Validate --> CheckOK
    CheckOK --> GenContext
    CheckOK --> Error
    GenContext --> CreateParams
    CreateParams --> InstantiateScheme
    InstantiateScheme --> Enable
    Enable --> Ready
    Ready --> KeyPair
    KeyPair --> EvalKeys
    EvalKeys --> Ops
```

### Example: CKKS Context Creation

```
// Step 1: Configure parameters
CCParams<CryptoContextCKKS> parameters;
parameters.SetMultiplicativeDepth(10);
parameters.SetScalingModSize(50);
parameters.SetBatchSize(8192);
parameters.SetSecurityLevel(HEStd_128_classic);
parameters.SetScalingTechnique(FLEXIBLEAUTO);
parameters.SetFirstModSize(60);

// Step 2-3: Validate and generate context
auto cc = GenCryptoContext(parameters);

// Step 4: Enable features
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);
cc->Enable(ADVANCEDSHE);

// Step 5: Key generation
auto keys = cc->KeyGen();
cc->EvalMultKeyGen(keys.secretKey);
cc->EvalRotateKeyGen(keys.secretKey, {1, 2, 4, 8});

// Step 6: Use context
std::vector<double> input = {1.0, 2.0, 3.0, 4.0};
auto plaintext = cc->MakeCKKSPackedPlaintext(input);
auto ciphertext = cc->Encrypt(keys.publicKey, plaintext);
```

**Sources:** [src/pke/examples/README.md L76-L123](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L123)

 [src/pke/include/cryptocontext.h L200-L211](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L200-L211)

---

## Parameter System Overview

The parameter system in OpenFHE handles the complex task of configuring cryptographic parameters that satisfy security requirements while enabling the desired computational depth. The system consists of three main components: configuration, validation, and generation.

### Parameter Flow

```mermaid
flowchart TD

subgraph Generated_Parameters ["Generated Parameters"]
end

subgraph Parameter_Generation ["Parameter Generation"]
end

subgraph Validation_Layer ["Validation Layer"]
end

subgraph UserFacing_Configuration ["User-Facing Configuration"]
end

Common["Common ParametersmultiplicativeDepthsecurityLevelringDimbatchSizesecretKeyDist"]
CKKSSpec["CKKS-SpecificscalingModSizefirstModSizescalingTechniquedecryptionNoiseModeexecutionMode"]
BFVSpec["BFV-SpecificptModulusmultiplicationTechniqueencryptionTechnique"]
BGVSpec["BGV-SpecificptModulusscalingModSizePREModePRENumHopsmultipartyMode"]
Validate["validateParametersForCryptocontext()"]
Check1["Ring DimensionMust be power of 2"]
Check2["Multiplicative DepthFeasible with Q budget"]
Check3["Security LevelMeets HE standard"]
Check4["Scheme ConstraintsNOISE_FLOODING_HRA requiresFIXEDMANUAL scaling"]
ParamGen["Parameter Generation Functions"]
CompRing["computeRingDimension()Find N for security level"]
CompMod["computeModuli()Generate prime chain Qq0, q1, ..., qL"]
CompNoise["computeNoiseEstimates()Berr, Bkey, Vnorm"]
FindPrimes["FirstPrime(), LastPrime()Prime utilities"]
ILDCRTParams["ILDCRTParamsRNS Tower StructureCyclotomic order M = 2NComponent moduli q0,...,qLPrecomputed NTT tables"]
EncodingParams["EncodingParamsPlaintext modulusBatch size"]
StdLattice["StdLatticeParm LookupFind maxQ for (distType, secLevel, ringDim)"]

    Validate --> Check1
    Validate --> Check2
    Validate --> Check3
    Validate --> Check4
    ParamGen --> CompRing
    ParamGen --> CompMod
    ParamGen --> CompNoise
    CompMod --> FindPrimes
    Common --> Validate
    CKKSSpec --> Validate
    BFVSpec --> Validate
    BGVSpec --> Validate
    Validate --> ParamGen
    ParamGen --> ILDCRTParams
    ParamGen --> EncodingParams
    CompRing --> StdLattice
    CompMod --> StdLattice
```

**Key Concepts:**

1. **RNS (Residue Number System) Representation:** Ciphertexts are represented as `DCRTPoly` objects with multiple modular components. The modulus chain `Q = q0 × q1 × ... × qL` allows level-by-level operations via modulus reduction. See <FileRef file-url="[https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L0-L100](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L0-L100)" 0 max=100 file-path="src/pke/include/schemerns/rns-cryptoparameters.h">Hii (approximate range).
2. **Security Standards:** The `StdLatticeParm` lookup table implements security standards from homomorphicencryption.org. Given a ring dimension and security level, it provides the maximum log(Q) allowed. See [src/core/include/lattice/stdlatticeparms.h L82-L130](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L82-L130)

 [src/core/lib/lattice/stdlatticeparms.cpp L116-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L116-L185)
3. **Noise Budget:** The parameter generation estimates noise growth through operations (Berr for error distribution, Bkey for key switching, Vnorm for norm bounds) to ensure correct decryption. See parameter generation implementations.

**Sources:** [src/pke/examples/README.md L125-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L125-L212)

 [src/core/include/lattice/stdlatticeparms.h L1-L130](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L1-L130)

 [src/core/lib/lattice/stdlatticeparms.cpp L46-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L46-L185)

---

## Key Management System

OpenFHE uses a **static global key cache** system to store evaluation keys, enabling efficient key reuse across different `CryptoContext` instances that share the same secret key.

### Key Types and Storage

```mermaid
flowchart TD

subgraph Key_Switching_Implementation ["Key Switching Implementation"]
end

subgraph Static_Global_Key_Cache ["Static Global Key Cache"]
end

subgraph Evaluation_Key_Generation ["Evaluation Key Generation"]
end

subgraph Key_Generation ["Key Generation"]
end

SecretKey["PrivateKeyImplm_privateElement: s(X)m_keyTag: unique identifier"]
PublicKey["PublicKeyImplm_publicElement: [-(a*s+e), a]m_keyTag: matches secret key"]
KeyGen["cc->KeyGen()Returns KeyPair"]
EvalMultKeyGen["cc->EvalMultKeyGen(sk)For relinearization after mult"]
EvalRotKeyGen["cc->EvalRotateKeyGen(sk, indices)For cyclic rotations"]
EvalSumKeyGen["cc->EvalSumKeyGen(sk)For summation operations"]
MultKeyMap["s_evalMultKeyMapmap<string keyTag, vector<EvalKey>>Stores relinearization keys"]
AutoKeyMap["s_evalAutomorphismKeyMapmap<string keyTag, map<uint32_t index, EvalKey>>Stores rotation/summation keys"]
MapAccess["Key Retrieval MethodsGetEvalMultKeyVector(keyTag)GetEvalAutomorphismKeyMap(keyTag)GetPartialEvalAutomorphismKeyMapPtr(keyTag, indices)"]
BVTech["BV Key SwitchingDigit decompositiondigitSize parameterSecurity depends on Q"]
HybridTech["HYBRID Key SwitchingAuxiliary modulus PnumLargeDigits parameterSecurity depends on P×Q"]
KeySwitchCore["KeySwitchCore(c2, evalKey)Reduces ct size from 3 to 2"]

    KeyGen --> SecretKey
    KeyGen --> PublicKey
    SecretKey --> EvalMultKeyGen
    SecretKey --> EvalRotKeyGen
    SecretKey --> EvalSumKeyGen
    EvalMultKeyGen --> MultKeyMap
    EvalRotKeyGen --> AutoKeyMap
    EvalSumKeyGen --> AutoKeyMap
    MultKeyMap --> MapAccess
    AutoKeyMap --> MapAccess
    MapAccess --> KeySwitchCore
    BVTech --> KeySwitchCore
    HybridTech --> KeySwitchCore
```

**Key Management Workflow:**

1. **Key Generation:** `KeyGen()` creates a `KeyPair` with matching `keyTag` values. The `keyTag` (typically a string) uniquely identifies the secret key and allows key lookup in caches. See [src/pke/include/cryptocontext.h L259-L261](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L259-L261)
2. **Evaluation Key Storage:** When `EvalMultKeyGen()` or `EvalRotateKeyGen()` is called, the resulting keys are stored in static maps indexed by `keyTag`:

* `s_evalMultKeyMap[keyTag]` stores relinearization keys as a vector
* `s_evalAutomorphismKeyMap[keyTag]` stores rotation keys as a map from automorphism index to `EvalKey`

See [src/pke/lib/cryptocontext.cpp L70-L87](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L70-L87)

 [src/pke/lib/cryptocontext.cpp L258-L269](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L258-L269)
3. **Key Retrieval:** Operations like `EvalMult()` and `EvalRotate()` retrieve keys from caches using the ciphertext's `keyTag`. See [src/pke/lib/cryptocontext.cpp L365-L398](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L365-L398)
4. **Cache Management:** Methods like `ClearEvalMultKeys()`, `ClearEvalSumKeys()`, `InsertEvalMultKey()` manage the global caches. See [src/pke/lib/cryptocontext.cpp L90-L123](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L90-L123)

 [src/pke/lib/cryptocontext.cpp L332-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L332-L362)

**Sources:** [src/pke/include/cryptocontext.h L258-L261](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L258-L261)

 [src/pke/lib/cryptocontext.cpp L70-L186](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L70-L186)

 [src/pke/lib/cryptocontext.cpp L258-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L258-L362)

---

## Security Levels and Standards

OpenFHE implements security standards from the Homomorphic Encryption Standardization effort, providing predefined security levels and automated parameter selection.

### Security Level Enumeration

```mermaid
flowchart TD

subgraph Standard_Lattice_Parameters ["Standard Lattice Parameters"]
end

subgraph Distribution_Types ["Distribution Types"]
end

subgraph Security_Levels ["Security Levels"]
end

subgraph Secret_Key_Distribution_Options ["Secret Key Distribution Options"]
end

SKDist["SecretKeyDist enum"]
Gaussian["GAUSSIANStandard Gaussian"]
UniformTern["UNIFORM_TERNARYUniform {-1,0,1}"]
SparseTern["SPARSE_TERNARYHamming weight h"]
SparseEnc["SPARSE_ENCAPSULATEDEfficiency optimization"]
SecEnum["SecurityLevel enumFrom lattice/stdlatticeparms.h"]
Classic["Classical SecurityHEStd_128_classicHEStd_192_classicHEStd_256_classic"]
Quantum["Quantum SecurityHEStd_128_quantumHEStd_192_quantumHEStd_256_quantum"]
NotSet["HEStd_NotSetManual configuration"]
DistEnum["DistributionType enum"]
Uniform["HEStd_uniformUniform secret key"]
Error["HEStd_errorGaussian error"]
Ternary["HEStd_ternaryTernary secret key"]
StdLattice["StdLatticeParm ClassLookup tables for security"]
FindMaxQ["FindMaxQ(distType, secLevel, ringDim)Returns max log(Q) allowed"]
FindRingDim["FindRingDim(distType, secLevel, logQ)Returns min ring dimension needed"]
ParamTable["Parameter Table124+ predefined entriesRing dims: 1024 to 131072Security: 128/192/256 bits"]

    SecEnum --> Classic
    SecEnum --> Quantum
    SecEnum --> NotSet
    DistEnum --> Uniform
    DistEnum --> Error
    DistEnum --> Ternary
    StdLattice --> FindMaxQ
    StdLattice --> FindRingDim
    StdLattice --> ParamTable
    Classic --> FindMaxQ
    Quantum --> FindMaxQ
    Uniform --> FindMaxQ
    Error --> FindMaxQ
    Ternary --> FindMaxQ
    SKDist --> Gaussian
    SKDist --> UniformTern
    SKDist --> SparseTern
    SKDist --> SparseEnc
```

**Security Guarantees:**

| Security Level | Classical Bits | Quantum Bits | Description |
| --- | --- | --- | --- |
| `HEStd_128_classic` | 128 | ~64 | Standard security against classical attacks |
| `HEStd_192_classic` | 192 | ~96 | High security against classical attacks |
| `HEStd_256_classic` | 256 | ~128 | Very high security against classical attacks |
| `HEStd_128_quantum` | ~256 | 128 | Standard security against quantum attacks |
| `HEStd_192_quantum` | ~384 | 192 | High security against quantum attacks |
| `HEStd_256_quantum` | ~512 | 256 | Very high security against quantum attacks |

The security level determines the maximum ciphertext modulus `Q` allowed for a given ring dimension `N`. OpenFHE automatically selects parameters that meet these constraints using the `StdLatticeParm::FindMaxQ()` and `StdLatticeParm::FindRingDim()` lookup methods.

**Sources:** [src/core/include/lattice/stdlatticeparms.h L62-L130](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L62-L130)

 [src/core/lib/lattice/stdlatticeparms.cpp L46-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L46-L185)

 [src/pke/examples/README.md L187-L188](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L187-L188)

---

## Core Operational Capabilities

### Homomorphic Operations

OpenFHE provides a rich set of homomorphic operations organized into feature groups. Each feature group must be explicitly enabled via `Enable()` before use.

```mermaid
flowchart TD

subgraph KEYSWITCH_Feature ["KEYSWITCH Feature"]
end

subgraph MULTIPARTY_Feature ["MULTIPARTY Feature"]
end

subgraph FHE_Feature ["FHE Feature"]
end

subgraph ADVANCEDSHE_Feature ["ADVANCEDSHE Feature"]
end

subgraph LEVELEDSHE_Feature ["LEVELEDSHE Feature"]
end

subgraph PKE_Feature ["PKE Feature"]
end

KeySwitch["KEYSWITCHEnable(KEYSWITCH)"]
KSOps["KeySwitchGen(oldSK, newSK)KeySwitch(ct, evalKey)"]
Multiparty["MULTIPARTYEnable(MULTIPARTY)"]
MPKeyGen["MultipartyKeyGen(vecSK, makeSparse)MultiKeySwitchGen(oldSK, newPK, evalKey)"]
MPDecrypt["MultipartyDecryptMain(ct, sk, &partialCt)MultipartyDecryptFusion(partialCtVec, &ptxt)"]
FHE["FHEEnable(FHE)"]
BootstrapOp["Bootstrap(ct)CKKS: Full 4-phase bootstrapRefresh noise and modulus"]
AdvancedSHE["ADVANCEDSHEEnable(ADVANCEDSHE)"]
RotateOps["Rotation OperationsEvalRotate(ct, steps)EvalAtIndex(ct, index)"]
SumOps["Summation OperationsEvalSum(ct, batchSize)EvalSumRows(ct, rows)EvalSumCols(ct, cols)"]
PolyOps["Polynomial EvaluationEvalPoly(ct, coeffs)EvalChebyshev(ct, func, a, b, deg)"]
BatchOps["Batch OperationsEvalAddMany(ctVec)EvalMultMany(ctVec, evalKeys)"]
LeveledSHE["LEVELEDSHEEnable(LEVELEDSHE)"]
AddOps["Arithmetic OperationsEvalAdd(ct1, ct2)EvalSub(ct1, ct2)EvalNegate(ct)EvalMult(ct, plaintext)"]
MultOps["MultiplicationEvalMult(ct1, ct2, evalKey)EvalSquare(ct, evalKey)Relinearize(ct, evalKeyVec)"]
LevelOps["Level ManagementModReduce(ct, levels)LevelReduce(ct, levels)AdjustLevels(ct1, ct2)"]
PKE["PKEEnable(PKE)"]
KeyGenOp["KeyGen()Generate keypair"]
EncryptOp["Encrypt(pk, ptxt)Encrypt(sk, ptxt)"]
DecryptOp["Decrypt(sk, ctxt, &ptxt)"]

    KeySwitch --> KSOps
    Multiparty --> MPKeyGen
    Multiparty --> MPDecrypt
    FHE --> BootstrapOp
    AdvancedSHE --> RotateOps
    AdvancedSHE --> SumOps
    AdvancedSHE --> PolyOps
    AdvancedSHE --> BatchOps
    LeveledSHE --> AddOps
    LeveledSHE --> MultOps
    LeveledSHE --> LevelOps
    PKE --> KeyGenOp
    PKE --> EncryptOp
    PKE --> DecryptOp
```

**Feature Dependencies:**

* **LEVELEDSHE** requires **KEYSWITCH** for multiplication operations (relinearization)
* **ADVANCEDSHE** requires **LEVELEDSHE** for rotation and summation operations
* **FHE** requires **ADVANCEDSHE** for bootstrapping (uses rotations internally)
* **MULTIPARTY** can work with any of the above features

**Sources:** [src/pke/include/schemebase/base-scheme.h L97-L158](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L97-L158)

 [src/pke/lib/schemebase/base-leveledshe.cpp L46-L341](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L46-L341)

 [src/pke/lib/schemebase/base-advancedshe.cpp L44-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L44-L159)

---

## Constants and Enumerations

OpenFHE uses strongly-typed enumerations to configure cryptographic behavior. All enums are defined in [src/pke/include/constants.h L1-L93](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L1-L93)

 with conversion utilities in [src/pke/lib/constants-impl.cpp L1-L450](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L1-L450)

 (approximate).

### Primary Configuration Enums

| Enumeration | Values | Purpose |
| --- | --- | --- |
| **`SCHEME`** | `INVALID_SCHEME`, `CKKSRNS_SCHEME`, `BFVRNS_SCHEME`, `BGVRNS_SCHEME` | Identifies the cryptographic scheme |
| **`PKESchemeFeature`** | `PKE`, `KEYSWITCH`, `LEVELEDSHE`, `ADVANCEDSHE`, `MULTIPARTY`, `PRE`, `FHE`, `SCHEMESWITCH` | Feature flags for `Enable()` |
| **`ScalingTechnique`** | `FIXEDMANUAL`, `FIXEDAUTO`, `FLEXIBLEAUTO`, `FLEXIBLEAUTOEXT`, `COMPOSITESCALINGAUTO`, `COMPOSITESCALINGMANUAL`, `NORESCALE` | Modulus switching strategy (CKKS/BGV) |
| **`KeySwitchTechnique`** | `BV`, `HYBRID` | Key switching method |
| **`SecurityLevel`** | `HEStd_128_classic`, `HEStd_192_classic`, `HEStd_256_classic`, `HEStd_128_quantum`, `HEStd_192_quantum`, `HEStd_256_quantum`, `HEStd_NotSet` | Security standard compliance |
| **`SecretKeyDist`** | `GAUSSIAN`, `UNIFORM_TERNARY`, `SPARSE_TERNARY`, `SPARSE_ENCAPSULATED` | Secret key distribution |
| **`ProxyReEncryptionMode`** | `NOT_SET`, `INDCPA`, `FIXED_NOISE_HRA`, `NOISE_FLOODING_HRA` | PRE security mode (BGV only) |
| **`MultipartyMode`** | `INVALID_MULTIPARTY_MODE`, `FIXED_NOISE_MULTIPARTY`, `NOISE_FLOODING_MULTIPARTY` | Threshold FHE noise handling |
| **`DecryptionNoiseMode`** | `FIXED_NOISE_DECRYPT`, `NOISE_FLOODING_DECRYPT` | Noise flooding for IND-CPA^D (CKKS) |
| **`MultiplicationTechnique`** | `BEHZ`, `HPS`, `HPSPOVERQ`, `HPSPOVERQLEVELED` | BFV multiplication method |
| **`EncryptionTechnique`** | `STANDARD`, `EXTENDED` | BFV encryption variant |
| **`ExecutionMode`** | `EXEC_EVALUATION`, `EXEC_NOISE_ESTIMATION` | CKKS noise flooding workflow |
| **`COMPRESSION_LEVEL`** | `COMPACT`, `SLACK` | Interactive bootstrapping compression |
| **`CKKSDataType`** | `COMPLEX`, `REAL` | CKKS data type for dynamic noise estimation |

**Usage Example:**

```
CCParams<CryptoContextBGVRNS> parameters;
parameters.SetSecurityLevel(HEStd_128_quantum);
parameters.SetScalingTechnique(FLEXIBLEAUTO);
parameters.SetKeySwitchTechnique(HYBRID);
parameters.SetSecretKeyDist(UNIFORM_TERNARY);
parameters.SetPREMode(NOISE_FLOODING_HRA);
parameters.SetMultipartyMode(NOISE_FLOODING_MULTIPARTY);
```

**Sources:** [src/pke/include/constants.h L1-L93](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L1-L93)

 [src/pke/lib/constants-impl.cpp L38-L450](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L38-L450)

 (approximate range)

---

## Summary

OpenFHE provides a comprehensive FHE implementation with:

1. **Unified API:** `CryptoContextImpl` provides a consistent interface across CKKS, BFV, and BGV schemes
2. **Flexible Configuration:** `CCParams` objects with extensive validation and automatic parameter generation
3. **Multiple Paradigms:** Arithmetic operations (CKKS/BFV/BGV) and Boolean circuits (BinFHE) with scheme switching
4. **Production Features:** Serialization, multiparty computation, proxy re-encryption, and noise flooding security
5. **Standards Compliance:** Implements homomorphicencryption.org security standards with predefined parameter sets

For detailed information on specific subsystems, refer to the linked pages at the top of this document.

**Sources:** [src/pke/include/cryptocontext.h L72-L84](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L72-L84)

 [src/pke/examples/README.md L1-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L1-L212)