# CKKS Distribution Sampling

> **Relevant source files**
> * [algorithms/ckks/distributions.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py)
> * [algorithms/ckks/distributions64.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py)

## Purpose and Scope

This document describes the distribution sampling functions used in the CKKS homomorphic encryption scheme implementation. These functions generate cryptographic parameters including ring elements, secret keys, error terms, and encryption randomness according to specific probability distributions required by the CKKS protocol.

The CKKS scheme uses distribution sampling during key generation, encryption, and other cryptographic operations. For information about how these distributions are used in the overall CKKS scheme, see [CKKS Core Implementation](/pfsongzw/HE/3.1-ckks-core-implementation). For the arithmetic operations that work with the sampled values, see [CKKS Arithmetic Layer](/pfsongzw/HE/3.3-ckks-arithmetic-layer).

**Sources:** [algorithms/ckks/distributions.py L1-L73](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L1-L73)

 [algorithms/ckks/distributions64.py L1-L70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L1-L70)

---

## Dual Implementation Architecture

The CKKS distribution sampling layer follows the same dual-precision strategy as the arithmetic layer, providing two parallel implementations:

| Implementation | File | Precision | Primary Library | Use Case |
| --- | --- | --- | --- | --- |
| Arbitrary Precision | `distributions.py` | Unlimited | `mpmath` | Maximum security, research |
| 64-bit Optimized | `distributions64.py` | Standard float64/int64 | `numpy` | Production performance |

Both implementations expose identical function signatures, allowing the CKKS core to switch between them based on the `arithmetic64` flag without code changes. The 64-bit version includes `arith64bits = True` as a module-level indicator.

**Sources:** [algorithms/ckks/distributions.py L1-L73](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L1-L73)

 [algorithms/ckks/distributions64.py L1-L70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L1-L70)

```mermaid
flowchart TD

Core["CKKSScheme Class"]
Decision["arithmetic64 flag"]
DistMP["distributions.py"]
MPLib["mpmath + numpy"]
Dist64["distributions64.py"]
NPLib["numpy only"]

    Core --> Decision
    Decision -->|False| DistMP
    Decision -->|True| Dist64
    DistMP -->|Same API| Dist64
subgraph Distribution_Sampling_Layer ["Distribution Sampling Layer"]
    Decision
end

subgraph CKKS_Core_schemepy ["CKKS Core (scheme.py)"]
    Core
end

subgraph 64bit_Optimized ["64-bit Optimized"]
    Dist64
    NPLib
    Dist64 -->|True| NPLib
end

subgraph Arbitrary_Precision ["Arbitrary Precision"]
    DistMP
    MPLib
    DistMP -->|Same API| MPLib
end
```

**Diagram: Distribution Implementation Selection**

**Sources:** [algorithms/ckks/distributions.py L1-L5](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L1-L5)

 [algorithms/ckks/distributions64.py L1-L5](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L1-L5)

---

## Distribution Types

### Ring Sampling

The `sampleRing` function generates random vectors in the ring space R_q, where elements are bounded by the modulus `ql`. This distribution is used for generating public randomness during encryption.

**Function Signature:**

```
sampleRing(ql, N) -> array
```

**Parameters:**

* `ql`: Current level modulus
* `N`: Ring dimension (polynomial degree)

**Implementation Differences:**

| Aspect | Arbitrary Precision | 64-bit Optimized |
| --- | --- | --- |
| Range calculation | `mp.fdiv(ql, 2)` | `np.rint(ql/2)` |
| Sampling method | Bit-level via `random.getrandbits` | `np.random.randint` |
| Centering | Manual subtraction from ql/2 | Symmetric range in randint |
| Return type | Python list of mpmath floats | numpy int64 array |

The arbitrary precision version samples random bits up to `log₂(ql) - 1` bits and centers the result around zero by subtracting `ql/2`. The 64-bit version directly samples from the symmetric range `[-ql/2+1, ql/2+1]`.

**Sources:** [algorithms/ckks/distributions.py L6-L14](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L6-L14)

 [algorithms/ckks/distributions64.py L7-L11](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L7-L11)

---

### Secret Key Distributions

Secret keys in CKKS are sampled from ternary distributions (values in {-1, 0, 1}) to balance security and efficiency. The implementation provides two ternary variants:

```mermaid
flowchart TD

sampleSecret["sampleSecret(h, N, sparce_ternary)"]
Decision["sparce_ternary flag"]
Sparse["sample_Sparce_ternary(h, N)"]
Uniform["sample_Uniform_ternary(N)"]
Weight["hammingWeight(coef)"]

    sampleSecret --> Decision
    Decision -->|True| Sparse
    Decision -->|False| Uniform
    Sparse -->|Check h==target| Weight
    Weight -->|Check h==target| Sparse
```

**Diagram: Secret Key Sampling Decision Flow**

**Sources:** [algorithms/ckks/distributions.py L39-L48](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L39-L48)

 [algorithms/ckks/distributions64.py L36-L45](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L36-L45)

#### Sparse Ternary Distribution

The `sample_Sparce_ternary` function generates vectors with exactly `h` non-zero elements (Hamming weight = h).

**Implementation:**

```
sample_Sparce_ternary(h, N) -> array
```

This function uses a brute-force approach: repeatedly sample random ternary vectors until one with the exact target Hamming weight is found. The `hammingWeight` helper function counts non-zero coefficients.

**Security Note:** The implementation comments indicate this was the original CKKS paper approach but has been superseded by uniform ternary for security reasons.

**Sources:** [algorithms/ckks/distributions.py L24-L32](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L24-L32)

 [algorithms/ckks/distributions64.py L21-L29](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L21-L29)

 [algorithms/ckks/distributions.py L16-L22](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L16-L22)

 [algorithms/ckks/distributions64.py L13-L19](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L13-L19)

#### Uniform Ternary Distribution

The `sample_Uniform_ternary` function generates vectors where each coefficient is independently sampled from {-1, 0, 1} with equal probability.

**Implementation:**

```
sample_Uniform_ternary(N) -> array
```

Uses `np.random.randint(-1, 2, N, dtype=np.int64)` to directly sample the ternary distribution. This is the default and recommended distribution for secret keys.

**Sources:** [algorithms/ckks/distributions.py L34-L37](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L34-L37)

 [algorithms/ckks/distributions64.py L31-L34](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L31-L34)

#### Combined Interface

The `sampleSecret` function provides a unified interface to both ternary distributions:

```
sampleSecret(h, N, sparce_ternary=False) -> array
```

* Default behavior (`sparce_ternary=False`): Returns uniform ternary distribution
* Legacy mode (`sparce_ternary=True`): Returns sparse ternary with Hamming weight `h`

**Sources:** [algorithms/ckks/distributions.py L39-L48](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L39-L48)

 [algorithms/ckks/distributions64.py L36-L45](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L36-L45)

---

### Discrete Gaussian Distribution

The `sampleDG` function generates error terms following a discrete Gaussian distribution with variance σ². Gaussian noise is fundamental to the security of lattice-based cryptography, including CKKS.

**Function Signature:**

```
sampleDG(sigma, N) -> array
```

**Parameters:**

* `sigma`: Standard deviation of the Gaussian distribution
* `N`: Number of coefficients to sample

**Implementation:**
Both versions use `np.random.normal(loc=0.0, scale=sigma, size=N)` to generate continuous Gaussian samples, then round to the nearest integer using `np.rint` and cast to `np.int64`.

This distribution is used for:

* Encryption noise (error term `e`)
* Key generation noise
* Other cryptographic randomness requiring Gaussian distribution

**Sources:** [algorithms/ckks/distributions.py L51-L54](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L51-L54)

 [algorithms/ckks/distributions64.py L48-L51](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L48-L51)

---

### Zero-One Distribution

The `sampleZO` function implements a specialized distribution with three possible values:

| Value | Probability |
| --- | --- |
| 0 | 1 - ρ |
| +1 | ρ/2 |
| -1 | ρ/2 |

**Function Signature:**

```
sampleZO(N, rho=0.5) -> array
```

**Parameters:**

* `N`: Vector dimension
* `rho`: Probability parameter (0 ≤ ρ ≤ 1), hardcoded to 0.5

**Implementation Details:**

With `rho=0.5`, each coefficient has:

* 50% chance of being zero
* 25% chance of being +1
* 25% chance of being -1

The implementation uses nested random bit generation:

1. First random bit determines if value is non-zero
2. If non-zero, second random bit determines sign

This distribution provides a balance between sparsity and uniform ternary, potentially used for specific optimizations in the CKKS protocol.

**Sources:** [algorithms/ckks/distributions.py L57-L71](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L57-L71)

 [algorithms/ckks/distributions64.py L54-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L54-L68)

---

## Distribution Function Overview

The following diagram maps the cryptographic purposes to their corresponding sampling functions:

```mermaid
flowchart TD

KeyGen["Key Generation"]
Encrypt["Encryption"]
Noise["Error/Noise Addition"]
sampleSecret["sampleSecret()Uniform/Sparse Ternary{-1, 0, 1}"]
sampleRing["sampleRing()Uniform in R_q[-ql/2, ql/2]"]
sampleDG["sampleDG()Discrete GaussianN(0, σ²)"]
sampleZO["sampleZO()Zero-One Sparse0:50%, ±1:25%"]
SecretKey["Secret Key (s)"]
PublicKey["Public Key (a, b)"]
ErrorTerm["Error Terms (e)"]

    KeyGen --> SecretKey
    KeyGen --> PublicKey
    SecretKey --> sampleSecret
    PublicKey --> sampleRing
    PublicKey --> sampleDG
    Noise --> sampleDG
    ErrorTerm --> sampleZO
subgraph Key_Components ["Key Components"]
    SecretKey
    PublicKey
    ErrorTerm
end

subgraph Distribution_Functions ["Distribution Functions"]
    sampleSecret
    sampleRing
    sampleDG
    sampleZO
end

subgraph Cryptographic_Operations ["Cryptographic Operations"]
    KeyGen
    Encrypt
    Noise
    Encrypt --> Noise
end
```

**Diagram: Distribution Functions and Their Cryptographic Uses**

**Sources:** [algorithms/ckks/distributions.py L6-L71](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L6-L71)

 [algorithms/ckks/distributions64.py L7-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L7-L68)

---

## Implementation Comparison Table

The following table summarizes the key differences between the two implementations:

| Function | Arbitrary Precision Approach | 64-bit Approach | Both Use |
| --- | --- | --- | --- |
| `sampleRing` | `random.getrandbits` + `mpmath` arithmetic | `np.random.randint` direct range | Centering around 0 |
| `hammingWeight` | Iterate and count non-zero | Iterate and count non-zero | Same logic |
| `sample_Sparce_ternary` | `np.random.randint` brute force | `np.random.randint` brute force | Same logic |
| `sample_Uniform_ternary` | `np.random.randint(-1, 2)` | `np.random.randint(-1, 2)` | Identical |
| `sampleSecret` | Dispatch to ternary functions | Dispatch to ternary functions | Same logic |
| `sampleDG` | `np.random.normal` + round | `np.random.normal` + round | Identical |
| `sampleZO` | Nested `random.randint` | Nested `random.randint` | Identical |

Most functions use identical logic between implementations. The primary difference is in `sampleRing`, where the arbitrary precision version uses bit-level sampling for compatibility with `mpmath`, while the 64-bit version leverages numpy's efficient integer range sampling.

**Sources:** [algorithms/ckks/distributions.py L1-L73](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L1-L73)

 [algorithms/ckks/distributions64.py L1-L70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L1-L70)

---

## Usage Context in CKKS

The distribution functions are called by the CKKS core implementation during various cryptographic operations:

[ERROR_PROCESSING_ELEMENT: PRE]

**Diagram: Distribution Sampling in CKKS Protocol Flow**

**Sources:** [algorithms/ckks/distributions.py L1-L73](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions.py#L1-L73)

 [algorithms/ckks/distributions64.py L1-L70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/distributions64.py#L1-L70)

For detailed information on how these sampled values are used in encryption, decryption, and homomorphic operations, see [CKKS Core Implementation](/pfsongzw/HE/3.1-ckks-core-implementation).