# Security vs Performance Tradeoffs

> **Relevant source files**
> * [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [Tutorial 3 - Benchmarks.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb)
> * [Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Purpose and Scope

This page provides practical guidance for balancing security level, computational depth, precision, computation time, and communication overhead when selecting homomorphic encryption parameters for TenSEAL applications. The material covers the fundamental tradeoffs inherent in CKKS and BFV parameter selection and demonstrates how to optimize parameters for specific use cases.

For detailed explanations of individual parameters and their roles, see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters). For benchmarking methodology and measurement techniques, see [Benchmarking and Analysis](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis).

---

## The Five-Dimensional Tradeoff Space

Homomorphic encryption parameter selection involves balancing five competing dimensions. Each improvement in one dimension typically requires sacrifices in others.

```mermaid
flowchart TD

subgraph Performance_Dimensions ["Performance Dimensions"]
end

subgraph Parameter_Space ["Parameter Space"]
end

PM["poly_modulus_degree(2048, 4096, 8192, 16384)"]
CM["coeff_mod_bit_sizes(list of prime bit sizes)"]
GS["global_scale(2^20 to 2^40)"]
SEC["Security Level(bits)"]
DEPTH["Multiplicative Depth(operations)"]
PREC["Precision(fractional bits)"]
TIME["Computation Time(seconds)"]
COMM["Communication Size(bytes)"]

    PM --> SEC
    PM --> TIME
    CM --> DEPTH
    CM --> SEC
    CM --> PREC
    GS --> PREC
    PM --> COMM
    CM --> COMM
```

**Sources:** [Tutorial 3 - Benchmarks.ipynb

1-767](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L1-L767)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

428-431](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L428-L431)

---

## Security Level Constraints

The security level (in bits) depends on the relationship between `poly_modulus_degree` and the total coefficient modulus size. Microsoft SEAL enforces security bounds based on the Homomorphic Encryption Security Standard.

### Security Bounds by Polynomial Modulus Degree

| `poly_modulus_degree` | Max Total Coeff Mod Bits (128-bit security) | Max Total Coeff Mod Bits (192-bit security) | Max Total Coeff Mod Bits (256-bit security) |
| --- | --- | --- | --- |
| 2048 | ~54 | ~37 | ~29 |
| 4096 | ~109 | ~75 | ~58 |
| 8192 | ~218 | ~152 | ~121 |
| 16384 | ~438 | ~305 | ~244 |

**Key Rules:**

* **Increasing** `poly_modulus_degree` allows **larger** total coefficient modulus while maintaining security
* **Decreasing** total coefficient modulus bits **increases** security level for a given `poly_modulus_degree`
* Once `sum(coeff_mod_bit_sizes)` exceeds the bound, you must increase `poly_modulus_degree` or reduce coefficient modulus

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

428-431](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L428-L431)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

375-383](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L375-L383)

---

## Multiplicative Depth Requirements

The number of primes in `coeff_mod_bit_sizes` determines the maximum multiplicative depth. Each homomorphic multiplication consumes one level.

### Depth Calculation

```mermaid
flowchart TD

subgraph Available_Depth ["Available Depth"]
end

subgraph Coefficient_Modulus_Structure ["Coefficient Modulus Structure"]
end

FIRST["First Prime(special)"]
M1["Middle Prime 1"]
M2["Middle Prime 2"]
M3["Middle Prime 3"]
LAST["Last Prime(special)"]
D["Depth = len(middle primes)= len(coeff_mod_bit_sizes) - 2"]

    FIRST --> M1
    M1 --> M2
    M2 --> M3
    M3 --> LAST
    M1 --> D
    M2 --> D
    M3 --> D
```

**Depth Formula:**

```
multiplicative_depth = len(coeff_mod_bit_sizes) - 2
```

The first and last primes are reserved for encoding/decoding. Only middle primes contribute to computation depth.

### Common Operation Depths

| Operation | CKKS Depth | BFV Depth | Example |
| --- | --- | --- | --- |
| Ciphertext-plaintext multiplication | 0 | 0 | `enc_x * plain_weight` |
| Ciphertext-ciphertext multiplication | 1 | 1 | `enc_x * enc_x` (square) |
| Vector-matrix multiplication | 1 | 1 | `enc_x.mm(plain_matrix)` |
| Dot product (sum after mult) | 1 | 1 | `enc_x.dot(plain_vector)` |
| Convolution (im2col) | 1 | 1 | `enc_x.conv2d_im2col(kernel, windows)` |
| Polynomial evaluation (degree 3) | 2 | 2 | `enc_x.polyval([0.5, 0.197, 0, -0.004])` |

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

428-431](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L428-L431)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

80-81](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L80-L81)

---

## Precision and Scale Tradeoffs

The `global_scale` parameter controls the precision of fractional values in CKKS encryption. Higher scale provides more precision but consumes more coefficient modulus bits.

### Scale Selection Guidelines

```mermaid
flowchart TD

APP["Application Requirements"]
ML["Machine LearningModerate precision"]
FIN["FinancialHigh precision"]
STATS["StatisticsLow-moderate precision"]
S20["scale = 2^20 to 2^21~6-7 decimal digits"]
S26["scale = 2^26 to 2^30~8-9 decimal digits"]
S16["scale = 2^16 to 2^20~5-6 decimal digits"]
REQ1["Middle primes: 20-21 bits"]
REQ2["Middle primes: 26-30 bits"]
REQ3["Middle primes: 16-20 bits"]

    APP --> ML
    APP --> FIN
    APP --> STATS
    ML --> S20
    FIN --> S26
    STATS --> S16
    S20 --> REQ1
    S26 --> REQ2
    S16 --> REQ3
```

**Critical Constraint:** All middle primes in `coeff_mod_bit_sizes` should have the same bit size, matching the scale's bit size.

```
# Example: For scale = 2^26, use 26-bit middle primes
bits_scale = 26
coeff_mod_bit_sizes = [31, 26, 26, 26, 26, 26, 26, 31]
#                      ^   ^^  ^^  ^^  ^^  ^^  ^^  ^
#                      |    |   all middle primes = 26 bits
#                      |    |
#                      |    first/last can differ
```

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

392-408](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L392-L408)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

508-514](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L508-L514)

---

## Computation Time Costs

Computation time increases with both `poly_modulus_degree` and the number of coefficient modulus primes.

### Time Complexity Factors

```mermaid
flowchart TD

POLY["poly_modulus_degree(N)"]
PRIMES["Number of Primes(L)"]
NTT["NTT OperationsO(N log N)"]
MULT["Modular MultiplicationsO(L)"]
TOTAL["Total TimeO(L × N log N)"]
EX1["N=4096, L=3:~fast"]
EX2["N=8192, L=8:~2s per inference"]
EX3["N=16384, L=8:~8s per inference"]

    POLY --> NTT
    PRIMES --> MULT
    NTT --> TOTAL
    MULT --> TOTAL
    TOTAL --> EX1
    TOTAL --> EX2
    TOTAL --> EX3
```

**Empirical Performance** (from Tutorial 4 on Intel i7-3612QM @ 2.10GHz):

* **Single CNN inference:** ~2 seconds with `poly_modulus_degree=8192` and depth=6
* **Single LR training epoch:** ~160 seconds per epoch with `poly_modulus_degree=8192` and depth=6

**Optimization Strategies:**

1. **Minimize depth:** Use polynomial approximations with lower degree
2. **Reduce polynomial modulus:** Use smallest degree that satisfies security and precision needs
3. **Batch operations:** CKKS supports SIMD operations on multiple values per ciphertext

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

455-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L455-L456)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

664-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L664-L698)

---

## Communication Overhead

Serialization sizes for contexts and ciphertexts directly impact client-server deployment scenarios.

### Context Serialization Sizes

Context size depends on which keys are included and the parameters chosen:

```mermaid
flowchart TD

CTX["TenSEAL Context"]
PARAMS["Base Parameters~100 bytes"]
SK["Secret Key(symmetric only)"]
PK["Public Key(asymmetric only)"]
GK["Galois Keys(rotation operations)"]
RK["Relin Keys(multiplication)"]
SKS["~40 KB to 260 KB"]
PKS["~25 KB to 525 KB"]
GKS["~1 MB to 87 MB"]
RKS["~20 KB to 3.6 MB"]

    CTX --> PARAMS
    CTX --> SK
    CTX --> PK
    CTX --> GK
    CTX --> RK
    SK --> SKS
    PK --> PKS
    GK --> GKS
    RK --> RKS
```

**Example Sizes** (from Tutorial 3 benchmarks):

| Configuration | No Keys | Secret Key | Galois Keys | All Keys |
| --- | --- | --- | --- | --- |
| `poly_mod=4096, coeff=[40,20,40]` | 92 B | 62.6 KB | 5.48 MB | 62.6 KB + 5.48 MB + 253 KB |
| `poly_mod=8192, coeff=[40,21,21,21,21,21,21,40]` | 112 B | 263 KB | 86.9 MB | 263 KB + 86.9 MB + 3.6 MB |

**Key Observation:** Galois keys dominate serialization size. For client-server scenarios:

* Include galois keys in initial context transmission (one-time cost)
* Subsequent operations only transmit ciphertexts

**Sources:** [Tutorial 3 - Benchmarks.ipynb

130-447](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L130-L447)

### Ciphertext Serialization Sizes

Single ciphertext size depends on `poly_modulus_degree` and the current level (remaining primes):

```mermaid
flowchart TD

CT["Ciphertext Size"]
FORMULA["size ≈ 2 × N × L × 8 bytes(N=poly_mod, L=remaining primes)"]
EX1["N=4096, L=3:~200 KB"]
EX2["N=8192, L=8:~1 MB"]
EX3["After operations(L decreases):~476 KB input~70 KB output"]

    CT --> FORMULA
    FORMULA --> EX1
    FORMULA --> EX2
    FORMULA --> EX3
```

**Tutorial 4 CNN Example:**

* **Encrypted input:** ~476 KB (freshly encrypted, all levels available)
* **Encrypted output:** ~70 KB (after 6 multiplications, fewer levels remain)

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

455-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L455-L456)

---

## Use Case Parameter Selection

The following decision tree and examples demonstrate parameter selection for three common scenarios.

### Decision Tree

```mermaid
flowchart TD

START["Start: Define Requirements"]
DEPTH["RequiredMultiplicativeDepth?"]
LOW["Low Depth Scenario"]
MED["Medium Depth Scenario"]
HIGH["High Depth Scenario"]
PREC1["PrecisionRequirements?"]
PREC2["PrecisionRequirements?"]
PREC3["PrecisionRequirements?"]
CONFIG1["poly_mod=4096coeff=[40,20,40]scale=2^20"]
CONFIG2["poly_mod=4096coeff=[30,20,30]scale=2^20"]
CONFIG3["poly_mod=4096coeff=[40,20,20,20,40]scale=2^20"]
CONFIG4["poly_mod=8192coeff=[40,21,21,21,40]scale=2^21"]
CONFIG5["poly_mod=8192coeff=[31,21,21,21,21,21,21,31]scale=2^21"]
CONFIG6["poly_mod=8192coeff=[31,26,26,26,26,26,26,31]scale=2^26"]

    START --> DEPTH
    DEPTH --> LOW
    DEPTH --> MED
    DEPTH --> HIGH
    LOW --> PREC1
    MED --> PREC2
    HIGH --> PREC3
    PREC1 --> CONFIG1
    PREC1 --> CONFIG2
    PREC2 --> CONFIG3
    PREC2 --> CONFIG4
    PREC3 --> CONFIG5
    PREC3 --> CONFIG6
```

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

287-301](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L287-L301)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

507-515](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L507-L515)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

392-408](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L392-L408)

### Example 1: Logistic Regression Evaluation (Depth=1)

**Requirements:**

* Single dot product operation (depth=1)
* Moderate precision acceptable
* Minimize computation time and context size

**Selected Parameters:**

```
poly_mod_degree = 4096
coeff_mod_bit_sizes = [40, 20, 40]
global_scale = 2 ** 20
```

**Rationale:**

* Depth=1 requires only 3 primes (first + 1 middle + last)
* Small polynomial modulus minimizes computation time
* 20-bit scale provides sufficient precision for ML classification
* Total bits = 100, well under 128-bit security bound for 4096

**Performance Characteristics:**

* Context size (with galois keys): ~11.9 MB
* Single ciphertext: ~200 KB
* Evaluation time: ~1 second for 334 test samples

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

287-301](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L287-L301)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

318-327](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L318-L327)

### Example 2: Logistic Regression Training (Depth=6)

**Requirements:**

* Forward pass (depth=2 for sigmoid) + backward pass (depth=3) + updates (depth=1) = total depth ≥ 6
* Moderate precision for gradient calculations
* Regularization keeps sigmoid inputs in [-5, 5] range

**Selected Parameters:**

```
poly_mod_degree = 8192
coeff_mod_bit_sizes = [40, 21, 21, 21, 21, 21, 21, 40]
global_scale = 2 ** 21
```

**Rationale:**

* Depth=6 requires 8 primes (first + 6 middle + last)
* Total bits = 187, requires 8192 for 128-bit security
* 21-bit scale balances precision with coefficient modulus constraints
* Regularization (0.05 factor) keeps values in sigmoid approximation range

**Performance Characteristics:**

* Context size (with galois keys): ~86.9 MB
* Training time: ~160 seconds per epoch (780 training samples)
* Decryption + re-encryption between epochs: ~26 seconds

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

507-515](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L507-L515)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

530-536](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L530-L536)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

664-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L664-L698)

### Example 3: CNN Inference (Depth=6, High Precision)

**Requirements:**

* Conv layer (depth=2) + square (depth=1) + FC1 (depth=1) + square (depth=1) + FC2 (depth=1) = total depth 6
* High precision to maintain accuracy through multiple layers
* Large output values require more integer bits

**Selected Parameters:**

```
bits_scale = 26
poly_modulus_degree = 8192
coeff_mod_bit_sizes = [31, 26, 26, 26, 26, 26, 26, 31]
global_scale = pow(2, bits_scale)
```

**Rationale:**

* 26-bit scale provides ~8 decimal digits of precision
* First/last primes at 31 bits allow 5 bits (31-26) for integer part
* Total bits = 218, at the maximum for 8192 with 128-bit security
* Higher scale prevents precision loss across 6 multiplications

**Performance Characteristics:**

* Context size (with galois keys): ~86.9 MB
* Encrypted input size: ~476 KB
* Encrypted output size: ~70 KB
* Inference time: ~2 seconds per sample
* Accuracy: 97% (matching plain model)

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

375-408](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L375-L408)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

455-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L455-L456)

---

## Parameter Selection Workflow

```mermaid
flowchart TD

START[""]
DEPTH["Count multiplicationsin your computation"]
PRIMES[""]
SCALE[""]
MIDDLE[""]
TOTAL[""]
CHECK["Total bits withinsecurity bound?"]
INCREASE["Increase poly_modulus_degree"]
VALID[""]
TEST[""]
REFINE["Meets performancerequirements?"]
ADJUST["Adjust scale or depth"]
FINAL["Final Parameters"]

    START --> DEPTH
    DEPTH --> PRIMES
    PRIMES --> SCALE
    SCALE --> MIDDLE
    MIDDLE --> TOTAL
    TOTAL --> CHECK
    CHECK --> INCREASE
    CHECK --> VALID
    INCREASE --> TOTAL
    VALID --> TEST
    TEST --> REFINE
    REFINE --> ADJUST
    REFINE --> FINAL
    ADJUST --> SCALE
```

**Concrete Steps:**

1. **Count multiplicative depth:**

* Trace through your algorithm
* Count ciphertext-ciphertext multiplications
* Add 1 for each polynomial evaluation of degree d
2. **Determine prime count:**

```
num_primes = multiplicative_depth + 2
```
3. **Choose initial scale:**

* Start with 2^20 for moderate precision
* Increase to 2^26 or higher for critical precision needs
4. **Set coefficient modulus:**

```
middle_size = int(math.log2(scale))
coeff_mod_bit_sizes = [40] + [middle_size] * depth + [40]
```
5. **Check security bound:**

* Calculate `sum(coeff_mod_bit_sizes)`
* Verify against table in Security Level Constraints section
* If exceeded, increase `poly_modulus_degree`
6. **Set first/last primes:**

* Reserve extra bits for integer part if needed
* Typical: 31-40 bits for first/last primes
7. **Benchmark:**

* Measure serialization sizes
* Test computation time
* Verify precision on sample data

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

428-431](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L428-L431)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

375-383](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L375-L383)

---

## Common Pitfalls and Solutions

### Pitfall 1: Insufficient Coefficient Modulus for Depth

**Symptom:** Runtime error during multiplication: "noise budget exhausted"

**Cause:** Not enough coefficient modulus primes for the required depth

**Solution:**

```
# Wrong: Only 3 primes for depth-4 operation
coeff_mod_bit_sizes = [40, 20, 40]  # depth = 1

# Correct: 6 primes for depth-4 operation
coeff_mod_bit_sizes = [40, 20, 20, 20, 20, 40]  # depth = 4
```

### Pitfall 2: Scale Mismatch with Middle Primes

**Symptom:** Poor precision or unexpected errors during rescaling

**Cause:** Middle prime bit sizes don't match scale bit size

**Solution:**

```
# Wrong: scale=2^26 but middle primes are 21 bits
scale = 2 ** 26
coeff_mod_bit_sizes = [40, 21, 21, 21, 40]

# Correct: scale and middle primes both use 26 bits
scale = 2 ** 26
coeff_mod_bit_sizes = [40, 26, 26, 26, 40]
```

### Pitfall 3: Exceeding Security Bounds

**Symptom:** Security warning or error during context creation

**Cause:** Total coefficient modulus bits too large for polynomial modulus degree

**Solution:**

```
# Wrong: 187 total bits exceeds 109-bit bound for poly_mod=4096
poly_modulus_degree = 4096
coeff_mod_bit_sizes = [40, 21, 21, 21, 21, 21, 21, 40]  # sum = 187

# Correct: Use poly_mod=8192 for 187 total bits
poly_modulus_degree = 8192
coeff_mod_bit_sizes = [40, 21, 21, 21, 21, 21, 21, 40]  # sum = 187
```

### Pitfall 4: Ignoring Integer Part Capacity

**Symptom:** Overflow in final results, especially for activation functions

**Cause:** Insufficient bits in last prime for integer part

**Solution:**

```
# Wrong: Last prime only has 1 bit for integer (26-25=1)
coeff_mod_bit_sizes = [31, 26, 26, 26, 26, 26, 26, 26]

# Correct: Last prime has 5 bits for integer (31-26=5)
coeff_mod_bit_sizes = [31, 26, 26, 26, 26, 26, 26, 31]
```

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

428-431](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L428-L431)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

375-383](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L375-L383)

---

## Summary Table: Common Configurations

| Use Case | Depth | Precision | `poly_mod` | `coeff_mod_bit_sizes` | `scale` | Context Size | Perf Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Simple Evaluation | 1 | Low | 4096 | `[40,20,40]` | 2^20 | ~12 MB | Fast, minimal overhead |
| ML Evaluation | 1-2 | Medium | 4096 | `[40,21,21,40]` | 2^21 | ~22 MB | Good for inference |
| ML Training | 5-6 | Medium | 8192 | `[40,21,21,21,21,21,21,40]` | 2^21 | ~87 MB | Slow, high memory |
| CNN Inference | 6 | High | 8192 | `[31,26,26,26,26,26,26,31]` | 2^26 | ~87 MB | ~2s per sample |
| Deep Network | 10+ | High | 16384 | `[40,30,30,...,30,40]` | 2^30 | ~350+ MB | Very slow |

**Key Takeaways:**

1. **Evaluation-only** use cases can use smaller parameters (depth=1-2)
2. **Training** requires significantly more depth and larger parameters
3. **CNN/deep networks** need high precision (scale ≥ 2^26) to prevent accuracy loss
4. **Galois keys** dominate context size; consider caching them client-side
5. **Test empirically** - theoretical depth may differ from practical requirements

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

287-301](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L287-L301)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

507-515](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L507-L515)

 [Tutorial 3 - Benchmarks.ipynb

130-447](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L130-L447)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

392-408](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L392-L408)