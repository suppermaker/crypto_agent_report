# Context and Key Serialization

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

## Purpose and Scope

This page documents OpenFHE's serialization infrastructure for persisting and recovering `CryptoContextImpl` instances and cryptographic keys (public keys, private keys, and evaluation keys). Serialization enables distributed computation, checkpointing, and key storage across sessions. For information about serializing ciphertexts and plaintexts, see page [13.1](/pfsongzw/openfhe-development/13.1-serialization-formats). For general serialization format documentation, see page [13](/pfsongzw/openfhe-development/13-serialization-and-persistence).

This page covers:

* CryptoContext serialization and deserialization
* Evaluation key serialization (EvalMultKey, EvalAutomorphismKey, EvalSumKey)
* Public and private key serialization
* Global key cache management and keyTag-based indexing
* Serialization format options (JSON vs Binary)

---

## Serialization Architecture Overview

OpenFHE provides a comprehensive serialization system built around static methods in `CryptoContextImpl` that manage global key caches. The architecture separates concerns between context configuration, key material, and key caching to enable flexible deployment patterns including multiparty computation and key distribution.

```

```

**Serialization Architecture**: The system uses static global key caches indexed by keyTag strings. Serialization methods can operate on entire caches, specific keyTags, or specific CryptoContext instances. Deserialization automatically creates CryptoContext instances if they don't exist and populates key caches.

Sources: [src/pke/include/cryptocontext.h L634-L903](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L634-L903)

 [src/pke/lib/cryptocontext.cpp L45-L49](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L45-L49)

---

## Global Key Cache Structure

OpenFHE maintains two static global key caches in `CryptoContextImpl` that persist evaluation keys across all contexts in an application. Keys are indexed by `keyTag`, a string identifier typically derived from the secret key.

```

```

**Key Cache Structure**: EvalMultKeys are stored as vectors (for different relinearization degrees), while EvalAutomorphismKeys are stored as nested maps with uint32_t indices representing rotation/automorphism parameters. Each keyTag corresponds to a different secret key owner.

| Cache Variable | Type | Purpose | Key Structure |
| --- | --- | --- | --- |
| `s_evalMultKeyMap` | `map<string, vector<EvalKey<Element>>>` | Relinearization keys | keyTag → vector of keys for different powers |
| `s_evalAutomorphismKeyMap` | `map<string, shared_ptr<map<uint32_t, EvalKey<Element>>>>` | Rotation/automorphism keys | keyTag → (index → key) mapping |

Sources: [src/pke/include/cryptocontext.h L259-L261](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L259-L261)

 [src/pke/lib/cryptocontext.cpp L45-L49](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L45-L49)

---

## CryptoContext Serialization

A `CryptoContextImpl` instance encapsulates cryptographic parameters (`m_params`), the scheme implementation (`m_scheme`), and scheme identifier (`m_schemeId`). Serializing the context preserves this configuration but **does not include keys** — keys are serialized separately through dedicated methods.

### Context Serialization Workflow

```

```

**Context Serialization Workflow**: The context is serialized using standard serialization utilities. On deserialization, `CryptoContextFactory` either retrieves an existing matching context or creates a new one.

### Serialization Format Options

OpenFHE supports two serialization formats controlled by the `SerType` parameter:

| Format | Enum Value | Use Case | Characteristics |
| --- | --- | --- | --- |
| JSON | `SerType::JSON` | Debugging, human inspection, cross-platform | Text-based, larger size, slower |
| Binary | `SerType::BINARY` | Production, performance | Compact, faster, platform-dependent |

Example serialization pattern:

```

```

Sources: [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L136-L224](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L136-L224)

 [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L126-L154](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L126-L154)

---

## Evaluation Key Serialization

Evaluation keys enable homomorphic operations beyond basic addition and must be serialized separately from the context. OpenFHE provides three types of evaluation keys, each with dedicated serialization methods.

### EvalMultKey Serialization

`EvalMultKey` (relinearization keys) enable homomorphic multiplication by reducing ciphertext size after multiplication. These keys are stored as vectors to support different maximum relinearization degrees.

```

```

**EvalMultKey Serialization Methods**: Three serialization patterns support different use cases: serializing all keys for backup, serializing specific keyTags for individual parties, or serializing all keys belonging to a specific CryptoContext.

**API Methods**:

| Method | Signature | Purpose |
| --- | --- | --- |
| `SerializeEvalMultKey` | `(ostream& ser, ST sertype, string keyTag="")` | Serialize all or specific keyTag |
| `SerializeEvalMultKey` | `(ostream& ser, ST sertype, CryptoContext<Element> cc)` | Serialize keys for specific context |
| `DeserializeEvalMultKey` | `(istream& ser, ST sertype)` | Deserialize and insert into cache |
| `InsertEvalMultKey` | `(vector<EvalKey<Element>>&, string keyTag="")` | Manually insert keys into cache |
| `ClearEvalMultKeys` | `()` or `(string keyTag)` or `(CryptoContext<Element>)` | Clear entire cache, specific keyTag, or context |

Sources: [src/pke/include/cryptocontext.h L634-L731](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L634-L731)

 [src/pke/lib/cryptocontext.cpp L70-L123](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L70-L123)

### EvalAutomorphismKey Serialization

`EvalAutomorphismKey` (rotation/automorphism keys) enable cyclic rotations and other automorphism operations. These keys are indexed by `uint32_t` indices representing automorphism parameters, stored in a nested map structure.

```

```

**EvalAutomorphismKey Serialization**: Supports full or partial serialization. Partial serialization is useful when only specific rotation indices are needed, reducing serialization overhead for large key sets.

**Partial Index Serialization Example**:

* Generate rotation keys for indices [5, 15, 127]
* Serialize only indices [5, 127] for transmission
* Receiver has subset of rotation capabilities

**API Methods**:

| Method | Signature | Purpose |
| --- | --- | --- |
| `SerializeEvalAutomorphismKey` | `(ostream&, ST, string keyTag="")` | Serialize all or specific keyTag |
| `SerializeEvalAutomorphismKey` | `(ostream&, ST, CryptoContext<Element>)` | Serialize keys for context |
| `SerializeEvalAutomorphismKey` | `(ostream&, ST, string keyTag, vector<uint32_t> indexList)` | Serialize specific indices only |
| `DeserializeEvalAutomorphismKey` | `(istream&, ST)` | Deserialize and merge into cache |
| `GetPartialEvalAutomorphismKeyMapPtr` | `(string keyTag, vector<uint32_t> indexList)` | Extract subset of keys |
| `InsertEvalAutomorphismKey` | `(shared_ptr<map<uint32_t, EvalKey>>, string)` | Insert/merge keys into cache |

Sources: [src/pke/include/cryptocontext.h L800-L903](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L800-L903)

 [src/pke/lib/cryptocontext.cpp L205-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L205-L362)

### EvalSumKey Serialization

`EvalSumKey` operations are implemented using automorphism keys, so serialization delegates to `EvalAutomorphismKey` methods. The API provides convenience aliases for clarity.

```

```

**EvalSumKey Delegation**: EvalSum operations require the same rotation keys as general automorphisms, so no separate cache is needed. The EvalSumKey API provides semantic clarity while sharing infrastructure.

Sources: [src/pke/include/cryptocontext.h L733-L799](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L733-L799)

 [src/pke/lib/cryptocontext.cpp L138-L252](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L138-L252)

---

## Public and Private Key Serialization

Unlike evaluation keys which use global caches, public and private keys are serialized as standalone objects using OpenFHE's standard serialization framework.

```

```

**Public/Private Key Serialization**: Keys must be serialized after their associated CryptoContext. On deserialization, keys automatically associate with the matching context (or create one if needed).

**Typical Serialization Order**:

1. Serialize `CryptoContext` to establish parameters
2. Serialize `PublicKey` (includes keyTag)
3. Serialize `PrivateKey` (for authorized parties only)
4. Serialize evaluation keys (EvalMultKey, EvalAutomorphismKey)
5. Serialize ciphertexts (if needed)

**Security Note**: Private keys should only be serialized in secure contexts. For multiparty scenarios, each party typically only serializes and distributes their public key and generated evaluation keys.

Sources: [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L226-L320](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L226-L320)

 [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L156-L231](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L156-L231)

---

## Serialization Workflow Patterns

### Single-Party Serialization Pattern

```

```

**Single-Party Pattern**: All keys are serialized together. Common for checkpointing or moving computation between machines under single control.

### Multiparty Serialization Pattern

```

```

**Multiparty Pattern**: Each party generates their own keys with distinct keyTags and shares only public keys and evaluation keys. Private keys remain local. The global cache accumulates keys from all parties indexed by keyTag.

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L1-L644](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp#L1-L644)

---

## Key Cache Management Operations

The global key caches provide management operations for lifecycle control, useful for long-running applications or when managing multiple computation sessions.

```

```

**Cache Management**: Clear operations support three granularities: clear everything, clear for specific keyTag, or clear for specific CryptoContext. Query operations provide read-only access to cache contents.

### Cache Management API

| Operation | Method | Purpose |
| --- | --- | --- |
| **Clear All** | `ClearEvalMultKeys()` | Remove all EvalMultKeys from cache |
| **Clear By Tag** | `ClearEvalMultKeys(string keyTag)` | Remove keys for specific keyTag |
| **Clear By Context** | `ClearEvalMultKeys(CryptoContext<Element>)` | Remove keys associated with context |
| **Get Keys** | `GetEvalMultKeyVector(string keyTag)` | Retrieve keys for keyTag (throws if not found) |
| **Get All Keys** | `GetAllEvalMultKeys()` | Get reference to entire cache map |
| **Insert Keys** | `InsertEvalMultKey(vector<EvalKey>, string keyTag)` | Add/replace keys for keyTag |

The same patterns apply to `EvalAutomorphismKey` and `EvalSumKey` operations with additional index-level queries for automorphism keys.

Sources: [src/pke/include/cryptocontext.h L707-L786](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L707-L786)

 [src/pke/lib/cryptocontext.cpp L90-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L90-L362)

---

## Practical Considerations

### KeyTag Management

The `keyTag` is a critical identifier that links keys to their owner. It is automatically set during key generation but can be explicitly specified:

```

```

**Best Practices**:

* Use auto-generated keyTags for single-party scenarios
* Use descriptive keyTags for multiparty (e.g., "alice", "bob", "party1")
* Ensure keyTag consistency across serialization/deserialization
* Document keyTag naming conventions in distributed systems

### Serialization Order Dependencies

Deserialization must respect dependencies:

```

```

**Dependency Order**: Always deserialize CryptoContext first. Keys and ciphertexts can be deserialized in any order after the context, but evaluation keys must be present before performing operations requiring them.

### Thread Safety

The global key caches (`s_evalMultKeyMap`, `s_evalAutomorphismKeyMap`) are **not thread-safe** by default. Applications must provide external synchronization when:

* Generating keys in parallel threads
* Serializing/deserializing keys concurrently
* Accessing keys from multiple threads

For thread-safe multiparty scenarios, use sequential key generation and distribution phases, or implement application-level locking around cache operations.

### Memory Management

Key caches persist for application lifetime. For long-running applications:

* Use `ClearEvalMultKeys()` / `ClearEvalAutomorphismKeys()` to free memory after computation phases
* Clear specific keyTags when parties leave multiparty computation
* Monitor cache size in applications with many key generations

### Partial Key Serialization for Efficiency

When distributing keys in bandwidth-constrained environments:

```

```

This reduces transmission overhead while maintaining core functionality. Receivers can request additional indices separately if needed.

Sources: [src/pke/include/cryptocontext.h L849-L866](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L849-L866)

 [src/pke/lib/cryptocontext.cpp L205-L223](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L205-L223)

---

## Summary

OpenFHE's serialization infrastructure provides comprehensive support for persisting cryptographic contexts and keys:

* **CryptoContext serialization**: Preserves parameters and scheme configuration
* **Global key caches**: Static maps indexed by keyTag enable key sharing across contexts
* **Three evaluation key types**: EvalMultKey (relinearization), EvalAutomorphismKey (rotations), EvalSumKey (summations via rotations)
* **Flexible serialization scope**: Serialize all keys, specific keyTags, specific contexts, or specific indices
* **Format options**: JSON for debugging, Binary for production
* **Multiparty support**: KeyTag-based indexing enables clean separation of party keys

The serialization system enables distributed computation patterns, checkpointing, and flexible key distribution for both single-party and multiparty homomorphic encryption applications.

Sources: [src/pke/include/cryptocontext.h L634-L903](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L634-L903)

 [src/pke/lib/cryptocontext.cpp L45-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L45-L362)