# Number Theoretic Transform (NTT)

> **Relevant source files**
> * [algorithms/bfv/ntt.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py)

## Purpose and Scope

This document describes the Number Theoretic Transform (NTT) implementation in the BFV scheme, which provides efficient polynomial multiplication with O(n log n) complexity instead of O(n²). The NTT is a discrete Fourier transform variant that operates over finite fields, enabling fast convolution of polynomials under modular arithmetic.

For information about how the NTT is used within polynomial operations, see [Polynomial Arithmetic (Poly Class)](/pfsongzw/HE/2.3.1-polynomial-arithmetic-(poly-class)). For details on the parameter generation and root of unity computation that supports NTT, see [Helper Utilities](/pfsongzw/HE/2.3.3-helper-utilities).

**Sources:** [algorithms/bfv/ntt.py L1-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L1-L68)

---

## Overview

The NTT module provides two core functions that transform polynomials between the coefficient domain and the NTT domain. In the NTT domain, polynomial multiplication becomes element-wise multiplication, dramatically reducing computational complexity. This optimization is critical for the performance of homomorphic encryption operations in BFV, where polynomial multiplications occur frequently.

### NTT Domain Transformation

```mermaid
flowchart TD

A["Polynomial A(x)Coefficients: [a₀, a₁, ..., aₙ₋₁]"]
B["Polynomial B(x)Coefficients: [b₀, b₁, ..., bₙ₋₁]"]
C["Result C(x)O(n²) multiplication"]
A_NTT["NTT(A)[â₀, â₁, ..., âₙ₋₁]"]
B_NTT["NTT(B)[b̂₀, b̂₁, ..., b̂ₙ₋₁]"]
C_NTT["Pointwise multiply[ĉᵢ = âᵢ × b̂ᵢ]O(n) operation"]
subgraph NTT_Domain ["NTT Domain"]
    A_NTT
    B_NTT
    C_NTT
end

subgraph Coefficient_Domain ["Coefficient Domain"]
    A
    B
    C
    A -->|NTT transformO(n log n)| A
    B -->|NTT transformO(n log n)| B
end
```

**Sources:** [algorithms/bfv/ntt.py L1-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L1-L68)

---

## Function Signatures

The module provides two main functions:

| Function | Purpose | Input | Output |
| --- | --- | --- | --- |
| `NTT(A, W_table, q)` | Forward transform | Standard order coefficients | Bit-reversed NTT values |
| `INTT(A, W_table, q)` | Inverse transform | Bit-reversed NTT values | Standard order coefficients |

### Parameters

* **A**: List of polynomial coefficients (or NTT values for INTT)
* **W_table**: Pre-computed powers of the nth root of unity (ψ or ψ⁻¹)
* **q**: The modulus for all operations

**Sources:** [algorithms/bfv/ntt.py L13-L39](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L13-L39)

 [algorithms/bfv/ntt.py L39-L66](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L39-L66)

---

## Forward NTT Algorithm

The `NTT` function transforms a polynomial from coefficient representation to NTT representation using an iterative butterfly algorithm.

### Algorithm Structure

```mermaid
flowchart TD

Input["Input: A (coefficients)W_table (root powers)q (modulus)"]
Copy["Copy A to B[ntt.py:16]"]
ComputeV["v = log₂(n)[ntt.py:18]"]
OuterLoop["for i in range(v)Iteration levels"]
MiddleLoop["for j in range(2^i)Butterfly groups"]
InnerLoop["for k in range(2^(v-i-1))Butterflies per group"]
ComputeIndices["Compute indices:s = j × 2^(v-i) + kt = s + 2^(v-i-1)[ntt.py:23-24]"]
LookupRoot["w = W_table[(2^i) × k][ntt.py:27]"]
Butterfly["Butterfly operation:B[s] = (B[s] + B[t]) mod qB[t] = ((B[s] - B[t]) × w) mod q[ntt.py:32-33]"]
BitReverse["B = indexReverse(B, v)[ntt.py:35]"]
Output["Output: B (NTT values)"]

    Input --> Copy
    Copy --> ComputeV
    BitReverse --> Output

    ComputeV --> OuterLoop
    Butterfly --> BitReverse
subgraph Triple_Nested_Loop ["Triple Nested Loop"]
    OuterLoop
    MiddleLoop
    InnerLoop
    ComputeIndices
    LookupRoot
    Butterfly
    OuterLoop --> MiddleLoop
    MiddleLoop --> InnerLoop
    InnerLoop --> ComputeIndices
    ComputeIndices --> LookupRoot
    LookupRoot --> Butterfly
end
```

### Butterfly Operation Detail

The core computation at each butterfly stage [algorithms/bfv/ntt.py L29-L33](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L29-L33)

:

1. Store temporary values: `as_temp = B[s]`, `at_temp = B[t]`
2. Update `B[s]`: `(as_temp + at_temp) % q`
3. Update `B[t]`: `((as_temp - at_temp) * w) % q`

This operation combines two elements using a twiddle factor `w`, which is a power of the root of unity.

**Sources:** [algorithms/bfv/ntt.py L13-L37](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L13-L37)

---

## Inverse NTT Algorithm

The `INTT` function reverses the NTT transformation, converting from NTT domain back to coefficient domain. The algorithm is nearly identical to forward NTT, with a critical normalization step at the end.

### Key Differences from Forward NTT

```mermaid
flowchart TD

INV_Input["NTT values"]
INV_Butterfly["Butterfly operationswith W_table (ψ^(-k))"]
INV_BitRev["Bit reversal"]
INV_Normalize["Normalize by n⁻¹ mod q[ntt.py:62-64]"]
INV_Output["Coefficients"]
FWD_Input["Input coefficients"]
FWD_Butterfly["Butterfly operationswith W_table (ψ^k)"]
FWD_BitRev["Bit reversal"]
FWD_Output["NTT values"]
subgraph Inverse_NTT ["Inverse NTT"]
    INV_Output
end

subgraph Forward_NTT ["Forward NTT"]
    INV_Input
    INV_Butterfly
    INV_BitRev
    INV_Normalize
    FWD_Input
    FWD_Butterfly
    FWD_BitRev
    FWD_Output
end
```

### Normalization Step

After the butterfly operations and bit reversal, INTT requires division by n (the polynomial degree) to complete the inverse transform [algorithms/bfv/ntt.py L62-L64](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L62-L64)

:

```
n_inv = modinv(n, q)
for i in range(n):
    B[i] = (B[i] * n_inv) % q
```

This normalization ensures that `INTT(NTT(A)) = A`, making NTT and INTT truly inverse operations.

**Sources:** [algorithms/bfv/ntt.py L39-L66](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L39-L66)

---

## Butterfly Algorithm Structure

The NTT implementation uses an iterative Cooley-Tukey butterfly algorithm with three nested loops.

### Loop Structure and Indices

| Loop Variable | Range | Purpose |
| --- | --- | --- |
| `i` | `0` to `v-1` | Iteration level (v = log₂(n)) |
| `j` | `0` to `2^i - 1` | Butterfly group index |
| `k` | `0` to `2^(v-i-1) - 1` | Butterfly within group |

### Index Computation

For each butterfly operation [algorithms/bfv/ntt.py L23-L24](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L23-L24)

:

* `s = j * 2^(v-i) + k`: First element index
* `t = s + 2^(v-i-1)`: Second element index (paired with s)

The twiddle factor index: `(2^i) * k`

### Butterfly Pattern Example (n=8)

```mermaid
flowchart TD

B0_0["Indices (0,4)w = W_table[0]"]
B0_1["Indices (1,5)w = W_table[0]"]
B0_2["Indices (2,6)w = W_table[0]"]
B0_3["Indices (3,7)w = W_table[0]"]
B1_0["Indices (0,2)w = W_table[0]"]
B1_1["Indices (1,3)w = W_table[0]"]
B1_2["Indices (4,6)w = W_table[2]"]
B1_3["Indices (5,7)w = W_table[2]"]
B2_0["Indices (0,1)w = W_table[0]"]
B2_1["Indices (2,3)w = W_table[4]"]
B2_2["Indices (4,5)w = W_table[0]"]
B2_3["Indices (6,7)w = W_table[4]"]
subgraph Stage_2_i2_4_butterflies ["Stage 2: i=2, 4 butterflies"]
    B2_0
    B2_1
    B2_2
    B2_3
end

subgraph Stage_1_i1_4_butterflies ["Stage 1: i=1, 4 butterflies"]
    B1_0
    B1_1
    B1_2
    B1_3
end

subgraph Stage_0_i0_4_butterflies ["Stage 0: i=0, 4 butterflies"]
    B0_0
    B0_1
    B0_2
    B0_3
end
```

**Sources:** [algorithms/bfv/ntt.py L20-L33](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L20-L33)

---

## Bit-Reversal Permutation

Both NTT and INTT apply bit-reversal permutation after butterfly operations using `indexReverse(B, v)` [algorithms/bfv/ntt.py

35](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L35-L35)

 [algorithms/bfv/ntt.py

60](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L60-L60)

 This function is imported from the `helper` module.

### Purpose

The iterative butterfly algorithm processes elements in a specific order that results in bit-reversed output. The final permutation reorders elements to standard sequential order.

### Bit-Reversal Example (n=8, v=3)

| Original Index | Binary | Reversed Binary | New Index |
| --- | --- | --- | --- |
| 0 | 000 | 000 | 0 |
| 1 | 001 | 100 | 4 |
| 2 | 010 | 010 | 2 |
| 3 | 011 | 110 | 6 |
| 4 | 100 | 001 | 1 |
| 5 | 101 | 101 | 5 |
| 6 | 110 | 011 | 3 |
| 7 | 111 | 111 | 7 |

**Sources:** [algorithms/bfv/ntt.py

35](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L35-L35)

 [algorithms/bfv/ntt.py

60](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L60-L60)

---

## Integration with Poly Class

The NTT functions are called by the `Poly` class to enable efficient polynomial multiplication.

```mermaid
flowchart TD

PolyMul["poly_mul_ntt() method"]
ToNTT["to_ntt() method"]
FromNTT["from_ntt() method"]
NTTFunc["NTT(A, W_table, q)"]
INTTFunc["INTT(A, W_table, q)"]
IndexRev["indexReverse(B, v)"]
ModInv["modinv(n, q)"]
ParamGen["Parameter generation:q, psi, psiv, w, wv"]
HomOps["Homomorphic operations:multiplication, relinearization"]

    ToNTT -->|calls| NTTFunc
    FromNTT -->|calls| INTTFunc
    NTTFunc -->|uses| IndexRev
    INTTFunc -->|uses| IndexRev
    INTTFunc -->|uses| ModInv
    HomOps -->|triggers| PolyMul
    ParamGen -->|provides| NTTFunc
    ParamGen -->|provides| INTTFunc
subgraph BFV_Core_BFVpy ["BFV Core [BFV.py]"]
    ParamGen
    HomOps
end

subgraph Helper_Module_helperpy ["Helper Module [helper.py]"]
    IndexRev
    ModInv
end

subgraph NTT_Module_nttpy ["NTT Module [ntt.py]"]
    NTTFunc
    INTTFunc
end

subgraph Poly_Class_polypy ["Poly Class [poly.py]"]
    PolyMul
    ToNTT
    FromNTT
    PolyMul -->|uses| ToNTT
    PolyMul -->|uses| FromNTT
end
```

### Parameter Flow

1. **Parameter Generation**: The BFV core generates `w` (forward root) and `wv` (inverse root) along with pre-computed power tables
2. **Poly Initialization**: Each `Poly` object stores references to W_table and modulus q
3. **NTT Calls**: When polynomial multiplication is needed, `Poly` calls `NTT()` with the stored parameters
4. **Domain Conversion**: `to_ntt()` and `from_ntt()` methods manage transformations between domains

**Sources:** [algorithms/bfv/ntt.py L1-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L1-L68)

---

## Pre-computed Root Tables

The NTT functions accept a `W_table` parameter containing pre-computed powers of the root of unity. This optimization avoids repeated modular exponentiation during butterfly operations.

### Table Structure

For forward NTT:

* `W_table[k]` = ψ^k mod q, where ψ is the 2n-th root of unity

For inverse NTT:

* `W_table[k]` = ψ^(-k) mod q, where ψ^(-1) is the multiplicative inverse of ψ

### Table Lookup Pattern

During butterfly operations [algorithms/bfv/ntt.py

27](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L27-L27)

 [algorithms/bfv/ntt.py

52](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L52-L52)

:

```
w = W_table[((2 ** i) * k)]
```

The index `(2^i) * k` selects the appropriate twiddle factor based on:

* Current iteration level `i`
* Butterfly position within group `k`

**Sources:** [algorithms/bfv/ntt.py L13-L66](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L13-L66)

---

## Computational Complexity

The NTT algorithm structure provides the following complexity characteristics:

| Operation | Complexity | Notes |
| --- | --- | --- |
| Forward NTT | O(n log n) | v iterations, each with O(n) butterflies |
| Inverse NTT | O(n log n) | Same structure + O(n) normalization |
| Bit-reversal | O(n) | Single pass permutation |
| Total per transform | O(n log n) | Dominates overall complexity |

### Multiplication Comparison

| Method | Complexity | Implementation |
| --- | --- | --- |
| Coefficient domain multiplication | O(n²) | Direct convolution |
| NTT-based multiplication | O(n log n) | 2 × NTT + O(n) pointwise + INTT |

For large polynomial degrees (n ≥ 1024, typical in BFV), NTT provides substantial speedup.

**Sources:** [algorithms/bfv/ntt.py L1-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L1-L68)

---

## Usage Pattern

[ERROR_PROCESSING_ELEMENT: PRE]

**Sources:** [algorithms/bfv/ntt.py L1-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L1-L68)

---

## Summary

The NTT module provides efficient polynomial multiplication for BFV through:

1. **Fast Transform**: O(n log n) butterfly algorithm for forward and inverse transforms
2. **Modular Arithmetic**: All operations performed under modulus q
3. **Pre-computed Tables**: W_table eliminates repeated root of unity calculations
4. **Bit-reversal**: Permutation ensures correct output ordering
5. **Normalization**: INTT includes division by n to ensure perfect reconstruction

The implementation transforms the most expensive BFV operation (polynomial multiplication) from O(n²) to O(n log n), making homomorphic encryption practical for reasonable polynomial degrees.

**Sources:** [algorithms/bfv/ntt.py L1-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L1-L68)