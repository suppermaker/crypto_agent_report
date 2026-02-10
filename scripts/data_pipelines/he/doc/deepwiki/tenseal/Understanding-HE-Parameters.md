# Understanding HE Parameters

> **Relevant source files**
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [Tutorial 3 - Benchmarks.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb)

## Purpose and Scope

This page provides a detailed technical explanation of the homomorphic encryption parameters used in TenSEAL, including `poly_modulus_degree`, `coeff_mod_bit_sizes`, `plain_modulus`, and `global_scale`. It covers what each parameter controls, their interdependencies, and the constraints that govern valid parameter combinations. For guidance on selecting parameters based on application requirements, see [Security vs Performance Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs). For practical benchmarking methodology, see [Benchmarking and Analysis](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis).

---

## Core Parameters Overview

TenSEAL exposes four primary parameters that control the behavior of homomorphic encryption schemes:

### Polynomial Modulus Degree (poly_modulus_degree)

The polynomial modulus degree, denoted as `N` in SEAL documentation, is a fundamental parameter that determines the algebraic structure of the encryption scheme.

**What it controls:**

* Number of coefficients in plaintext polynomials
* Size of all ciphertext elements
* Number of values that can be batched (SIMD slots = N/2 for CKKS)
* Computational performance (larger = slower)
* Security level (larger = more secure)

**Constraints:**

* Must be a power of 2: `1024`, `2048`, `4096`, `8192`, `16384`, or `32768`
* Typical values: `4096` or `8192` for most applications

**Code Usage:**

```
context = ts.context(
    ts.SCHEME_TYPE.CKKS, 
    poly_modulus_degree=8192,  # Power of 2
    coeff_mod_bit_sizes=[40, 21, 21, 21, 21, 21, 21, 40]
)
```

Sources: [Tutorial 2 - Working with Approximate Numbers.ipynb

73-82](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L73-L82)

 [Tutorial 3 - Benchmarks.ipynb

46-54](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L46-L54)

### Coefficient Modulus Sizes (coeff_mod_bit_sizes)

The coefficient modulus is a list of prime numbers represented by their bit sizes. SEAL generates primes of the specified bit sizes to form the coefficient modulus chain.

**What it controls:**

* Ciphertext element size (proportional to sum of bit sizes)
* Multiplicative depth (length of list = max depth + 1)
* Security level (larger total bits = less secure)
* Precision in CKKS (larger middle primes = better precision)

**Constraints:**

* Each prime must be at most 60 bits
* Each prime must be congruent to 1 modulo `2 * poly_modulus_degree`
* First and last primes are "special" (used for encoding/rescaling)
* Middle primes correspond to multiplicative levels

**Structure for CKKS:**

```
[first_prime, middle_prime_1, middle_prime_2, ..., middle_prime_k, last_prime]
```

* `first_prime`: Special prime for initial encoding
* `middle_primes`: One consumed per multiplication operation
* `last_prime`: Special prime for final rescaling

Sources: [Tutorial 2 - Working with Approximate Numbers.ipynb

83-93](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L83-L93)

 [Tutorial 3 - Benchmarks.ipynb

56-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L56-L66)

### Plain Modulus (plain_modulus) - BFV Only

For the BFV scheme, the plain modulus determines the plaintext space for integer arithmetic.

**What it controls:**

* Range of integers that can be encrypted
* Security level (interacts with coefficient modulus)
* Arithmetic precision (modular reduction occurs at this modulus)

**Constraints:**

* Must be a prime number
* Must be smaller than the coefficient modulus
* Typical value: `786433` (used in benchmarks)

**Code Usage:**

```
context = ts.context(
    scheme=ts.SCHEME_TYPE.BFV,
    poly_modulus_degree=8192,
    plain_modulus=786433,
    coeff_mod_bit_sizes=[40, 20, 40]
)
```

Sources: [Tutorial 3 - Benchmarks.ipynb

510-539](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L510-L539)

### Global Scale (global_scale) - CKKS Only

The global scale (or scaling factor) is specific to the CKKS scheme and controls the precision of floating-point encoding.

**What it controls:**

* Binary precision of encoded real numbers
* Magnitude of values that can be encrypted
* Precision after homomorphic operations

**Constraints:**

* Typically a power of 2: `2^20`, `2^21`, `2^26`, `2^40`
* Must be smaller than the coefficient modulus primes
* Should match the middle primes in `coeff_mod_bit_sizes` for optimal precision

**Code Usage:**

```
context = ts.context(
    ts.SCHEME_TYPE.CKKS, 
    8192, 
    coeff_mod_bit_sizes=[40, 21, 21, 21, 21, 21, 21, 40]
)
context.global_scale = 2 ** 21  # Matches 21-bit middle primes
```

Sources: [Tutorial 2 - Working with Approximate Numbers.ipynb

63-72](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L63-L72)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

200-209](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L200-L209)

---

## Parameter Interdependencies

Parameters do not operate independently. Their interactions determine the overall behavior and limitations of the encryption scheme.

```mermaid
flowchart TD

subgraph Size_Dimension ["Size Dimension"]
end

subgraph Computational_Dimension ["Computational Dimension"]
end

subgraph Security_Dimension ["Security Dimension"]
end

subgraph Precision_Dimension_CKKS ["Precision Dimension (CKKS)"]
end

SCALE["global_scale"]
PREC["Decryption Precision"]
MIDPRIMES["Middle prime sizes"]
VALRANGE["Value Range"]
PMD["poly_modulus_degree(N)"]
CMB["coeff_mod_bit_sizes(total bits)"]
SEC["Security Level(128-bit typical)"]
DEPTH["Multiplicative Depth"]
CMBLEN["len(coeff_mod_bit_sizes)"]
RELIN["Relinearization"]
RESCALE["Rescaling (CKKS)"]
CTSIZE["Ciphertext Size"]
CTXSIZE["Context Size"]

    PMD --> SEC
    CMB --> SEC
    CMBLEN --> DEPTH
    DEPTH --> RELIN
    DEPTH --> RESCALE
    PMD --> CTSIZE
    PMD --> CTXSIZE
    CMB --> CTSIZE
    CMB --> CTXSIZE
    PMD --> CMB
    DEPTH --> CMB
    SCALE --> PREC
    MIDPRIMES --> PREC
    SCALE --> VALRANGE
    SCALE --> MIDPRIMES
```

**Key Interdependencies:**

1. **Security Triangle**: `poly_modulus_degree` ↑ and total `coeff_mod_bit_sizes` ↓ both increase security. These must be balanced to achieve 128-bit security while supporting required operations.
2. **Depth Budget**: The number of middle primes in `coeff_mod_bit_sizes` determines the maximum multiplicative depth. Each multiplication consumes one prime (via rescaling in CKKS).
3. **Precision Matching**: For CKKS, `global_scale` should match the bit size of middle primes (e.g., `scale=2^21` with `21`-bit primes) for optimal precision.
4. **Size Scaling**: Both ciphertext and context serialization sizes scale with `poly_modulus_degree` and the sum of `coeff_mod_bit_sizes`.
5. **Prime Constraint**: Each prime in `coeff_mod_bit_sizes` must satisfy `prime ≡ 1 (mod 2N)` where `N = poly_modulus_degree`. This constrains which combinations are valid.

Sources: [Tutorial 2 - Working with Approximate Numbers.ipynb

46-94](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L46-L94)

 [Tutorial 3 - Benchmarks.ipynb

35-67](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L35-L67)

 [Tutorial 3 - Benchmarks.ipynb

548-557](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L548-L557)

---

## Parameter Effects Matrix

The following table summarizes how each parameter affects different aspects of the encryption scheme:

| Parameter | Security | Depth | Precision | Ciphertext Size | Computation Time | Batching Capacity |
| --- | --- | --- | --- | --- | --- | --- |
| `poly_modulus_degree` ↑ | ↑ Better | - | - | ↑ Larger | ↑ Slower | ↑ More slots |
| `coeff_mod_bit_sizes` (total) ↑ | ↓ Worse | - | - | ↑ Larger | ↑ Slower | - |
| `coeff_mod_bit_sizes` (length) ↑ | ↓ Worse | ↑ More | - | ↑ Larger | ↑ Slower | - |
| `coeff_mod_bit_sizes` (middle values) ↑ | ↓ Worse | - | ↑ Better | ↑ Larger | - | - |
| `global_scale` ↑ (CKKS) | - | - | ↑ Better* | Same | Same | - |
| `plain_modulus` ↑ (BFV) | ↓ Worse | - | ↑ Larger range | Same | - | - |

*Global scale improves precision up to a point; too large causes encoding failures.

---

## Concrete Parameter Examples from Codebase

### Example 1: Simple CKKS Evaluation (Low Depth)

Used in [Tutorial 2 - Working with Approximate Numbers.ipynb

200-204](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L200-L204)

:

```
context = ts.context(ts.SCHEME_TYPE.CKKS, 8192, coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = pow(2, 40)
```

**Analysis:**

* `poly_modulus_degree=8192`: Supports 4096 SIMD slots, good security
* `coeff_mod_bit_sizes=[60, 40, 40, 60]`: Two middle primes → depth 2
* `global_scale=2^40`: High precision (40 bits)
* Total coeff modulus: 200 bits

**Use case:** Simple encrypted inference with 1-2 multiplications

Sources: [Tutorial 2 - Working with Approximate Numbers.ipynb

200-204](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L200-L204)

### Example 2: Deep CKKS Training (High Depth)

Used in [Tutorial 2 - Working with Approximate Numbers.ipynb

527-541](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L527-L541)

:

```
poly_mod_degree = 8192
coeff_mod_bit_sizes = [40, 21, 21, 21, 21, 21, 21, 40]
ctx = ts.context(ts.SCHEME_TYPE.CKKS, poly_mod_degree, -1, coeff_mod_bit_sizes)
ctx.global_scale = 2 ** 21
```

**Analysis:**

* `poly_modulus_degree=8192`: Supports 4096 SIMD slots
* `coeff_mod_bit_sizes=[40, 21, 21, 21, 21, 21, 21, 40]`: Six middle primes → depth 6
* `global_scale=2^21`: Moderate precision, matches 21-bit middle primes
* Total coeff modulus: 208 bits

**Use case:** Encrypted neural network with multiple layers and activations

Sources: [Tutorial 2 - Working with Approximate Numbers.ipynb

527-541](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L527-L541)

### Example 3: BFV Integer Arithmetic

Used in [Tutorial 3 - Benchmarks.ipynb

510-516](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L510-L516)

:

```
context = ts.context(
    scheme=ts.SCHEME_TYPE.BFV,
    poly_modulus_degree=8192,
    plain_modulus=786433,
    coeff_mod_bit_sizes=[40, 20, 40]
)
```

**Analysis:**

* `poly_modulus_degree=8192`: Standard security
* `plain_modulus=786433`: Prime modulus for integer range
* `coeff_mod_bit_sizes=[40, 20, 40]`: One middle prime → depth 1
* Total coeff modulus: 100 bits

**Use case:** Exact integer computations with limited depth

Sources: [Tutorial 3 - Benchmarks.ipynb

510-516](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L510-L516)

---

## Parameter Constraints and Validation Rules

```

```

### Hard Constraints (Enforced by SEAL)

1. **Polynomial Modulus**: Must be a power of 2 in range [1024, 32768]
2. **Prime Bit Sizes**: Each coefficient modulus prime ≤ 60 bits
3. **Prime Congruence**: Each prime `p ≡ 1 (mod 2N)` where `N = poly_modulus_degree`
4. **Scale Constraint (CKKS)**: `global_scale` must be less than coefficient modulus primes

### Soft Constraints (Best Practices)

1. **Security**: Total coefficient modulus bits should provide 128-bit security for chosen `poly_modulus_degree`
2. **Precision Matching (CKKS)**: `global_scale = 2^k` where `k` matches middle prime bit sizes
3. **Depth Planning**: Number of middle primes = maximum desired multiplicative depth
4. **Size Optimization**: Use minimum parameters that satisfy application requirements

Sources: [Tutorial 2 - Working with Approximate Numbers.ipynb

73-93](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L73-L93)

 [Tutorial 3 - Benchmarks.ipynb

46-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L46-L66)

---

## Parameter Impact on Serialization Sizes

The following table shows representative serialization sizes from [Tutorial 3 - Benchmarks.ipynb

141-446](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L141-L446)

:

| poly_mod | coeff_mod_bit_sizes | Context (no keys) | Context (all keys) | Galois Keys | Ciphertext |
| --- | --- | --- | --- | --- | --- |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | 112 B | 263 KB | 86.87 MB | 427 KB |
| 8192 | [40, 20, 40] | 91 B | 125 KB | 11.89 MB | 153 KB |
| 8192 | [20, 20, 20] | 85 B | 79 KB | 7.48 MB | 105 KB |
| 4096 | [40, 20, 40] | 92 B | 63 KB | 5.48 MB | 79 KB |
| 4096 | [20, 20, 20] | 84 B | 40 KB | 3.44 MB | 53 KB |
| 2048 | [20, 20] | 80 B | 13 KB | 533 KB | 13 KB |

**Key Observations:**

1. **Context without keys** is tiny (78-112 B) - only stores parameters
2. **Galois keys** dominate context size - needed for rotations
3. **Ciphertext size** scales linearly with `poly_modulus_degree` and total coeff modulus bits
4. **Doubling poly_mod** roughly doubles all sizes
5. **Adding primes** increases context size proportionally

Sources: [Tutorial 3 - Benchmarks.ipynb

130-446](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L130-L446)

 [Tutorial 3 - Benchmarks.ipynb

548-557](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L548-L557)

---

## Precision Analysis for CKKS

The decryption precision achievable depends on the value range being encrypted and the chosen parameters. Data from [Tutorial 3 - Benchmarks.ipynb

726-1094](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L726-L1094)

:

### Precision for Small Values [2^-1, 2^0]

| poly_mod | coeff_mod_bit_sizes | global_scale | Encryption Precision | After Addition |
| --- | --- | --- | --- | --- |
| 8192 | [60, 40, 60] | 2^40 | 2^-28 | 2^-27 |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | 2^40 | 2^-30 | 2^-29 |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | 2^21 | 2^-11 | 2^-10 |
| 4096 | [40, 20, 40] | 2^40 | 2^-31 | 2^-30 |
| 4096 | [20, 20, 20] | 2^38 | 2^-28 | 2^-27 |

### Precision for Large Values [2^21, 2^22]

| poly_mod | coeff_mod_bit_sizes | global_scale | Status |
| --- | --- | --- | --- |
| 8192 | [60, 40, 60] | 2^40 | 2^-31 precision |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | 2^40 | 2^-31 precision |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | 2^21 | 2^-9 precision |
| 8192 | [40, 20, 40] | 2^40 | Encryption failed |
| 4096 | [40, 20, 40] | 2^40 | Encryption failed |

**Key Insights:**

1. **Larger scale** (2^40) provides better precision but supports smaller value ranges
2. **Smaller scale** (2^21) supports larger values but with reduced precision
3. **Scale must be appropriate** for the magnitude of values being encrypted
4. **Precision degrades** slightly after each operation (addition adds ~1 bit of noise)

Sources: [Tutorial 3 - Benchmarks.ipynb

722-1094](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L722-L1094)

---

## Multiplicative Depth Budget

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph Coefficient_Modulus_Chain ["Coefficient Modulus Chain"]
end

P0["First Prime(special)"]
P1["Middle Prime 1(level 1)"]
P2["Middle Prime 2(level 2)"]
P3["Middle Prime 3(level 3)"]
PN["Last Prime(special)"]
ENC["Encoding"]
MUL1["Multiplication 1+ Rescale"]
MUL2["Multiplication 2+ Rescale"]
MUL3["Multiplication 3+ Rescale"]

    P0 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> PN
    ENC --> P0
    MUL1 --> P1
    MUL2 --> P2
    MUL3 --> P3
```

**Depth Calculation:**

* If `coeff_mod_bit_sizes = [first, m1, m2, ..., mk, last]`
* Maximum multiplicative depth = `k` (number of middle primes)
* Each homomorphic multiplication followed by rescaling consumes one prime

**Examples:**

* `[40, 20, 40]` → 1 middle prime → depth 1
* `[40, 21, 21, 21, 21, 21, 21, 40]` → 6 middle primes → depth 6
* `[60, 40, 40, 60]` → 2 middle primes → depth 2

Sources: [Tutorial 2 - Working with Approximate Numbers.ipynb

125-142](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L125-L142)

---

## Summary: Parameter Selection Workflow

For a systematic approach to parameter selection based on application requirements, refer to [Security vs Performance Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs). The general workflow is:

1. **Determine multiplicative depth** needed by application
2. **Choose `poly_modulus_degree`** based on security and slot requirements
3. **Design `coeff_mod_bit_sizes`** with appropriate number of middle primes
4. **Set `global_scale`** to match middle prime sizes (CKKS)
5. **Validate security level** using SEAL's security estimation
6. **Benchmark** serialization sizes and precision using methodology from [Benchmarking and Analysis](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis)

Sources: [Tutorial 2 - Working with Approximate Numbers.ipynb

175-209](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L175-L209)

 [Tutorial 3 - Benchmarks.ipynb

1-67](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L1-L67)