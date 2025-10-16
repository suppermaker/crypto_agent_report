# BFV Usage and Examples

> **Relevant source files**
> * [algorithms/bfv/BFV_demo.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py)

## Purpose and Scope

This document provides a practical guide to using the BFV (Brakerski/Fan-Vercauteren) homomorphic encryption scheme through the demonstration script. It covers parameter selection, system initialization, key generation, and performing homomorphic operations on encrypted integers. This page focuses on the usage patterns and workflow demonstrated in the example code.

For details about the internal implementation of the BFV scheme, see [BFV Core Implementation](/pfsongzw/HE/2.1-bfv-core-implementation). For information about the underlying mathematical primitives, see [BFV Mathematical Foundation](/pfsongzw/HE/2.3-bfv-mathematical-foundation).

## Overview of BFV_demo.py

The `BFV_demo.py` script serves as the primary entry point for understanding BFV operations. It demonstrates a complete workflow from parameter generation through encrypted arithmetic operations.

**Workflow Diagram**

```mermaid
flowchart TD

Start["Start Demo"]
ParamSelect["Parameter Selection(n, q, t)"]
ParamGen["Generate Derived Parameters(psi, w, tables)"]
CreateEval["Create BFV Evaluator"]
KeyGen["Key Generation(sk, pk, rlk, gk)"]
GenMsg["Generate Random Integers(n1, n2)"]
Encode["IntEncode()Integer → Polynomial"]
Encrypt["Encryption()Polynomial → Ciphertext"]
HomOps["Homomorphic Operations(Add, Sub, Mul)"]
Relin["RelinearizationV1()(for multiplication)"]
Decrypt["Decryption()Ciphertext → Polynomial"]
Decode["IntDecode()Polynomial → Integer"]
Verify["Verify Results"]

    Start --> ParamSelect
    ParamSelect --> ParamGen
    ParamGen --> CreateEval
    CreateEval --> KeyGen
    KeyGen --> GenMsg
    GenMsg --> Encode
    Encode --> Encrypt
    Encrypt --> HomOps
    HomOps --> Relin
    Relin --> Decrypt
    Decrypt --> Decode
    Decode --> Verify
```

Sources: [algorithms/bfv/BFV_demo.py L1-L216](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L1-L216)

## Parameter Configuration

### Parameter Selection Modes

The demo supports two modes for parameter configuration, controlled by the `PD` variable [algorithms/bfv/BFV_demo.py

20](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L20-L20)

:

| Mode | Value | Description | Lines |
| --- | --- | --- | --- |
| Generate | `PD = 0` | Uses pre-computed parameter sets with manually specified `n`, `q`, `psi` | [22-31](https://github.com/pfsongzw/HE/blob/114f87de/22-31) |
| Programmatic | `PD = 1` | Generates parameters using `ParamGen(n, logq)` | [32-39](https://github.com/pfsongzw/HE/blob/114f87de/32-39) |

**Parameter Selection Flow**

```mermaid
flowchart TD

PD["PD == 0?"]
PreDef["Predefined Parametersn, q, psi"]
GenParams["ParamGen(n, logq)"]
CalcDerived["Calculate Derived Parameterspsiv = modinv(psi, q)w = pow(psi, 2, q)wv = modinv(w, q)"]
BuildTables["Build Lookup Tablesw_table, wv_tablepsi_table, psiv_table"]

    PD -->|Yes| PreDef
    PD -->|No| GenParams
    PreDef --> CalcDerived
    GenParams --> CalcDerived
    CalcDerived --> BuildTables
```

Sources: [algorithms/bfv/BFV_demo.py L19-L60](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L19-L60)

### Core Parameters

The BFV scheme requires several fundamental parameters that determine security, performance, and computational depth:

| Parameter | Symbol | Description | Example Values |
| --- | --- | --- | --- |
| Ring Size | `n` | Polynomial degree (power of 2) | 1024, 2048, 4096 |
| Ciphertext Modulus | `q` | Coefficient modulus for ciphertext domain | 132120577, 137438691329 |
| Plaintext Modulus | `t` | Coefficient modulus for plaintext domain | 16, 256, 1024 |
| Root of Unity | `psi` | Primitive (2n)-th root of unity modulo q | Derived from n and q |

**Parameter Sets**

The demo provides three pre-configured parameter sets [algorithms/bfv/BFV_demo.py L24-L26](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L24-L26)

:

```
Set 1: t=16,   n=1024, q=132120577,         log(q)=27
Set 2: t=256,  n=2048, q=137438691329,      log(q)=37
Set 3: t=1024, n=4096, q=288230376135196673, log(q)=58
```

The selection of these parameters follows the constraint that together they determine the **multiplicative depth** - the number of successive multiplications that can be performed on encrypted data [algorithms/bfv/BFV_demo.py

17](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L17-L17)

Sources: [algorithms/bfv/BFV_demo.py L10-L17](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L10-L17)

 [algorithms/bfv/BFV_demo.py L24-L26](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L24-L26)

### Derived Parameters

From the core parameters, several derived values are computed:

**Mathematical Relationships**

```mermaid
flowchart TD

Psi["psi(2n-th root of unity)"]
PsiInv["psiv = modinv(psi, q)(inverse of psi)"]
W["w = pow(psi, 2, q)(n-th root of unity)"]
WInv["wv = modinv(w, q)(inverse of w)"]
Tables["Lookup Tables:w_table[i] = w^i mod qwv_table[i] = wv^i mod qpsi_table[i] = psi^i mod qpsiv_table[i] = psiv^i mod q"]

    Psi --> PsiInv
    Psi --> W
    W --> WInv
    W --> Tables
    WInv --> Tables
    Psi --> Tables
    PsiInv --> Tables
```

The lookup tables are precomputed for efficient polynomial arithmetic operations [algorithms/bfv/BFV_demo.py L50-L60](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L50-L60)

:

* `w_table`, `wv_table`: Used in NTT/INTT transformations
* `psi_table`, `psiv_table`: Used in polynomial domain conversions

Sources: [algorithms/bfv/BFV_demo.py L29-L31](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L29-L31)

 [algorithms/bfv/BFV_demo.py L49-L60](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L49-L60)

### Noise and Relinearization Parameters

Additional parameters control cryptographic noise and key switching:

| Parameter | Description | Value in Demo | Line Reference |
| --- | --- | --- | --- |
| `mu` | Mean of discrete Gaussian distribution | 0 | [42](https://github.com/pfsongzw/HE/blob/114f87de/42) |
| `sigma` | Standard deviation for noise sampling | 0.5 * 3.2 = 1.6 | [43](https://github.com/pfsongzw/HE/blob/114f87de/43) |
| `T` | Decomposition base for relinearization v1 | 256 | [46](https://github.com/pfsongzw/HE/blob/114f87de/46) |
| `p` | Large modulus for relinearization v2 | q³ + 1 | [47](https://github.com/pfsongzw/HE/blob/114f87de/47) |

The choice of `T` and `p` is based on noise analysis to ensure correct decryption after homomorphic operations [algorithms/bfv/BFV_demo.py

45](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L45-L45)

Sources: [algorithms/bfv/BFV_demo.py L41-L47](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L41-L47)

## System Initialization

### BFV Evaluator Creation

The `BFV` class is instantiated with the configured parameters [algorithms/bfv/BFV_demo.py

65](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L65-L65)

:

```
Evaluator = BFV(n, q, t, mu, sigma, qnp)
```

Where:

* `n`, `q`, `t`: Core scheme parameters
* `mu`, `sigma`: Noise distribution parameters
* `qnp`: Packed lookup tables `[w_table, wv_table, psi_table, psiv_table]` [algorithms/bfv/BFV_demo.py 60](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L60-L60)

**Evaluator Initialization Sequence**

[ERROR_PROCESSING_ELEMENT: PRE]

Sources: [algorithms/bfv/BFV_demo.py

60](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L60-L60)

 [algorithms/bfv/BFV_demo.py

65](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L65-L65)

### Key Generation Workflow

After creating the evaluator, a sequence of key generation operations must be performed [algorithms/bfv/BFV_demo.py L67-L71](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L67-L71)

:

**Key Generation Sequence**

```mermaid
flowchart TD

Start["Evaluator Created"]
SK["SecretKeyGen()Generate secret key sk"]
PK["PublicKeyGen()Generate public key pk from sk"]
RLK1["EvalKeyGenV1(T)Generate relinearization key rlk1"]
RLK2["EvalKeyGenV2(p)Generate relinearization key rlk2"]
Ready["System Ready for Encryption"]
Note1["Required for encryption"]
Note2["Required for multiplication"]

    Start --> SK
    SK --> PK
    PK --> RLK1
    RLK1 --> RLK2
    RLK2 --> Ready
    PK --> Note1
    RLK1 --> Note2
```

| Method | Purpose | Required For | Line Reference |
| --- | --- | --- | --- |
| `SecretKeyGen()` | Generate secret key | Decryption | [68](https://github.com/pfsongzw/HE/blob/114f87de/68) |
| `PublicKeyGen()` | Generate public key from secret key | Encryption | [69](https://github.com/pfsongzw/HE/blob/114f87de/69) |
| `EvalKeyGenV1(T)` | Generate relinearization key (decomposition-based) | Multiplication | [70](https://github.com/pfsongzw/HE/blob/114f87de/70) |
| `EvalKeyGenV2(p)` | Generate relinearization key (modulus-based) | Multiplication (alternative) | [71](https://github.com/pfsongzw/HE/blob/114f87de/71) |

The demo displays system parameters after key generation using `print(Evaluator)` [algorithms/bfv/BFV_demo.py

74](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L74-L74)

Sources: [algorithms/bfv/BFV_demo.py L67-L74](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L67-L74)

## Basic Operations Workflow

### Integer Encoding and Encryption

**End-to-End Encryption Flow**

```mermaid
flowchart TD

Int["Integer(n1, n2)"]
Encode["IntEncode()"]
Poly["Polynomial(m1, m2)"]
Encrypt["Encryption()"]
CT["Ciphertext(ct1, ct2)"]
PK["Public Key(pk)"]

    Int --> Encode
    Encode --> Poly
    Poly -->|Used by| Encrypt
    Encrypt -->|Used by| CT
    PK -->|Used by| Encrypt
```

**Step 1: Integer Encoding**

Integers are encoded into polynomial representations [algorithms/bfv/BFV_demo.py L89-L95](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L89-L95)

:

```
m1 = Evaluator.IntEncode(n1)
m2 = Evaluator.IntEncode(n2)
```

The `IntEncode()` method converts an integer into a polynomial in the plaintext domain `Z[x]_t/(x^n + 1)`.

**Step 2: Encryption**

Plaintext polynomials are encrypted to ciphertexts [algorithms/bfv/BFV_demo.py L98-L106](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L98-L106)

:

```
ct1 = Evaluator.Encryption(m1)
ct2 = Evaluator.Encryption(m2)
```

Each ciphertext is represented as a list `[c0, c1]` containing two polynomial components.

Sources: [algorithms/bfv/BFV_demo.py L76-L106](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L76-L106)

### Homomorphic Operations

The demo demonstrates three fundamental homomorphic operations on encrypted data.

**Operation Comparison Table**

| Operation | Method | Ciphertext Size | Relinearization Required | Lines |
| --- | --- | --- | --- | --- |
| Addition | `HomomorphicAddition()` | [c0, c1] | No | [109-127](https://github.com/pfsongzw/HE/blob/114f87de/109-127) |
| Subtraction | `HomomorphicSubtraction()` | [c0, c1] | No | [130-148](https://github.com/pfsongzw/HE/blob/114f87de/130-148) |
| Multiplication | `HomomorphicMultiplication()` | [c0, c1, c2] | Yes | [151-169](https://github.com/pfsongzw/HE/blob/114f87de/151-169) |

**Homomorphic Addition**

```mermaid
flowchart TD

CT1["ct1 = Enc(m1)"]
CT2["ct2 = Enc(m2)"]
Add["HomomorphicAddition(ct1, ct2)"]
Result["ct_add = Enc(m1 + m2)"]

    CT1 --> Add
    CT2 --> Add
    Add --> Result
```

The addition operation [algorithms/bfv/BFV_demo.py L109-L127](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L109-L127)

:

1. Computes `ct = HomomorphicAddition(ct1, ct2)`
2. Decrypts: `mt = Decryption(ct)`
3. Decodes: `nr = IntDecode(mt)`
4. Verifies: `nr == (n1 + n2)`

**Homomorphic Subtraction**

Similar workflow to addition [algorithms/bfv/BFV_demo.py L130-L148](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L130-L148)

:

1. Computes `ct = HomomorphicSubtraction(ct1, ct2)`
2. Decrypts and decodes
3. Verifies: `nr == (n1 - n2)`

Sources: [algorithms/bfv/BFV_demo.py L108-L148](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L108-L148)

### Multiplication and Relinearization

Multiplication requires special handling due to ciphertext expansion.

**Multiplication Workflow Variants**

```mermaid
flowchart TD

CT1["ct1 = Enc(m1)"]
CT2["ct2 = Enc(m2)"]
Mul["HomomorphicMultiplication(ct1, ct2)"]
CT3["ct_mul = [c0, c1, c2](3 components)"]
Dec2["DecryptionV2(ct_mul)"]
Relin1["RelinearizationV1(ct_mul)"]
CT2_V1["ct_relin = [c0, c1](2 components)"]
Dec1_V1["Decryption(ct_relin)"]
Relin2["RelinearizationV2(ct_mul)"]
CT2_V2["ct_relin = [c0, c1](2 components)"]
Dec1_V2["Decryption(ct_relin)"]

    CT1 --> Mul
    CT2 --> Mul
    Mul --> CT3

    Relin1 --> CT2
    Relin2 --> CT2
    CT3 --> Dec2
    CT3 --> Relin1
    CT3 --> Relin2
subgraph Variant_3_Relinearization_V2 ["Variant 3: Relinearization V2"]
    Relin2
    CT2_V2
    Dec1_V2
end

subgraph Variant_2_Relinearization_V1 ["Variant 2: Relinearization V1"]
    Relin1
    CT2_V1
    Dec1_V1
end

subgraph Variant_1_No_Relinearization ["Variant 1: No Relinearization"]
    Dec2
end
```

**Variant 1: Multiplication Without Relinearization** [algorithms/bfv/BFV_demo.py L151-L169](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L151-L169)

```
ct = Evaluator.HomomorphicMultiplication(ct1, ct2)
mt = Evaluator.DecryptionV2(ct)  # Special decryption for 3-component ciphertext
nr = Evaluator.IntDecode(mt)
```

Result: `ct` has 3 components `[c0, c1, c2]`, requiring `DecryptionV2()` for decryption.

**Variant 2: Multiplication With Relinearization V1** [algorithms/bfv/BFV_demo.py L172-L191](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L172-L191)

```
ct = Evaluator.HomomorphicMultiplication(ct1, ct2)
ct = Evaluator.RelinearizationV1(ct)  # Reduce to 2 components
mt = Evaluator.Decryption(ct)  # Standard decryption
nr = Evaluator.IntDecode(mt)
```

The `RelinearizationV1()` method uses the evaluation key generated by `EvalKeyGenV1(T)` with decomposition parameter `T=256` [algorithms/bfv/BFV_demo.py

46](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L46-L46)

**Variant 3: Multiplication With Relinearization V2** [algorithms/bfv/BFV_demo.py L193-L214](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L193-L214)

```
ct = Evaluator.HomomorphicMultiplication(ct1, ct2)
ct = Evaluator.RelinearizationV2(ct)  # Reduce using modulus p
mt = Evaluator.Decryption(ct)
nr = Evaluator.IntDecode(mt)
```

This variant uses the evaluation key generated by `EvalKeyGenV2(p)` with large modulus `p = q³ + 1` [algorithms/bfv/BFV_demo.py

47](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L47-L47)

 Note: This section is commented out in the demo [algorithms/bfv/BFV_demo.py

193](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L193-L193)

Sources: [algorithms/bfv/BFV_demo.py L150-L214](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L150-L214)

### Decryption and Decoding

**Reverse Flow**

```mermaid
flowchart TD

CT["Ciphertext(ct)"]
Decrypt["Decryption()"]
Poly["Polynomial(mt)"]
Decode["IntDecode()"]
Int["Integer(nr)"]
SK["Secret Key(sk)"]

    CT -->|Used by| Decrypt
    Decrypt -->|Used by| Poly
    Poly --> Decode
    Decode --> Int
    SK -->|Used by| Decrypt
```

**Decryption Methods**

| Method | Ciphertext Size | Used For | Line Examples |
| --- | --- | --- | --- |
| `Decryption(ct)` | 2 components `[c0, c1]` | Addition, subtraction, relinearized multiplication | [110](https://github.com/pfsongzw/HE/blob/114f87de/110) <br>  [131](https://github.com/pfsongzw/HE/blob/114f87de/131) <br>  [174](https://github.com/pfsongzw/HE/blob/114f87de/174) |
| `DecryptionV2(ct)` | 3 components `[c0, c1, c2]` | Non-relinearized multiplication | [152](https://github.com/pfsongzw/HE/blob/114f87de/152) |

**Decoding**

After decryption, the plaintext polynomial is decoded back to an integer [algorithms/bfv/BFV_demo.py

112](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L112-L112)

:

```
nr = Evaluator.IntDecode(mt)
```

Sources: [algorithms/bfv/BFV_demo.py L110-L112](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L110-L112)

 [algorithms/bfv/BFV_demo.py L131-L133](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L131-L133)

 [algorithms/bfv/BFV_demo.py L152-L154](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L152-L154)

## Example Execution

### Test Data Generation

The demo generates random integers for testing [algorithms/bfv/BFV_demo.py L76-L86](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L76-L86)

:

```
n1, n2 = randint(-(2**15), 2**15-1), randint(-(2**15), 2**15-1)
```

This creates two random 16-bit signed integers in the range `[-32768, 32767]`. The demo then prints:

* The original integers: `n1`, `n2`
* Expected results: `n1+n2`, `n1-n2`, `n1*n2`

### Verification Pattern

Each operation follows a consistent verification pattern:

**Verification Flow**

```mermaid
flowchart TD

Compute["Compute Encrypted Result(ct_result)"]
Decrypt["Decrypt(mt = Decryption(ct_result))"]
Decode["Decode(nr = IntDecode(mt))"]
ExpectedCalc["Calculate Expected(ne = n1 op n2)"]
Compare["nr == ne?"]
Success["Print: Operation works"]
Failure["Print: Operation does not work"]

    Compute --> Decrypt
    Decrypt --> Decode
    Decode -->|Yes| Compare
    ExpectedCalc -->|No| Compare
    Compare -->|Yes| Success
    Compare -->|No| Failure
```

Example verification code [algorithms/bfv/BFV_demo.py L112-L126](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L112-L126)

:

```
nr = Evaluator.IntDecode(mt)  # Result from decryption
ne = (n1 + n2)                # Expected result
if nr == ne:
    print("* Homomorphic addition works.")
else:
    print("* Homomorphic addition does not work.")
```

Sources: [algorithms/bfv/BFV_demo.py L76-L86](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L76-L86)

 [algorithms/bfv/BFV_demo.py L112-L126](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L112-L126)

## Operation Summary

**Complete Operation Matrix**

| Operation | Input | Method Sequence | Output Verification |
| --- | --- | --- | --- |
| **Addition** | ct1, ct2 | `HomomorphicAddition` → `Decryption` → `IntDecode` | Matches `n1 + n2` |
| **Subtraction** | ct1, ct2 | `HomomorphicSubtraction` → `Decryption` → `IntDecode` | Matches `n1 - n2` |
| **Multiplication (no relin)** | ct1, ct2 | `HomomorphicMultiplication` → `DecryptionV2` → `IntDecode` | Matches `n1 * n2` |
| **Multiplication (relin v1)** | ct1, ct2 | `HomomorphicMultiplication` → `RelinearizationV1` → `Decryption` → `IntDecode` | Matches `n1 * n2` |
| **Multiplication (relin v2)** | ct1, ct2 | `HomomorphicMultiplication` → `RelinearizationV2` → `Decryption` → `IntDecode` | Matches `n1 * n2` |

**Key Takeaways:**

1. **Addition and subtraction** maintain ciphertext size and require no relinearization
2. **Multiplication** expands ciphertext from 2 to 3 components
3. **Relinearization** reduces expanded ciphertexts back to 2 components, enabling further operations
4. **DecryptionV2** handles 3-component ciphertexts; standard `Decryption` handles 2-component ciphertexts
5. **Parameter choice** (`n`, `q`, `t`) determines the maximum multiplicative depth supported

Sources: [algorithms/bfv/BFV_demo.py L1-L216](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV_demo.py#L1-L216)