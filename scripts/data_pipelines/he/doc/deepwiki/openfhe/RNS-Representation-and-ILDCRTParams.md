# RNS Representation and ILDCRTParams

> **Relevant source files**
> * [src/core/include/lattice/hal/default/ildcrtparams.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h)
> * [src/core/include/lattice/hal/default/ilparams.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/schemebase/base-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-cryptoparameters.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h)
> * [src/pke/include/schemerns/rns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h)

## Purpose and Scope

This document explains the Residue Number System (RNS) representation used throughout OpenFHE and the `ILDCRTParams` class that manages the Double-CRT tower structure. RNS representation enables efficient homomorphic operations by decomposing large-modulus polynomials into multiple smaller-modulus polynomials. This page covers the structure of RNS parameters, modulus tower management, and integration with scheme-specific crypto parameters.

For information about how these parameters are generated and validated, see [Parameter Generation](/pfsongzw/openfhe-development/3.2-parameter-generation). For details on crypto parameter classes that use ILDCRTParams, see [Parameter Configuration](/pfsongzw/openfhe-development/3.1-parameter-configuration).

---

## RNS and Double-CRT Overview

### What is RNS?

The Residue Number System (RNS) represents a large integer modulo a composite modulus Q = q₀ × q₁ × ... × qₙ as a vector of integers modulo each component prime qᵢ. By the Chinese Remainder Theorem (CRT), arithmetic operations can be performed independently on each component, then combined to recover the result modulo Q.

**Key advantages:**

* Large modulus operations decompose into multiple small modulus operations
* Component operations use native integer arithmetic (typically 64-bit)
* Enables efficient modular arithmetic without multi-precision integers during homomorphic operations
* Supports level/depth management by dropping towers

### Double-CRT Representation

In lattice cryptography, polynomials are represented in the Double-CRT form: each polynomial coefficient is represented in RNS form, and each RNS component is represented in NTT (Number Theoretic Transform) form. This representation, introduced in the work by Gentry, Halevi, and Smart (CRYPTO 2012), provides:

* Fast polynomial multiplication via component-wise multiplication in NTT domain
* Efficient modular reduction by dropping RNS towers
* Native arithmetic operations without big integer libraries during evaluation

**Sources:**

* [src/core/include/lattice/hal/default/ildcrtparams.h L57-L67](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L57-L67)

---

## ILDCRTParams Class Structure

### Class Hierarchy

```mermaid
flowchart TD

ElemParams["ElemParams<IntType>Abstract base parameters"]
ILParamsImpl["ILParamsImpl<IntType>Single modulus parameters(cyclotomic order, modulus, root of unity)"]
ILDCRTParams["ILDCRTParams<IntType>Multi-modulus RNS parameters(vector of ILNativeParams)"]
ILNativeParams["ILNativeParams= ILParamsImpl<NativeInteger>"]
note1["Key Components:• m_cyclotomicOrder• m_ciphertextModulus (Q)• m_rootOfUnity"]
note2["Single Tower:• order: cyclotomic order• modulus: qᵢ• rootOfUnity: ωᵢ"]
note3["RNS Tower:• m_params: vector<ILNativeParams>• Composite Q = ∏ qᵢ"]

    ElemParams --> ILParamsImpl
    ElemParams --> ILDCRTParams
    ILParamsImpl --> ILNativeParams
    ILDCRTParams --> ILNativeParams
    ElemParams --> note1
    ILParamsImpl --> note2
    ILDCRTParams --> note3
```

**Sources:**

* [src/core/include/lattice/hal/default/ildcrtparams.h L69-L71](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L69-L71)
* [src/core/include/lattice/hal/default/ilparams.h L59-L62](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h#L59-L62)

### Core Data Structure

The `ILDCRTParams` class stores an ordered vector of `ILNativeParams`, where each component represents one tower in the RNS decomposition:

| Member Variable | Type | Description |
| --- | --- | --- |
| `m_params` | `std::vector<std::shared_ptr<ILNativeParams>>` | Vector of component parameters, one per RNS tower |
| `m_ciphertextModulus` | `IntType` | Composite modulus Q = q₀ × q₁ × ... × qₙ (inherited from `ElemParams`) |
| `m_cyclotomicOrder` | `uint32_t` | Cyclotomic order (same for all towers, inherited from `ElemParams`) |

Each `ILNativeParams` contains:

* `modulus`: The prime qᵢ (NativeInteger, typically 64-bit)
* `rootOfUnity`: The 2n-th root of unity modulo qᵢ
* `cyclotomicOrder`: The cyclotomic order (matches parent)

**Sources:**

* [src/core/include/lattice/hal/default/ildcrtparams.h L365-L367](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L365-L367)
* [src/core/include/lattice/hal/default/ilparams.h L59-L90](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h#L59-L90)

---

## Modulus Tower Construction

### Constructor Patterns

`ILDCRTParams` provides multiple constructors for different use cases:

#### 1. Automatic Construction from Target Modulus

```
ILDCRTParams(uint32_t corder, const IntType& modulus, const IntType& rootOfUnity = IntType(0))
```

Automatically generates a tower of primes until the composite modulus exceeds the target:

```mermaid
flowchart TD

Start["Input: order, target modulus"]
FindFirst["q₀ = LastPrime(MAX_MODULUS_SIZE, order)"]
AddTower1["Add ILNativeParams(order, q₀)"]
CheckMod["Q = ∏ qᵢ> target?"]
FindNext["qᵢ₊₁ = PreviousPrime(qᵢ, order)"]
AddTowerN["Add ILNativeParams(order, qᵢ₊₁)"]
Done["Set m_ciphertextModulus = Q"]

    Start --> FindFirst
    FindFirst --> AddTower1
    AddTower1 --> CheckMod
    CheckMod --> FindNext
    FindNext --> AddTowerN
    AddTowerN --> CheckMod
    CheckMod --> Done
```

**Sources:**

* [src/core/include/lattice/hal/default/ildcrtparams.h L75-L91](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L75-L91)

#### 2. Fixed Depth Construction

```
ILDCRTParams(uint32_t corder, uint32_t depth, uint32_t bits)
```

Generates a tower with a fixed number of levels, each using primes of specified bit size:

| Parameter | Description |
| --- | --- |
| `corder` | Cyclotomic order |
| `depth` | Number of RNS towers to generate |
| `bits` | Bit size for each prime (default: `MAX_MODULUS_SIZE`) |

**Process:**

1. Find largest prime: `q₀ = LastPrime(bits, corder)`
2. Generate `depth` primes: `qᵢ = PreviousPrime(qᵢ₋₁, corder)` for i = 1..depth-1
3. Compute composite modulus: `Q = ∏ᵢ qᵢ`

**Sources:**

* [src/core/include/lattice/hal/default/ildcrtparams.h L100-L117](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L100-L117)

#### 3. Explicit Moduli Construction

```
ILDCRTParams(uint32_t corder, 
             const std::vector<NativeInteger>& moduli,
             const std::vector<NativeInteger>& rootsOfUnity)
```

Directly specifies the RNS tower with pre-computed primes and roots of unity. Used when parameter generation has already computed optimal moduli.

**Sources:**

* [src/core/include/lattice/hal/default/ildcrtparams.h L131-L145](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L131-L145)

#### 4. From Existing Parameters

```
ILDCRTParams(uint32_t corder, 
             const std::vector<std::shared_ptr<ILNativeParams>>& params)
```

Constructs from a pre-existing vector of component parameters. Useful for creating parameter subsets or combinations.

**Sources:**

* [src/core/include/lattice/hal/default/ildcrtparams.h L192-L195](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L192-L195)

---

## Tower Management Operations

### Dynamic Tower Manipulation

`ILDCRTParams` supports dynamic modification of the RNS tower during homomorphic operations:

```mermaid
flowchart TD

subgraph Tower_Operations ["Tower Operations"]
end

Full["Full TowerQ = q₀ × q₁ × q₂ × q₃"]
Pop["PopLastParam()Remove last tower"]
PopFirst["PopFirstParam()Remove first tower"]
Partition["GetParamPartition(start, end)Extract subset"]
After1["Q' = q₀ × q₁ × q₂"]
After2["Q' = q₁ × q₂ × q₃"]
Subset["Q_subset = qₛₜₐᵣₜ × ... × qₑₙ𝒹"]
Note["Each operation updatesm_ciphertextModulusto reflect new composite"]

    Full --> Pop
    Full --> PopFirst
    Full --> Partition
    Pop --> After1
    PopFirst --> After2
    Partition --> Subset
    After1 --> Note
    After2 --> Note
    Subset --> Note
```

| Method | Purpose | Modulus Update |
| --- | --- | --- |
| `PopLastParam()` | Remove highest tower (used after modular reduction) | `Q = Q / qₙ` |
| `PopFirstParam()` | Remove lowest tower | `Q = Q / q₀` |
| `GetParamPartition(start, end)` | Extract contiguous subset | Returns new ILDCRTParams with subset |
| `RecalculateModulus()` | Recompute composite from components | `Q = ∏ᵢ qᵢ` |

**Sources:**

* [src/core/include/lattice/hal/default/ildcrtparams.h L261-L275](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L261-L275)
* [src/core/include/lattice/hal/default/ildcrtparams.h L236-L241](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L236-L241)
* [src/core/include/lattice/hal/default/ildcrtparams.h L314-L319](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L314-L319)

### Accessing Individual Towers

```
// Direct access by index
std::shared_ptr<ILNativeParams>& operator[](size_t i);
const std::shared_ptr<ILNativeParams>& operator[](size_t i) const;

// Get all parameters
const std::vector<std::shared_ptr<ILNativeParams>>& GetParams() const;
```

Each tower is accessed through its index, where index 0 corresponds to the first (often largest) prime in the chain.

**Sources:**

* [src/core/include/lattice/hal/default/ildcrtparams.h L249-L254](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L249-L254)
* [src/core/include/lattice/hal/default/ildcrtparams.h L225-L227](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L225-L227)

---

## Integration with Crypto Parameters

### RNS Parameters in Scheme Context

```mermaid
flowchart TD

subgraph Parameter_Hierarchy ["Parameter Hierarchy"]
end

CryptoParamsBase["CryptoParametersBase<Element>• m_params: shared_ptr<Element::Params>• m_encodingParams: EncodingParams"]
CryptoParamsRLWE["CryptoParametersRLWE<DCRTPoly>RLWE-specific parameters• distributionParameter• security level• secret key distribution"]
CryptoParamsRNS["CryptoParametersRNSRNS-specific parameters• m_ksTechnique: KeySwitchTechnique• m_scalTechnique: ScalingTechnique• Precomputed CRT tables"]
SchemeParams["Scheme-Specific Parameters• CryptoParametersCKKSRNS• CryptoParametersBFVRNS• CryptoParametersBGVRNS"]
ILDCRTParamsRef["m_params points toILDCRTParams<BigInteger>Contains RNS tower"]
AuxParams["Auxiliary RNS Parameters• m_paramsP: hybrid key switching• m_paramsQP: combined basis• m_paramsPartQ: digit partitions"]

    CryptoParamsBase --> CryptoParamsRLWE
    CryptoParamsRLWE --> CryptoParamsRNS
    CryptoParamsRNS --> SchemeParams
    CryptoParamsBase --> ILDCRTParamsRef
    CryptoParamsRNS --> AuxParams
```

### Key Parameter Members in CryptoParametersRNS

The `CryptoParametersRNS` class uses `ILDCRTParams` for multiple purposes:

| Member | Type | Purpose |
| --- | --- | --- |
| `m_params` | `shared_ptr<ILDCRTParams<BigInteger>>` | Primary ciphertext modulus Q (inherited from base) |
| `m_paramsP` | `shared_ptr<ILDCRTParams<BigInteger>>` | Auxiliary basis P for HYBRID key switching |
| `m_paramsQP` | `shared_ptr<ILDCRTParams<BigInteger>>` | Combined basis Q∪P for key generation |
| `m_paramsPartQ[i]` | `vector<shared_ptr<ILDCRTParams<BigInteger>>>` | Digit partitions for hybrid key switching |
| `m_paramsQl[l]` | `vector<shared_ptr<ILDCRTParams<BigInteger>>>` | Level-specific parameters Q^(l) |
| `m_paramsQr` | `shared_ptr<ILDCRTParams<BigInteger>>` | Extended basis Q∪{r} for BFV encryption |

**Sources:**

* [src/pke/include/schemerns/rns-cryptoparameters.h L57-L58](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L57-L58)
* [src/pke/include/schemerns/rns-cryptoparameters.h L356-L390](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L356-L390)
* [src/pke/include/schemerns/rns-cryptoparameters.h L721-L751](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L721-L751)

### Parameter Creation Flow

```mermaid
sequenceDiagram
  participant User
  participant Gen
  participant Compute
  participant ILDCRT
  participant Precomp

  User->Gen: ParamsGen(depth, scalingModSize, ...)
  Gen->Compute: computeModuli(cyclotomicOrder, depth, bits)
  Compute-->Gen: Find largest prime q₀
  Gen->ILDCRT: qᵢ = PreviousPrime(qᵢ₋₁, order)
  ILDCRT-->Gen: Generate auxiliary primes P (if HYBRID)
  Gen->Precomp: Return moduli vectors
  Precomp-->Gen: Create ILDCRTParams(order, moduli, roots)
  Gen-->User: Construct m_params vector
```

**Sources:**

* [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L54-L148](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L54-L148)
* [src/pke/include/schemerns/rns-cryptoparameters.h L183-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L183-L185)

---

## Precomputed CRT Tables

### Purpose of Precomputation

The `CryptoParametersRNS::PrecomputeCRTTables()` method generates numerous lookup tables to accelerate CRT operations during homomorphic evaluation. These tables avoid expensive modular arithmetic computations during runtime.

### Key Table Categories

```mermaid
flowchart TD

subgraph CRT_Precomputation_Categories ["CRT Precomputation Categories"]
end

ModReduce["Modulus Reduction TablesUsed in ModReduceInternal"]
QlInv["• [qᵢ⁻¹]_qⱼ• [Q^(l)*[Q^(l)⁻¹]_qₗ/qₗ]_qᵢ"]
KeySwitch["Key Switching TablesUsed in HYBRID/BV techniques"]
PInv["• [P⁻¹]_qᵢ• [(P/pⱼ)⁻¹]_pⱼ• [P/pⱼ]_qᵢ"]
Partition["• PartQlHatInvModq[part][sublvl]• PartQlHatModp[lvl][part]• modComplPartqBarrettMu"]
Scaling["Scaling Factor TablesUsed in CKKS rescaling"]
ScaleFactor["• m_scalingFactorsReal[l]• m_scalingFactorsInt[l]• m_dmoduliQ[l]"]
BFVTables["BFV-Specific TablesMultiplication and decryption"]
BFVMult["• QlHatInvModq• QlHatModr• RlHatInvModr• tQHatInvModqDivqFrac"]

    ModReduce --> QlInv
    KeySwitch --> PInv
    KeySwitch --> Partition
    Scaling --> ScaleFactor
    BFVTables --> BFVMult
```

### Example: Basic Modulus Reduction Tables

For modulus reduction (dropping the last tower), the following are precomputed:

**Table 1: Inverse Moduli**

```
[qᵢ⁻¹]_qⱼ for all pairs (i,j) where i ≠ j
```

Stored in: `m_qlInvModq[i][j]` and precomputation `m_qlInvModqPrecon[i][j]`

**Table 2: Composite Modulus Reduction**

```
[Q^(l) * [Q^(l)⁻¹]_qₗ / qₗ]_qᵢ
where Q^(l) = q₀ × q₁ × ... × q_(l-1)
```

Stored in: `m_QlQlInvModqlDivqlModq[i]` and precomputation `m_QlQlInvModqlDivqlModqPrecon[i]`

**Sources:**

* [src/pke/include/schemerns/rns-cryptoparameters.h L313-L343](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L313-L343)
* [src/pke/include/schemerns/rns-cryptoparameters.h L183-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L183-L185)

### Example: HYBRID Key Switching Tables

For HYBRID key switching (used in CKKS and BGV), additional auxiliary basis tables are needed:

**Auxiliary Basis P:**

* Separate set of primes {p₀, p₁, ..., pₖ} coprime to Q
* Combined basis: Q∪P with composite modulus Q×P

**Precomputed Tables:**

| Table | Formula | Use Case |
| --- | --- | --- |
| `m_PModq[i]` | `[P]_qᵢ` | Basis extension Q → P |
| `m_PInvModq[i]` | `[P⁻¹]_qᵢ` | Approximate basis extension |
| `m_PHatInvModp[j]` | `[(P/pⱼ)⁻¹]_pⱼ` | CRT reconstruction in P |
| `m_PHatModq[j][i]` | `[P/pⱼ]_qᵢ` | Fast basis extension |
| `m_PartQlHatInvModq[part][sublvl]` | Partition-specific QHat inverses | Digit decomposition |

**Sources:**

* [src/pke/include/schemerns/rns-cryptoparameters.h L356-L390](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L356-L390)
* [src/pke/include/schemerns/rns-cryptoparameters.h L441-L500](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L441-L500)

---

## RNS Operations: Example Workflows

### Workflow 1: Modular Reduction (Dropping a Tower)

```mermaid
flowchart TD

Start["Ciphertext at level lModulus Q^(l) = q₀×...×qₗ"]
ModReduce["ModReduceInternal()"]
ComputeApprox["For each tower i < l:Compute approximate valueusing [Q^(l)*Q^(l)⁻¹_qₗ/qₗ]_qᵢ"]
DropTower["Drop last tower qₗparams.PopLastParam()"]
NewLevel["New ciphertext at level l-1Modulus Q^(l-1) = q₀×...×qₗ₋₁"]
Note["Uses precomputed:• m_QlQlInvModqlDivqlModq• m_QlQlInvModqlDivqlModqPrecon"]

    Start --> ModReduce
    ModReduce --> ComputeApprox
    ComputeApprox --> DropTower
    DropTower --> NewLevel
    ComputeApprox --> Note
```

**Sources:**

* [src/pke/include/schemerns/rns-cryptoparameters.h L307-L325](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L307-L325)

### Workflow 2: HYBRID Key Switching

```mermaid
flowchart TD

Start["Input: Ciphertext cunder key s₁Modulus Q"]
Decompose["Digit DecompositionSplit into d digitsusing partitions"]
Extend["For each digit:Approximate basis extensionQ → Q∪P"]
Multiply["Multiply by evaluation keycomponents in Q∪P"]
Contract["Basis contractionQ∪P → Q"]
Result["Output: Ciphertext c'under key s₂Modulus Q"]
Note1["Uses m_paramsPartQ[i]for digit extraction"]
Note2["Uses m_paramsQPand extension tables"]
Note3["Uses m_PInvModqfor contraction"]

    Start --> Decompose
    Decompose --> Extend
    Extend --> Multiply
    Multiply --> Contract
    Contract --> Result
    Decompose --> Note1
    Extend --> Note2
    Contract --> Note3
```

**Sources:**

* [src/pke/include/schemerns/rns-cryptoparameters.h L414-L423](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L414-L423)
* [src/pke/include/schemerns/rns-cryptoparameters.h L441-L485](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L441-L485)

---

## Relationship to DCRTPoly

### DCRTPoly Structure

The `DCRTPoly` (Double-CRT Polynomial) class uses `ILDCRTParams` to define its structure:

```mermaid
flowchart TD

DCRTPoly["DCRTPoly(Ciphertext coefficient)"]
ILDCRTParams["ILDCRTParams(Parameter definition)"]
PolyVec["Vector of Poly elementsOne per RNS tower"]
Tower0["ILNativeParams[0]order, q₀, ω₀"]
Tower1["ILNativeParams[1]order, q₁, ω₁"]
TowerN["ILNativeParams[n]order, qₙ, ωₙ"]
Poly0["Poly mod q₀(in NTT form)"]
Poly1["Poly mod q₁(in NTT form)"]
PolyN["Poly mod qₙ(in NTT form)"]

    DCRTPoly --> ILDCRTParams
    DCRTPoly --> PolyVec
    ILDCRTParams --> Tower0
    ILDCRTParams --> Tower1
    ILDCRTParams --> TowerN
    PolyVec --> Poly0
    PolyVec --> Poly1
    PolyVec --> PolyN
    Tower0 --> Poly0
    Tower1 --> Poly1
    TowerN --> PolyN
```

**Key Points:**

* Each coefficient of a DCRTPoly is stored as a vector of `Poly` objects
* The i-th `Poly` operates modulo qᵢ in NTT form
* Operations like addition and multiplication happen component-wise
* Parameters define the moduli, roots of unity, and cyclotomic order for all components

**Sources:**

* [src/pke/include/schemerns/rns-cryptoparameters.h L57-L58](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L57-L58)

---

## Summary Table: Key Classes and Their Roles

| Class | Purpose | Key Members | Usage Context |
| --- | --- | --- | --- |
| `ILParamsImpl<IntType>` | Single modulus parameters | `m_cyclotomicOrder`, `m_ciphertextModulus`, `m_rootOfUnity` | Building block for single-tower operations |
| `ILDCRTParams<IntType>` | Multi-modulus RNS parameters | `m_params` (vector of ILNativeParams), composite modulus | Defines RNS tower for DCRTPoly |
| `CryptoParametersRNS` | RNS crypto parameters with CRT tables | `m_params`, `m_paramsP`, `m_paramsQP`, precomputed tables | Scheme-agnostic RNS parameter container |
| `CryptoParametersCKKSRNS` | CKKS-specific RNS parameters | Scaling factors, bootstrap parameters | CKKS scheme implementation |
| `CryptoParametersBFVRNS` | BFV-specific RNS parameters | Multiplication technique tables, R basis | BFV scheme implementation |
| `CryptoParametersBGVRNS` | BGV-specific RNS parameters | PRE tables, noise flooding parameters | BGV scheme implementation |

**Sources:**

* [src/core/include/lattice/hal/default/ilparams.h L59-L90](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ilparams.h#L59-L90)
* [src/core/include/lattice/hal/default/ildcrtparams.h L69-L71](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/hal/default/ildcrtparams.h#L69-L71)
* [src/pke/include/schemerns/rns-cryptoparameters.h L47-L148](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L47-L148)
* [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h L47-L90](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h#L47-L90)
* [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h L47-L81](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h#L47-L81)
* [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h L47-L81](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h#L47-L81)