# CKKS Core Implementation

> **Relevant source files**
> * [algorithms/ckks/scheme.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py)

## Purpose and Scope

This document provides a detailed technical overview of the `CKKSScheme` class implementation, which is the core of the CKKS (Cheon-Kim-Kim-Song) homomorphic encryption scheme. CKKS enables approximate arithmetic on encrypted real and complex numbers, making it suitable for privacy-preserving machine learning and numerical computations.

This page focuses on:

* The `CKKSScheme` class architecture and initialization
* Encoding/decoding between complex vectors and polynomial representations
* Key generation (secret, public, evaluation keys)
* Encryption and decryption operations
* Homomorphic operations (addition, multiplication)
* Rescaling and level management for noise control
* Error bound tracking

For usage examples and parameter selection guidance, see [CKKS Usage and Examples](/pfsongzw/HE/3.2-ckks-usage-and-examples). For details on the underlying arithmetic and distribution modules, see [CKKS Arithmetic Layer](/pfsongzw/HE/3.3-ckks-arithmetic-layer) and [CKKS Distribution Sampling](/pfsongzw/HE/3.4-ckks-distribution-sampling).

**Sources:** [algorithms/ckks/scheme.py L1-L402](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L1-L402)

---

## CKKSScheme Class Overview

The `CKKSScheme` class provides a complete implementation of CKKS homomorphic encryption without bootstrapping, RNS (Residue Number System) optimization, or ciphertext rotation. The implementation supports dual arithmetic backends (arbitrary precision vs 64-bit optimized) selectable at initialization.

### Class Structure

```mermaid
flowchart TD

Leveling["leveling(c1, c2, leveling_rescale)→ (c1, c2)"]
LevelMod["leveling_mod(c1, c2)→ (c1, c2)"]
LevelRescale["leveling_rescale(c1, c2)→ (c1, c2)"]
CypherLevel["cypher_leveling_mod(c, level)→ cyphertext"]
Cadd["Cadd(c1, c2)→ cyphertext"]
Cmul["Cmul(c1, c2)→ cyphertext"]
Relin["relinearization(cmult)→ (rel0, rel1, level)"]
CmulCte["Cmul_cte(c, m)→ cyphertext"]
ReScale["reScale(c)→ cyphertext"]
Encrypt["encrypt(m, nu)→ cyphertext"]
Decrypt["decrypt(c, secret)→ mu"]
KeyGen["keyGen(sparse_ternary)→ secret"]
PubKeyGen["_pub_keygen(ql, s, poly_mod)→ (b, a)"]
EvkKeyGen["_evk_keygen(ql, s, poly_mod)→ (bprim, aprim)"]
Encode["encode(z, scale)→ (coef, nu)"]
SigmaInv["sigma_inverse(b)"]
SigmaRDisc["sigma_R_discretization(z)"]
Decode["decode(coef, scale)→ z"]
Sigma["_sigma(coef)"]
VanderMatrix["vandermonde_matrix(xi, M)"]
PiProj["pi_projection(z)"]
PiProjInv["pi_projection_inverse(z)"]
Init["init(M, h, scale, P, level, q0, arithmetic64)"]
ArithBackend["arithmetic module(mpmath-based or numpy-based)"]
DistBackend["distributions module(sampling functions)"]

    Init --> ArithBackend
    Init --> DistBackend
    Cmul --> Relin
    KeyGen --> PubKeyGen
    KeyGen --> EvkKeyGen
    Encode --> SigmaInv
    Encode --> SigmaRDisc
    Decode --> Sigma
subgraph CKKSScheme_Class ["CKKSScheme Class"]
    Init
end

subgraph Level_Management ["Level Management"]
    LevelRescale
    CypherLevel
    Decode
end

subgraph Homomorphic_Operations ["Homomorphic Operations"]
    CmulCte
    ReScale
    VanderMatrix
    PiProj
end

subgraph EncryptionDecryption ["Encryption/Decryption"]
    Leveling
    LevelMod
    Cmul
    Encrypt
    Decrypt
    KeyGen
    Encode
end

subgraph Key_Management ["Key Management"]
    Cadd
    Relin
    PubKeyGen
    EvkKeyGen
    SigmaInv
    SigmaRDisc
    Sigma
end

subgraph EncodingDecoding ["Encoding/Decoding"]
    PiProjInv
end
```

**Sources:** [algorithms/ckks/scheme.py L31-L402](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L31-L402)

---

## Ciphertext Structure

CKKS uses a `cyphertext` dataclass to encapsulate encrypted data along with metadata for noise tracking and level management.

### Cyphertext Dataclass

| Field | Type | Description |
| --- | --- | --- |
| `first` | `list` | First polynomial component (b in (b, a) representation) |
| `second` | `list` | Second polynomial component (a in (b, a) representation) |
| `level` | `int` | Current level depth (starts at `level_max`, decreases with rescaling) |
| `nu` | `int` | Norm of the encoded plaintext polynomial |
| `B` | `int` | Error bound accumulated in the ciphertext |

**Sources:** [algorithms/ckks/scheme.py L22-L28](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L22-L28)

---

## Initialization and Parameters

The `CKKSScheme` constructor configures the scheme with cryptographic parameters and initializes the encoding infrastructure.

### Constructor Parameters

```
CKKSScheme(M, h, scale, P, level, q0, arithmetic64=False)
```

| Parameter | Description |
| --- | --- |
| `M` | Cyclotomic polynomial order (must be power of 2) |
| `h` | Hamming weight for sparse ternary secret keys |
| `scale` | Scaling factor (typically 2^k) for fixed-point encoding |
| `P` | Auxiliary modulus for relinearization |
| `level` | Maximum level depth (number of multiplications supported) |
| `q0` | Base modulus (ql = scale^level * q0 at level l) |
| `arithmetic64` | If True, use 64-bit optimized arithmetic; else use arbitrary precision |

### Computed Values

The constructor computes several derived values:

```mermaid
flowchart TD

M["M (cyclotomic order)"]
N["N = M/2(polynomial degree)"]
xi["xi = exp(2πi/M)(M-th root of unity)"]
OrigLen["original_len = N/2(vector dimension)"]
PolyMod["poly_mod = X^N + 1"]
SigmaBasis["sigma_R_basis(Vandermonde matrix)"]
scale["scale"]
qL["qL = scale^level * q0(starting modulus)"]
h["h"]
Bounds["B_clean, B_sk, B_scale(error bounds)"]

    M --> N
    M --> xi
    N --> OrigLen
    N --> PolyMod
    xi --> SigmaBasis
    scale --> qL
    h --> Bounds
```

The initialization also validates security parameters by checking: `N >= (110/7.2) * log2(P * qL)`

**Sources:** [algorithms/ckks/scheme.py L37-L70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L70)

 [algorithms/ckks/scheme.py L123-L127](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L123-L127)

---

## Encoding/Decoding Pipeline

CKKS encoding transforms complex vectors into polynomial representations suitable for encryption. The process involves canonical embedding via roots of unity and lattice discretization.

### Encoding Pipeline

```mermaid
flowchart TD

Input["z ∈ C^(N/2)Complex vector"]
Pad["pad_zeros(z)Expand to N/2 if needed"]
PiInv["pi_projection_inverse(z)Expand with conjugatez → (z, conj(z))"]
Scale["Scale by factorscaled_pi_z = pi_z * scale"]
Disc["sigma_R_discretization(scaled_pi_z)Project onto lattice σ(R)"]
SigInv["sigma_inverse(rounded_scale_pi_zi)Solve Vandermonde systemto get coefficients"]
Output["(coef, nu)Polynomial coefficients + norm"]
Coords["compute_basis_coordinates(z)Project onto sigma_R_basis"]
Round["coordinate_wise_random_roundingRandom rounding to integers"]
MatMul["Reconstruct: sigma_R_basis^T * rounded_coords"]

    Input --> Pad
    Pad --> PiInv
    PiInv --> Scale
    Scale --> Disc
    Disc --> SigInv
    SigInv --> Output

    Disc --> Coords
subgraph Discretization_Detail ["Discretization Detail"]
    Coords
    Round
    MatMul
    Coords --> Round
    Round --> MatMul
end
```

**Encoding Steps:**

1. **Padding** [algorithms/ckks/scheme.py L144-L152](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L144-L152) : Expands input vector to N/2 dimension
2. **Projection Inverse** [algorithms/ckks/scheme.py L114-L120](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L114-L120) : Expands to full H space by appending complex conjugates
3. **Scaling** [algorithms/ckks/scheme.py 162](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L162-L162) : Multiplies by the scaling factor
4. **Lattice Discretization** [algorithms/ckks/scheme.py L135-L141](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L135-L141) : Projects onto σ(R) using coordinate-wise random rounding
5. **Inverse σ** [algorithms/ckks/scheme.py L93-L98](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L93-L98) : Solves Vandermonde system to obtain polynomial coefficients

### Decoding Pipeline

```mermaid
flowchart TD

InputDec["coefPolynomial coefficients"]
Rescale["Divide by scalerescaled_p = coef / scale"]
SigmaEval["_sigma(rescaled_p)Evaluate at M-th roots of unity"]
PiProj["pi_projection(z)Take first N elements"]
Unpad["Extract original_len elements"]
OutputDec["z ∈ C^(N/2)Decoded complex vector"]

    InputDec --> Rescale
    Rescale --> SigmaEval
    SigmaEval --> PiProj
    PiProj --> Unpad
    Unpad --> OutputDec
```

Decoding reverses the encoding process: remove scaling, evaluate polynomial at roots of unity, and project back to C^(N/2).

**Sources:** [algorithms/ckks/scheme.py L154-L177](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L154-L177)

 [algorithms/ckks/scheme.py L93-L141](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L93-L141)

### Vandermonde Matrix Construction

The encoding/decoding relies on the Vandermonde matrix formed by M-th roots of unity:

| Row | Powers of ξ^(2i+1) |
| --- | --- |
| 0 | [1, ξ^1, ξ^2, ..., ξ^(N-1)] |
| 1 | [1, ξ^3, ξ^6, ..., ξ^(3(N-1))] |
| ... | ... |
| N-1 | [1, ξ^(2N-1), ξ^(2(2N-1)), ...] |

**Sources:** [algorithms/ckks/scheme.py L76-L90](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L76-L90)

---

## Key Generation

CKKS requires three types of keys: secret key, public key, and evaluation key (for relinearization).

### Key Generation Flow

```mermaid
flowchart TD

SampleAprim["a' ← uniform(Z_(P*ql)^N)"]
ComputeBprim["b' = -a's + e' + Ps^2 (mod P*ql)"]
SampleEprim["e' ← discrete Gaussian σ"]
EvkOut["evk = (b', a')"]
SampleA["a ← uniform(Z_ql^N)"]
ComputeB["b = -a*s + e (mod ql)"]
SampleE["e ← discrete Gaussian σ"]
PubOut["pub = (b, a)"]
Start["keyGen(sparse_ternary)"]
GenSecret["Sample secret key sfrom {-1, 0, 1}^Nwith Hamming weight h"]
GenPub["_pub_keygen(ql, s, poly_mod)"]
GenEvk["_evk_keygen(ql, s, poly_mod)"]
Output["Return secret = (1, s)Store pub, evk as instance variables"]

    Start --> GenSecret
    GenSecret --> GenPub
    GenSecret --> GenEvk
    GenPub --> Output
    GenEvk --> Output
subgraph Evaluation_Key_Generation ["Evaluation Key Generation"]
end

subgraph Public_Key_Generation ["Public Key Generation"]
    SampleAprim
    ComputeBprim
    SampleEprim
    EvkOut
    SampleA
    ComputeB
    SampleE
    PubOut
    SampleAprim --> ComputeBprim
    SampleEprim --> ComputeBprim
    ComputeBprim --> EvkOut
    SampleA --> ComputeB
    SampleE --> ComputeB
    ComputeB --> PubOut
end
```

### Key Components

**Secret Key**: `secret = (1, s)` where `s` is sampled from a ternary distribution (sparse or uniform) with Hamming weight `h`.

**Public Key**: `pub = (b, a)` where:

* `a` is uniformly random from Z_ql
* `e` is sampled from discrete Gaussian with parameter σ = 3.2
* `b = -a*s + e (mod ql)`

**Evaluation Key**: `evk = (b', a')` where:

* `a'` is uniformly random from Z_(P*ql)
* `e'` is sampled from discrete Gaussian
* `b' = -a'*s + e' + P*s^2 (mod P*ql)`

The evaluation key enables relinearization after homomorphic multiplication, reducing ciphertext size from 3 polynomials back to 2.

**Sources:** [algorithms/ckks/scheme.py L180-L224](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L180-L224)

---

## Encryption and Decryption

### Encryption Process

Encryption takes an encoded plaintext polynomial `m` and its norm `nu`, producing a ciphertext at the maximum level.

```mermaid
flowchart TD

Input["m (encoded polynomial)nu (plaintext norm)"]
SampleV["v ← ZO(N, 0.5)(zero-one distribution)"]
SampleE0["e0 ← DG(σ, N)(discrete Gaussian)"]
SampleE1["e1 ← DG(σ, N)(discrete Gaussian)"]
AddNoise["mc = (m + e0, e1)"]
MultPub0["vpk0 = v * pub[0] (mod ql)"]
MultPub1["vpk1 = v * pub[1] (mod ql)"]
ComputeC0["c0 = vpk0 + mc[0] (mod ql)"]
ComputeC1["c1 = vpk1 + mc[1] (mod ql)"]
Output["cyphertext(c0, c1, level_max, nu, B_clean)"]

    Input --> AddNoise
    Input --> SampleV
    Input --> SampleE0
    Input --> SampleE1
    SampleV --> MultPub0
    SampleV --> MultPub1
    AddNoise --> ComputeC0
    MultPub0 --> ComputeC0
    AddNoise --> ComputeC1
    MultPub1 --> ComputeC1
    ComputeC0 --> Output
    ComputeC1 --> Output
```

**Encryption Formula:**

```
c = (c0, c1) = (v*pub[0] + m + e0, v*pub[1] + e1) (mod ql)
```

Where:

* `v` is sampled from zero-one distribution
* `e0`, `e1` are discrete Gaussian noise samples
* Initial error bound: `B_clean = 8√2*σ*N + 6*σ*√N + 16*σ*√(h*N)`

**Sources:** [algorithms/ckks/scheme.py L227-L243](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L227-L243)

### Decryption Process

Decryption recovers the noisy plaintext polynomial from the ciphertext using the secret key.

```mermaid
flowchart TD

InputDec["c = cyphertext(c0, c1, level, nu, B)secret = (1, s)"]
GetLevel["ql = scale^level * q0"]
MultAS["a*s = c1 * s (mod ql)"]
AddBS["mu = c0 + a*s (mod ql)(centered modulus)"]
OutputDec["mu (noisy plaintext polynomial)"]

    InputDec --> GetLevel
    InputDec --> MultAS
    MultAS --> AddBS
    GetLevel --> AddBS
    AddBS --> OutputDec
```

**Decryption Formula:**

```
mu = c0 + c1*s (mod ql)
  = v*pub[0] + m + e0 + v*pub[1]*s + e1*s
  = v*(-a*s + e) + m + e0 + v*a*s + e1*s
  = m + (v*e + e0 + e1*s)
```

The result contains the original message `m` plus accumulated noise.

**Sources:** [algorithms/ckks/scheme.py L246-L257](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L246-L257)

---

## Homomorphic Operations

CKKS supports homomorphic addition and multiplication on encrypted data, with rescaling to manage noise growth.

### Homomorphic Addition

Addition of ciphertexts is performed component-wise at the polynomial level.

```mermaid
flowchart TD

InputAdd["c1, c2 (cyphertexts)"]
CheckLevel["c1.level == c2.level?"]
DoLeveling["leveling(c1, c2)Equalize levels"]
GetQL["ql = new_mod(level)"]
AddFirst["b = c1.first + c2.first (mod ql)"]
AddSecond["a = c1.second + c2.second (mod ql)"]
OutputAdd["cyphertext(b, a, level,nu1+nu2, B1+B2)"]

    InputAdd --> CheckLevel
    CheckLevel -->|No| DoLeveling
    CheckLevel -->|Yes| GetQL
    DoLeveling -->|No| GetQL
    GetQL -->|Yes| AddFirst
    GetQL -->|No| AddSecond
    AddFirst --> OutputAdd
    AddSecond --> OutputAdd
```

**Error Accumulation**: Both norms and error bounds are additive: `nu_result = nu1 + nu2`, `B_result = B1 + B2`

**Sources:** [algorithms/ckks/scheme.py L303-L315](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L303-L315)

### Homomorphic Multiplication

Multiplication is more complex, producing a 3-component ciphertext that requires relinearization.

```mermaid
flowchart TD

DivP["d2p = d2 / P"]
MultEvk0["p0 = d2p * evk[0] (mod ql)"]
MultEvk1["p1 = d2p * evk[1] (mod ql)"]
Add0["rel0 = d0 + p0 (mod ql)"]
Add1["rel1 = d1 + p1 (mod ql)"]
InputMul["c1 = (b1, a1), c2 = (b2, a2)"]
CheckLevelMul["c1.level == c2.level?"]
DoLevelingMul["leveling(c1, c2)"]
Mult0["d0 = b1 * b2 (mod ql)"]
Mult1A["a1b2 = a1 * b2 (mod ql)"]
Mult1B["a2b1 = a2 * b1 (mod ql)"]
Mult1["d1 = a1b2 + a2b1 (mod ql)"]
Mult2["d2 = a1 * a2 (mod ql)"]
Relin["relinearization((d0, d1, d2, level))"]
ComputeB["B_mul = (qlB_sk)/P + B_scaleB_total = nu1B2 + B1nu2 + B1B2 + B_mul"]
OutputMul["cyphertext(rel0, rel1, level,nu1*nu2, B_total)"]

    InputMul --> CheckLevelMul
    CheckLevelMul -->|No| DoLevelingMul
    CheckLevelMul -->|Yes| Mult0
    DoLevelingMul -->|No| Mult0
    Mult0 -->|Yes| Relin
    Mult1A --> Mult1
    Mult1B --> Mult1
    Mult1 --> Relin
    Mult2 --> Relin
    Relin --> ComputeB
    ComputeB --> OutputMul
subgraph Relinearization_Detail ["Relinearization Detail"]
    DivP
    MultEvk0
    MultEvk1
    Add0
    Add1
end
```

**Multiplication Steps:**

1. **Component-wise multiplication** produces 3 polynomials: `(d0, d1, d2)`
2. **Relinearization** [algorithms/ckks/scheme.py L329-L351](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L329-L351)  uses evaluation key to reduce back to 2 components
3. **Error bound update**: Complex formula accounting for multiplication noise and relinearization noise

**Sources:** [algorithms/ckks/scheme.py L354-L379](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L354-L379)

### Plaintext Multiplication

Multiplying a ciphertext by a plaintext polynomial is simpler and doesn't require relinearization.

```mermaid
flowchart TD

InputCte["c = (c0, c1), m (plaintext polynomial)"]
MultCte0["b = m * c0 (mod ql)"]
MultCte1["a = m * c1 (mod ql)"]
OutputCte["cyphertext(b, a, level, nu, B)(nu and B unchanged)"]

    InputCte --> MultCte0
    InputCte --> MultCte1
    MultCte0 --> OutputCte
    MultCte1 --> OutputCte
```

**Sources:** [algorithms/ckks/scheme.py L318-L326](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L318-L326)

---

## Level Management and Rescaling

CKKS uses a leveled scheme where each ciphertext has an associated level determining its modulus size. Rescaling is critical for managing noise growth after multiplication.

### Level Modulus Computation

The modulus at level `l` is computed as:

```
q_l = (scale^l) * q0
```

Starting at `level_max`, each rescaling operation decrements the level.

**Sources:** [algorithms/ckks/scheme.py L71-L73](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L71-L73)

### Rescaling Operation

After homomorphic multiplication, both the scaling factor and noise are squared. Rescaling reduces both proportionally.

```mermaid
flowchart TD

InputRS["c = cyphertext at level l(contains scale^2 factor after multiplication)"]
GetMods["ql = new_mod(level)ql_1 = new_mod(level - 1)"]
ComputeRatio["ratio = ql_1 / ql"]
Scale0["c0_new = round(c.first * ratio)"]
Scale1["c1_new = round(c.second * ratio)"]
UpdateBounds["B_scale = √(N/3) * (3 + 8√h)B_new = ratio * B + B_scalenu_new = ratio * nu"]
DecrementLevel["level_new = level - 1"]
OutputRS["cyphertext(c0_new, c1_new,level_new, nu_new, B_new)"]

    InputRS --> GetMods
    GetMods --> ComputeRatio
    ComputeRatio --> Scale0
    ComputeRatio --> Scale1
    Scale0 --> UpdateBounds
    Scale1 --> UpdateBounds
    UpdateBounds --> DecrementLevel
    DecrementLevel --> OutputRS
```

**Rescaling Effect:**

* Divides ciphertext coefficients by `scale`
* Decrements level by 1
* Reduces modulus from `q_l` to `q_(l-1)`
* Maintains approximate plaintext value while reducing noise magnitude

**Sources:** [algorithms/ckks/scheme.py L382-L401](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L382-L401)

### Leveling Strategy

When operating on ciphertexts at different levels, CKKS provides two strategies:

```mermaid
flowchart TD

Input["c1 at level l1, c2 at level l2(l1 ≠ l2)"]
Choice["leveling_rescale flag?"]
MethodA["leveling_rescale(c1, c2)Rescale higher level ciphertextrepeatedly until levels match"]
MethodB["leveling_mod(c1, c2)Reduce modulus of higher levelciphertext to match lower level"]
Output["c1, c2 at same level"]

    Input --> Choice
    Choice -->|True| MethodA
    Choice -->|False| MethodB
    MethodA -->|True| Output
    MethodB -->|False| Output
```

**Leveling Methods:**

| Method | Implementation | Use Case |
| --- | --- | --- |
| `leveling_mod` | `cypher_leveling_mod(c, level)` - reduce modulus | Default; preserves ciphertext values |
| `leveling_rescale` | Repeatedly call `reScale()` | Alternative; reduces noise but changes scale |

The global flag `LEVELING_RESCALE` (default: `False`) controls which method is used in `Cadd()` and `Cmul()` when level mismatch occurs.

**Sources:** [algorithms/ckks/scheme.py L259-L300](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L259-L300)

---

## Noise and Error Bounds

CKKS tracks error bounds throughout computation to ensure correctness and security.

### Error Bound Parameters

| Parameter | Computation | Description |
| --- | --- | --- |
| `B_clean` | `8√2*σ*N + 6*σ*√N + 16*σ*√(h*N)` | Initial encryption noise bound |
| `B_sk` | `8*σ*N/√3` | Secret key contribution to noise |
| `B_scale` | `√(N/3)*(3 + 8√h)` | Rescaling noise bound |

### Error Propagation

**Addition:**

```
B_result = B_1 + B_2
nu_result = nu_1 + nu_2
```

**Multiplication:**

```
B_mul = (q_l * B_sk) / P + B_scale
B_result = nu_1*B_2 + B_1*nu_2 + B_1*B_2 + B_mul
nu_result = nu_1 * nu_2
```

**Rescaling:**

```
B_new = (q_(l-1) / q_l) * B_old + B_scale
nu_new = (q_(l-1) / q_l) * nu_old
```

The `cyphertext` dataclass carries both `nu` (plaintext norm) and `B` (accumulated error bound) throughout all operations, enabling runtime noise monitoring.

**Sources:** [algorithms/ckks/scheme.py L66-L70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L66-L70)

 [algorithms/ckks/scheme.py L314-L315](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L314-L315)

 [algorithms/ckks/scheme.py L376-L378](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L376-L378)

 [algorithms/ckks/scheme.py L397-L400](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L397-L400)

---

## Arithmetic Backend Selection

The `CKKSScheme` class supports two arithmetic backends selected via the `arithmetic64` flag at initialization:

```mermaid
flowchart TD

Init["CKKSScheme(..., arithmetic64)"]
Check["arithmetic64 == True?"]
Import64["import arithmetic64 as arithmeticimport distributions64 as dist"]
ImportMP["import arithmetic as arithmeticimport distributions as dist"]
StoreBackend["self.arithmetic = arithmeticself.dist = dist"]
UseBackend["All operations useself.arithmetic.* and self.dist.*"]

    Init --> Check
    Check -->|Yes| Import64
    Check -->|No| ImportMP
    Import64 --> StoreBackend
    ImportMP --> StoreBackend
    StoreBackend --> UseBackend
```

| Backend | Module | Precision | Performance | Use Case |
| --- | --- | --- | --- | --- |
| Arbitrary Precision | `arithmetic.py` + `distributions.py` | Unlimited (mpmath) | Slower | High precision requirements |
| 64-bit Optimized | `arithmetic64.py` + `distributions64.py` | Fixed (numpy float64) | Faster | Performance-critical applications |

**Sources:** [algorithms/ckks/scheme.py L37-L46](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L46)

---

## Summary

The `CKKSScheme` class provides a complete CKKS homomorphic encryption implementation with the following key capabilities:

* **Encoding**: Complex vectors ↔ polynomial coefficients via Vandermonde matrices and lattice discretization
* **Key Generation**: Secret, public, and evaluation keys supporting homomorphic operations
* **Encryption/Decryption**: RLWE-based encryption with discrete Gaussian noise
* **Homomorphic Operations**: Addition (component-wise) and multiplication (with relinearization)
* **Rescaling**: Manages noise growth by reducing ciphertext modulus after multiplication
* **Level Management**: Supports depth-limited computations with automatic or manual leveling
* **Error Tracking**: Maintains bounds on accumulated noise via `nu` and `B` fields
* **Dual Backends**: Arbitrary precision (mpmath) or 64-bit optimized (numpy) arithmetic

The implementation follows the CKKS specification closely, with modulus ladder `q_l = scale^l * q0`, security parameter σ = 3.2, and sophisticated noise bound tracking throughout computation.

**Sources:** [algorithms/ckks/scheme.py L1-L402](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L1-L402)