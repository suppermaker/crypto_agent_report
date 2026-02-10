# Key Generation and Management

> **Relevant source files**
> * [src/core/include/lattice/constants-lattice.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h)
> * [src/core/lib/lattice/constants-lattice-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/constants-lattice-impl.cpp)
> * [src/pke/include/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md)
> * [src/pke/include/cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h)
> * [src/pke/include/schemebase/base-advancedshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-advancedshe.h)
> * [src/pke/include/schemebase/base-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h)
> * [src/pke/include/schemebase/base-scheme.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h)
> * [src/pke/lib/cryptocontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp)
> * [src/pke/lib/keyswitch/keyswitch-bv.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp)
> * [src/pke/lib/keyswitch/keyswitch-hybrid.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp)
> * [src/pke/lib/schemebase/base-advancedshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp)
> * [src/pke/lib/schemebase/base-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp)
> * [src/pke/lib/schemebase/base-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp)
> * [src/pke/lib/schemebase/base-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp)
> * [src/pke/lib/schemebase/base-scheme.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-scheme.cpp)
> * [src/pke/lib/schemerns/rns-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp)

This document covers the key generation and management system in OpenFHE. It explains how cryptographic keys are generated, stored, and accessed through the `CryptoContextImpl` interface. For information about using keys in homomorphic operations, see [Basic Operations](/pfsongzw/openfhe-development/2.3-basic-operations). For multiparty protocols involving distributed key generation, see [Multiparty and Threshold FHE](/pfsongzw/openfhe-development/11-multiparty-and-threshold-fhe).

## Overview

OpenFHE implements a centralized key management system where:

* **Key pairs** (public/private) are generated through `KeyGen()`
* **Evaluation keys** enable advanced operations (multiplication, rotation, summation)
* **Keys are cached globally** in static maps indexed by `keyTag` strings
* **Key generation delegates** to scheme-specific implementations

All key operations are accessed through the `CryptoContextImpl` class, which acts as a facade over the underlying scheme implementations.

---

## Key Types and Generation Flow

```mermaid
flowchart TD

User["User Application"]
KeyGen["cc->KeyGen()"]
PrivKey["PrivateKey"]
PubKey["PublicKey"]
SecretElement["Secret Element sGAUSSIAN / UNIFORM_TERNARYSPARSE_TERNARY / SPARSE_ENCAPSULATED"]
PublicElements["Public Elements (b, a)b = nse - as"]
EvalKeys["Evaluation Key Generation"]
MultKey["EvalMultKeyGen()→ s_evalMultKeyMap[keyTag]"]
RotKey["EvalAutomorphismKeyGen()→ s_evalAutomorphismKeyMap[keyTag]"]
SumKey["EvalSumKeyGen()→ s_evalAutomorphismKeyMap[keyTag]"]
MultKeyDesc["Relinearization KeysFor depth-2 to depth-1ciphertext conversion"]
RotKeyDesc["Automorphism KeysFor cyclic rotationsIndexed by rotation index"]
SumKeyDesc["Summation KeysSubset of rotation keysLog-depth summation"]

    User --> KeyGen
    KeyGen --> PrivKey
    KeyGen --> PubKey
    PrivKey --> SecretElement
    PubKey --> PublicElements
    PrivKey --> EvalKeys
    EvalKeys --> MultKey
    EvalKeys --> RotKey
    EvalKeys --> SumKey
    MultKey --> MultKeyDesc
    RotKey --> RotKeyDesc
    SumKey --> SumKeyDesc
```

**Figure 1: Key Generation Flow and Key Types**

Sources: [src/pke/include/cryptocontext.h L259-L261](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L259-L261)

 [src/pke/lib/cryptocontext.cpp L70-L166](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L70-L166)

---

## Key Pair Generation

### KeyGen Operation

The `KeyGen()` method generates a public-private key pair. The process delegates to the scheme's `KeyGenInternal()` implementation:

```mermaid
flowchart TD

A["cc->KeyGen()"]
B["SchemeBase::KeyGen()"]
C["PKEBase::KeyGenInternal()"]
D["Generate Secret Key s"]
D1["Distribution Type:GAUSSIAN / UNIFORM_TERNARYSPARSE_TERNARY / SPARSE_ENCAPSULATED"]
E["Generate Public Key"]
E1["Sample a ← U(R_q)"]
E2["Sample e ← χ"]
E3["b = ns·e - a·s"]
F["KeyPair(secretKey, publicKey)"]
G["Set keyTag"]

    A --> B
    B --> C
    C --> D
    D --> D1
    D --> E
    E --> E1
    E --> E2
    E --> E3
    E3 --> F
    F --> G
```

**Figure 2: KeyGen Internal Flow**

### Secret Key Distributions

| Distribution | Description | Use Case | Hamming Weight |
| --- | --- | --- | --- |
| `GAUSSIAN` | Discrete Gaussian | Standard security | N/A |
| `UNIFORM_TERNARY` | Uniform ternary {-1,0,1} | Default, all schemes | ~N/2 |
| `SPARSE_TERNARY` | Sparse ternary | Optimized operations | 192 |
| `SPARSE_ENCAPSULATED` | Dual sparsity | Bootstrapping optimization | 32 (boot), 192 (ops) |

The secret key distribution is configured in `CryptoParameters` and accessed during key generation:

Sources: [src/pke/lib/schemebase/base-pke.cpp L47-L98](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp#L47-L98)

 [src/core/include/lattice/constants-lattice.h L44-L51](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h#L44-L51)

 [src/core/lib/lattice/constants-lattice-impl.cpp L40-L93](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/constants-lattice-impl.cpp#L40-L93)

### KeyTag System

Each key pair is assigned a unique `keyTag` string that serves as an identifier:

* Generated automatically during `KeyGen()`
* Used to index evaluation keys in global caches
* Ensures ciphertexts and keys are properly matched
* Enables key serialization and retrieval

Sources: [src/pke/lib/schemebase/base-pke.cpp L92-L97](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp#L92-L97)

---

## Evaluation Key Generation

### Multiplication Keys (Relinearization)

`EvalMultKeyGen()` generates keys to reduce ciphertext size after multiplication. A multiplication produces a depth-2 ciphertext (3 elements), which must be relinearized back to depth-1 (2 elements):

```mermaid
flowchart TD

A["cc->EvalMultKeyGen(privateKey)"]
B["Check s_evalMultKeyMap[keyTag]"]
C["Generate New Key"]
D["Return Cached"]
E["LeveledSHEBase::EvalMultKeyGen()"]
F["Create s² from privateKey"]
G["KeySwitchGen(s², s)"]
H["Store in s_evalMultKeyMap[keyTag]"]
I["Return EvalKey"]

    A --> B
    B --> C
    B --> D
    C --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Figure 3: EvalMultKeyGen Flow**

For schemes requiring multiple relinearization keys (higher-degree relinearization), `EvalMultKeysGen()` generates a vector of keys:

Sources: [src/pke/lib/cryptocontext.cpp L70-L87](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L70-L87)

 [src/pke/lib/schemebase/base-leveledshe.cpp L136-L163](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L136-L163)

### Automorphism Keys (Rotations)

`EvalAutomorphismKeyGen()` generates keys for automorphism operations, primarily used for rotations:

```mermaid
flowchart TD

A["EvalAutomorphismKeyGen(privateKey, indexList)"]
B["For each index i in indexList"]
C["Compute inverse: i⁻¹ mod M"]
D["Precompute automorphism map"]
E["Apply automorphism: s'ᵢ = σᵢ(s)"]
F["KeySwitchGen(s, s'ᵢ)"]
G["evalKeys[i] = EvalKey"]
H["Return map"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

**Figure 4: Automorphism Key Generation**

The generated keys are stored in a map where:

* **Key**: Automorphism index (e.g., rotation amount)
* **Value**: `EvalKey` enabling the transformation

Sources: [src/pke/lib/schemebase/base-leveledshe.cpp L348-L386](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L348-L386)

### Summation Keys

`EvalSumKeyGen()` generates a subset of automorphism keys specifically for efficient summation:

```mermaid
flowchart TD

subgraph Indices_for_Powerof2_Rotations ["Indices for Power-of-2 Rotations"]
end

A["EvalSumKeyGen(privateKey)"]
B["GetScheme()->EvalSumKeyGen()"]
C["Generate rotation indicesfor log-depth summation"]
D["Call EvalAutomorphismKeyGen()"]
E["Insert into s_evalAutomorphismKeyMap"]
F["Batch size = NIndices: g, g², g⁴, ..., g^(2^k)where g = 5 (generator)"]

    A --> B
    B --> C
    C --> D
    D --> E
    C --> F
```

**Figure 5: EvalSumKeyGen Process**

For row and column summations in matrix-encoded data:

* `EvalSumRowsKeyGen()` - generates keys for row-wise summation
* `EvalSumColsKeyGen()` - generates keys for column-wise summation

Sources: [src/pke/lib/cryptocontext.cpp L130-L166](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L130-L166)

### At-Index Keys (Generic Rotations)

`EvalAtIndexKeyGen()` is a convenience wrapper that converts integer rotation indices to automorphism indices:

Sources: [src/pke/lib/cryptocontext.cpp L259-L269](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L259-L269)

 [src/pke/lib/schemebase/base-leveledshe.cpp L473-L481](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L473-L481)

---

## Global Key Cache System

### Static Key Maps

OpenFHE maintains two primary static maps for evaluation keys:

```
// From src/pke/include/cryptocontext.h:259-261
static std::map<std::string, std::vector<EvalKey<Element>>> s_evalMultKeyMap;
static std::map<std::string, std::shared_ptr<std::map<uint32_t, EvalKey<Element>>>> s_evalAutomorphismKeyMap;
```

**Key Cache Architecture:**

```mermaid
flowchart TD

subgraph s_evalAutomorphismKeyMap ["s_evalAutomorphismKeyMap"]
end

subgraph s_evalMultKeyMap ["s_evalMultKeyMap"]
end

M1["keyTag1 → vector"]
M2["keyTag2 → vector"]
M3["keyTag3 → vector"]
A1["keyTag1 → map{index1: EvalKey,index2: EvalKey, ...}"]
A2["keyTag2 → map{index1: EvalKey,index5: EvalKey, ...}"]
Mult["EvalMult Operation"]
Rotate["EvalRotate(index2)"]
Sum["EvalSum"]

    Mult --> M1
    Rotate --> A1
    Sum --> A1
```

**Figure 6: Global Key Cache Structure**

### Key Cache Operations

| Operation | Method | Description |
| --- | --- | --- |
| **Insert** | `InsertEvalMultKey()` | Add/replace mult keys for keyTag |
|  | `InsertEvalAutomorphismKey()` | Add/merge automorphism keys for keyTag |
| **Retrieve** | `GetEvalMultKeyVector()` | Get mult keys, throw if not found |
|  | `GetEvalAutomorphismKeyMap()` | Get automorphism map, throw if not found |
|  | `GetPartialEvalAutomorphismKeyMapPtr()` | Get subset of keys by index list |
| **Clear** | `ClearEvalMultKeys()` | Clear all mult keys |
|  | `ClearEvalMultKeys(keyTag)` | Clear mult keys for specific keyTag |
|  | `ClearEvalMultKeys(cc)` | Clear mult keys for specific context |
|  | `ClearEvalAutomorphismKeys()` | Clear all automorphism keys |

Sources: [src/pke/lib/cryptocontext.cpp L90-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L90-L362)

### Key Insertion Logic

The insertion methods handle merging of new keys with existing keys:

```mermaid
flowchart TD

A["InsertEvalAutomorphismKey(map, keyTag)"]
B["Map empty?"]
Z["Return"]
C["Get or create keyTag entry"]
D["Existing keysfor keyTag?"]
E["Insert full map"]
F["Get unique indices"]
G["For each new unique index"]
H["Insert key[index]"]
I["Merge complete"]

    A --> B
    B --> Z
    B --> C
    C --> D
    D --> E
    D --> F
    F --> G
    G --> H
    H --> I
```

**Figure 7: Automorphism Key Insertion Flow**

This design allows incremental key generation - you can call `EvalAtIndexKeyGen()` multiple times with different index lists, and only new indices will be generated.

Sources: [src/pke/lib/cryptocontext.cpp L332-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L332-L362)

---

## Key Retrieval and Usage

### Retrieval Flow

```mermaid
flowchart TD

A["Homomorphic Operation(EvalMult, EvalRotate, etc)"]
B["Get keyTag from ciphertext"]
C["Lookup in global cache"]
D["Key found?"]
E["Use key in operation"]
F["THROW exception"]
G["User must callEvalXXXKeyGen() first"]

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    F --> G
```

**Figure 8: Key Retrieval During Operations**

### Example: EvalMult Key Usage

When `EvalMult()` is called with an evaluation key parameter:

1. Multiply ciphertexts → produces depth-2 ciphertext with 3 elements
2. Apply `KeySwitchCore()` on 3rd element using `EvalMultKey`
3. Add result to first two elements
4. Resize to 2 elements (relinearization complete)

Sources: [src/pke/lib/schemebase/base-leveledshe.cpp L182-L199](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L182-L199)

### Example: EvalAtIndex Key Usage

```mermaid
sequenceDiagram
  participant User
  participant CryptoContext
  participant Cache
  participant Scheme

  User->CryptoContext: EvalAtIndex(ct, index=5)
  CryptoContext->Cache: Get keyTag from ct
  Cache-->CryptoContext: GetEvalAutomorphismKeyMap(keyTag)
  CryptoContext->Scheme: map<uint32_t, EvalKey>
  Scheme-->User: Find key for index 5
```

**Figure 9: Key Lookup During Rotation**

Sources: [src/pke/lib/cryptocontext.cpp L390-L398](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L390-L398)

---

## Multiparty Key Generation

For threshold FHE scenarios, OpenFHE provides multiparty key generation where multiple parties collaboratively generate keys:

### Joint Key Generation

```mermaid
flowchart TD

A["Party 1"]
K1["KeyPair 1(pk1, sk1)"]
B["Party 2"]
K2["KeyPair 2(pk2, sk2)"]
C["Party 3"]
K3["KeyPair 3(pk3, sk3)"]
M["MultipartyKeyGen(cc, {sk1, sk2, sk3})"]
J["Joint Key Pair"]
JS["s_joint = s1 + s2 + s3"]
JP["pk_joint = (b_joint, a)b_joint = ns·e - a·s_joint"]

    A --> K1
    B --> K2
    C --> K3
    K1 --> M
    K2 --> M
    K3 --> M
    M --> J
    J --> JS
    J --> JP
```

**Figure 10: Joint Multiparty Key Generation**

### Multiparty Evaluation Keys

```mermaid
flowchart TD

A["MultiKeySwitchGen(oldKey, newKey, evalKey)"]
B["Generates key switch from oldKey to newKeyusing existing evalKey as basis"]
C["MultiEvalAutomorphismKeyGen(privateKey, evalKeyMap, indices)"]
D["For each index i"]
E["Get existing evalKey[i] from map"]
F["Generate additional key component"]
G["Combine with existing key"]
H["MultiAddEvalKeys(evalKey1, evalKey2)"]
I["Component-wise addition of keysEnables key aggregation"]

    A --> B
    C --> D
    D --> E
    E --> F
    F --> G
    H --> I
```

**Figure 11: Multiparty Evaluation Key Operations**

Key multiparty operations:

* `MultipartyKeyGen()` - aggregate secret keys from multiple parties
* `MultiKeySwitchGen()` - generate key switch for multiparty setting
* `MultiEvalAutomorphismKeyGen()` - generate rotation keys incrementally
* `MultiEvalSumKeyGen()` - generate summation keys for multiparty
* `MultiAddEvalKeys()` - combine evaluation keys from different parties
* `MultiAddEvalMultKeys()` - combine relinearization keys

Sources: [src/pke/lib/schemebase/base-multiparty.cpp L52-L413](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L52-L413)

---

## Key Serialization

OpenFHE provides comprehensive serialization support for all key types:

### Serialization Methods

| Method | Purpose |
| --- | --- |
| `SerializeEvalMultKey(stream, sertype, keyTag)` | Serialize all or specific mult keys |
| `DeserializeEvalMultKey(stream, sertype)` | Deserialize mult keys |
| `SerializeEvalAutomorphismKey(stream, sertype, keyTag)` | Serialize all or specific automorphism keys |
| `SerializeEvalAutomorphismKey(stream, sertype, keyTag, indexList)` | Serialize specific indices only |
| `DeserializeEvalAutomorphismKey(stream, sertype)` | Deserialize automorphism keys |
| `SerializeEvalSumKey()` | Wrapper for automorphism key serialization |
| `DeserializeEvalSumKey()` | Wrapper for automorphism key deserialization |

### Serialization Flow

```mermaid
flowchart TD

subgraph Deserialization ["Deserialization"]
end

subgraph Serialization ["Serialization"]
end

A["Key Cache"]
B["SerializeEvalMultKey()"]
C["Stream/File"]
D["Stream/File"]
E["DeserializeEvalMultKey()"]
F["Reconstruct Keys"]
G["InsertEvalMultKey()"]
H["Key Cache"]

    A --> B
    B --> C
    D --> E
    E --> F
    F --> G
    G --> H
    C --> D
```

**Figure 12: Key Serialization and Deserialization**

### Partial Serialization

For efficiency, you can serialize only specific automorphism keys:

```
// Serialize only keys for indices {1, 5, 10}
std::vector<uint32_t> indices = {1, 5, 10};
cc->SerializeEvalAutomorphismKey(stream, SerType::BINARY, keyTag, indices);
```

This is useful when:

* Different computation nodes need different subsets of keys
* Reducing network transfer size in distributed settings
* Storing only necessary keys for specific operation sequences

Sources: [src/pke/include/cryptocontext.h L642-L903](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L642-L903)

 [src/pke/lib/cryptocontext.cpp L642-L704](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L642-L704)

---

## Key Management Best Practices

### Initialization Sequence

```mermaid
flowchart TD

A[""]
B[""]
C[""]
D[""]
D1["EvalMultKeyGen()if multiplication needed"]
D2["EvalAutomorphismKeyGen()if rotations needed"]
D3["EvalSumKeyGen()if summations needed"]
E[""]

    A --> B
    B --> C
    C --> D
    D --> D1
    D --> D2
    D --> D3
    D1 --> E
    D2 --> E
    D3 --> E
```

**Figure 13: Recommended Key Generation Sequence**

### Key Generation Considerations

1. **Generate all keys before operations**: Evaluation keys must be generated before performing operations that require them
2. **KeyTag consistency**: Ensure ciphertexts and keys share the same keyTag
3. **Cache awareness**: Keys are cached globally - regenerating with same keyTag replaces existing keys
4. **Multiparty coordination**: In threshold settings, use appropriate `Multi*` methods for key aggregation
5. **Serialization strategy**: Serialize keys separately from context for flexible key management

### Error Handling

Common exceptions during key operations:

| Exception | Cause | Solution |
| --- | --- | --- |
| "Call EvalMultKeyGen()" | Mult key not generated | Call `EvalMultKeyGen()` before multiplication |
| "EvalAutomorphismKeys are not generated" | Rotation key missing | Call `EvalAutomorphismKeyGen()` with required indices |
| "Key was not generated with this crypto context" | Key/context mismatch | Ensure key and operation use same context |
| "Ciphertexts were not encrypted with same keys" | KeyTag mismatch | Verify all ciphertexts have matching keyTags |

Sources: [src/pke/lib/cryptocontext.cpp L179-L202](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L179-L202)

---

## Implementation Details

### Key Storage Structure

```mermaid
flowchart TD

subgraph Key_Generation_Components ["Key Generation Components"]
end

subgraph EvalKeyRelinImpl_Structure ["EvalKeyRelinImpl Structure"]
end

A["EvalKey"]
B["vector a_vector"]
C["vector b_vector"]
D["string keyTag"]
E["CryptoContext context"]
F["Old Secret Key"]
G["Decomposition"]
H["Multiple key components"]
I["Each component → (a, b) pair"]

    A --> B
    A --> C
    A --> D
    A --> E
    F --> G
    G --> H
    H --> I
    I --> B
    I --> C
```

**Figure 14: Evaluation Key Internal Structure**

The evaluation key is structured as:

* **A-vector**: Public random elements
* **B-vector**: Encrypted key components
* Each vector contains multiple elements for digit decomposition (BV) or partitioned structure (HYBRID)

Sources: [src/pke/include/key/evalkeyrelin.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/key/evalkeyrelin.h)

 [src/pke/lib/keyswitch/keyswitch-bv.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp)

### Key Switching Techniques

OpenFHE supports two key switching methods that affect evaluation key structure:

| Technique | Description | Key Structure |
| --- | --- | --- |
| **BV** | Brakerski-Vaikuntanathan | Digit decomposition based on `digitSize` |
| **HYBRID** | Hybrid approach with auxiliary modulus | Partitioned Q with extra primes P |

The technique is set in `CryptoParameters` and affects:

* Size of evaluation keys
* Performance of key switching operations
* Noise growth characteristics

Sources: [src/pke/lib/keyswitch/keyswitch-bv.cpp L51-L122](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L51-L122)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L48-L135](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L48-L135)

---

This completes the documentation for key generation and management in OpenFHE. The system provides a robust, cache-based approach to managing cryptographic keys, with comprehensive support for single-party and multiparty scenarios, serialization, and various homomorphic operations.