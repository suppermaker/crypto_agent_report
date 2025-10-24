# BFV Scheme

> **Relevant source files**
> * [algorithms/bfv/BFV.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py)
> * [algorithms/bfv/BFV_demo.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py)

## Purpose and Scope

This page provides an overview of the Brakerski/Fan-Vercauteren (BFV) homomorphic encryption scheme implementation in the HE library. It covers the architecture, key parameters, and operational capabilities of the BFV subsystem. For detailed information on specific components, see:

* Core implementation details: [BFV Core Implementation](/pfsongzw/HE/2.1-bfv-core-implementation)
* Usage examples and demonstrations: [BFV Usage and Examples](/pfsongzw/HE/2.2-bfv-usage-and-examples)
* Mathematical primitives and utilities: [BFV Mathematical Foundation](/pfsongzw/HE/2.3-bfv-mathematical-foundation)

For information on choosing between BFV, CKKS, and LightPHE schemes, see [Choosing a Scheme](/pfsongzw/HE/5-choosing-a-scheme).

## Overview

The BFV scheme is a somewhat homomorphic encryption (SHE) scheme that enables **exact arithmetic on encrypted integers**. Unlike approximate schemes, BFV preserves integer values through homomorphic operations without introducing rounding errors. The implementation follows the specification from [https://eprint.iacr.org/2012/144.pdf](https://eprint.iacr.org/2012/144.pdf).

**Key Characteristics:**

* **Polynomial Ring Structure**: Operations performed in Z_q[x]/(x^n + 1) for ciphertext and Z_t[x]/(x^n + 1) for plaintext
* **Exact Integer Arithmetic**: Supports addition, subtraction, and multiplication on encrypted integers
* **Limited Multiplicative Depth**: Number of sequential multiplications bounded by parameter choices
* **Relinearization**: Maintains ciphertext size after multiplication operations

The BFV subsystem is independent from CKKS and LightPHE, with no shared code dependencies between major schemes.

Sources: [algorithms/bfv/BFV.py L1-L10](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L1-L10)

 [algorithms/bfv/BFV_demo.py L7-L17](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L7-L17)

## Component Architecture

The BFV subsystem consists of a core implementation that delegates to specialized mathematical modules:

```mermaid
flowchart TD

Demo["BFV_demo.pyDemonstration andParameter Setup"]
Core["BFV.pyBFV Class___SecretKeyGen()PublicKeyGen()EvalKeyGenV1()Encryption()Decryption()HomomorphicAddition()HomomorphicSubtraction()HomomorphicMultiplication()RelinearizationV1()IntEncode()IntDecode()"]
Poly["poly.pyPoly ClassPolynomial Arithmetic"]
NTT["ntt.pyNTT/INTTFast Transforms"]
Helper["helper.pyParamGen()Modular ArithmeticRoot Finding"]
Prime["generate_prime.pyPrime GenerationMiller-Rabin Test"]
subgraph BFV_Subsystem ["BFV Subsystem"]
    Demo
    Core
    Poly
    NTT
    Helper
    Prime
    Demo --> Core
    Core --> Poly
    Poly --> NTT
    Core --> Helper
    Helper --> Prime
end
```

**Component Responsibilities:**

| Component | File | Primary Responsibilities |
| --- | --- | --- |
| **BFV Class** | `BFV.py` | Key generation, encryption/decryption, homomorphic operations, integer encoding/decoding |
| **Poly Class** | `poly.py` | Polynomial representation and arithmetic in coefficient/NTT domains |
| **NTT Module** | `ntt.py` | Fast polynomial multiplication via Number Theoretic Transform |
| **Helper Module** | `helper.py` | Parameter generation, modular arithmetic, primitive root finding |
| **Prime Generator** | `generate_prime.py` | Cryptographic prime number generation |

Sources: [algorithms/bfv/BFV.py L1-L322](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L1-L322)

 [algorithms/bfv/BFV_demo.py L1-L216](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L1-L216)

## Parameters

The BFV scheme requires several parameters that together determine security level, plaintext space, and multiplicative depth:

```mermaid
flowchart TD

mu["μDistribution Mean"]
sigma["σDistribution Std Dev"]
n["nRing Size(power of 2)"]
q["qCiphertext Modulus(large prime)"]
t["tPlaintext Modulus(small integer)"]
psi["ψ2n-th Root of Unity"]
psiv["ψ⁻¹Inverse of ψ"]
w["ω = ψ²n-th Root of Unity"]
wv["ω⁻¹Inverse of ω"]
T["TRelinearization Base"]
p["pAuxiliary Modulus"]
Security["Security Level"]
Depth["Multiplicative Depth"]
NTT["Fast PolynomialMultiplication"]
Relin["RelinearizationEfficiency"]

    n --> Security
    q --> Security
    q --> Depth
    t --> Depth
    psi --> NTT
    w --> NTT
    T --> Relin
    p --> Relin
subgraph Evaluation_Key_Parameters ["Evaluation Key Parameters"]
    T
    p
end

subgraph NTT_Parameters ["NTT Parameters"]
    psi
    psiv
    w
    wv
end

subgraph Core_Parameters ["Core Parameters"]
    q
    t
end

subgraph Distribution_Parameters ["Distribution Parameters"]
    mu
    sigma
    n
end
```

**Parameter Initialization in BFV Class:**

The `BFV.__init__()` method ([algorithms/bfv/BFV.py L34-L48](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L34-L48)

) accepts:

* `n`: Ring dimension (polynomial degree)
* `q`: Ciphertext coefficient modulus
* `t`: Plaintext coefficient modulus
* `mu`: Mean for error distribution
* `sigma`: Standard deviation for error distribution
* `qnp`: Array containing precomputed NTT parameters `[w_table, wv_table, psi_table, psiv_table]`

**Common Parameter Sets:**

| Set | t | n | log(q) | Security Level |
| --- | --- | --- | --- | --- |
| Small | 16 | 1024 | 27 | ~80 bits |
| Medium | 256 | 2048 | 37 | ~128 bits |
| Large | 1024 | 4096 | 58 | ~192 bits |

Sources: [algorithms/bfv/BFV.py L21-L48](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L21-L48)

 [algorithms/bfv/BFV_demo.py L19-L48](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L19-L48)

## Cryptographic Operations

The BFV class implements a complete set of operations for homomorphic encryption:

```mermaid
flowchart TD

SK["SecretKeyGen()sk ← R₂"]
PK["PublicKeyGen()pk = [-(a·sk + e), a]"]
EK["EvalKeyGenV1(T)rlk for relinearization"]
Encode["IntEncode(m)Integer → Polynomial"]
Decode["IntDecode(m)Polynomial → Integer"]
Enc["Encryption(m)ct = [c₀, c₁]"]
Dec["Decryption(ct)m = round((c₁·sk + c₀)·t/q)"]
Add["HomomorphicAddition(ct₁, ct₂)Component-wise addition"]
Sub["HomomorphicSubtraction(ct₁, ct₂)Component-wise subtraction"]
Mul["HomomorphicMultiplication(ct₁, ct₂)Returns [c₀, c₁, c₂]"]
Relin["RelinearizationV1(ct)[c₀, c₁, c₂] → [c₀', c₁']"]

    Encode --> Enc
    Enc --> Add
    Enc --> Sub
    Enc --> Mul
    Add --> Dec
    Sub --> Dec
    Relin --> Dec
    Dec --> Decode
subgraph Homomorphic_Operations ["Homomorphic Operations"]
    Add
    Sub
    Mul
    Relin
    Mul --> Relin
end

subgraph EncryptionDecryption ["Encryption/Decryption"]
    Enc
    Dec
end

subgraph EncodingDecoding ["Encoding/Decoding"]
    Encode
    Decode
end

subgraph Key_Generation ["Key Generation"]
    SK
    PK
    EK
    SK --> PK
    SK --> EK
end
```

**Operation Details:**

| Operation | Input | Output | Notes |
| --- | --- | --- | --- |
| `SecretKeyGen()` | None | Updates `self.sk` | Samples sk from R_2 (binary coefficients) |
| `PublicKeyGen()` | Requires sk | Updates `self.pk` | pk = [-(a·sk + e), a] |
| `EvalKeyGenV1(T)` | Base T | Updates `self.rlk1` | Generates l+1 key pairs for relinearization |
| `IntEncode(m)` | Integer m | Poly object | Binary decomposition into polynomial |
| `Encryption(m)` | Poly m | [c0, c1] | Ciphertext pair |
| `Decryption(ct)` | [c0, c1] | Poly m | Recovers plaintext polynomial |
| `HomomorphicMultiplication(ct1, ct2)` | Two ciphertexts | [c0, c1, c2] | Three-component ciphertext |
| `RelinearizationV1(ct)` | [c0, c1, c2] | [c0', c1'] | Reduces ciphertext size |

Sources: [algorithms/bfv/BFV.py L62-L321](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L62-L321)

## Encryption Workflow

The typical workflow for performing homomorphic computation with BFV follows this sequence:

[ERROR_PROCESSING_ELEMENT: PRE]

**Phase Breakdown:**

1. **Setup Phase** ([algorithms/bfv/BFV_demo.py L19-L71](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L19-L71) ): Parameter generation and key generation
2. **Encryption Phase** ([algorithms/bfv/BFV_demo.py L88-L106](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L88-L106) ): Encode integers and encrypt to ciphertexts
3. **Computation Phase** ([algorithms/bfv/BFV_demo.py L108-L191](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L108-L191) ): Homomorphic operations on ciphertexts
4. **Decryption Phase**: Decrypt and decode back to integers

Sources: [algorithms/bfv/BFV_demo.py L1-L216](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L1-L216)

 [algorithms/bfv/BFV.py L34-L321](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L34-L321)

## Ciphertext Structure

BFV ciphertexts consist of polynomial pairs or triples depending on the operation:

```mermaid
flowchart TD

Fresh["ct = [c₀, c₁]c₀ = pk[0]·u + e₁ + Δ·mc₁ = pk[1]·u + e₂Δ = ⌊q/t⌋"]
AddResult["ct = [c₀', c₁']___Component-wise operationSize unchanged"]
MulResult["ct = [c₀'', c₁'', c₂]___Three componentsRequires relinearization"]
RelinResult["ct = [c₀''', c₁''']___Back to two componentsReady for more operations"]

    Fresh --> AddResult
    Fresh --> MulResult
    MulResult --> RelinResult
    RelinResult --> AddResult
    RelinResult --> MulResult
subgraph After_Relinearization ["After Relinearization"]
    RelinResult
end

subgraph After_Multiplication ["After Multiplication"]
    MulResult
end

subgraph After_AdditionSubtraction ["After Addition/Subtraction"]
    AddResult
end

subgraph Fresh_Ciphertext ["Fresh Ciphertext"]
    Fresh
end
```

**Ciphertext Component Details:**

* **Two-component ciphertext** `[c0, c1]`: Standard form after encryption or relinearization * Decryption: `m = round((c1·sk + c0)·t/q) mod t` ([algorithms/bfv/BFV.py L164-L177](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L164-L177) )
* **Three-component ciphertext** `[c0, c1, c2]`: Result of multiplication * Decryption: `m = round((c2·sk² + c1·sk + c0)·t/q) mod t` ([algorithms/bfv/BFV.py L179-L195](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L179-L195) ) * Requires `DecryptionV2()` or relinearization before standard decryption

Sources: [algorithms/bfv/BFV.py L136-L250](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L136-L250)

## Integer Encoding Scheme

BFV uses binary decomposition to encode integers into polynomials:

```mermaid
flowchart TD

NegInt["Integer m < 0Example: -13"]
NegBin["Negated Binary: 1101"]
NegPoly["Polynomial (mod t):(t-1) + 0·x + (t-1)·x² + (t-1)·x³"]
PosInt["Integer m > 0Example: 13"]
PosBin["Binary: 1101"]
PosPoly["Polynomial:1 + 0·x + 1·x² + 1·x³"]
subgraph Negative_Integer_Encoding ["Negative Integer Encoding"]
end

subgraph Positive_Integer_Encoding ["Positive Integer Encoding"]
    NegInt
    NegBin
    NegPoly
    PosInt
    PosBin
    PosPoly
    NegInt --> NegBin
    NegBin --> NegPoly
    PosInt --> PosBin
    PosBin --> PosPoly
end
```

**Encoding Algorithm** ([algorithms/bfv/BFV.py L252-L266](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L252-L266)

):

* For positive m: Binary decomposition, least significant bit at coefficient 0
* For negative m: Binary decomposition of |m|, then negate coefficients modulo t
* Supports integers in range `[-(2^n - 1), 2^n - 1]` where n is ring size

**Decoding Algorithm** ([algorithms/bfv/BFV.py L268-L277](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L268-L277)

):

* Extract coefficients and reconstruct integer using powers of 2
* Coefficients ≥ threshold interpreted as negative contributions
* Threshold: t/2 for t > 2, or 2 for t = 2

Sources: [algorithms/bfv/BFV.py L252-L277](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L252-L277)

## Key Generation and Management

The BFV class maintains multiple key types in instance variables:

```mermaid
flowchart TD

SK["self.skSecret Key___Poly from R₂(binary coefficients)"]
PK["self.pk = [pk[0], pk[1]]Public Key___pk[0] = -(a·sk + e)pk[1] = a"]
RLK1["self.rlk1 = [[rlk₀⁽⁰⁾, rlk₁⁽⁰⁾], ..., [rlk₀⁽ˡ⁾, rlk₁⁽ˡ⁾]]Relinearization Keys V1___Base-T decompositionl = ⌊log_T(q)⌋"]
RLK2["self.rlk2 = [rlk[0], rlk[1]]Relinearization Keys V2___Alternative method (experimental)"]
Params["Parameter Storage___n, q, t, T, l, pmu, sigmaqnp (NTT parameters)"]
subgraph BFV_Instance_State ["BFV Instance State"]
    SK
    PK
    RLK1
    RLK2
    Params
    SK --> PK
    SK --> RLK1
    SK --> RLK2
    Params --> SK
    Params --> PK
    Params --> RLK1
    Params --> RLK2
end
```

**Key Generation Methods:**

* `SecretKeyGen()` ([algorithms/bfv/BFV.py L62-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L62-L68) ): Samples secret key from R_2
* `PublicKeyGen()` ([algorithms/bfv/BFV.py L70-L82](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L70-L82) ): Generates public key pair from secret key
* `EvalKeyGenV1(T)` ([algorithms/bfv/BFV.py L84-L105](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L84-L105) ): Creates relinearization keys using base-T decomposition
* `EvalKeyGenV2(p)` ([algorithms/bfv/BFV.py L107-L134](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L107-L134) ): Alternative relinearization key generation (note: marked as needing fixes)

Sources: [algorithms/bfv/BFV.py L34-L134](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L34-L134)

## Noise Growth and Multiplicative Depth

The BFV scheme accumulates noise with each operation. The relationship between parameters determines maximum achievable depth:

**Noise Growth Characteristics:**

| Operation | Noise Growth | Ciphertext Size |
| --- | --- | --- |
| Addition | Additive | Unchanged (2 components) |
| Subtraction | Additive | Unchanged (2 components) |
| Multiplication | Multiplicative | Grows to 3 components |
| Relinearization | Small additive | Reduces to 2 components |

**Parameter Selection for Depth:**

The multiplicative depth is primarily constrained by:

* Ratio q/t: Larger ratio allows more multiplications
* Ring size n: Affects security and noise tolerance
* Error distribution σ: Lower noise allows deeper circuits

The demo ([algorithms/bfv/BFV_demo.py L45-L47](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L45-L47)

) suggests typical values:

* T = 256 for relinearization base
* p = q³ + 1 for alternative relinearization (V2)

Sources: [algorithms/bfv/BFV_demo.py L17-L47](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L17-L47)

## Usage Example Summary

A minimal BFV workflow from the demo:

```
# 1. Generate parameters
q, psi, psiv, w, wv = ParamGen(n, logq)
qnp = [w_table, wv_table, psi_table, psiv_table]

# 2. Initialize BFV
evaluator = BFV(n, q, t, mu, sigma, qnp)

# 3. Generate keys
evaluator.SecretKeyGen()
evaluator.PublicKeyGen()
evaluator.EvalKeyGenV1(T)

# 4. Encode and encrypt
m1 = evaluator.IntEncode(42)
ct1 = evaluator.Encryption(m1)

# 5. Homomorphic operations
ct_result = evaluator.HomomorphicMultiplication(ct1, ct2)
ct_result = evaluator.RelinearizationV1(ct_result)

# 6. Decrypt and decode
m_result = evaluator.Decryption(ct_result)
result = evaluator.IntDecode(m_result)
```

For complete working examples, see [BFV Usage and Examples](/pfsongzw/HE/2.2-bfv-usage-and-examples).

Sources: [algorithms/bfv/BFV_demo.py L62-L191](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L62-L191)