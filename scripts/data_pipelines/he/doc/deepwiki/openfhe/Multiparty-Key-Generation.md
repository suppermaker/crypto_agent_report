# Multiparty Key Generation

> **Relevant source files**
> * [src/core/include/lattice/constants-lattice.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h)
> * [src/core/lib/lattice/constants-lattice-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/constants-lattice-impl.cpp)
> * [src/pke/include/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md)
> * [src/pke/lib/keyswitch/keyswitch-bv.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp)
> * [src/pke/lib/keyswitch/keyswitch-hybrid.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp)
> * [src/pke/lib/schemebase/base-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp)
> * [src/pke/lib/schemebase/base-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp)
> * [src/pke/lib/schemerns/rns-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp)

## Purpose and Scope

This page documents the multiparty key generation subsystem in OpenFHE, which enables multiple parties to collaboratively generate cryptographic keys for threshold homomorphic encryption. This allows distributed computation where no single party possesses the complete secret key, providing enhanced security for collaborative encrypted computation scenarios.

For information about threshold decryption protocols, see [Threshold Decryption](/pfsongzw/openfhe-development/11.2-threshold-decryption). For interactive bootstrapping in multiparty settings, see [Interactive Bootstrapping](/pfsongzw/openfhe-development/11.3-interactive-bootstrapping).

---

## Overview

Multiparty key generation allows multiple parties to create a shared public key infrastructure where:

* The public key encrypts data that can only be decrypted by collaboration of multiple parties
* Evaluation keys enable homomorphic operations on jointly encrypted data
* The secret key is distributed across parties as shares (s₁, s₂, ..., sₙ) where the effective secret is s = s₁ + s₂ + ... + sₙ

The system supports two primary modes:

| Mode | Description | Use Case |
| --- | --- | --- |
| **Joint Key** | All parties contribute to a single public key where pk encrypts under s = Σsᵢ | Standard threshold FHE where parties jointly own data |
| **Fresh Key** | Each party generates independent key pairs | Proxy re-encryption scenarios where parties maintain separate keys |

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L52-L132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L52-L132)

---

## Multiparty Key Generation Modes

```mermaid
flowchart TD

subgraph Fresh_Key_Generation_Mode ["Fresh Key Generation Mode"]
end

subgraph Joint_Key_Generation_Mode ["Joint Key Generation Mode"]
end

P1F["Party 1Has existing pk"]
P2F["Party 2MultipartyKeyGen(cc, pk, fresh=true)"]
P3F["Party 3MultipartyKeyGen(cc, pk, fresh=true)"]
ResultF2["Party 2 KeyPairpk₂: (b₂, a)sk₂: s₂"]
ResultF3["Party 3 KeyPairpk₃: (b₃, a)sk₃: s₃"]
UseF["Each party has own pkUsed for PRE scenarios"]
P1J["Party 1KeyGen() → (pk₁, sk₁)"]
AggJ["MultipartyKeyGen(cc, [sk₁, sk₂, sk₃])"]
P2J["Party 2KeyGen() → (pk₂, sk₂)"]
P3J["Party 3KeyGen() → (pk₃, sk₃)"]
ResultJ["Joint KeyPairpk: (b₁+b₂+b₃, a)sk: s₁+s₂+s₃"]
UseJ["All parties use same pkDecrypt requires threshold"]

    P1F --> P2F
    P1F --> P3F
    P2F --> ResultF2
    P3F --> ResultF3
    ResultF2 --> UseF
    ResultF3 --> UseF
    P1J --> AggJ
    P2J --> AggJ
    P3J --> AggJ
    AggJ --> ResultJ
    ResultJ --> UseJ
```

### Joint Key Mode

In joint key mode, the secret key is additively shared: s = s₁ + s₂ + ... + sₙ. The public key is constructed such that:

* All parties use the same random element `a`
* Each party contributes noise: bᵢ = ns·eᵢ - a·sᵢ
* The final public key is: pk = (b₁ + b₂ + ... + bₙ, a)

This ensures that encryption under pk can only be decrypted with knowledge of all secret shares.

### Fresh Key Mode

In fresh key mode (controlled by `fresh=true` parameter), each party generates an independent key pair:

* Each party samples their own secret key sᵢ from the configured distribution
* Each party generates their own noise eᵢ
* The public key uses the same `a` element but fresh `b` = ns·e - a·s

This mode is used for proxy re-encryption where parties need separate key pairs.

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L83-L132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L83-L132)

---

## Key Generation from Private Key Vector

The `MultipartyKeyGen` function with a vector of private keys generates a joint public key:

```mermaid
flowchart TD

subgraph Output ["Output"]
end

subgraph MultipartyKeyGen_Process ["MultipartyKeyGen Process"]
end

subgraph Input ["Input"]
end

SK1["PrivateKey sk₁"]
SK2["PrivateKey sk₂"]
SKN["PrivateKey skₙ"]
CC["CryptoContext cc"]
Sum["Compute s = Σsᵢ[base-multiparty.cpp:60-62]"]
GenA["Generate uniform aDugType [line 66-67]"]
GenE["Generate Gaussian noise eDggType [line 69]"]
CalcB["b = ns·e - a·s[line 72-73]"]
PK["PublicKey(b, a)"]
SK["PrivateKeys = Σsᵢ"]

    SK1 --> Sum
    SK2 --> Sum
    SKN --> Sum
    CC --> GenA
    CC --> GenE
    Sum --> CalcB
    GenA --> CalcB
    GenE --> CalcB
    CalcB --> PK
    Sum --> SK
```

### Function Signature

```
KeyPair<Element> MultipartyKeyGen(
    CryptoContext<Element> cc,
    const std::vector<PrivateKey<Element>>& privateKeyVec,
    bool makeSparse = false
)
```

### Implementation Details

| Step | Operation | Line Reference |
| --- | --- | --- |
| 1. Sum secret keys | `s = Σ pk->GetPrivateElement()` | [base-multiparty.cpp L60-L62](https://github.com/pfsongzw/openfhe-development/blob/d8676598/base-multiparty.cpp#L60-L62) |
| 2. Sample uniform `a` | `DugType dug; a(dug, elementParams)` | [base-multiparty.cpp L66-L67](https://github.com/pfsongzw/openfhe-development/blob/d8676598/base-multiparty.cpp#L66-L67) |
| 3. Sample Gaussian noise | `e(dgg, elementParams)` | [base-multiparty.cpp <br> 69](https://github.com/pfsongzw/openfhe-development/blob/d8676598/base-multiparty.cpp#L69-L69) |
| 4. Compute public key | `b = ns·e - a·s` | [base-multiparty.cpp L72-L73](https://github.com/pfsongzw/openfhe-development/blob/d8676598/base-multiparty.cpp#L72-L73) |
| 5. Create KeyPair | Set pk=(b,a), sk=s | [base-multiparty.cpp L75-L79](https://github.com/pfsongzw/openfhe-development/blob/d8676598/base-multiparty.cpp#L75-L79) |

The noise scale `ns` is obtained from `cryptoParams->GetNoiseScale()` and scales the Gaussian noise to the appropriate level for the cryptographic parameters.

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L52-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L52-L80)

---

## Key Generation with Existing Public Key

The second `MultipartyKeyGen` variant allows a party to generate a key pair given an existing public key:

```mermaid
flowchart TD

subgraph Level_Adjustment ["Level Adjustment"]
end

subgraph Public_Key_Computation ["Public Key Computation"]
end

subgraph Secret_Key_Generation ["Secret Key Generation"]
end

subgraph Input_Parameters ["Input Parameters"]
end

CC["CryptoContext cc"]
PK["PublicKey publicKey(b₀, a)"]
Fresh["bool fresh"]
Dist["SecretKeyDist[line 96]"]
Gauss["s ~ DggType[line 98]"]
Tern["s ~ TugType[line 101]"]
Sparse["s ~ TugTypehamming=192[line 105]"]
GetA["Extract a from publicKey[line 112]"]
GenNoise["Generate e ~ DggType[line 113]"]
CalcB["b = ns·e - a·s[line 118]"]
FreshCheck["fresh?[line 119]"]
AddB0["b += b₀[line 120]"]
SkipAdd["Use b as-is"]
CheckSize["sizePK > sizeQ?[line 124]"]
Drop["s.DropLastElements[line 125]"]
NoDrop["Keep s as-is"]
Output["KeyPair(pk: (b, a),sk: s)"]

    Dist --> Gauss
    Dist --> Tern
    Dist --> Sparse
    FreshCheck --> AddB0
    FreshCheck --> SkipAdd
    CheckSize --> Drop
    CheckSize --> NoDrop
    CC --> Dist
    PK --> GetA
    Fresh --> FreshCheck
    Gauss --> CalcB
    Tern --> CalcB
    Sparse --> CalcB
    GetA --> CalcB
    GenNoise --> CalcB
    CalcB --> FreshCheck
    AddB0 --> CheckSize
    SkipAdd --> CheckSize
    Drop --> Output
    NoDrop --> Output
```

### Secret Key Distribution

The secret key is sampled according to the configured distribution:

| Distribution | Sampling Method | Security Property | Line Reference |
| --- | --- | --- | --- |
| `GAUSSIAN` | Discrete Gaussian Generator (DGG) | Standard RLWE assumption | [base-multiparty.cpp <br> 98](https://github.com/pfsongzw/openfhe-development/blob/d8676598/base-multiparty.cpp#L98-L98) |
| `UNIFORM_TERNARY` | Ternary Uniform Generator (TUG) | Coefficients in {-1, 0, 1} | [base-multiparty.cpp <br> 101](https://github.com/pfsongzw/openfhe-development/blob/d8676598/base-multiparty.cpp#L101-L101) |
| `SPARSE_TERNARY` | TUG with hamming weight 192 | Sparse ternary, 192 non-zero | [base-multiparty.cpp <br> 105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/base-multiparty.cpp#L105-L105) |
| `SPARSE_ENCAPSULATED` | TUG with hamming weight 192 | Used for efficient bootstrapping | [base-multiparty.cpp <br> 105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/base-multiparty.cpp#L105-L105) |

### Joint vs Fresh Mode

* **Joint Mode (`fresh=false`)**: The generated `b` is added to the existing public key's `b₀`, creating an aggregated public key: `b_new = ns·e - a·s + b₀`
* **Fresh Mode (`fresh=true`)**: The generated `b` is used as-is without adding to `b₀`, creating an independent key pair

### Level Adjustment

If the public key parameters (`paramsPK`) have more RNS towers than the element parameters, the secret key is adjusted by dropping the excess towers to match the ciphertext modulus chain.

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L83-L132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L83-L132)

---

## Evaluation Key Generation

Evaluation keys enable homomorphic operations on encrypted data. In multiparty settings, each party must generate their share of evaluation keys, which are then aggregated.

### Key Switching Key Generation

```mermaid
flowchart TD

subgraph Used_By ["Used By"]
end

subgraph MultiKeySwitchGen ["MultiKeySwitchGen"]
end

OldSK["PrivateKeyoldPrivateKey"]
NewSK["PrivateKeynewPrivateKey"]
EvalKey["EvalKeyevalKey (optional)"]
Delegate["Delegates toKeySwitchGen[line 138]"]
Result["EvalKeyfor switching"]
KSHYBRID["KeySwitchHYBRID::KeySwitchGenInternal"]
KSBV["KeySwitchBV::KeySwitchGenInternal"]

    OldSK --> Delegate
    NewSK --> Delegate
    EvalKey --> Delegate
    Delegate --> Result
    Delegate --> KSHYBRID
    Delegate --> KSBV
```

The `MultiKeySwitchGen` function generates a key switching evaluation key that transforms ciphertexts encrypted under `oldPrivateKey` to be encrypted under `newPrivateKey`. It delegates to the underlying key switching implementation (BV or HYBRID).

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L135-L139](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L135-L139)

### Automorphism Key Generation

```mermaid
flowchart TD

subgraph Output ["Output"]
end

subgraph MultiEvalAutomorphismKeyGen_Process ["MultiEvalAutomorphismKeyGen Process"]
end

subgraph Input ["Input"]
end

SK["PrivateKeyprivateKey"]
EKMap["MapevalKeyMap"]
Indices["vectorindexList"]
ExtractS["Extract s from privateKey[line 145]"]
GetN["N = s.GetRingDimension()[line 146]"]
ValidateSize["Validate indexList.size() ≤ N-1[line 148-149]"]
Loop["For each index i[line 156]"]
CalcInv["index = i⁻¹ mod 2N[line 159]"]
Precompute["PrecomputeAutoMap(N, index)[line 161]"]
Transform["sPermuted = s.AutomorphismTransform[line 163]"]
CheckKey["Verify evalKeyMap[i] exists[line 167-170]"]
GenKey["MultiKeySwitchGen(privateKey, privateKeyPermuted,evalKeyMap[i])[line 172]"]
ResultMap["Mapresult"]

    SK --> ExtractS
    EKMap --> CheckKey
    Indices --> Loop
    ExtractS --> Loop
    GetN --> ValidateSize
    Loop --> CalcInv
    CalcInv --> Precompute
    Precompute --> Transform
    Transform --> CheckKey
    CheckKey --> GenKey
    GenKey --> ResultMap
```

The automorphism key generation process:

1. **Extracts** the secret polynomial s from the private key
2. **Validates** that the index list doesn't exceed the ring dimension
3. **For each index** i in the list:
* Computes the modular inverse: `index = i⁻¹ mod 2N`
* Precomputes the automorphism map for efficient transformation
* Applies automorphism to s: `sPermuted = s.AutomorphismTransform(index, vec)`
* Verifies the corresponding evaluation key exists in the map
* Generates key switching key from s to sPermuted using the existing evaluation key

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L142-L175](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L142-L175)

### Rotation Key Generation

```mermaid
flowchart TD

subgraph MultiEvalAtIndexKeyGen ["MultiEvalAtIndexKeyGen"]
end

SK["PrivateKey"]
EKMap["EvalKeyMap"]
RotIndices["vectorindexList"]
GetM["M = GetCyclotomicOrder()[line 183]"]
Convert["Scheme?[line 188]"]
CKKS["FindAutomorphismIndex2nComplex[line 188]"]
Other["FindAutomorphismIndex2n[line 189]"]
AutoIndices["vectorautoIndices"]
Call["MultiEvalAutomorphismKeyGen(privateKey, evalKeyMap,autoIndices)[line 192]"]
Result["Map"]

    Convert --> CKKS
    Convert --> Other
    CKKS --> AutoIndices
    Other --> AutoIndices
    SK --> GetM
    EKMap --> Call
    RotIndices --> Convert
    AutoIndices --> Call
    Call --> Result
```

Rotation keys enable cyclic rotations of encrypted vectors. The function:

* Converts rotation indices to automorphism indices based on the scheme
* For CKKS: Uses `FindAutomorphismIndex2nComplex` to handle complex number rotations
* For BFV/BGV: Uses `FindAutomorphismIndex2n` for integer rotations
* Delegates to `MultiEvalAutomorphismKeyGen` with converted indices

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L178-L193](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L178-L193)

### Summation Key Generation

```mermaid
flowchart TD

subgraph MultiEvalSumKeyGen ["MultiEvalSumKeyGen"]
end

SK["PrivateKey"]
EKMap["EvalKeyMap"]
GetBatch["batchSize = GetBatchSize()[line 201]"]
GetM["M = GetCyclotomicOrder()[line 202]"]
CheckBatch["batchSize > 1?[line 206]"]
EmptyIndices["indices = []"]
CalcSize["isize = ceil(log₂(batchSize)) - 1[line 207]"]
InitG["g = 5[line 209]"]
LoopGen["For i in 0..isize[line 210]"]
AddG["indices.push_back(g)[line 211]"]
Square["g = (g × g) mod M[line 212]"]
CheckCondition["2×batchSize < M?[line 214]"]
AddG2["indices.push_back(g)[line 215]"]
AddM["indices.push_back(M-1)[line 217]"]
CallGen["MultiEvalAutomorphismKeyGen[line 220]"]
Result["Map"]

    CheckBatch --> EmptyIndices
    CheckBatch --> CalcSize
    CalcSize --> InitG
    InitG --> LoopGen
    LoopGen --> AddG
    AddG --> Square
    Square --> LoopGen
    LoopGen --> CheckCondition
    CheckCondition --> AddG2
    CheckCondition --> AddM
    AddG2 --> CallGen
    AddM --> CallGen
    EmptyIndices --> CallGen
    SK --> GetBatch
    EKMap --> CallGen
    CallGen --> Result
```

Summation keys enable efficient computation of `EvalSum` operations using a logarithmic-depth tree of rotations. The key generation:

1. **Computes** required rotation indices based on batch size
2. **Generates** powers of the generator g=5 modulo M
3. **Creates** approximately log₂(batchSize) automorphism keys
4. **Adds** a final key for the last rotation (g or M-1 depending on whether 2×batchSize < M)

The indices follow the pattern: [5, 25, 625, ...] mod M, enabling binary tree aggregation.

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L196-L221](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L196-L221)

---

## Key Aggregation Functions

Key aggregation combines evaluation keys from multiple parties into joint evaluation keys.

### Public Key Aggregation

```mermaid
flowchart TD

subgraph MultiAddPubKeys ["MultiAddPubKeys"]
end

PK1["PublicKey pk₁(b₁, a)"]
PK2["PublicKey pk₂(b₂, a)"]
Extract1["Extract b₁, a[line 295-297]"]
Extract2["Extract b₂[line 296]"]
Add["b_sum = b₁ + b₂[line 298]"]
Create["PublicKey(b_sum, a)[line 298]"]
Result["PublicKey(b₁+b₂, a)"]

    PK1 --> Extract1
    PK2 --> Extract2
    Extract1 --> Add
    Extract2 --> Add
    Add --> Create
    Create --> Result
```

Adds two public keys by:

* Extracting the `b` components from both keys
* Adding them: `b_sum = b₁ + b₂`
* Keeping the same `a` component
* Creating a new public key with `(b_sum, a)`

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L291-L301](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L291-L301)

### Evaluation Key Aggregation

```mermaid
flowchart TD

subgraph MultiAddEvalKeys ["MultiAddEvalKeys"]
end

EK1["EvalKey₁aVector, bVector₁"]
EK2["EvalKey₂aVector, bVector₂"]
GetA["Extract common aVector[line 309]"]
GetB1["Extract bVector₁[line 310]"]
GetB2["Extract bVector₂[line 311]"]
Loop["For i in 0..a.size()[line 316]"]
AddB["b[i] = b₁[i] + b₂[i][line 317]"]
Create["Create EvalKeyRelinImpl[line 307]"]
SetA["SetAVector(a)[line 320]"]
SetB["SetBVector(b)[line 321]"]
Result["EvalKey(a, b₁+b₂)"]

    EK1 --> GetA
    EK1 --> GetB1
    EK2 --> GetB2
    GetA --> Loop
    GetB1 --> Loop
    GetB2 --> Loop
    Loop --> AddB
    AddB --> SetB
    GetA --> SetA
    Create --> SetA
    SetA --> SetB
    SetB --> Result
```

Adds two evaluation keys by:

* Extracting the common `aVector` (same for both keys)
* Extracting both `bVector₁` and `bVector₂`
* Element-wise addition: `b[i] = b₁[i] + b₂[i]` for all i
* Creating new evaluation key with `(a, b_sum)`

**Note:** `MultiAddEvalKeys` is the general version, while `MultiAddEvalMultKeys` additionally adds both `a` vectors (for multiplication keys where both vectors differ).

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L304-L323](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L304-L323)

 [src/pke/lib/schemebase/base-multiparty.cpp L326-L350](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L326-L350)

### Map-Based Key Aggregation

```mermaid
flowchart TD

subgraph MultiAddEvalAutomorphismKeys ["MultiAddEvalAutomorphismKeys"]
end

Map1["MapevalKeyMap₁"]
Map2["MapevalKeyMap₂"]
Iterate["For each (index, key₁)in evalKeyMap₁[line 391]"]
Find["Find index in evalKeyMap₂[line 392]"]
Check["Found?[line 393]"]
AddKeys["resultMap[index] =MultiAddEvalKeys(key₁, key₂)[line 394]"]
Skip["Skip this index"]
Result["MapresultMap"]

    Check --> AddKeys
    Check --> Skip
    Iterate --> Find
    Find --> Check
    Map1 --> Iterate
    Map2 --> Find
    AddKeys --> Result
```

Aggregates two maps of evaluation keys by:

1. Iterating through all indices in the first map
2. Finding matching indices in the second map
3. For each matching index, calling `MultiAddEvalKeys` to aggregate the keys
4. Storing the result in the output map

Only indices present in **both** maps are included in the result.

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L386-L398](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L386-L398)

 [src/pke/lib/schemebase/base-multiparty.cpp L401-L413](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L401-L413)

---

## Multiplication Evaluation Key Generation

The `MultiMultEvalKey` function generates a party's contribution to a multiplication evaluation key by "re-randomizing" an existing evaluation key with the party's secret key.

```mermaid
flowchart TD

subgraph MultiMultEvalKey ["MultiMultEvalKey"]
end

SK["PrivateKeyprivateKey (s)"]
EK["EvalKeyevalKey"]
ExtractS["Extract secret s[line 367]"]
GetA0["aVector₀ = evalKey.GetAVector()[line 364]"]
GetB0["bVector₀ = evalKey.GetBVector()[line 365]"]
GetNS["ns = GetNoiseScale()[line 368]"]
GetDGG["dgg = GetDiscreteGaussianGenerator()[line 359]"]
Loop["For i in 0..a₀.size()[line 375]"]
GenNoise["e_i ~ dgg[line 376-377]"]
CalcA["a[i] = a₀[i] × s + ns × e_i[line 376]"]
CalcB["b[i] = b₀[i] × s + ns × e_i[line 377]"]
CreateEK["Create EvalKeyRelinImpl[line 362]"]
SetVectors["SetAVector(a)SetBVector(b)[line 380-381]"]
Result["EvalKey(a₀×s + noise,b₀×s + noise)"]

    SK --> ExtractS
    EK --> GetA0
    EK --> GetB0
    ExtractS --> Loop
    GetA0 --> Loop
    GetB0 --> Loop
    GetNS --> Loop
    GetDGG --> GenNoise
    Loop --> CalcA
    Loop --> CalcB
    CalcA --> SetVectors
    CalcB --> SetVectors
    CreateEK --> SetVectors
    SetVectors --> Result
```

### Purpose

This function is used in threshold FHE scenarios where:

* An initial evaluation key is generated (often by one party or through aggregation)
* Other parties need to generate their own shares that maintain the evaluation key structure
* The result preserves the homomorphic properties while distributing trust

### Algorithm

For each element i in the evaluation key vectors:

* `a[i] = a₀[i] × s + ns × e_i` (multiply by secret and add fresh noise)
* `b[i] = b₀[i] × s + ns × e_i` (same operation on b vector)

The noise `e_i` is freshly sampled from the discrete Gaussian generator for each element, ensuring semantic security.

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L353-L383](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L353-L383)

 [src/pke/lib/schemerns/rns-multiparty.cpp L172-L233](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L172-L233)

---

## Implementation Comparison: Base vs RNS

The multiparty operations have both base implementations and RNS-specific implementations that handle the tower structure of DCRT polynomials.

### RNS-Specific Enhancements

| Operation | Base Implementation | RNS Implementation | Key Difference |
| --- | --- | --- | --- |
| `MultipartyDecryptLead` | Standard noise flooding | Multiple noise modes | Supports `NOISE_FLOODING_MULTIPARTY` mode with CRT basis expansion |
| `MultipartyDecryptMain` | Standard noise flooding | Multiple noise modes | Handles level adjustment and CRT structure |
| `MultiMultEvalKey` | Single element params | QP basis extension | Extends secret key to Q∪P basis for HYBRID key switching |

### HYBRID Key Switching in Multiparty

For HYBRID key switching (see [HYBRID Key Switching](/pfsongzw/openfhe-development/10.2-hybrid-key-switching)), the multiparty implementation extends the secret key to the QP basis:

```mermaid
flowchart TD

subgraph RNS_MultiMultEvalKey_with_HYBRID ["RNS MultiMultEvalKey with HYBRID"]
end

SK["Secret Key sin basis Q"]
Clone["s_ext = s.Clone()[line 206]"]
ToCoeff["s_ext.SetFormat(COEFFICIENT)[line 208]"]
CreateQP["Create DCRTPoly in QP basis[line 209]"]
LoopQ["For i in 0..sizeQ[line 211-213]"]
CopyQ["s_ext[i] = s[i]"]
LoopP["For j in sizeQ..sizeQP[line 215-221]"]
SwitchMod["Switch s[0] to modulus p_j[line 218]"]
CopyP["s_ext[j] = switched element"]
ToEval["s_ext.SetFormat(EVALUATION)[line 222]"]
GenKeys["Generate a[i], b[i] for all ia[i] = a₀[i]×s_ext + ns×e_ib[i] = b₀[i]×s_ext + ns×e_i[line 224-227]"]
Result["EvalKey in QP basis"]

    SK --> Clone
    Clone --> ToCoeff
    ToCoeff --> CreateQP
    CreateQP --> LoopQ
    LoopQ --> CopyQ
    CopyQ --> LoopP
    LoopP --> SwitchMod
    SwitchMod --> CopyP
    CopyP --> ToEval
    ToEval --> GenKeys
    GenKeys --> Result
```

The RNS implementation:

1. Clones the secret key (originally in basis Q)
2. Creates extended DCRT polynomial in QP basis (Q ∪ P where P is auxiliary modulus)
3. Copies Q components directly
4. For P components: switches modulus of s[0] to each p_j using `SwitchModulus`
5. Generates evaluation key vectors using the extended secret key

This is necessary for HYBRID key switching which operates in the extended QP basis for better noise management.

**Sources:** [src/pke/lib/schemerns/rns-multiparty.cpp L172-L233](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L172-L233)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L48-L135](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L48-L135)

---

## Typical Multiparty Key Generation Workflow

```

```

### Workflow Stages

1. **Individual Key Generation**: Each party independently generates their own KeyPair using standard `KeyGen()`
2. **Joint Public Key Creation**: Parties securely share their secret keys (or just provide them to the aggregator), which computes the joint public key using `MultipartyKeyGen` with the vector of private keys
3. **Evaluation Key Generation**: Each party generates their share of evaluation keys (multiplication, rotation, etc.) using the joint public key and their individual secret key
4. **Key Aggregation**: The evaluation keys are combined using `MultiAddEvalKeys`, `MultiAddEvalMultKeys`, or `MultiAddEvalAutomorphismKeys` to create joint evaluation keys
5. **Operations**: The system is now ready for homomorphic operations using the joint keys. Decryption requires threshold protocols (see [Threshold Decryption](/pfsongzw/openfhe-development/11.2-threshold-decryption))

**Sources:** [src/pke/lib/schemebase/base-multiparty.cpp L52-L413](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L52-L413)

---

## Security Considerations

### Secret Key Distribution

The choice of `SecretKeyDist` affects both security and efficiency:

* **GAUSSIAN**: Standard RLWE security, higher noise but full security proof
* **UNIFORM_TERNARY**: More efficient, coefficients in {-1, 0, 1}, widely used default
* **SPARSE_TERNARY**: Even more efficient, Hamming weight 192, suitable for most applications
* **SPARSE_ENCAPSULATED**: Optimized for bootstrapping scenarios

### Noise Flooding

The system uses noise flooding to ensure security in multiparty scenarios:

* Fresh Gaussian noise is added during key generation: `ns × e`
* The noise scale `ns` is configured via cryptographic parameters
* In decryption, additional noise flooding protects against side-channel attacks (see [Threshold Decryption](/pfsongzw/openfhe-development/11.2-threshold-decryption))

### Fresh vs Joint Mode

* **Joint Mode**: Provides stronger security as the complete secret key is never held by a single party
* **Fresh Mode**: Used when parties need independent keys, such as in proxy re-encryption scenarios

**Sources:** [src/core/include/lattice/constants-lattice.h L44-L51](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h#L44-L51)

 [src/pke/lib/schemebase/base-multiparty.cpp L52-L132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L52-L132)