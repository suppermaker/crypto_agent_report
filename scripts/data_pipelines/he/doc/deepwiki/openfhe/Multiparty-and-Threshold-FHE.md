# Multiparty and Threshold FHE

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/core/include/lattice/constants-lattice.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h)
> * [src/core/lib/lattice/constants-lattice-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/constants-lattice-impl.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
> * [src/pke/include/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md)
> * [src/pke/lib/keyswitch/keyswitch-bv.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp)
> * [src/pke/lib/keyswitch/keyswitch-hybrid.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp)
> * [src/pke/lib/schemebase/base-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp)
> * [src/pke/lib/schemebase/base-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp)
> * [src/pke/lib/schemerns/rns-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp)

**Purpose**: This page documents the multiparty and threshold FHE capabilities in OpenFHE, which enable multiple parties to jointly perform homomorphic computations without revealing their individual secret keys. These protocols allow collaborative key generation, threshold decryption, and interactive bootstrapping among multiple participants.

**Scope**: This page covers the high-level architecture and workflows of multiparty FHE. For detailed information about specific protocols, see:

* [Multiparty Key Generation](/pfsongzw/openfhe-development/11.1-multiparty-key-generation) - Joint and fresh key generation modes
* [Threshold Decryption](/pfsongzw/openfhe-development/11.2-threshold-decryption) - Three-phase decryption with noise flooding
* [Interactive Bootstrapping](/pfsongzw/openfhe-development/11.3-interactive-bootstrapping) - RNS multiparty interactive bootstrapping

For general key management, see [Key Generation and Management](/pfsongzw/openfhe-development/2.2-key-generation-and-management). For noise flooding security modes, see [Noise Flooding Modes](/pfsongzw/openfhe-development/12.2-noise-flooding-modes).

## Overview

Multiparty FHE in OpenFHE enables scenarios where multiple parties collectively encrypt data, perform operations, and decrypt results without any single party having complete access to the secret key. The system supports:

* **Threshold Encryption**: Multiple parties jointly create a public key using individual secret key shares
* **Threshold Decryption**: Multiple parties collaborate to decrypt a ciphertext, each using their secret key share
* **Interactive Bootstrapping**: Distributed bootstrapping where intermediate results are shared among parties
* **Secure Multi-Key Operations**: Evaluation keys can be aggregated from multiple parties

The implementation is scheme-agnostic, supporting BFV, BGV, and CKKS schemes with appropriate security modes.

**Sources**: [src/pke/examples/README.md L55-L56](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L55-L56)

 [src/pke/lib/schemebase/base-multiparty.cpp L48-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L48-L80)

## System Architecture

```mermaid
flowchart TD

subgraph Interactive_Bootstrapping ["Interactive Bootstrapping"]
end

subgraph Key_Aggregation ["Key Aggregation"]
end

subgraph Decryption_Protocol ["Decryption Protocol"]
end

subgraph Core_Operations ["Core Operations"]
end

subgraph Multiparty_Framework ["Multiparty Framework"]
end

MultipartyBase["MultipartyBase<Element>Abstract base classbase-multiparty.cpp"]
MultipartyRNS["MultipartyRNSRNS-specific implementationrns-multiparty.cpp"]
KeyGen["MultipartyKeyGenJoint or fresh modeCreates shared public key"]
KeySwitch["MultiKeySwitchGenGenerates key switching keysbetween secret keys"]
EvalKeyGen["MultiEvalAutomorphismKeyGenMultiEvalAtIndexKeyGenMultiEvalSumKeyGenRotation/summation keys"]
DecryptLead["MultipartyDecryptLeadFirst party computationAdds c0 + s*c1 + noise"]
DecryptMain["MultipartyDecryptMainOther parties computationAdds s*c1 + noise"]
DecryptFusion["MultipartyDecryptFusionAggregates partial decryptionsRecovers plaintext"]
AddPubKeys["MultiAddPubKeysCombines public keys"]
AddEvalKeys["MultiAddEvalKeysMultiAddEvalMultKeysCombines evaluation keys"]
MultEvalKey["MultiMultEvalKeyMultiplies eval key by secret"]
IntBootDecrypt["IntBootDecryptDecrypt to 2 RNS limbs"]
IntBootEncrypt["IntBootEncryptEncrypt with basis extension"]
IntBootAdd["IntBootAddAdd partial results"]

    MultipartyRNS --> MultipartyBase
    MultipartyBase --> KeyGen
    MultipartyBase --> KeySwitch
    MultipartyBase --> EvalKeyGen
    MultipartyBase --> DecryptLead
    MultipartyBase --> DecryptMain
    MultipartyBase --> DecryptFusion
    MultipartyBase --> AddPubKeys
    MultipartyBase --> AddEvalKeys
    MultipartyBase --> MultEvalKey
    MultipartyRNS --> IntBootDecrypt
    MultipartyRNS --> IntBootEncrypt
    MultipartyRNS --> IntBootAdd
    KeyGen --> AddPubKeys
    EvalKeyGen --> AddEvalKeys
    DecryptLead --> DecryptFusion
    DecryptMain --> DecryptFusion
```

**Architecture Overview**

The multiparty system is organized into two layers:

1. **MultipartyBase**: Provides scheme-independent multiparty operations. Implements basic protocols for key generation, decryption, and key aggregation that work across BFV, BGV, and CKKS.
2. **MultipartyRNS**: Extends the base with RNS-specific operations, particularly for interactive bootstrapping which requires special handling of the RNS tower structure.

All operations follow a generate-aggregate pattern: individual parties generate partial keys or decryption shares, which are then combined using aggregation functions.

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L48-L415](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L48-L415)

 [src/pke/lib/schemerns/rns-multiparty.cpp L43-L509](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L43-L509)

## Key Generation Protocols

The multiparty key generation system supports two modes: joint key generation (where parties aggregate their contributions) and fresh key generation (where a new party joins an existing setup).

### Joint Key Generation

```mermaid
sequenceDiagram
  participant P1
  participant P2
  participant PN
  participant CC

  Note over P1,PN: Each party generates individual key pair
  P1->CC: KeyGen() → (pk1, sk1)
  CC-->P1: KeyGen() → (pk2, sk2)
  Note over P1,PN: Collect private keys
  Note over P1,PN: Joint public key pk_joint = (b, a)
```

In joint mode, the function `MultipartyKeyGen(cc, privateKeyVec, makeSparse)` aggregates multiple private keys:

* Sums all secret key elements: `s = s1 + s2 + ... + sN`
* Generates a single uniform random element `a`
* Creates public key `b = ns * e - a * s` where `e` is Gaussian noise

The result is a joint public key that corresponds to the sum of individual secret keys.

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L52-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L52-L80)

### Fresh Key Generation

```mermaid
sequenceDiagram
  participant Lead
  participant New
  participant CC

  Note over Lead: Has existing public key pk_old
  Lead->New: Send pk_old
  New->CC: MultipartyKeyGen(cc, pk_old, fresh=true)
  CC-->New: Generate new secret s_new
  New->Lead: Extract a from pk_old
  Lead->CC: e ← DGG(params)
  CC-->Lead: b_new = ns*e - a*s_new
  Note over CC: fresh=true: b_new only
```

In fresh mode, `MultipartyKeyGen(cc, publicKey, makeSparse, fresh)` allows a new party to join:

* Generates a new secret key `s_new` with the specified distribution (GAUSSIAN, UNIFORM_TERNARY, SPARSE_TERNARY, or SPARSE_ENCAPSULATED)
* Reuses the existing `a` element from the input public key
* Creates `b = ns * e - a * s_new`
* If `fresh=false`, adds the previous `b` component to create a joint key
* If `fresh=true`, creates an independent key with the same `a`

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L83-L132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L83-L132)

## Evaluation Key Generation

Multiparty evaluation key generation follows a similar generate-aggregate pattern, where each party contributes a share of the evaluation key based on their secret key.

```mermaid
flowchart TD

subgraph Aggregation ["Aggregation"]
end

subgraph Each_Party_Independently ["Each Party Independently"]
end

PartialEvalKey1["Partial EvalKey 1"]
MultiAddEvalKeys["MultiAddEvalKeysSum B vectorsKeep A vectors same"]
PartialEvalKey2["Partial EvalKey 2"]
PartialEvalKeyN["Partial EvalKey N"]
JointEvalKey["Joint EvalKey"]
PrivateKey["Private Key ski"]
MultiKeySwitchGen["MultiKeySwitchGenGenerate key switch keyfrom ski to transformed ski"]
ExistingEvalKey["Existing EvalKey(from previous parties)"]
PartialEvalKey["Partial EvalKey i"]

    PartialEvalKey1 --> MultiAddEvalKeys
    PartialEvalKey2 --> MultiAddEvalKeys
    PartialEvalKeyN --> MultiAddEvalKeys
    MultiAddEvalKeys --> JointEvalKey
    PrivateKey --> MultiKeySwitchGen
    ExistingEvalKey --> MultiKeySwitchGen
    MultiKeySwitchGen --> PartialEvalKey
```

### Automorphism Keys for Rotations

For generating rotation keys (`MultiEvalAutomorphismKeyGen`):

1. Each party transforms their secret key using the automorphism index: `sPermuted = s.AutomorphismTransform(index)`
2. Generates a key switching key from `s` to `sPermuted` using `MultiKeySwitchGen`
3. Passes the existing evaluation key map to ensure consistent `a` elements
4. The resulting partial keys are aggregated using `MultiAddEvalAutomorphismKeys`

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L142-L175](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L142-L175)

 [src/pke/lib/schemebase/base-multiparty.cpp L386-L398](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L386-L398)

### Summation Keys

`MultiEvalSumKeyGen` generates keys for logarithmic-depth summation:

* Computes rotation indices based on batch size and cyclotomic order `M`
* For batch size > 1: generates powers of generator `g=5` as `g, g^2, g^4, ...`
* Calls `MultiEvalAutomorphismKeyGen` with the computed indices
* The final index is either `g^(ceil(log2(batchSize))-1)` or `M-1` depending on whether `2*batchSize < M`

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L196-L221](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L196-L221)

## Threshold Decryption

Threshold decryption in OpenFHE uses a three-phase protocol that ensures security through noise flooding. The protocol prevents leakage of individual secret key shares by adding substantial noise to each partial decryption.

```mermaid
sequenceDiagram
  participant App
  participant Lead
  participant P2
  participant PN

  App->Lead: ciphertext c = (c0, c1)
  Note over Lead: Phase 1: Lead Party
  Lead->App: MultipartyDecryptLead(c, sk_lead)
  P2->App: e_lead ← DGG(MP_SD)
  PN->App: b_lead = c0 + s_lead*c1 + ns*e_lead
  Note over P2,PN: Phase 2: Other Parties
  Note over App: Phase 3: Fusion
```

### Noise Flooding for Security

The decryption protocol uses noise flooding to ensure security:

* **FIXED_NOISE_MULTIPARTY**: Uses standard noise with standard deviation `NoiseFlooding::MP_SD`
* **NOISE_FLOODING_MULTIPARTY**: Uses uniform noise over all but the first RNS limb, then extends to full basis using `ExpandCRTBasisReverseOrder`

In `NOISE_FLOODING_MULTIPARTY` mode:

```
e ← DUG(params[1..sizeQl-1])  // Uniform over q1, q2, ..., q(sizeQl-1)
e.ExpandCRTBasisReverseOrder() // Extend back to include q0
```

This ensures that the noise is large enough to hide the individual secret key contributions while still allowing correct decryption when all shares are combined.

**Sources**: [src/pke/lib/schemerns/rns-multiparty.cpp L45-L109](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L45-L109)

 [src/pke/lib/schemerns/rns-multiparty.cpp L111-L170](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L111-L170)

 [src/pke/lib/schemebase/base-multiparty.cpp L270-L288](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L270-L288)

### Decryption Functions

| Function | Role | Output |
| --- | --- | --- |
| `MultipartyDecryptLead` | First party computes `c0 + s*c1 + noise` | Partial ciphertext with one element |
| `MultipartyDecryptMain` | Other parties compute `s*c1 + noise` | Partial ciphertext with one element |
| `MultipartyDecryptFusion` | Sums all partial decryptions | `NativePoly` plaintext |

The fusion step simply adds all elements and converts to coefficient representation:

```
Element b = cv0[0];
for (size_t i = 1; i < ciphertextVec.size(); i++) {
    b += cvi[0];
}
b.SetFormat(Format::COEFFICIENT);
*plaintext = b.ToNativePoly();
```

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L224-L288](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L224-L288)

## Interactive Bootstrapping

Interactive bootstrapping in RNS enables multiple parties to collaboratively refresh a ciphertext without any party obtaining the full decryption. This is particularly important for CKKS where bootstrapping is necessary to reduce noise.

```mermaid
flowchart TD

subgraph Reencryption ["Re-encryption"]
end

subgraph Aggregation ["Aggregation"]
end

subgraph Party_2N_Partial_Decryptions ["Party 2...N: Partial Decryptions"]
end

subgraph Party_1_Partial_Decryption ["Party 1: Partial Decryption"]
end

CT2["Same Ciphertext ct"]
IntDec2["IntBootDecrypt(sk_i, ct)"]
PolyRound2["PolynomialRound"]
Result2["Partial decrypt d_i(2 RNS limbs)"]
CT1["Ciphertext ct(at level l)"]
IntDec1["IntBootDecrypt(sk1, ct)"]
PolyRound1["PolynomialRoundif |coeff| > Q/4, add Q/2"]
Result1["Partial decrypt d1(2 RNS limbs)"]
Result1A["d1"]
Result2A["d2"]
ResultNA["dN"]
IntBootAdd["IntBootAdd"]
IntBootAdd2["IntBootAdd"]
Aggregated["Aggregated d(2 RNS limbs)"]
ExtendBasis["ExtendBasis2 RNS limbs → full Q"]
IntBootEnc["IntBootEncrypt(pk, d)"]
Refreshed["Refreshed Ciphertext(level 0, reduced noise)"]

    Result1A --> IntBootAdd
    Result2A --> IntBootAdd2
    ResultNA --> IntBootAdd2
    IntBootAdd --> Aggregated
    IntBootAdd2 --> Aggregated
    Aggregated --> ExtendBasis
    ExtendBasis --> IntBootEnc
    IntBootEnc --> Refreshed
    CT2 --> IntDec2
    IntDec2 --> PolyRound2
    PolyRound2 --> Result2
    CT1 --> IntDec1
    IntDec1 --> PolyRound1
    PolyRound1 --> Result1
```

### IntBootDecrypt: Partial Decryption

The `IntBootDecrypt` function performs partial decryption and prepares the result for aggregation:

1. **Decrypt**: Computes `cs = c0 + s*c1` (or `c1*s + c0` for single-element ciphertext)
2. **Convert to COEFFICIENT**: Switches to coefficient representation
3. **PolynomialRound**: Applies rounding to prevent overflow
* For each coefficient, if `|coefficient| > Q/4`, add `Q/2`
* This ensures `rounded_c0 + rounded_c1 < Q/2` after aggregation
4. **Output**: Returns ciphertext with one DCRTPoly element (2 RNS limbs)

The `PolynomialRound` function is crucial for preventing overflow. It uses 128-bit arithmetic to compute the CRT composition and check if coefficients exceed `Q/4`:

```
// For each coefficient at position k
NativeInteger::DNativeInt x128 = CRT_compose(poly[0][k], poly[1][k]);
if ((x128 > Q/4) && (x128 <= 3*Q/4)) {
    poly[0][k].ModAddFastEq(Q/2 mod q0, q0);
    poly[1][k].ModAddFastEq(Q/2 mod q1, q1);
}
```

**Sources**: [src/pke/lib/schemerns/rns-multiparty.cpp L373-L403](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L373-L403)

 [src/pke/lib/schemerns/rns-multiparty.cpp L241-L290](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L241-L290)

### IntBootAdd: Aggregation

The `IntBootAdd` function combines partial decryptions:

1. **Extract**: Gets the single DCRTPoly from each partial decryption
2. **Extend Basis**: Extends the second operand from 2 RNS limbs to full Q basis using `ExtendBasis`
3. **Add**: Adds the two elements in EVALUATION format
4. **Output**: Returns aggregated ciphertext

The basis extension uses exact RNS techniques from [Bajard et al. 2018](https://eprint.iacr.org/2018/117):

* Precomputes `QHatInvModq`, `QHatModp`, and `alphaQModp`
* Uses Barrett modulo reduction with 128-bit precomputed multipliers
* Ensures exact conversion from small basis `q` to large basis `Q`

**Sources**: [src/pke/lib/schemerns/rns-multiparty.cpp L483-L507](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L483-L507)

 [src/pke/lib/schemerns/rns-multiparty.cpp L296-L371](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L296-L371)

### IntBootEncrypt: Re-encryption

The `IntBootEncrypt` function re-encrypts the aggregated partial decryption:

1. **Extend Basis**: Converts from 2 RNS limbs to full Q using `ExtendBasis`
2. **Generate Randomness**:
* `v` ← GAUSSIAN or UNIFORM_TERNARY (based on `SecretKeyDist`)
* `e0`, `e1` ← GAUSSIAN
3. **Encrypt**: Computes standard PKE encryption
* `ct0 = pk[0] * v + ptxt + e0`
* `ct1 = pk[1] * v + e1`
4. **Copy Metadata**: Preserves encoding type, scaling factor, noise scale degree, and slots from input

**Sources**: [src/pke/lib/schemerns/rns-multiparty.cpp L405-L481](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L405-L481)

## Parameter Configuration

Multiparty FHE requires specific parameter settings to ensure security and correctness.

### MultipartyMode

```
// In CCParams configuration
parameters.SetMultipartyMode(NOISE_FLOODING_MULTIPARTY);  // Enhanced security
// or
parameters.SetMultipartyMode(FIXED_NOISE_MULTIPARTY);     // Standard noise
```

**Modes**:

* `FIXED_NOISE_MULTIPARTY`: Uses standard noise with fixed standard deviation (default for BGV/BFV)
* `NOISE_FLOODING_MULTIPARTY`: Uses uniform noise flooding over most RNS limbs (enhanced security)

**Compatibility**:

* BGV/BFV: Both modes supported
* CKKS: Uses `FIXED_NOISE_MULTIPARTY` internally (not explicitly set by user)

**Sources**: [src/pke/examples/README.md

154](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L154-L154)

### Threshold Parameters

```
// Number of parties in threshold application
parameters.SetThresholdNumOfParties(5);

// Statistical security parameter (bits)
parameters.SetStatisticalSecurity(40);  // 2^(-40) success probability

// Number of adversarial queries expected
parameters.SetNumAdversarialQueries(100);
```

**Parameters**:

| Parameter | Type | Purpose | Used By |
| --- | --- | --- | --- |
| `thresholdNumOfParties` | uint32_t | Number of parties, bounds joint secret key | BGV/BFV |
| `statisticalSecurity` | uint32_t | Security level in bits (e.g., 40 → 2^-40) | BGV NOISE_FLOODING_HRA, CKKS NOISE_FLOODING_MULTIPARTY |
| `numAdversarialQueries` | uint32_t | Expected adversarial queries | BGV NOISE_FLOODING_HRA, CKKS NOISE_FLOODING_MULTIPARTY |

**Sources**: [src/pke/examples/README.md L167-L172](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L167-L172)

### Noise Flooding Constraints

For `NOISE_FLOODING_MULTIPARTY` mode:

* **Minimum towers**: Requires `sizeQl >= 3` (at least 3 RNS limbs at decryption level)
* **Reason**: Noise is generated over limbs 1 through `sizeQl-1`, then extended to include limb 0
* **Error thrown**: If `sizeQl < 3`, `MultipartyDecryptLead` and `MultipartyDecryptMain` will throw an exception

```
if (sizeQl < 3) {
    OPENFHE_THROW("sizeQl must be at least 3 in NOISE_FLOODING_MULTIPARTY mode.");
}
```

**Sources**: [src/pke/lib/schemerns/rns-multiparty.cpp L62-L65](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L62-L65)

 [src/pke/lib/schemerns/rns-multiparty.cpp L128-L130](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L128-L130)

## Example Workflows

### Basic Threshold Decryption (3 Parties)

```mermaid
sequenceDiagram
  participant A
  participant P1
  participant P2
  participant P3

  A->P1: GenCryptoContext(params)
  P1->A: Enable(MULTIPARTY)
  Note over P1,P3: Independent key generation
  A->P2: KeyGen() → (pk1, sk1)
  P2->A: KeyGen() → (pk2, sk2)
  A->P3: KeyGen() → (pk3, sk3)
  Note over P1,P3: Aggregate keys
  P3->A: MultipartyKeyGen({sk1,sk2,sk3}) → pk_joint
  Note over P1,P3: Threshold decryption
```

**Code Example Location**: [src/pke/examples/threshold-fhe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/threshold-fhe.cpp)

**Sources**: [src/pke/examples/README.md

55](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L55-L55)

### Interactive Bootstrapping (2 Parties)

```mermaid
sequenceDiagram
  participant A
  participant P1
  participant P2

  Note over A: Setup
  A->P1: GenCryptoContext(CKKS with bootstrap params)
  P1->A: Enable(MULTIPARTY)
  A->P2: EvalBootstrapSetup()
  P2->A: KeyGen() → (pk1, sk1)
  Note over A: Compute on encrypted data
  Note over A: ct_result has high noise, needs refresh
  Note over P1,P2: Interactive bootstrap
  Note over A: ct_refreshed has reduced noise at level 0
```

**Code Example Locations**:

* Two-party: [src/pke/examples/interactive-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/interactive-bootstrapping.cpp)
* N-party: [src/pke/examples/tckks-interactive-mp-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/tckks-interactive-mp-bootstrapping.cpp)
* With Chebyshev: [src/pke/examples/tckks-interactive-mp-bootstrapping-Chebyshev.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/tckks-interactive-mp-bootstrapping-Chebyshev.cpp)

**Sources**: [src/pke/examples/README.md L32-L34](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L32-L34)

 [src/pke/examples/README.md L53-L54](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L53-L54)

## Key Switching in Multiparty Context

Both BV and HYBRID key switching techniques support multiparty operations through the `ekPrev` parameter, which allows for threshold key generation.

### BV Key Switching

In `KeySwitchGenInternal(oldKey, newKey, ek)`:

* If `ek == nullptr`: Generates fresh random `a` elements (single-key HE)
* If `ek != nullptr`: Reuses `a` elements from `ek` (threshold HE)
* Both cases add `filtered - (a * sNew + ns * e)` to create `b` vectors

This enables multiple parties to contribute to the same key switching key by each generating their portion with consistent `a` elements.

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L124-L207](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L124-L207)

### HYBRID Key Switching

In `KeySwitchGenInternal(oldKey, newKey, ekPrev)`:

* If `ekPrev == nullptr`: Generates fresh random `a` elements in basis QP
* If `ekPrev != nullptr`: Reuses `a` elements from previous party's key
* Computes `b = -a * sNewExt + P * sOld + ns * e` for relevant parts

The HYBRID technique uses an auxiliary modulus `P` for improved noise management, which is particularly beneficial in multiparty settings where noise accumulates from multiple parties.

**Sources**: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L48-L135](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L48-L135)

## Multiparty Evaluation Key Multiplication

The `MultiMultEvalKey` function allows a party to multiply an existing evaluation key by their secret key, which is useful for certain multiparty protocols:

```
EvalKey<DCRTPoly> MultiMultEvalKey(PrivateKey<DCRTPoly> privateKey,
                                   EvalKey<DCRTPoly> evalKey) const
```

**Algorithm**:

1. Extract `a0` and `b0` vectors from input `evalKey`
2. For each index `i`:
* Compute `a[i] = a0[i] * s + ns * e`
* Compute `b[i] = b0[i] * s + ns * e`
3. Return new evaluation key with multiplied vectors

This is used in protocols where evaluation keys need to be re-randomized or combined with new secret key shares.

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L353-L383](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L353-L383)

 [src/pke/lib/schemerns/rns-multiparty.cpp L172-L233](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L172-L233)

## Security Considerations

### Noise Flooding Parameters

The noise flooding standard deviation `NoiseFlooding::MP_SD` is carefully chosen to ensure:

* Individual secret key shares remain hidden in partial decryptions
* Aggregated noise is small enough for correct decryption
* Security holds against adaptive adversaries with bounded query access

### RNS Limb Requirements

In `NOISE_FLOODING_MULTIPARTY` mode:

* Minimum 3 RNS limbs required at decryption level
* Noise generated over all but first limb, then extended
* First limb serves as "anchor" for basis extension

### Statistical Security

The `statisticalSecurity` parameter bounds adversary success probability:

* Value of 40 means adversary has at most 2^(-40) success probability
* Higher values increase noise, requiring more RNS limbs
* Must be balanced against performance requirements

**Sources**: [src/pke/examples/README.md L167-L172](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L167-L172)

 [src/pke/lib/schemerns/rns-multiparty.cpp L61-L90](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L61-L90)