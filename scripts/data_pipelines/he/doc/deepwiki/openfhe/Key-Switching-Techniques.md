# Key Switching Techniques

> **Relevant source files**
> * [src/core/include/lattice/constants-lattice.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h)
> * [src/core/lib/lattice/constants-lattice-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/constants-lattice-impl.cpp)
> * [src/pke/include/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md)
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h)
> * [src/pke/include/schemerns/rns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h)
> * [src/pke/lib/keyswitch/keyswitch-bv.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp)
> * [src/pke/lib/keyswitch/keyswitch-hybrid.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp)
> * [src/pke/lib/schemebase/base-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp)
> * [src/pke/lib/schemebase/base-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp)
> * [src/pke/lib/schemerns/rns-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp)

## Purpose and Scope

This document describes the two key switching techniques implemented in OpenFHE: **BV (Brakerski-Vaikuntanathan)** and **HYBRID**. Key switching is a fundamental operation in homomorphic encryption that enables ciphertext transformations such as relinearization after multiplication, automorphisms for rotations, and multiparty operations. This page focuses on the algorithmic differences, implementation details, and parameter tradeoffs between these techniques.

For general information about homomorphic operations that use key switching, see [Basic Operations](/pfsongzw/openfhe-development/2.3-basic-operations). For relinearization specifically, see [Leveled Homomorphic Operations](/pfsongzw/openfhe-development/8-leveled-homomorphic-operations). For parameter configuration including key switching technique selection, see [Parameter Configuration](/pfsongzw/openfhe-development/3.1-parameter-configuration).

---

## Overview of Key Switching

Key switching transforms a ciphertext encrypted under one secret key to a ciphertext encrypted under a different secret key. In OpenFHE, this operation is used for:

1. **Relinearization**: After homomorphic multiplication, ciphertexts have degree > 1. Key switching reduces them back to degree 1.
2. **Automorphisms**: Rotations and other permutations require switching from `s` to `s^k` (or its automorphic transformation).
3. **Multiparty operations**: Switching between different parties' keys in threshold FHE.
4. **Proxy re-encryption**: Delegating decryption rights to another party.

The two techniques differ in their approach to decomposing ciphertext elements and managing noise growth:

| Aspect | BV | HYBRID |
| --- | --- | --- |
| **Decomposition Method** | Digit decomposition in base 2^w | Partition into multiple RNS digits |
| **Auxiliary Modulus** | Not used | Uses auxiliary basis P |
| **Noise Growth** | Higher noise accumulation | Better noise management |
| **Performance** | Faster for small parameters | More efficient for large parameters |
| **Memory** | Lower key storage | Higher key storage |
| **Configuration Parameter** | `digitSize` | `numPartQ` (number of partitions) |

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L225-L227](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L225-L227)

 [src/pke/include/README.md L39-L41](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L39-L41)

---

## Key Switching Workflow

```

```

**Sources:** [src/pke/lib/keyswitch/keyswitch-bv.cpp L298-L302](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L298-L302)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L211-L227](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L211-L227)

 [src/pke/include/schemerns/rns-cryptoparameters.h L225-L267](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L225-L267)

---

## BV Key Switching

### Algorithm Description

The BV (Brakerski-Vaikuntanathan) technique uses **digit decomposition** to break down the ciphertext element into smaller components. For a ciphertext element `c2` that needs to be switched from secret key `sOld` to `sNew`:

1. **Key Generation**: For each "digit" of `sOld`, create evaluation key pairs `(A[i], B[i])` where:

* `B[i] = sOld[i] - (A[i] · sNew + ns · e[i])`
* `A[i]` is uniformly random
* `e[i]` is Gaussian noise
2. **Decomposition**: Decompose `c2` into digits using base `2^digitSize`:

* `c2 = Σ d[i] · 2^(i·digitSize)` where `d[i]` are the "digits"
3. **Key Switching**: Compute new ciphertext:

* `c0' = Σ B[i] · d[i]`
* `c1' = Σ A[i] · d[i]`

The `digitSize` parameter controls the tradeoff between key size and noise growth. Smaller values mean more digits (larger keys) but less noise.

### Implementation Details

```

```

**Key Functions:**

* **`KeySwitchGenInternal`** [src/pke/lib/keyswitch/keyswitch-bv.cpp L51-L122](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L51-L122)

: Generates evaluation keys using digit decomposition
* Uses `PowersOfBase(digitSize)` to decompose each RNS tower
* Creates `nWindows` evaluation key pairs (one per digit)
* **`CRTDecompose`** [src/pke/lib/keyswitch/keyswitch-bv.cpp

307](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L307-L307)

: Decomposes ciphertext element into digits
* Called during key switching operation
* **`EvalFastKeySwitchCore`** [src/pke/lib/keyswitch/keyswitch-bv.cpp L310-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L310-L334)

: Performs the actual key switch
* Multiplies each digit by corresponding evaluation key component
* Sums results to get new ciphertext

**Sources:** [src/pke/lib/keyswitch/keyswitch-bv.cpp L51-L122](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L51-L122)

 [src/pke/lib/keyswitch/keyswitch-bv.cpp L298-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L298-L334)

### Parameter Configuration

The BV technique is controlled by the `digitSize` parameter:

```

```

The `digitSize` is set in `CryptoParametersRLWE` [src/pke/include/schemebase/rlwe-cryptoparameters.h L182-L184](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L182-L184)

 and accessed via `GetDigitSize()` [src/pke/include/schemerns/rns-cryptoparameters.h L256-L258](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L256-L258)

**Sources:** [src/pke/include/schemebase/rlwe-cryptoparameters.h L182-L184](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L182-L184)

 [src/pke/lib/keyswitch/keyswitch-bv.cpp L65-L84](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L65-L84)

---

## HYBRID Key Switching

### Algorithm Description

The HYBRID technique (also called GHS after Gentry-Halevi-Smart) uses an **auxiliary RNS basis P** in addition to the main ciphertext modulus Q. This allows for better noise management through approximate basis extension.

1. **Key Generation**: Partition Q into `numPartQ` parts. For each partition:

* Generate evaluation key in extended basis `Q ∪ P`
* Each key component has form: `B[part] = -A[part] · sNew + P · sOld[part] + ns · e[part]`
2. **Basis Extension**: Extend ciphertext from basis Q to basis `Q ∪ P`:

* Multiply by `P mod Q` to get ciphertext in extended basis
3. **Digit Decomposition**: Partition ciphertext into `numPartQ` parts and convert each to complementary basis
4. **Key Switching**: Sum over all partitions in extended basis
5. **Basis Reduction**: Use `ApproxModDown` to reduce from `Q ∪ P` back to Q

The key advantage is that noise growth is controlled by the auxiliary modulus P rather than the digit size.

### Implementation Details

```

```

**Key Functions:**

* **`KeySwitchGenInternal`** [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L48-L135](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L48-L135)

: Generates keys in extended basis QP
* Extends `sNew` from Q to QP by modulus switching
* For each partition, applies `P · sOld[part]` only to towers in that partition
* **`EvalKeySwitchPrecomputeCore`** [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L328-L414](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L328-L414)

: Partitions and basis-switches
* Splits ciphertext into `numPartQl` parts based on current level
* Uses `ApproxSwitchCRTBasis` to convert each part to complementary basis
* **`KeySwitchExt`** [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L229-L254](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L229-L254)

: Extends ciphertext to QP basis
* Multiplies by `PModq` precomputed values
* **`KeySwitchDown`** [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L256-L291](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L256-L291)

: Reduces from QP to Q
* Uses `ApproxModDown` with precomputed tables

**Sources:** [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L48-L135](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L48-L135)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L328-L414](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L328-L414)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L229-L254](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L229-L254)

### Precomputed Tables and Parameters

HYBRID key switching requires extensive precomputation stored in `CryptoParametersRNS`:

```

```

**Table Getters:**

| Method | Purpose | Line Reference |
| --- | --- | --- |
| `GetParamsQP()` | Get Q∪P basis | [src/pke/include/schemerns/rns-cryptoparameters.h L356-L358](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L356-L358) |
| `GetParamsP()` | Get auxiliary basis P | [src/pke/include/schemerns/rns-cryptoparameters.h L388-L390](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L388-L390) |
| `GetNumPartQ()` | Get number of partitions | [src/pke/include/schemerns/rns-cryptoparameters.h L365-L367](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L365-L367) |
| `GetNumPerPartQ()` | Get towers per partition | [src/pke/include/schemerns/rns-cryptoparameters.h L400-L402](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L400-L402) |
| `GetPModq()` | Get [P]_{qi} | [src/pke/include/schemerns/rns-cryptoparameters.h L374-L376](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L374-L376) |
| `GetPInvModq()` | Get [P^{-1}]_{qi} | [src/pke/include/schemerns/rns-cryptoparameters.h L511-L513](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L511-L513) |

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L349-L558](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L349-L558)

---

## Technique Selection and Parameter Generation

### Configuration in Scheme Initialization

The key switching technique is configured when creating a `CryptoContext`:

```

```

**Sources:** [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L107-L134](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L107-L134)

 [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h L72-L92](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h#L72-L92)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L71-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L71-L96)

### Computing numPartQ for HYBRID

For HYBRID key switching, the number of partitions `numPartQ` is computed based on `numLargeDigits`:

```

```

The computation uses `EstimateLogP` [src/pke/include/schemerns/rns-cryptoparameters.h L203-L205](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L203-L205)

 which estimates the size of the auxiliary modulus based on:

* Number of partitions `numPartQ`
* First modulus size
* DCRT bits
* Number of RNS limbs

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L203-L205](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L203-L205)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L130-L132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L130-L132)

---

## Noise Growth Analysis and Tradeoffs

### BV Noise Growth

In BV key switching with digit size `w`:

* Number of digits per tower: `⌈log₂(q) / w⌉`
* Noise growth factor: `O(⌈log₂(q) / w⌉ · 2^w)`

Smaller `w` → more digits → larger keys but lower noise per digit

### HYBRID Noise Growth

In HYBRID key switching with `numPartQ` partitions and auxiliary modulus P:

* Number of partitions: `numPartQ`
* Noise growth factor: `O(numPartQ · √(P))`
* Auxiliary modulus P is chosen to balance noise and efficiency

Larger P → better noise control but larger keys

### Performance Comparison

| Metric | BV | HYBRID |
| --- | --- | --- |
| **Key Size** | `O(n · ⌈log q / w⌉)` | `O(n · numPartQ · (sizeQ + sizeP))` |
| **Noise Growth** | `O(⌈log q / w⌉ · 2^w)` | `O(numPartQ · √P)` |
| **Computation** | Digit decomposition | Basis extension + reduction |
| **Memory Access** | Linear in digits | Partitioned access pattern |
| **Recommended For** | Small parameters, fast operations | Large parameters, deep circuits |

**Sources:** [src/pke/include/README.md L39-L41](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L39-L41)

---

## Multiparty Key Switching

Both techniques support multiparty (threshold) key switching where evaluation keys are jointly generated:

```

```

For BV, see [src/pke/lib/keyswitch/keyswitch-bv.cpp L124-L207](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L124-L207)

 where `ekPrev` controls whether A is generated fresh or reused.

For HYBRID, see [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L102-L105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L102-L105)

 where the same pattern applies.

The aggregation uses `MultiAddEvalKeys` [src/pke/lib/schemebase/base-multiparty.cpp L304-L323](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L304-L323)

 which sums the B vectors while keeping A constant.

**Sources:** [src/pke/lib/keyswitch/keyswitch-bv.cpp L124-L207](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L124-L207)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L48-L135](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L48-L135)

 [src/pke/lib/schemebase/base-multiparty.cpp L304-L323](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L304-L323)

 [src/pke/lib/schemerns/rns-multiparty.cpp L172-L233](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L172-L233)

---

## Usage Examples

### Setting Key Switching Technique in CKKS

```
CCParams<CryptoContextCKKSRNS> parameters;

// Option 1: Use BV with digit size
parameters.SetKeySwitchTechnique(BV);
parameters.SetDigitSize(16);  // 16 bits per digit

// Option 2: Use HYBRID with number of large digits
parameters.SetKeySwitchTechnique(HYBRID);
parameters.SetNumLargeDigits(3);  // 3 partitions

auto cc = GenCryptoContext(parameters);
```

### Setting Key Switching Technique in BFV

```
CCParams<CryptoContextBFVRNS> parameters;

parameters.SetKeySwitchTechnique(HYBRID);
parameters.SetDigitSize(20);  // Still used for some internal operations

auto cc = GenCryptoContext(parameters);
```

### Accessing Key Switching Technique

```
auto cryptoParams = cc->GetCryptoParameters();
auto ksTech = cryptoParams->GetKeySwitchTechnique();

if (ksTech == BV) {
    uint32_t digitSize = cryptoParams->GetDigitSize();
    // BV-specific operations
} else if (ksTech == HYBRID) {
    uint32_t numPartQ = cryptoParams->GetNumPartQ();
    auto paramsP = cryptoParams->GetParamsP();
    // HYBRID-specific operations
}
```

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L225-L227](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L225-L227)

 [src/pke/include/schemerns/rns-cryptoparameters.h L256-L258](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L256-L258)

 [src/pke/include/schemerns/rns-cryptoparameters.h L365-L367](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L365-L367)

---

## Summary

Key switching is fundamental to homomorphic operations in OpenFHE. The library provides two complementary techniques:

* **BV**: Simple digit decomposition, faster for small parameters, higher noise growth
* **HYBRID**: Auxiliary modulus approach, better for large parameters and deep circuits, superior noise management

The choice between them depends on:

1. Parameter sizes (ring dimension, modulus chain)
2. Circuit depth requirements
3. Memory constraints
4. Performance requirements

Both techniques support single-key and threshold (multiparty) scenarios, with automatic key aggregation for collaborative computation.

**Sources:** [src/pke/lib/keyswitch/keyswitch-bv.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp)

 [src/pke/include/schemerns/rns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h)