# Interactive Bootstrapping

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

## Purpose and Scope

This document describes the **interactive bootstrapping** protocol for multiparty homomorphic encryption in OpenFHE. Interactive bootstrapping enables multiple parties to collaboratively refresh the noise in a ciphertext without revealing their secret keys, allowing computation to continue beyond the multiplicative depth limits of leveled homomorphic encryption.

Interactive bootstrapping is a specialized multiparty operation available in the RNS-based schemes (CKKS, BFV, BGV). For general multiparty operations like joint key generation and threshold decryption, see [Threshold Decryption](/pfsongzw/openfhe-development/11.2-threshold-decryption). For standard (non-interactive) bootstrapping in CKKS, see [CKKS Bootstrapping](/pfsongzw/openfhe-development/4.3-ckks-bootstrapping).

**Key Components:**

* `IntBootDecrypt`: Each party partially decrypts the ciphertext using their secret key share
* `IntBootEncrypt`: Re-encrypts the aggregated partial decryptions
* `IntBootAdd`: Combines partial decryptions from multiple parties
* Helper functions for basis extension and coefficient rounding

**Sources:** [src/pke/examples/README.md L32-L54](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L32-L54)

 [src/pke/lib/schemerns/rns-multiparty.cpp L235-L509](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L235-L509)

---

## Interactive Bootstrapping Protocol Overview

Interactive bootstrapping follows a multi-round protocol where parties collaboratively reduce noise without pooling their secret keys. The protocol operates on ciphertexts encrypted under a joint public key.

### Protocol Flow Diagram

```mermaid
sequenceDiagram
  participant Lead
  participant Main1
  participant Main2
  participant Ctx

  Note over Lead,Ctx: Initial ciphertext has accumulated noise
  Note over Lead,Ctx: Goal: Refresh noise without revealing secret keys
  Main1->Lead: IntBootDecrypt(sk_lead, c)
  Note over Lead: Computes c_lead = c[0] + s_lead*c[1]
  Main2->Lead: IntBootDecrypt(sk_1, c)
  Note over Main1: Computes c_1 = s_1*c[1]
  Note over Main2: Computes c_i = s_i*c[1]
  Note over Lead: Extends basis and adds
  Note over Lead: Aggregates all partial decryptions
  Note over Lead: ExtendBasis: 2 limbs → full Q
  Note over Lead,Ctx: Output: Fresh ciphertext with reduced noise
```

**Key Properties:**

* Each party only processes their own secret key share
* Partial decryptions use small modulus (2 RNS limbs) for efficiency
* `PolynomialRound` prevents overflow during aggregation
* Final re-encryption uses full modulus Q
* Protocol maintains IND-CPA security under joint public key

**Sources:** [src/pke/lib/schemerns/rns-multiparty.cpp L373-L507](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L373-L507)

---

## Core Operation: IntBootDecrypt

The `IntBootDecrypt` function performs the first phase of interactive bootstrapping: each party partially decrypts the ciphertext using their secret key share. The result is a polynomial with reduced modulus (2 RNS limbs) that can be safely communicated to other parties.

### IntBootDecrypt Process

```mermaid
flowchart TD

Input["Input: PrivateKey sk, Ciphertext ct"]
CheckPoly["Number ofpolynomialsin ct?"]
OnePoly["Compute: cs = c[0] * s"]
TwoPoly["Compute: cs = c[1] * s + c[0]"]
SetCoeff["cs.SetFormat(COEFFICIENT)"]
Round["PolynomialRound(cs)"]
CheckRound["PolynomialRoundguarantees"]
RoundLogic["For each coefficient:If |coeff| > Q/4:  coeff += Q/2Ensures: c_0 + c_1 < Q/2"]
Output["Output: Ciphertext withsingle DCRTPoly (2 RNS limbs)"]

    Input --> CheckPoly
    CheckPoly --> OnePoly
    CheckPoly --> TwoPoly
    OnePoly --> SetCoeff
    TwoPoly --> SetCoeff
    SetCoeff --> Round
    Round --> CheckRound
    CheckRound --> RoundLogic
    RoundLogic --> Output
```

### Implementation Details

**Function Signature:**

```
Ciphertext<DCRTPoly> MultipartyRNS::IntBootDecrypt(
    const PrivateKey<DCRTPoly> privateKey,
    ConstCiphertext<DCRTPoly> ciphertext) const
```

**Key Steps:**

1. **Validate Input**: Ciphertext must contain 1 or 2 polynomials
2. **Extract Secret Key Share**: Get `s` from `privateKey` and adjust size to match ciphertext level
3. **Compute Partial Decryption**:
* If 1 polynomial: `cs = c[0] * s`
* If 2 polynomials: `cs = c[1] * s + c[0]`
4. **Apply PolynomialRound**: Prevents overflow when partial decryptions are summed
5. **Return Result**: Ciphertext with single polynomial (2 RNS limbs)

**Critical Constraint:**
The output ciphertext has exactly **2 RNS limbs** (towers). This reduced modulus makes communication efficient and enables the subsequent basis extension in `IntBootEncrypt`.

**Sources:** [src/pke/lib/schemerns/rns-multiparty.cpp L373-L403](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L373-L403)

---

## Core Operation: IntBootEncrypt

After all parties have computed their partial decryptions and the lead party has aggregated them, `IntBootEncrypt` re-encrypts the result under the joint public key. This operation extends the polynomial from the small modulus (2 RNS limbs) to the full modulus Q and produces a fresh ciphertext.

### IntBootEncrypt Process

```mermaid
flowchart TD

Input["Input: PublicKey pk_joint,Ciphertext ctxt (aggregated)"]
Extract["Extract plaintext polynomial:ptxt = ctxt.GetElements()[0]"]
SetFormat["ptxt.SetFormat(COEFFICIENT)"]
Extend["ExtendBasis(ptxt, paramsQ)"]
ExtendDetail["Basis Extension:2 RNS limbs → full QUses exact RNS procedurefrom eprint.iacr.org/2018/117"]
Sample["Sample randomness:v ~ SecretKeyDiste0 ~ DiscreteGaussiane1 ~ DiscreteGaussian"]
AddNoise["Add noise in coefficient form:ptxt += e0"]
SetEval["ptxt.SetFormat(EVALUATION)"]
Encrypt["Compute ciphertext:cv[0] = pk[0] * v + ptxtcv[1] = pk[1] * v + e1"]
CopyMeta["Copy metadata from input:- EncodingType- ScalingFactor- NoiseScaleDeg- Level (set to 0)- Slots"]
Output["Output: Fresh Ciphertext(full modulus Q)"]

    Input --> Extract
    Extract --> SetFormat
    SetFormat --> Extend
    Extend --> ExtendDetail
    ExtendDetail --> Sample
    Sample --> AddNoise
    AddNoise --> SetEval
    SetEval --> Encrypt
    Encrypt --> CopyMeta
    CopyMeta --> Output
```

**Key Operations:**

| Step | Operation | Purpose |
| --- | --- | --- |
| Extract & Format | Get polynomial, convert to coefficient form | Prepare for basis extension |
| ExtendBasis | 2 limbs → full Q using exact RNS | Enable encryption under full modulus |
| Sample Randomness | Generate v, e0, e1 from distributions | Provide fresh randomness for encryption |
| Encrypt | Standard public key encryption | Create fresh ciphertext |
| Metadata Copying | Preserve encoding parameters | Maintain computation context |

**Sources:** [src/pke/lib/schemerns/rns-multiparty.cpp L405-L481](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L405-L481)

---

## Core Operation: IntBootAdd

The `IntBootAdd` function combines partial decryptions from multiple parties. It extends the basis of the second ciphertext and adds it to the first, accumulating contributions from all parties.

### IntBootAdd Implementation

```mermaid
flowchart TD

Input1["Ciphertext 1(accumulator,full Q basis)"]
Input2["Ciphertext 2(partial decrypt,2 RNS limbs)"]
Extract["Extract elements2[0]"]
SetCoeff["elements2[0].SetFormat(COEFFICIENT)"]
Extend["ExtendBasis(elements2[0], paramsQ)"]
SetEval["elements2[0].SetFormat(EVALUATION)"]
Add["elements1[0] += elements2[0]"]
Result["Output: UpdatedCiphertext 1"]

    Input1 --> Add
    Input2 --> Extract
    Extract --> SetCoeff
    SetCoeff --> Extend
    Extend --> SetEval
    SetEval --> Add
    Add --> Result
```

**Usage Pattern:**

```
// Lead party aggregates all partial decryptions
Ciphertext result = IntBootDecrypt(sk_lead, ciphertext);
for (auto& partial : other_party_shares) {
    result = IntBootAdd(result, partial);
}
Ciphertext fresh = IntBootEncrypt(pk_joint, result);
```

**Sources:** [src/pke/lib/schemerns/rns-multiparty.cpp L483-L507](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L483-L507)

---

## Helper Function: PolynomialRound

The `PolynomialRound` function is critical for preventing overflow during interactive bootstrapping. It operates on polynomials with exactly 2 RNS limbs and applies a rounding technique to keep coefficient magnitudes bounded.

### PolynomialRound Algorithm

```mermaid
flowchart TD

Input["Input: DCRTPoly with 2 RNS limbs"]
Validate["Verify exactly2 towers?"]
Error["Throw exception"]
Extract["Extract:poly[0] with modulus q[0]poly[1] with modulus q[1]"]
Precompute["Precompute:Q = q[0] * q[1]Q/2, Q/4, 3Q/4qInv[i] = q[j].ModInverse(q[i])"]
Loop["For k = 0 to ringDim-1:"]
CRT["Compute x128 using CRT:x128 = poly[0][k] * qInv[0] * q[1]    + poly[1][k] * qInv[1] * q[0]if x128 > Q: x128 %= Q"]
Check["x128 > Q/4 ANDx128 <= 3Q/4?"]
Adjust["Add Q/2 to both limbs:poly[0][k] += (Q/2 mod q[0])poly[1][k] += (Q/2 mod q[1])"]
Continue["Continue"]
LoopEnd["Morecoefficients?"]
Update["Update dcrtpoly withmodified poly[0] and poly[1]"]
Output["Output: Rounded DCRTPoly"]

    Input --> Validate
    Validate --> Error
    Validate --> Extract
    Extract --> Precompute
    Precompute --> Loop
    Loop --> CRT
    CRT --> Check
    Check --> Adjust
    Check --> Continue
    Adjust --> Continue
    Continue --> LoopEnd
    LoopEnd --> Loop
    LoopEnd --> Update
    Update --> Output
```

**Rounding Logic:**

* Reconstruct coefficient using CRT interpolation with 128-bit arithmetic
* If coefficient magnitude is in range (Q/4, 3Q/4], add Q/2
* Guarantees that when summing partial decryptions: `c_0 + c_1 < Q/2`
* Prevents overflow during aggregation phase

**Sources:** [src/pke/lib/schemerns/rns-multiparty.cpp L241-L290](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L241-L290)

---

## Helper Function: ExtendBasis

The `ExtendBasis` function extends a DCRTPoly from a small modulus (2 RNS limbs representing modulus q) to the full RNS basis (representing modulus Q). This is a subroutine of the exact RNS basis extension procedure from the BFV paper.

### ExtendBasis Operation

```mermaid
flowchart TD

Input["Input: DCRTPoly (2 RNS limbs, modulus q)Target: paramsQP (full basis Q)"]
Validate["Verify exactly2 limbs?"]
Error["Throw exception"]
LoadParams["Load parameters:moduliQ, rootsQ (original 2 limbs)moduliP, rootsP (extension limbs)sizeP = sizeQP - sizeQ"]
Precompute["Precompute RNS operations:QHatInvModq[i] = (Q/qi)^-1 mod qiQHatModp[j][i] = (Q/qi) mod pjalphaQModp[j][i] = Q*i mod pjmodpBarrettMu[j] = floor(2^128 / pj)"]
PrecomputeInv["Precompute floating point:qInv[i] = 1.0 / qi"]
CallExpand["Call dcrtpoly.ExpandCRTBasis(  paramsQP, paramsP,  QHatInvModq, QHatInvModqPrecon,  QHatModp, alphaQModp,  modpBarrettMu, qInv,  Format::COEFFICIENT)"]
ExpandDetail["ExpandCRTBasis algorithm:1. For each P limb j, initialize x_j = 02. For each Q limb i:  - u_i = (x_i * QHatInvModq[i]) mod qi  - For each P limb j:    x_j += u_i * QHatModp[j][i] mod pj3. Apply alpha correction using alphaQModp4. Use Barrett reduction with modpBarrettMu"]
Output["Output: DCRTPoly extended to full Q basis"]

    Input --> Validate
    Validate --> Error
    Validate --> LoadParams
    LoadParams --> Precompute
    Precompute --> PrecomputeInv
    PrecomputeInv --> CallExpand
    CallExpand --> ExpandDetail
    ExpandDetail --> Output
```

**RNS Basis Extension Details:**

The exact basis extension from [https://eprint.iacr.org/2018/117](https://eprint.iacr.org/2018/117) reconstructs a polynomial from its representation in small basis q to representation in large basis Q = q × P:

| Component | Description |
| --- | --- |
| `QHatInvModq` | Inverse of `(Q/qi)` modulo `qi` for each Q limb |
| `QHatModp` | Value of `(Q/qi)` modulo `pj` for each P limb |
| `alphaQModp` | Correction factors `Q*i mod pj` for handling carries |
| `modpBarrettMu` | Precomputed Barrett reduction constants for P limbs |
| `qInv` | Floating-point approximations `1/qi` for optimization |

**Sources:** [src/pke/lib/schemerns/rns-multiparty.cpp L296-L371](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L296-L371)

---

## Configuration Parameters

Interactive bootstrapping behavior is controlled by parameters in the `CryptoContext` configuration.

### Relevant Parameters

| Parameter | Type | Description | Default |
| --- | --- | --- | --- |
| `interactiveBootCompressionLevel` | `COMPRESSION_LEVEL` | Compression level for ciphertext communication: `SLACK` (weaker security, less efficient) or `COMPACT` (stronger security, more efficient) | Varies by scheme |
| `multipartyMode` | `MultipartyMode` | Multiparty security mode. For interactive bootstrapping, typically uses `FIXED_NOISE_MULTIPARTY` | `FIXED_NOISE_MULTIPARTY` |
| `noiseScale` | `NativeInteger` | Noise scale factor `ns` used in encryption operations | Computed from parameters |

**Setting Interactive Bootstrap Parameters:**

```
CCParams<CryptoContextCKKS> parameters;
parameters.SetInteractiveBootCompressionLevel(COMPACT);
// COMPACT: stronger security assumption, more efficient
// SLACK: weaker security assumption, less efficient

auto cc = GenCryptoContext(parameters);
```

**Sources:** [src/pke/examples/README.md L205-L206](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L205-L206)

---

## Usage Example Structure

Interactive bootstrapping follows a multi-party protocol. Below is the typical usage pattern:

### Two-Party Interactive Bootstrapping

```mermaid
flowchart TD

Setup["Setup Phase:1. Generate joint public key2. Each party generates secret key share3. Aggregate public keys"]
Encrypt["Encryption:Party 1 encrypts datausing joint public key"]
Compute["Computation Phase:Perform homomorphic operationsuntil noise is too high"]
NeedBoot["Needbootstrapping?"]
Phase1["Phase 1 - Partial Decryption:- Party 1: c1 = IntBootDecrypt(sk1, c)- Party 2: c2 = IntBootDecrypt(sk2, c)- Party 2 sends c2 to Party 1"]
Phase2["Phase 2 - Aggregation:Party 1: c_agg = IntBootAdd(c1, c2)"]
Phase3["Phase 3 - Re-encryption:Party 1: c_fresh = IntBootEncrypt(pk_joint, c_agg)- Basis extends from 2 limbs to full Q- Encrypts with joint public key"]
Continue["Continue computationwith fresh ciphertext"]
Final["Final Decryption:Use threshold decryption protocol"]

    Setup --> Encrypt
    Encrypt --> Compute
    Compute --> NeedBoot
    NeedBoot --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Continue
    Continue --> Compute
    NeedBoot --> Final
```

### N-Party Extension

For N parties (N > 2), the aggregation phase extends:

```
Lead party:
  c_agg = IntBootDecrypt(sk_lead, c)
  for i in 2..N:
    c_i = receive_from_party(i)
    c_agg = IntBootAdd(c_agg, c_i)
  c_fresh = IntBootEncrypt(pk_joint, c_agg)
```

**Example Programs:**

* Two-party: [src/pke/examples/interactive-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/interactive-bootstrapping.cpp)
* N-party: [src/pke/examples/tckks-interactive-mp-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/tckks-interactive-mp-bootstrapping.cpp)
* With Chebyshev: [src/pke/examples/tckks-interactive-mp-bootstrapping-Chebyshev.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/tckks-interactive-mp-bootstrapping-Chebyshev.cpp)

**Sources:** [src/pke/examples/README.md L32-L54](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L32-L54)

---

## Code Entity Summary

### Classes and Methods

| Class | Method | Purpose |
| --- | --- | --- |
| `MultipartyRNS` | `IntBootDecrypt` | Partially decrypt ciphertext with party's secret key share |
| `MultipartyRNS` | `IntBootEncrypt` | Re-encrypt aggregated partial decryptions under joint public key |
| `MultipartyRNS` | `IntBootAdd` | Combine two ciphertexts during aggregation phase |
| (Helper) | `PolynomialRound` | Round coefficients to prevent overflow in aggregation |
| (Helper) | `ExtendBasis` | Extend DCRTPoly from 2 RNS limbs to full Q basis |
| `CryptoParametersRNS` | Various getters | Retrieve precomputed RNS parameters for basis extension |

### Key Data Structures

| Structure | Description |
| --- | --- |
| `DCRTPoly` | Double-CRT polynomial representation with multiple RNS limbs |
| `Ciphertext<DCRTPoly>` | Encrypted data with metadata (level, scaling factor, etc.) |
| `PrivateKey<DCRTPoly>` | Secret key share for a party |
| `PublicKey<DCRTPoly>` | Joint public key for multiparty encryption |
| `ILDCRTParams` | RNS parameters specifying moduli and roots of unity |

### File Locations

* **Implementation:** [src/pke/lib/schemerns/rns-multiparty.cpp L235-L509](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L235-L509)
* **Interface:** [src/pke/include/schemerns/rns-multiparty.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-multiparty.h)
* **Base multiparty:** [src/pke/lib/schemebase/base-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp)
* **Key switching (used internally):** [src/pke/lib/keyswitch/keyswitch-hybrid.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp)

 [src/pke/lib/keyswitch/keyswitch-bv.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp)
* **Parameters:** [src/pke/examples/README.md L205-L206](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L205-L206)
* **Examples:** [src/pke/examples/interactive-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/interactive-bootstrapping.cpp)

 [src/pke/examples/tckks-interactive-mp-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/tckks-interactive-mp-bootstrapping.cpp)

**Sources:** [src/pke/lib/schemerns/rns-multiparty.cpp L1-L509](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L1-L509)

 [src/pke/lib/schemebase/base-multiparty.cpp L1-L421](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L1-L421)

 [src/pke/examples/README.md L1-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L1-L212)