# Serialization and Persistence

> **Relevant source files**
> * [src/pke/include/cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h)
> * [src/pke/include/schemebase/base-advancedshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-advancedshe.h)
> * [src/pke/include/schemebase/base-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h)
> * [src/pke/include/schemebase/base-scheme.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h)
> * [src/pke/lib/cryptocontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp)
> * [src/pke/lib/schemebase/base-advancedshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp)
> * [src/pke/lib/schemebase/base-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp)
> * [src/pke/lib/schemebase/base-scheme.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-scheme.cpp)
> * [src/pke/unittest/UnitTestENCRYPT.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestENCRYPT.cpp)
> * [src/pke/unittest/UnitTestEvalMult.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp)
> * [src/pke/unittest/UnitTestMultiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp)
> * [src/pke/unittest/UnitTestPRE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestPRE.cpp)
> * [src/pke/unittest/UnitTestSHE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp)

This document describes OpenFHE's serialization and persistence mechanisms for saving and loading cryptographic objects (contexts, keys, and ciphertexts) to disk or network streams. Serialization enables distributing computations across systems, checkpointing long-running operations, and implementing client-server architectures.

**Scope**: This page covers serialization of `CryptoContext`, keys (`PublicKey`, `PrivateKey`, `EvalKey`), and `Ciphertext` objects. For information about creating and configuring contexts, see [Context Creation and Configuration](/pfsongzw/openfhe-development/2.1-context-creation-and-configuration). For key generation operations, see [Key Generation and Management](/pfsongzw/openfhe-development/2.2-key-generation-and-management).

---

## Serialization Architecture

OpenFHE provides a unified serialization framework that supports multiple formats and handles complex dependencies between cryptographic objects. The system is built around the `Serial` utility class and format-specific serializers.

### Serialization System Overview

```mermaid
flowchart TD

subgraph Global_Key_Management ["Global Key Management"]
end

subgraph Storage ["Storage"]
end

subgraph Format_Layer ["Format Layer"]
end

subgraph Serialization_API ["Serialization API"]
end

subgraph User_Layer ["User Layer"]
end

User["Application Code"]
CCSerialize["CryptoContextImpl::Serialize()"]
KeySerialize["Key Serialization MethodsSerializeEvalMultKey()SerializeEvalAutomorphismKey()"]
CTSerialize["Ciphertext::Serialize()"]
PTSerialize["Plaintext::Serialize()"]
Serial["Serial Utility ClassSerial::Serialize()Serial::Deserialize()"]
JSON["JSON SerializerSerType::JSON"]
Binary["Binary SerializerSerType::BINARY"]
Stream["std::ostream/std::istreamFile StreamsNetwork Streams"]
MultKeyMap["s_evalMultKeyMapmap>"]
AutoKeyMap["s_evalAutomorphismKeyMapmap>"]

    User --> CCSerialize
    User --> KeySerialize
    User --> CTSerialize
    User --> PTSerialize
    CCSerialize --> Serial
    KeySerialize --> Serial
    CTSerialize --> Serial
    PTSerialize --> Serial
    KeySerialize --> MultKeyMap
    KeySerialize --> AutoKeyMap
    Serial --> JSON
    Serial --> Binary
    JSON --> Stream
    Binary --> Stream
```

**Key Components**:

* **CryptoContextImpl**: Provides context serialization and key serialization methods
* **Static Key Maps**: Global storage for evaluation keys indexed by keyTag
* **Serial Utility**: Handles format-specific serialization logic
* **Stream Interface**: Standard C++ streams for I/O operations

**Sources**: [src/pke/include/cryptocontext.h L642-L920](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L642-L920)

 [src/pke/lib/cryptocontext.cpp L1-L704](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L1-L704)

---

## Serialization Formats

OpenFHE supports two serialization formats controlled by the `SerType` enumeration:

| Format | Type | Description | Use Case |
| --- | --- | --- | --- |
| **JSON** | `SerType::JSON` | Human-readable text format | Debugging, inspection, cross-language interop |
| **BINARY** | `SerType::BINARY` | Compact binary format | Production, network transfer, storage efficiency |

### Format Selection Example

```
// JSON serialization - human readable
std::ofstream contextFile("context.json");
Serial::Serialize(cryptoContext, contextFile, SerType::JSON);

// Binary serialization - compact
std::ofstream contextFile("context.bin");
Serial::Serialize(cryptoContext, contextFile, SerType::BINARY);
```

**Performance Characteristics**:

* **BINARY**: Smaller file size (~30-50% reduction), faster I/O, preferred for production
* **JSON**: Larger files, human-readable, useful for debugging parameter issues

**Sources**: [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L120-L150](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L120-L150)

 [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L125-L145](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L125-L145)

---

## CryptoContext Serialization

The `CryptoContext` encapsulates all scheme parameters, configuration, and precomputed tables. Serializing the context preserves the complete cryptographic environment.

### Context Serialization Workflow

```mermaid
flowchart TD

subgraph Serialized_Data ["Serialized Data"]
end

subgraph Context_Contents ["Context Contents"]
end

subgraph Serialization_Process ["Serialization Process"]
end

subgraph Deserialization_Process ["Deserialization Process"]
end

Deserialize["Deserialize ContextSerial::Deserialize(cc, stream, sertype)"]
Reconstruct["Reconstruct CryptoContextCreate new instance"]
RestoreState["Restore Statem_params, m_scheme, m_schemeId"]
GenCC["Generate CryptoContextGenCryptoContext(params)"]
Enable["Enable FeaturesEnable(PKE|LEVELEDSHE|...)"]
Serialize["Serialize ContextSerial::Serialize(cc, stream, sertype)"]
Params["CryptoParametersm_params"]
Scheme["SchemeBasem_scheme"]
SchemeID["SCHEME m_schemeId"]
KeyGenLevel["m_keyGenLevel"]
ParamData["Scheme ParametersRing dimension, moduli, etc."]
SchemeData["Scheme TypeCKKSRNS/BFVRNS/BGVRNS"]
ConfigData["ConfigurationScaling technique, key switch, etc."]
TablesData["Precomputed TablesCRT tables, roots of unity"]

    GenCC --> Enable
    Enable --> Serialize
    Serialize --> Params
    Serialize --> Scheme
    Serialize --> SchemeID
    Serialize --> KeyGenLevel
    Params --> ParamData
    Scheme --> SchemeData
    Scheme --> ConfigData
    Params --> TablesData
    Deserialize --> Reconstruct
    Reconstruct --> RestoreState
```

### Serialization Methods

**Basic Context Serialization**:

```
// Serialize
CryptoContext<DCRTPoly> cc = GenCryptoContext(params);
std::ofstream contextFile("cryptocontext.txt");
Serial::Serialize(cc, contextFile, SerType::JSON);
contextFile.close();

// Deserialize
CryptoContext<DCRTPoly> ccDeserialized;
std::ifstream contextFileIn("cryptocontext.txt");
Serial::Deserialize(ccDeserialized, contextFileIn, SerType::JSON);
contextFileIn.close();
```

**Important Notes**:

* Contexts must be serialized before keys and ciphertexts
* Deserialized contexts are automatically registered in `CryptoContextFactory`
* All enabled features (PKE, LEVELEDSHE, etc.) are preserved
* Precomputed tables can be excluded with `SERIALIZE_PRECOMPUTE` flag

**Sources**: [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L200-L250](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L200-L250)

 [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L180-L230](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L180-L230)

---

## Key Serialization

Keys are serialized separately from the context. OpenFHE distinguishes between public/private keys and evaluation keys, with special handling for the global evaluation key cache.

### Key Types and Storage

```mermaid
flowchart TD

subgraph Serialization_Methods ["Serialization Methods"]
end

subgraph Storage_Mechanism ["Storage Mechanism"]
end

subgraph Key_Hierarchy ["Key Hierarchy"]
end

Keys["Cryptographic Keys"]
BasicKeys["Basic KeysPublicKey, PrivateKey"]
EvalKeys["Evaluation Keys"]
MultKeys["EvalMultKeyFor relinearization"]
AutoKeys["EvalAutomorphismKeyFor rotations"]
SumKeys["EvalSumKeyFor summations"]
DirectSerial["Direct SerializationSerial::Serialize(key, stream)"]
MultKeyMap["s_evalMultKeyMapstatic map>"]
AutoKeyMap["s_evalAutomorphismKeyMapstatic map>"]
KeyTag1["keyTag -> vector"]
KeyTag2["keyTag -> map"]
Stream1["Stream Output"]
SerEvalMult["SerializeEvalMultKey()By keyTag or CryptoContext"]
SerEvalAuto["SerializeEvalAutomorphismKey()By keyTag, context, or indices"]
Stream2["Stream Output"]

    Keys --> BasicKeys
    Keys --> EvalKeys
    EvalKeys --> MultKeys
    EvalKeys --> AutoKeys
    EvalKeys --> SumKeys
    BasicKeys --> DirectSerial
    MultKeys --> MultKeyMap
    AutoKeys --> AutoKeyMap
    SumKeys --> AutoKeyMap
    MultKeyMap --> KeyTag1
    AutoKeyMap --> KeyTag2
    DirectSerial --> Stream1
    MultKeyMap --> SerEvalMult
    AutoKeyMap --> SerEvalAuto
    SerEvalMult --> Stream2
    SerEvalAuto --> Stream2
```

### Evaluation Key Serialization Methods

**Global Static Key Maps**:

OpenFHE maintains global static maps for evaluation keys at [src/pke/include/cryptocontext.h L259-L261](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L259-L261)

:

```
// Static evaluation key storage
static std::map<std::string, std::vector<EvalKey<Element>>> s_evalMultKeyMap;
static std::map<std::string, std::shared_ptr<std::map<uint32_t, EvalKey<Element>>>> 
    s_evalAutomorphismKeyMap;
```

**Serialization Options**:

| Method | Serializes | Scope |
| --- | --- | --- |
| `SerializeEvalMultKey(stream, sertype, keyTag)` | Multiplication keys | Single keyTag or all |
| `SerializeEvalMultKey(stream, sertype, cc)` | Multiplication keys | All keys for context |
| `SerializeEvalAutomorphismKey(stream, sertype, keyTag)` | Automorphism keys | Single keyTag or all |
| `SerializeEvalAutomorphismKey(stream, sertype, cc)` | Automorphism keys | All keys for context |
| `SerializeEvalAutomorphismKey(stream, sertype, keyTag, indices)` | Automorphism keys | Specific indices only |

**Example - Complete Key Serialization**:

```
// Generate keys
auto keyPair = cc->KeyGen();
cc->EvalMultKeyGen(keyPair.secretKey);
cc->EvalAtIndexKeyGen(keyPair.secretKey, {1, 2, -1, -2});

// Serialize public/private keys
Serial::Serialize(keyPair.publicKey, pkFile, SerType::BINARY);
Serial::Serialize(keyPair.secretKey, skFile, SerType::BINARY);

// Serialize evaluation keys by keyTag
std::string keyTag = keyPair.secretKey->GetKeyTag();
CryptoContextImpl<DCRTPoly>::SerializeEvalMultKey(emFile, SerType::BINARY, keyTag);
CryptoContextImpl<DCRTPoly>::SerializeEvalAutomorphismKey(eaFile, SerType::BINARY, keyTag);

// Alternative: Serialize all keys for the context
CryptoContextImpl<DCRTPoly>::SerializeEvalMultKey(emFile, SerType::BINARY, cc);
CryptoContextImpl<DCRTPoly>::SerializeEvalAutomorphismKey(eaFile, SerType::BINARY, cc);
```

**Sources**: [src/pke/include/cryptocontext.h L642-L866](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L642-L866)

 [src/pke/lib/cryptocontext.cpp L70-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L70-L362)

---

## Key Deserialization and Management

Deserialization reconstructs keys and automatically integrates them into the global key cache system.

### Deserialization Workflow

```mermaid
flowchart TD

subgraph Key_Usage ["Key Usage"]
end

subgraph Key_Cache_Integration ["Key Cache Integration"]
end

subgraph Deserialization_Process ["Deserialization Process"]
end

LoadCC["Load CryptoContextSerial::Deserialize(cc, stream)"]
LoadKeys["Load Basic KeysSerial::Deserialize(key, stream)"]
LoadEvalKeys["Load Evaluation KeysDeserializeEvalMultKey()DeserializeEvalAutomorphismKey()"]
DeserEvalMult["DeserializeEvalMultKey(stream, sertype)"]
DeserEvalAuto["DeserializeEvalAutomorphismKey(stream, sertype)"]
ExtractTag1["Extract keyTag from keys"]
ExtractTag2["Extract keyTag from keys"]
InsertMult["InsertEvalMultKey(vec, keyTag)"]
InsertAuto["InsertEvalAutomorphismKey(map, keyTag)"]
MultCache["s_evalMultKeyMap[keyTag] = vec"]
AutoCache["s_evalAutomorphismKeyMap[keyTag] = map"]
EvalRotate["EvalRotate(ct, index)Automatically retrieves keys"]
EvalSum["EvalSum(ct, batchSize)Automatically retrieves keys"]

    DeserEvalMult --> ExtractTag1
    DeserEvalAuto --> ExtractTag2
    ExtractTag1 --> InsertMult
    ExtractTag2 --> InsertAuto
    InsertMult --> MultCache
    InsertAuto --> AutoCache
    MultCache --> EvalMult
    AutoCache --> EvalRotate
    AutoCache --> EvalSum
    LoadCC --> LoadKeys
    LoadKeys --> LoadEvalKeys
```

**Deserialization Example**:

```
// Deserialize context first
CryptoContext<DCRTPoly> cc;
Serial::Deserialize(cc, ccStream, SerType::BINARY);

// Deserialize basic keys
PublicKey<DCRTPoly> publicKey;
PrivateKey<DCRTPoly> secretKey;
Serial::Deserialize(publicKey, pkStream, SerType::BINARY);
Serial::Deserialize(secretKey, skStream, SerType::BINARY);

// Deserialize evaluation keys - automatically inserted into global maps
CryptoContextImpl<DCRTPoly>::DeserializeEvalMultKey(emStream, SerType::BINARY);
CryptoContextImpl<DCRTPoly>::DeserializeEvalAutomorphismKey(eaStream, SerType::BINARY);

// Keys are now available for operations
auto ct1 = cc->Encrypt(publicKey, plaintext1);
auto ct2 = cc->Encrypt(publicKey, plaintext2);
auto ctMult = cc->EvalMult(ct1, ct2);  // Uses deserialized EvalMultKey
auto ctRotate = cc->EvalAtIndex(ct1, 1);  // Uses deserialized EvalAutomorphismKey
```

**Key Cache Management Methods**:

| Method | Purpose |
| --- | --- |
| `InsertEvalMultKey(vec, keyTag)` | Manually insert multiplication keys |
| `InsertEvalAutomorphismKey(map, keyTag)` | Manually insert automorphism keys |
| `ClearEvalMultKeys()` | Clear all multiplication keys |
| `ClearEvalMultKeys(keyTag)` | Clear keys for specific keyTag |
| `ClearEvalMultKeys(cc)` | Clear keys for specific context |
| `ClearEvalAutomorphismKeys()` | Clear all automorphism keys |
| `ClearEvalAutomorphismKeys(keyTag)` | Clear keys for specific keyTag |
| `ClearEvalAutomorphismKeys(cc)` | Clear keys for specific context |

**Sources**: [src/pke/include/cryptocontext.h L692-L920](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L692-L920)

 [src/pke/lib/cryptocontext.cpp L90-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L90-L362)

---

## Ciphertext and Plaintext Serialization

Ciphertexts and plaintexts are serialized independently, carrying their own metadata including encoding type, level, and scaling factor.

### Serialization Structure

```mermaid
flowchart TD

subgraph Serialization_Process ["Serialization Process"]
end

subgraph Plaintext_Serialization ["Plaintext Serialization"]
end

subgraph Ciphertext_Serialization ["Ciphertext Serialization"]
end

CT["Ciphertext"]
Elements["GetElements()vector"]
Metadata["Metadata"]
KeyTag["GetKeyTag()string"]
Level["GetLevel()uint32_t"]
ScaleFactor["GetScalingFactor()double"]
NoiseScale["GetNoiseScaleDeg()size_t"]
Slots["GetSlots()uint32_t"]
Encoding["GetEncodingType()PlaintextEncodings"]
PolyData["Polynomial DataCoefficient or Evaluation form"]
PT["Plaintext"]
PTElement["GetElement()Element or NativePoly"]
PTMetadata["Metadata"]
PTEncoding["GetEncodingType()COEF_PACKED/PACKED"]
PTScaling["GetScalingFactorInt()NativeInteger"]
PTLevel["GetLevel()uint32_t"]
CTSerialize["Ciphertext::Serialize(stream, sertype)"]
PTSerialize["Plaintext::Serialize(stream, sertype)"]
Stream1["Stream Output"]
Stream2["Stream Output"]

    CT --> Elements
    CT --> Metadata
    Metadata --> KeyTag
    Metadata --> Level
    Metadata --> ScaleFactor
    Metadata --> NoiseScale
    Metadata --> Slots
    Metadata --> Encoding
    Elements --> PolyData
    PT --> PTElement
    PT --> PTMetadata
    PTMetadata --> PTEncoding
    PTMetadata --> PTScaling
    PTMetadata --> PTLevel
    CT --> CTSerialize
    PT --> PTSerialize
    CTSerialize --> Stream1
    PTSerialize --> Stream2
```

**Ciphertext Serialization Example**:

```
// Encrypt data
auto ciphertext = cc->Encrypt(publicKey, plaintext);
auto result = cc->EvalAdd(ciphertext, ciphertext);

// Serialize ciphertext
std::ofstream ctFile("ciphertext.bin", std::ios::binary);
Serial::Serialize(result, ctFile, SerType::BINARY);
ctFile.close();

// Deserialize ciphertext
Ciphertext<DCRTPoly> ctDeserialized;
std::ifstream ctFileIn("ciphertext.bin", std::ios::binary);
Serial::Deserialize(ctDeserialized, ctFileIn, SerType::BINARY);
ctFileIn.close();

// Use deserialized ciphertext
Plaintext ptResult;
cc->Decrypt(secretKey, ctDeserialized, &ptResult);
```

**Plaintext Serialization Example**:

```
// Create plaintext
std::vector<int64_t> values = {1, 2, 3, 4};
Plaintext plaintext = cc->MakePackedPlaintext(values);

// Serialize
std::ofstream ptFile("plaintext.bin", std::ios::binary);
Serial::Serialize(plaintext, ptFile, SerType::BINARY);
ptFile.close();

// Deserialize
Plaintext ptDeserialized;
std::ifstream ptFileIn("plaintext.bin", std::ios::binary);
Serial::Deserialize(ptDeserialized, ptFileIn, SerType::BINARY);
ptFileIn.close();
```

**Sources**: [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L250-L350](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L250-L350)

 [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L230-L330](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L230-L330)

---

## Partial Key Serialization

OpenFHE supports partial serialization of automorphism keys for specific rotation indices, reducing storage requirements when only certain rotations are needed.

### Partial Automorphism Key Serialization

```mermaid
flowchart TD

subgraph Deserialization ["Deserialization"]
end

subgraph Serialization_Output ["Serialization Output"]
end

subgraph Partial_Serialization ["Partial Serialization"]
end

subgraph Full_Key_Map ["Full Key Map"]
end

FullMap["s_evalAutomorphismKeyMap[keyTag]map"]
Key1["index: 5 -> EvalKey"]
Key2["index: 9 -> EvalKey"]
Key3["index: 17 -> EvalKey"]
Key4["index: 33 -> EvalKey"]
KeyN["index: 2047 -> EvalKey"]
Indices["Selected Indicesvector indexList = {5, 17}"]
GetPartial["GetPartialEvalAutomorphismKeyMapPtr(keyTag, indexList)"]
FilterMap["Filtered Map"]
PartKey1["index: 5 -> EvalKey"]
PartKey3["index: 17 -> EvalKey"]
SerPartial["SerializeEvalAutomorphismKey(stream, sertype, keyTag, indexList)"]
PartialFile["Partial Key FileSmaller size, specific indices only"]
DeserPartial["DeserializeEvalAutomorphismKey(stream, sertype, keyTag, indexList)"]
InsertPartial["InsertEvalAutomorphismKeyMerge into existing map"]
UpdatedMap["Updated MapOnly specified indices added"]

    Indices --> GetPartial
    GetPartial --> FilterMap
    FilterMap --> PartKey1
    FilterMap --> PartKey3
    FilterMap --> SerPartial
    SerPartial --> PartialFile
    PartialFile --> DeserPartial
    DeserPartial --> InsertPartial
    InsertPartial --> UpdatedMap
    FullMap --> Key1
    FullMap --> Key2
    FullMap --> Key3
    FullMap --> Key4
    FullMap --> KeyN
```

**Usage Example**:

```
// Generate keys for multiple indices
std::vector<int32_t> allIndices = {1, 2, 3, 4, 5, 6, 7, 8};
cc->EvalAtIndexKeyGen(secretKey, allIndices);

// Serialize only specific indices
std::vector<uint32_t> requiredIndices = {1, 3, 5};  // Subset of allIndices
std::ofstream partialFile("partial_automorphism_keys.bin");
CryptoContextImpl<DCRTPoly>::SerializeEvalAutomorphismKey(
    partialFile, SerType::BINARY, secretKey->GetKeyTag(), requiredIndices);
partialFile.close();

// Deserialize partial keys
std::ifstream partialFileIn("partial_automorphism_keys.bin");
CryptoContextImpl<DCRTPoly>::DeserializeEvalAutomorphismKey(
    partialFileIn, SerType::BINARY, secretKey->GetKeyTag(), requiredIndices);
partialFileIn.close();

// Only rotations with indices 1, 3, 5 are available
auto ct1 = cc->EvalAtIndex(ciphertext, 1);  // Works
auto ct3 = cc->EvalAtIndex(ciphertext, 3);  // Works
auto ct2 = cc->EvalAtIndex(ciphertext, 2);  // Throws exception - key not available
```

**Benefits**:

* **Storage Efficiency**: Serialize only required keys (e.g., for baby-step giant-step rotation)
* **Network Transfer**: Reduce bandwidth when sharing keys with limited operations
* **Security**: Minimize key material exposure by sharing only necessary keys

**Sources**: [src/pke/include/cryptocontext.h L858-L866](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L858-L866)

 [src/pke/lib/cryptocontext.cpp L205-L223](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L205-L223)

---

## Complete Serialization Workflow

This section demonstrates a complete end-to-end serialization and deserialization workflow.

### End-to-End Serialization Pattern

```mermaid
sequenceDiagram
  participant App
  participant CC
  participant Keys
  participant Cache
  participant Stream

  Note over App,Stream: Serialization Phase
  App->CC: Generate context with params
  CC-->App: CryptoContext instance
  App->CC: Enable features (PKE, LEVELEDSHE, etc.)
  App->Keys: KeyGen()
  Keys-->App: KeyPair
  App->Keys: EvalMultKeyGen(secretKey)
  Keys->Cache: Insert into s_evalMultKeyMap
  App->Keys: EvalAtIndexKeyGen(secretKey, indices)
  Keys->Cache: Insert into s_evalAutomorphismKeyMap
  App->Stream: Serialize CryptoContext
  App->Stream: Serialize PublicKey
  App->Stream: Serialize PrivateKey
  App->Stream: SerializeEvalMultKey(keyTag)
  App->Stream: SerializeEvalAutomorphismKey(keyTag)
  Note over App,Stream: Deserialization Phase
  App->Stream: Deserialize CryptoContext
  Stream-->CC: Reconstructed CryptoContext
  App->Stream: Deserialize PublicKey
  Stream-->Keys: Reconstructed PublicKey
  App->Stream: Deserialize PrivateKey
  Stream-->Keys: Reconstructed PrivateKey
  App->Stream: DeserializeEvalMultKey()
  Stream->Cache: Auto-insert into s_evalMultKeyMap
  App->Stream: DeserializeEvalAutomorphismKey()
  Stream->Cache: Auto-insert into s_evalAutomorphismKeyMap
  Note over App,Stream: Operations Phase
  App->CC: Encrypt(publicKey, plaintext)
  CC-->App: Ciphertext
  App->CC: EvalMult(ct1, ct2)
  CC->Cache: Retrieve EvalMultKey by keyTag
  Cache-->CC: EvalMultKey
  CC-->App: Result ciphertext
  App->CC: EvalAtIndex(ct, index)
  CC->Cache: Retrieve EvalAutomorphismKey by keyTag and index
  Cache-->CC: EvalAutomorphismKey
  CC-->App: Rotated ciphertext
```

**Complete Code Example**:

```
// ==== SERIALIZATION PHASE ====

// 1. Generate and configure context
CCParams<CryptoContextCKKSRNS> params;
params.SetMultiplicativeDepth(5);
params.SetScalingModSize(50);
params.SetBatchSize(16);
CryptoContext<DCRTPoly> cc = GenCryptoContext(params);
cc->Enable(PKE);
cc->Enable(LEVELEDSHE);
cc->Enable(ADVANCEDSHE);

// 2. Generate keys
auto keyPair = cc->KeyGen();
cc->EvalMultKeyGen(keyPair.secretKey);
cc->EvalAtIndexKeyGen(keyPair.secretKey, {1, 2, -1, -2});

// 3. Serialize context
std::ofstream ccFile("cryptocontext.bin", std::ios::binary);
Serial::Serialize(cc, ccFile, SerType::BINARY);
ccFile.close();

// 4. Serialize keys
std::ofstream pkFile("publickey.bin", std::ios::binary);
Serial::Serialize(keyPair.publicKey, pkFile, SerType::BINARY);
pkFile.close();

std::ofstream skFile("secretkey.bin", std::ios::binary);
Serial::Serialize(keyPair.secretKey, skFile, SerType::BINARY);
skFile.close();

// 5. Serialize evaluation keys by keyTag
std::string keyTag = keyPair.secretKey->GetKeyTag();
std::ofstream emFile("evalmultkey.bin", std::ios::binary);
CryptoContextImpl<DCRTPoly>::SerializeEvalMultKey(emFile, SerType::BINARY, keyTag);
emFile.close();

std::ofstream eaFile("evalautokey.bin", std::ios::binary);
CryptoContextImpl<DCRTPoly>::SerializeEvalAutomorphismKey(eaFile, SerType::BINARY, keyTag);
eaFile.close();

// ==== DESERIALIZATION PHASE ====

// 1. Deserialize context (must be first)
CryptoContext<DCRTPoly> ccNew;
std::ifstream ccFileIn("cryptocontext.bin", std::ios::binary);
Serial::Deserialize(ccNew, ccFileIn, SerType::BINARY);
ccFileIn.close();

// 2. Deserialize keys
PublicKey<DCRTPoly> publicKeyNew;
std::ifstream pkFileIn("publickey.bin", std::ios::binary);
Serial::Deserialize(publicKeyNew, pkFileIn, SerType::BINARY);
pkFileIn.close();

PrivateKey<DCRTPoly> secretKeyNew;
std::ifstream skFileIn("secretkey.bin", std::ios::binary);
Serial::Deserialize(secretKeyNew, skFileIn, SerType::BINARY);
skFileIn.close();

// 3. Deserialize evaluation keys (auto-inserted into cache)
std::ifstream emFileIn("evalmultkey.bin", std::ios::binary);
CryptoContextImpl<DCRTPoly>::DeserializeEvalMultKey(emFileIn, SerType::BINARY);
emFileIn.close();

std::ifstream eaFileIn("evalautokey.bin", std::ios::binary);
CryptoContextImpl<DCRTPoly>::DeserializeEvalAutomorphismKey(eaFileIn, SerType::BINARY);
eaFileIn.close();

// ==== OPERATIONS PHASE ====

// All operations work seamlessly with deserialized context and keys
std::vector<double> input = {1.0, 2.0, 3.0, 4.0};
Plaintext plaintext = ccNew->MakeCKKSPackedPlaintext(input);

auto ciphertext = ccNew->Encrypt(publicKeyNew, plaintext);
auto ctMult = ccNew->EvalMult(ciphertext, ciphertext);  // Uses deserialized EvalMultKey
auto ctRotate = ccNew->EvalAtIndex(ctMult, 1);  // Uses deserialized EvalAutomorphismKey

Plaintext result;
ccNew->Decrypt(secretKeyNew, ctRotate, &result);
```

**Sources**: [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L250-L450](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L250-L450)

 [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L230-L430](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L230-L430)

---

## Key Cache Lifecycle Management

Understanding the lifecycle of the global key cache is crucial for multi-context scenarios and memory management.

### Global Key Cache Structure

| Cache | Type | Key | Value | Purpose |
| --- | --- | --- | --- | --- |
| `s_evalMultKeyMap` | `map<string, vector<EvalKey>>` | keyTag | Vector of relinearization keys | Multiplication operations |
| `s_evalAutomorphismKeyMap` | `map<string, map<uint32_t, EvalKey>>` | keyTag | Map of index→key | Rotation operations |

**Key Cache Characteristics**:

* **Static Global Storage**: Shared across all `CryptoContext` instances
* **keyTag Indexing**: Keys are grouped by their keyTag (string identifier)
* **Automatic Retrieval**: Operations like `EvalMult()` and `EvalAtIndex()` automatically fetch keys
* **Manual Management**: Explicit clear methods for memory control

### Cache Management Operations

```mermaid
flowchart TD

subgraph Cache_Cleanup ["Cache Cleanup"]
end

subgraph Key_Usage ["Key Usage"]
end

subgraph Key_Generation ["Key Generation"]
end

ClearAll["ClearEvalMultKeys()ClearEvalAutomorphismKeys()"]
EmptyCache["Empty all key maps"]
ClearByTag["ClearEvalMultKeys(keyTag)ClearEvalAutomorphismKeys(keyTag)"]
RemoveTag["Remove keys for keyTag"]
ClearByCC["ClearEvalMultKeys(cc)ClearEvalAutomorphismKeys(cc)"]
RemoveContext["Remove keys for context"]
EvalMult["cc->EvalMult(ct1, ct2)"]
GetMultKey["GetEvalMultKeyVector(keyTag)"]
EvalRotate["cc->EvalAtIndex(ct, index)"]
GetAutoKey["GetEvalAutomorphismKeyMap(keyTag)[index]"]
MultCache["s_evalMultKeyMap[keyTag]"]
AutoCache["s_evalAutomorphismKeyMap[keyTag]"]
KeyGen["KeyGen()"]
GetKeyTag["keyTag = sk->GetKeyTag()"]
EvalMultKeyGen["EvalMultKeyGen(sk)"]
InsertMult["s_evalMultKeyMap[keyTag] = vec"]
EvalAtIndexKeyGen["EvalAtIndexKeyGen(sk, indices)"]
InsertAuto["s_evalAutomorphismKeyMap[keyTag] = map"]

    ClearAll --> EmptyCache
    ClearByTag --> RemoveTag
    ClearByCC --> RemoveContext
    EvalMult --> GetMultKey
    EvalRotate --> GetAutoKey
    GetMultKey --> MultCache
    GetAutoKey --> AutoCache
    KeyGen --> GetKeyTag
    EvalMultKeyGen --> InsertMult
    EvalAtIndexKeyGen --> InsertAuto
```

**Cache Management Example**:

```
// Scenario: Multiple contexts with different keys
CryptoContext<DCRTPoly> cc1 = GenCryptoContext(params1);
CryptoContext<DCRTPoly> cc2 = GenCryptoContext(params2);

auto kp1 = cc1->KeyGen();
auto kp2 = cc2->KeyGen();

cc1->EvalMultKeyGen(kp1.secretKey);  // Inserted into cache with kp1's keyTag
cc2->EvalMultKeyGen(kp2.secretKey);  // Inserted into cache with kp2's keyTag

// Both contexts can use their respective keys
auto ct1 = cc1->EvalMult(ctx1_a, ctx1_b);  // Uses kp1's keys
auto ct2 = cc2->EvalMult(ctx2_a, ctx2_b);  // Uses kp2's keys

// Clear keys for specific context
CryptoContextImpl<DCRTPoly>::ClearEvalMultKeys(cc1);  // Only cc1's keys removed

// Clear all keys (useful before application exit)
CryptoContextImpl<DCRTPoly>::ClearEvalMultKeys();
CryptoContextImpl<DCRTPoly>::ClearEvalAutomorphismKeys();
```

**Memory Management Best Practices**:

1. **Clear keys after deserialization** if re-serializing to avoid duplicate entries
2. **Use context-specific clear** when managing multiple contexts
3. **Clear all keys** before application shutdown to free memory
4. **Monitor keyTag values** to ensure proper key isolation between contexts

**Sources**: [src/pke/include/cryptocontext.h L707-L786](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L707-L786)

 [src/pke/lib/cryptocontext.cpp L90-L303](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L90-L303)

---

## Scheme-Specific Serialization Considerations

Different schemes have unique serialization requirements based on their parameters and operational characteristics.

### Scheme Serialization Differences

| Scheme | Key Considerations | Special Parameters |
| --- | --- | --- |
| **CKKS** | Scaling factors, noise scale degree | `GetScalingFactor()`, `GetNoiseScaleDeg()`, `GetSlots()` |
| **BFV** | Plaintext modulus, encryption technique | `GetPlaintextModulus()`, `GetEncryptionTechnique()` |
| **BGV** | Scaling technique, PRE mode | `GetScalingTechnique()`, `GetPREMode()`, `GetPRENumHops()` |

**CKKS-Specific Metadata**:

* Ciphertexts carry scaling factor and noise scale degree
* Plaintexts include slot count and data type (real/complex)
* Context serialization preserves scaling technique (FIXEDMANUAL, FLEXIBLEAUTO, etc.)

**BFV-Specific Metadata**:

* Plaintext modulus must match between contexts
* Multiplication technique (HPS, BEHZ, HPSPOVERQ, HPSPOVERQLEVELED) is preserved
* Encryption technique (STANDARD, EXTENDED) affects compatibility

**BGV-Specific Metadata**:

* PRE mode (INDCPA, FIXED_NOISE_HRA, NOISE_FLOODING_HRA, NOISE_FLOODING_MULTIPARTY) affects key serialization
* Number of PRE hops is stored in context
* Scaling technique compatibility is enforced during deserialization

**Compatibility Rules**:

* Ciphertexts serialized with one scheme cannot be deserialized with another
* Parameters must match between serialization and deserialization contexts
* Mixing schemes requires scheme switching (see [Scheme Switching](/pfsongzw/openfhe-development/7.3-scheme-switching))

**Sources**: [src/pke/include/cryptocontext.h L137-L462](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L137-L462)

 [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L120-L150](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L120-L150)

 [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L125-L145](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L125-L145)

---

## Common Serialization Patterns

### Pattern 1: Server-Client Architecture

```
// SERVER SIDE: Generate context and keys, serialize
CryptoContext<DCRTPoly> serverCC = GenCryptoContext(params);
serverCC->Enable(PKE | LEVELEDSHE | ADVANCEDSHE);

auto serverKeys = serverCC->KeyGen();
serverCC->EvalMultKeyGen(serverKeys.secretKey);

// Serialize public context and keys for client
Serial::Serialize(serverCC, contextStream, SerType::BINARY);
Serial::Serialize(serverKeys.publicKey, pkStream, SerType::BINARY);
CryptoContextImpl<DCRTPoly>::SerializeEvalMultKey(
    emStream, SerType::BINARY, serverKeys.secretKey->GetKeyTag());

// CLIENT SIDE: Deserialize, encrypt data, send back
CryptoContext<DCRTPoly> clientCC;
Serial::Deserialize(clientCC, contextStream, SerType::BINARY);

PublicKey<DCRTPoly> publicKey;
Serial::Deserialize(publicKey, pkStream, SerType::BINARY);

auto clientData = clientCC->MakeCKKSPackedPlaintext(inputData);
auto encryptedData = clientCC->Encrypt(publicKey, clientData);

Serial::Serialize(encryptedData, ctStream, SerType::BINARY);

// SERVER SIDE: Receive encrypted data, compute, decrypt
Ciphertext<DCRTPoly> ctFromClient;
Serial::Deserialize(ctFromClient, ctStream, SerType::BINARY);

auto result = serverCC->EvalMult(ctFromClient, ctFromClient);

Plaintext ptResult;
serverCC->Decrypt(serverKeys.secretKey, result, &ptResult);
```

### Pattern 2: Checkpointing Long Computations

```
// Save intermediate state
void SaveCheckpoint(const CryptoContext<DCRTPoly>& cc,
                   const Ciphertext<DCRTPoly>& intermediateResult,
                   int checkpointId) {
    std::string filename = "checkpoint_" + std::to_string(checkpointId) + ".bin";
    std::ofstream file(filename, std::ios::binary);
    Serial::Serialize(intermediateResult, file, SerType::BINARY);
    file.close();
}

// Resume from checkpoint
Ciphertext<DCRTPoly> LoadCheckpoint(const CryptoContext<DCRTPoly>& cc,
                                    int checkpointId) {
    std::string filename = "checkpoint_" + std::to_string(checkpointId) + ".bin";
    std::ifstream file(filename, std::ios::binary);
    Ciphertext<DCRTPoly> ct;
    Serial::Deserialize(ct, file, SerType::BINARY);
    file.close();
    return ct;
}

// Usage in long computation
auto ct = cc->Encrypt(publicKey, plaintext);
for (int depth = 0; depth < 10; ++depth) {
    ct = cc->EvalMult(ct, ct);
    SaveCheckpoint(cc, ct, depth);  // Save after each level
    
    if (depth == 5) {
        // Simulate crash/restart
        ct = LoadCheckpoint(cc, 5);
    }
}
```

### Pattern 3: Multi-Party Key Serialization

```
// Party 1: Generate and serialize their share
auto kp1 = cc->KeyGen();
cc->EvalMultKeyGen(kp1.secretKey);

Serial::Serialize(kp1.publicKey, pk1Stream, SerType::BINARY);
std::string keyTag1 = kp1.secretKey->GetKeyTag();
CryptoContextImpl<DCRTPoly>::SerializeEvalMultKey(em1Stream, SerType::BINARY, keyTag1);

// Party 2: Generate and serialize their share
auto kp2 = cc->MultipartyKeyGen(kp1.publicKey);  // Joint key gen
cc->EvalMultKeyGen(kp2.secretKey);

Serial::Serialize(kp2.publicKey, pk2Stream, SerType::BINARY);
std::string keyTag2 = kp2.secretKey->GetKeyTag();
CryptoContextImpl<DCRTPoly>::SerializeEvalMultKey(em2Stream, SerType::BINARY, keyTag2);

// Aggregator: Combine keys
PublicKey<DCRTPoly> pk1, pk2;
Serial::Deserialize(pk1, pk1Stream, SerType::BINARY);
Serial::Deserialize(pk2, pk2Stream, SerType::BINARY);

auto jointPublicKey = cc->MultiAddPubKeys(pk1, pk2, keyTag1);

// All parties deserialize joint evaluation keys
CryptoContextImpl<DCRTPoly>::DeserializeEvalMultKey(em1Stream, SerType::BINARY);
CryptoContextImpl<DCRTPoly>::DeserializeEvalMultKey(em2Stream, SerType::BINARY);
```

**Sources**: [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L250-L450](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L250-L450)

 [src/pke/unittest/UnitTestMultiparty.cpp L200-L600](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp#L200-L600)

---

## Troubleshooting and Common Issues

### Issue 1: "Key is not generated" Exception

**Problem**: Operations fail with message "EvalKey for index [X] is not found" or "Call EvalMultKeyGen() to have EvalMultKey available".

**Cause**: Evaluation keys were not deserialized or keyTag mismatch.

**Solution**:

```
// Ensure keys are deserialized before operations
CryptoContextImpl<DCRTPoly>::DeserializeEvalMultKey(stream, SerType::BINARY);
CryptoContextImpl<DCRTPoly>::DeserializeEvalAutomorphismKey(stream, SerType::BINARY);

// Verify keyTag matches
std::cout << "Secret key tag: " << secretKey->GetKeyTag() << std::endl;
std::cout << "Ciphertext key tag: " << ciphertext->GetKeyTag() << std::endl;
```

### Issue 2: Context Mismatch

**Problem**: Operations fail with "Ciphertext was not created in this CryptoContext".

**Cause**: Ciphertext was serialized with one context and deserialized with a different, incompatible context.

**Solution**:

```
// Always deserialize context before keys and ciphertexts
CryptoContext<DCRTPoly> cc;
Serial::Deserialize(cc, ccStream, SerType::BINARY);

// Then deserialize keys and ciphertexts
Serial::Deserialize(ciphertext, ctStream, SerType::BINARY);

// Verify context compatibility
if (ciphertext->GetCryptoContext() == cc) {
    // Safe to operate
}
```

### Issue 3: Precomputed Tables Not Serialized

**Problem**: Deserialized context is slower than original due to missing precomputed tables.

**Solution**:

```
// Check SERIALIZE_PRECOMPUTE flag in globals.h
// By default, precomputed tables are serialized for performance
// If disabled, tables are regenerated during deserialization

// To manually control: build with -DSERIALIZE_PRECOMPUTE=ON/OFF
```

### Issue 4: Large Serialization Files

**Problem**: Serialized files are unexpectedly large.

**Solutions**:

1. Use `SerType::BINARY` instead of `SerType::JSON`
2. Serialize only required evaluation keys using partial serialization
3. Clear unused contexts before serialization

```
// Partial key serialization
std::vector<uint32_t> requiredIndices = {1, 2, -1, -2};
CryptoContextImpl<DCRTPoly>::SerializeEvalAutomorphismKey(
    stream, SerType::BINARY, keyTag, requiredIndices);
```

**Sources**: [src/pke/include/cryptocontext.h L279-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L279-L361)

 [src/pke/lib/cryptocontext.cpp L70-L303](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L70-L303)

---

## Summary

OpenFHE's serialization system provides comprehensive support for persisting cryptographic state:

**Key Features**:

* **Multiple Formats**: JSON for debugging, BINARY for production
* **Complete State**: Context, keys, and ciphertexts fully serializable
* **Global Key Cache**: Automatic integration with static evaluation key maps
* **Partial Serialization**: Serialize specific key indices for efficiency
* **Scheme Support**: Works across CKKS, BFV, and BGV schemes

**Best Practices**:

1. Always serialize context before keys and ciphertexts
2. Use BINARY format for production systems
3. Match keyTags when deserializing keys for specific ciphertexts
4. Clear key caches when appropriate for memory management
5. Use partial key serialization for large key sets

**Related Pages**:

* [CryptoContext - The Central Orchestrator](/pfsongzw/openfhe-development/2-cryptocontext-the-central-orchestrator) - Context lifecycle and management
* [Key Generation and Management](/pfsongzw/openfhe-development/2.2-key-generation-and-management) - Key generation methods
* [Multiparty and Threshold FHE](/pfsongzw/openfhe-development/11-multiparty-and-threshold-fhe) - Multi-party key serialization patterns

**Sources**: [src/pke/include/cryptocontext.h L642-L920](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L642-L920)

 [src/pke/lib/cryptocontext.cpp L1-L704](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L1-L704)

 [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L1-L500](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L1-L500)

 [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L1-L450](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L1-L450)