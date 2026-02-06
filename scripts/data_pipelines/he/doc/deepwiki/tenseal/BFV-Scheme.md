# BFV Scheme

> **Relevant source files**
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)
> * [Tutorial 3 - Benchmarks.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb)

## Purpose and Scope

This page documents the BFV (Brakerski/Fan-Vercauteren) homomorphic encryption scheme as implemented in TenSEAL. BFV is designed for **exact integer arithmetic** on encrypted data, supporting addition, subtraction, and multiplication operations. This page covers BFV-specific parameters, the `BFVVector` data structure, supported operations, and performance characteristics.

For approximate arithmetic on real numbers suitable for machine learning applications, see [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme). For general context management concepts applicable to both schemes, see [TenSEAL Context](/pfsongzw/TenSEAL/3.2-tenseal-context). For benchmarking and parameter selection guidance, see [Benchmarking and Analysis](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis).

---

## Overview

The BFV scheme enables computations on encrypted integer vectors while preserving exact arithmetic results. Unlike CKKS which introduces approximation errors, BFV guarantees that decrypted results match the exact outcome of performing the same operations on plaintext integers (within the scheme's parameter constraints).

### BFV Workflow

```mermaid
flowchart TD

subgraph Decryption ["Decryption"]
end

subgraph Ciphertext_Space ["Ciphertext Space"]
end

subgraph Encryption_Process ["Encryption Process"]
end

subgraph Plaintext_Space ["Plaintext Space"]
end

P["Plain Integer Vector[60, 66, 73, 81, 90]"]
CTX["TenSEALContextSCHEME_TYPE.BFV"]
ENC["ts.bfv_vector()"]
BFV["BFVVectorencrypted data"]
OPS["Operations:+, -, *"]
RESULT["BFVVector result"]
DEC["decrypt()"]
OUT["Exact Integer Result[61, 68, 76, 85, 95]"]

    P --> ENC
    CTX --> ENC
    ENC --> BFV
    BFV --> OPS
    OPS --> RESULT
    RESULT --> DEC
    CTX --> DEC
    DEC --> OUT
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

170-173](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L170-L173)

---

## Core Parameters

BFV requires three primary parameters for context creation:

### Parameter Reference Table

| Parameter | Type | Description | Constraints |
| --- | --- | --- | --- |
| `poly_modulus_degree` | int | Degree of polynomial modulus (N) | Must be power of 2: 1024, 2048, 4096, 8192, 16384, 32768 |
| `plain_modulus` | int | Modulus for plaintext space (t) | Prime number, determines integer range |
| `coeff_mod_bit_sizes` | list[int] | Bit sizes for coefficient modulus primes | Each ≤ 60 bits, congruent to 1 mod 2N |

### Parameter Impact Diagram

```mermaid
flowchart TD

subgraph coeff_mod_bit_sizes ["coeff_mod_bit_sizes"]
end

subgraph plain_modulus ["plain_modulus"]
end

subgraph poly_modulus_degree ["poly_modulus_degree"]
end

CM["coeff_mod_bit_sizes"]
CM_DEPTH["Multiplicative depth"]
CM_SEC["Security level ↓"]
CM_SIZE["Context size ↑"]
PM["plain_modulust"]
PM_RANGE["Integer value range"]
PM_MOD["Modular arithmetic mod t"]
PMD["poly_modulus_degreeN"]
PMD_SEC["Security level ↑"]
PMD_PERF["Computation time ↑"]
PMD_SIZE["Ciphertext size ↑"]
PMD_SLOTS["Vector capacity ↑"]

    CM --> CM
    PM --> PM
    PMD --> PMD
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

81-82](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L81-L82)

 [Tutorial 3 - Benchmarks.ipynb

46-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L46-L66)

---

## Creating BFV Contexts

### Basic Context Creation

The `ts.context()` function creates a BFV context with specified parameters:

```
# Example from Tutorial 0
context = ts.context(
    ts.SCHEME_TYPE.BFV,
    poly_modulus_degree=4096,
    plain_modulus=1032193
)
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-83](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L83)

### Context with Coefficient Modulus

For operations requiring multiplicative depth, specify coefficient modulus bit sizes:

```
# Example from Tutorial 3 benchmarks
context = ts.context(
    scheme=ts.SCHEME_TYPE.BFV,
    poly_modulus_degree=8192,
    plain_modulus=786433,
    coeff_mod_bit_sizes=[40, 21, 21, 21, 40],
    encryption_type=ts.ENCRYPTION_TYPE.SYMMETRIC
)
```

**Sources:** [Tutorial 3 - Benchmarks.ipynb

510-516](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L510-L516)

### Context Serialization Sizes

The following table shows serialization sizes for different BFV configurations:

| poly_modulus | coeff_mod_bit_sizes | Keys Saved | Size |
| --- | --- | --- | --- |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | all | 263.54 KB |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | Galois keys | 86.88 MB |
| 8192 | [40, 20, 40] | all | 124.87 KB |
| 8192 | [40, 20, 40] | none | 90 B |
| 4096 | [40, 20, 40] | all | 62.54 KB |
| 4096 | [20, 20, 20] | all | 40.06 KB |
| 2048 | [20, 20] | all | 13.14 KB |

**Key observations:**

* Galois keys dominate context size when included
* Minimal context (no keys) is under 100 bytes
* Symmetric encryption produces smaller contexts than asymmetric

**Sources:** [Tutorial 3 - Benchmarks.ipynb

221-280](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L221-L280)

---

## BFVVector Operations

### Creation and Encryption

```mermaid
flowchart TD

subgraph Properties ["Properties"]
end

subgraph Python_API ["Python API"]
end

PLAIN["plain_vector = [60, 66, 73, 81, 90]"]
FUNC["ts.bfv_vector(context, plain_vector)"]
VEC["BFVVector object"]
SIZE["size() → 5"]
DEC["decrypt() → list[int]"]

    PLAIN --> FUNC
    FUNC --> VEC
    VEC --> SIZE
    VEC --> DEC
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

169-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L169-L174)

### Supported Operations

BFV supports three primary operations in element-wise fashion:

#### Operation Type Matrix

| Operation | Ciphertext-Plaintext (c2p) | Ciphertext-Ciphertext (c2c) | Result Type |
| --- | --- | --- | --- |
| Addition (`+`) | ✓ Fast | ✓ Slower | BFVVector |
| Subtraction (`-`) | ✓ Fast | ✓ Slower | BFVVector |
| Multiplication (`*`) | ✓ Fast | ✓ Slower | BFVVector |

**Performance note:** Ciphertext-to-plaintext operations are significantly faster than ciphertext-to-ciphertext operations. Tutorial 0 demonstrates c2c multiplication is ~12x slower than c2p multiplication.

**Sources:** [Tutorial 0 - Getting Started.ipynb

296-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L296-L325)

### Code Examples

```mermaid
flowchart TD

subgraph Multiplication_Example ["Multiplication Example"]
end

subgraph Subtraction_Example ["Subtraction Example"]
end

subgraph Addition_Example ["Addition Example"]
end

VEC3["encrypted_vector"]
MUL["encrypted_vector * [1, 2, 3, 4, 5]"]
PLAIN3["plain [1, 2, 3, 4, 5]"]
RES3["Result: [60, 132, 219, 324, 450]"]
VEC2["encrypted_vector"]
SUB["encrypted_vector - [1, 2, 3, 4, 5]"]
PLAIN2["plain [1, 2, 3, 4, 5]"]
RES2["Result: [59, 64, 70, 77, 85]"]
VEC1["encrypted_vector[60, 66, 73, 81, 90]"]
ADD["encrypted_vector + [1, 2, 3, 4, 5]"]
PLAIN1["plain [1, 2, 3, 4, 5]"]
RES1["Result: [61, 68, 76, 85, 95]"]

    VEC3 --> MUL
    PLAIN3 --> MUL
    MUL --> RES3
    VEC2 --> SUB
    PLAIN2 --> SUB
    SUB --> RES2
    VEC1 --> ADD
    PLAIN1 --> ADD
    ADD --> RES1
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

186-290](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L186-L290)

### Chained Operations

BFV supports composing operations:

```
# Example: (encrypted_add + sub_result) * encrypted_sub
encrypted_add = add_result + sub_result    # c2c addition
encrypted_sub = encrypted_add - encrypted_vector  # c2c subtraction
encrypted_mul = encrypted_add * encrypted_sub     # c2c multiplication
```

Each operation maintains the encrypted state until explicit decryption via `.decrypt()`.

**Sources:** [Tutorial 0 - Getting Started.ipynb

252-290](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L252-L290)

---

## Performance Characteristics

### Computational Complexity

```mermaid
flowchart TD

subgraph Operation_Performance_Ranking ["Operation Performance Ranking"]
end

C2P_ADD["c2p AdditionFastest"]
C2P_MUL["c2p MultiplicationFast: ~1.5ms"]
C2C_ADD["c2c AdditionModerate"]
C2C_MUL["c2c MultiplicationSlowest: ~18ms"]
```

**Timing measurements from Tutorial 0:**

* c2c multiply: ~18.7 ms
* c2p multiply: ~1.5 ms
* **Speedup:** 12x faster for c2p operations

**Design recommendation:** Never encrypt plaintext values that don't need privacy protection. Always prefer c2p operations when possible.

**Sources:** [Tutorial 0 - Getting Started.ipynb

300-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L300-L325)

### Ciphertext Serialization

BFV ciphertext sizes vary based on parameters:

| poly_modulus | coeff_mod_bit_sizes | Size | Overhead Ratio |
| --- | --- | --- | --- |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | 427.28 KB | 48.53x |
| 8192 | [40, 20, 40] | 154.59 KB | 17.56x |
| 4096 | [40, 20, 40] | 79.04 KB | 8.98x |
| 4096 | [20, 20, 20] | 53.46 KB | 6.07x |
| 2048 | [20, 20] | 13.03 KB | 1.48x |

**Baseline:** 8.8 KB for 1000 plaintext floats serialized with pickle.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

610-621](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L610-L621)

---

## Limitations

### Unsupported Operations

BFV does **not** support:

1. **Division** - No division operator on encrypted integers
2. **Square root** - No square root operation
3. **Approximate arithmetic** - Results must be exact integers
4. **Non-polynomial functions** - Exponential, logarithm, trigonometric functions

### Multiplicative Depth Constraints

The coefficient modulus length determines maximum multiplicative depth. Each ciphertext-ciphertext multiplication consumes one level:

```mermaid
flowchart TD

subgraph Depth_Consumption ["Depth Consumption"]
end

D0["InitialDepth = L"]
D1["After 1 c2c mulDepth = L-1"]
D2["After 2 c2c mulDepth = L-2"]
DN["After L c2c mulDepth = 0Cannot multiply"]

    D0 --> D1
    D1 --> D2
    D2 --> DN
```

Where L = length of `coeff_mod_bit_sizes` list - 2 (special primes at start/end).

**Sources:** [Tutorial 3 - Benchmarks.ipynb

60-65](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L60-L65)

### Integer Range Constraints

All operations are performed modulo `plain_modulus`. Values outside the range [0, plain_modulus-1] wrap around:

* If `plain_modulus = 786433`, then `786434 mod 786433 = 1`
* Negative numbers represented as `plain_modulus - |x|`

**Sources:** [Tutorial 3 - Benchmarks.ipynb

513-514](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L513-L514)

---

## BFV vs CKKS Comparison

### Scheme Selection Decision Tree

```mermaid
flowchart TD

START["ApplicationRequirements?"]
BFV_PATH["Use BFV Scheme"]
CKKS_PATH["Use CKKS Scheme"]
BFV_USE["Use Cases:- Database queries- Vote counting- Exact computations- Limited depth"]
CKKS_USE["Use Cases:- Machine learning- Signal processing- Neural networks- Deep computations"]
```

### Feature Comparison Table

| Feature | BFV | CKKS |
| --- | --- | --- |
| **Data Type** | Integers | Real/Complex numbers |
| **Precision** | Exact | Approximate |
| **Encoding** | Integer modulo t | Fixed-point encoding |
| **Scaling Factor** | Not used | Required (e.g., 2^20) |
| **Rescaling** | Not applicable | Automatic with `auto_rescale` |
| **ML Suitability** | Limited | Excellent |
| **Multiplicative Depth** | Limited | Higher (with more primes) |
| **SIMD Batching** | Yes (via slots) | Yes (via slots) |
| **Tutorial Coverage** | Tutorial 0 | Tutorials 1, 2, 4 |

**Sources:** [Tutorial 0 - Getting Started.ipynb

48-49](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L48-L49)

 [Tutorial 3 - Benchmarks.ipynb

116-119](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L116-L119)

---

## Code Entity Reference

### Key Classes and Functions

```mermaid
flowchart TD

subgraph Operators ["Operators"]
end

subgraph Vector_Operations ["Vector Operations"]
end

subgraph Context_Creation ["Context Creation"]
end

CTX_FUNC["ts.context()"]
SCHEME["ts.SCHEME_TYPE.BFV"]
CTX_OBJ["TenSEALContext"]
BFV_FUNC["ts.bfv_vector()"]
BFV_CLASS["BFVVector class"]
METHODS["Methods:decrypt()size()serialize()"]
ADD["add() +"]
SUB["sub() -"]
MUL["mul() *"]
```

### Import and Usage Pattern

```
import tenseal as ts

# Context creation
context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)

# Encryption
plain_vector = [60, 66, 73, 81, 90]
encrypted_vector = ts.bfv_vector(context, plain_vector)

# Operations
result = encrypted_vector + [1, 2, 3, 4, 5]  # c2p addition
result2 = encrypted_vector * encrypted_vector  # c2c multiplication

# Decryption
decrypted = result.decrypt()
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-290](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L290)

---

## Benchmark Reference

### Context Serialization by Configuration

Tutorial 3 provides comprehensive benchmarks showing how parameter choices affect serialization sizes. Notable configurations:

**Minimal Configuration** (smallest context):

* `poly_modulus_degree=2048`, `coeff_mod_bit_sizes=[20, 20]`
* Context with all keys: 13.14 KB
* Context with no keys: 85 B

**High Depth Configuration** (maximum multiplicative depth):

* `poly_modulus_degree=8192`, `coeff_mod_bit_sizes=[40, 21, 21, 21, 21, 21, 21, 40]`
* Context with all keys: 263.54 KB
* Context with Galois keys: 86.88 MB

**Balanced Configuration** (moderate security and depth):

* `poly_modulus_degree=4096`, `coeff_mod_bit_sizes=[40, 20, 40]`
* Context with all keys: 62.54 KB
* Ciphertext size: 79.04 KB

**Sources:** [Tutorial 3 - Benchmarks.ipynb

496-542](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L496-L542)

---

## Summary

The BFV scheme in TenSEAL provides:

1. **Exact integer arithmetic** on encrypted data
2. **Three core operations:** addition, subtraction, multiplication
3. **Configurable parameters** balancing security, depth, and performance
4. **Significant performance advantage** for ciphertext-to-plaintext operations (12x faster)
5. **Compact serialization** options (85 bytes without keys to 87 MB with all keys)

**Primary use case:** Applications requiring exact integer computation with limited multiplicative depth, such as database queries or vote counting.

**Not suitable for:** Machine learning, signal processing, or applications requiring non-polynomial functions. For these use cases, see [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme).

**Sources:** [Tutorial 0 - Getting Started.ipynb

1-440](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L1-L440)

 [Tutorial 3 - Benchmarks.ipynb

1-1160](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L1-L1160)