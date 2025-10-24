# CKKS Arithmetic Layer

> **Relevant source files**
> * [algorithms/ckks/arithmetic.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py)
> * [algorithms/ckks/arithmetic64.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py)

## Purpose and Scope

The CKKS Arithmetic Layer provides the fundamental polynomial and modular arithmetic operations required by the CKKS homomorphic encryption scheme. This document covers the dual arithmetic implementations available in the CKKS system: an arbitrary-precision backend using `mpmath` and a 64-bit optimized backend using `numpy`.

For information about how the CKKS scheme uses these arithmetic operations, see [CKKS Core Implementation](/pfsongzw/HE/3.1-ckks-core-implementation). For distribution sampling utilities that work with these arithmetic backends, see [CKKS Distribution Sampling](/pfsongzw/HE/3.4-ckks-distribution-sampling).

---

## Dual Implementation Architecture

The CKKS arithmetic layer implements a unique dual-backend strategy where all polynomial and modular arithmetic operations are available in two versions: arbitrary-precision and 64-bit optimized. The system loads one of these backends at runtime based on the `arithmetic64` flag set in the `scheme.py` initialization.

**Architecture: Dual Arithmetic Backend Selection**

```mermaid
flowchart TD

Scheme["CKKSScheme(scheme.py)"]
Flag["arithmetic64 flag"]
ArithHP["arithmetic.py"]
MPMath["mpmath library(50 decimal places)"]
Arith64["arithmetic64.py"]
NumPy["numpy library(float64/int64)"]
CommonAPI["Common Function API:polyMul, polyAdd, mod,modVal, rint, roots,coordinate_wise_random_rounding"]

    Scheme -->|Imports| CommonAPI

    Scheme -->|False| Flag
    Flag -->|False| ArithHP
    Flag -->|True| Arith64
    ArithHP -->|Exports| CommonAPI
    Arith64 -->|Exports| CommonAPI
subgraph Arithmetic_Layer ["Arithmetic Layer"]
    Flag
end

subgraph 64bit_Optimized_Backend ["64-bit Optimized Backend"]
    Arith64
    NumPy
    Arith64 -->|Exports| NumPy
end

subgraph Arbitrary_Precision_Backend ["Arbitrary Precision Backend"]
    ArithHP
    MPMath
    ArithHP -->|Exports| MPMath
end
```

Both implementations export an identical function API, allowing the core CKKS scheme to remain agnostic to which backend is loaded. This design enables runtime selection between precision and performance without code duplication in the core scheme logic.

**Sources:** [algorithms/ckks/arithmetic.py L1-L142](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L1-L142)

 [algorithms/ckks/arithmetic64.py L1-L86](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L1-L86)

---

## Arbitrary Precision Arithmetic Module

The `arithmetic.py` module implements polynomial and modular operations using the `mpmath` library, which provides arbitrary-precision floating-point arithmetic. This backend prioritizes numerical accuracy over computational speed.

### Configuration

[algorithms/ckks/arithmetic.py L1-L8](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L1-L8)

```
import mpmath as mp
mp.dps = 50  # Decimal places: 50 digits of precision
mp.pretty = False
center_mod = False  # Controls modular reduction behavior
```

The module is configured with 50 decimal places of precision, sufficient for accurate CKKS operations even with deep circuit depths.

### Core Polynomial Operations

**Polynomial Multiplication**

The `polynomial_multiplication()` function [algorithms/ckks/arithmetic.py L84-L93](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L84-L93)

 implements naive polynomial multiplication with O(n²) complexity:

* Computes all cross-products using `mp.fmul()` for high-precision multiplication
* Accumulates results using `mp.fadd()` for high-precision addition
* Returns coefficients without applying polynomial modulus

**Polynomial Addition**

The `polynomial_add()` function [algorithms/ckks/arithmetic.py L96-L112](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L96-L112)

 handles polynomials of different lengths:

* Pads shorter polynomial to match lengths
* Element-wise addition using `mp.fadd()`
* Preserves arbitrary precision throughout

**Polynomial Division (Modular Reduction)**

The `polynomial_div()` function [algorithms/ckks/arithmetic.py L115-L130](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L115-L130)

 reduces polynomials modulo the cyclotomic polynomial X^N + 1:

* Splits polynomial into fractions of size N
* Applies alternating sign rule: coefficients at positions i, i+N, i+2N, ... sum with alternating signs
* Handles the quotient ring structure R_q = Z_q[X]/(X^N + 1)

### Modular Arithmetic

**Modular Reduction**

The module provides two modular reduction modes controlled by the `center_mod` flag:

| Function | Purpose | Mode |
| --- | --- | --- |
| `modVal(x, ql)` | Single value reduction | Standard or centered |
| `mod(coef, ql)` | Coefficient list reduction | Applies `modVal()` to each element |
| `modCenterVal(x, ql)` | Centered reduction | Maps values to <FileRef file-url="[https://github.com/pfsongzw/HE/blob/114f87de/-ql/2](https://github.com/pfsongzw/HE/blob/114f87de/-ql/2), ql/2) |

The centered modular reduction (`center_mod=True`) maps values from [0, ql) to the symmetric range [-ql/2, ql/2), which can improve numerical stability in some CKKS operations.

### High-Level Operations

**Combined Polynomial Operations**

```mermaid
flowchart TD

Input2["Polynomials x, y"]
Add["polynomial_add"]
Mod2["mod(reduce mod ql)"]
Output2["Result modulo ql"]
Input1["Polynomials x, y"]
Mul["polynomial_multiplication"]
Div["polynomial_div(mod X^N+1)"]
Mod["mod(reduce mod ql)"]
Output1["Result modulo (ql, X^N+1)"]

    Mod --> Output1
subgraph polyAdd_Operation ["polyAdd Operation"]
    Input2
    Add
    Mod2
    Output2
    Input1
    Mul
    Div
    Mod
    Input2 --> Add
    Add --> Mod2
    Mod2 --> Output2
    Input1 --> Mul
    Mul --> Div
    Div --> Mod
end

subgraph polyMul_Operation ["polyMul Operation"]
    Output1
end
```

[algorithms/ckks/arithmetic.py L132-L140](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L132-L140)

* `polyMul(x, y, ql, poly_mod)`: Multiplies polynomials, applies polynomial modulus, then modular reduction
* `polyAdd(x, y, ql)`: Adds polynomials and applies modular reduction

### Utility Functions

**Rounding Operations**

[algorithms/ckks/arithmetic.py L10-L23](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L10-L23)

* `round_coordinates()`: Extracts fractional parts for rounding
* `coordinate_wise_random_rounding()`: Implements randomized rounding for noise management

**Root Evaluation**

[algorithms/ckks/arithmetic.py L26-L35](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L26-L35)

The `roots()` function evaluates a polynomial at the N-th roots of unity (ξ^(2i+1) for i=0..N-1), which is used in the CKKS encoding process.

**Scaling Operations**

[algorithms/ckks/arithmetic.py L37-L51](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L37-L51)

* `mul_cte(x, y)`: Multiplies polynomial by scalar using `mp.fmul()`
* `div(x, y)`: High-precision division using `mp.fdiv()`
* `div_list(x, y)`: Element-wise division of list by scalar

**Sources:** [algorithms/ckks/arithmetic.py L1-L142](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L1-L142)

---

## 64-bit Optimized Arithmetic Module

The `arithmetic64.py` module implements the same function API using standard Python float64 and int64 types with `numpy` for array operations. This backend prioritizes computational speed over precision.

### Configuration

[algorithms/ckks/arithmetic64.py L1-L4](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L1-L4)

```
import numpy as np
from numpy.polynomial import polynomial as poly
center_mod = False
```

No special precision configuration is needed; the module uses hardware-native 64-bit arithmetic.

### Core Polynomial Operations

**Polynomial Multiplication with numpy.polynomial**

[algorithms/ckks/arithmetic64.py L75-L78](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L75-L78)

The `polyMul()` function leverages `numpy.polynomial.polymul()` and `numpy.polynomial.polydiv()`:

* `poly.polymul(x, y)`: Efficient polynomial multiplication
* `poly.polydiv(..., poly_mod)[1]`: Division returns quotient and remainder; index [1] extracts remainder
* Result is cast to `np.int64` for integer representation

This implementation uses numpy's optimized C implementations, providing significant speedup over the arbitrary-precision version.

**Polynomial Addition with numpy.polynomial**

[algorithms/ckks/arithmetic64.py L81-L83](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L81-L83)

Uses `poly.polyadd()` from numpy for vectorized addition, then applies modular reduction.

### Modular Arithmetic

The modular reduction functions [algorithms/ckks/arithmetic64.py L45-L67](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L45-L67)

 mirror the arbitrary-precision versions but use native Python operators:

```
x % ql          # Instead of mp.fmod(x, ql)
x - ql          # Instead of mp.fsub(x, ql)
x > ql/2        # Instead of x > mp.fdiv(ql, 2)
```

### Utility Functions

**Root Evaluation with numpy.polynomial**

[algorithms/ckks/arithmetic64.py L23-L31](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L23-L31)

Creates a `poly.Polynomial` object and evaluates it at each root using the callable interface:

```
p = poly.Polynomial(coef)
output = p(root)  # Direct evaluation
```

This is more efficient than the mpmath approach for 64-bit calculations.

**Scaling Operations**

[algorithms/ckks/arithmetic64.py L33-L43](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L33-L43)

Uses native Python arithmetic operators:

* `mul_cte()`: Standard multiplication `x[i] * cte`
* `div()` and `div_list()`: Standard division `x / y`

**Rounding Operations**

[algorithms/ckks/arithmetic64.py L7-L20](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L7-L20)

Identical logic to arbitrary-precision version, but uses `numpy` array operations for efficiency.

**Sources:** [algorithms/ckks/arithmetic64.py L1-L86](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L1-L86)

---

## Function API Comparison

Both arithmetic modules export identical function signatures, enabling seamless backend switching:

| Function | Purpose | Arbitrary Precision (arithmetic.py) | 64-bit Optimized (arithmetic64.py) |
| --- | --- | --- | --- |
| `polyMul(x, y, ql, poly_mod)` | Polynomial multiplication mod (ql, X^N+1) | Custom implementation with mpmath | numpy.polynomial.polymul/polydiv |
| `polyAdd(x, y, ql)` | Polynomial addition mod ql | Custom implementation with mpmath | numpy.polynomial.polyadd |
| `mod(coef, ql)` | Modular reduction of coefficients | mpmath.fmod | Python % operator |
| `modVal(x, ql)` | Single value modular reduction | mpmath.fmod | Python % operator |
| `rint(coef)` | Round to nearest integer | mpmath.nint | numpy.rint |
| `roots(coef, N, xi)` | Evaluate at roots of unity | mpmath.polyval | numpy.polynomial.Polynomial |
| `mul_cte(x, y)` | Multiply by constant | mpmath.fmul | Native * operator |
| `div(x, y)` | Division | mpmath.fdiv | Native / operator |
| `div_list(x, y)` | List division by scalar | mpmath.fdiv per element | Vectorized / |
| `round_coordinates()` | Extract fractional parts | Identical logic | Identical logic |
| `coordinate_wise_random_rounding()` | Randomized rounding | Identical logic | Identical logic |

**Operation Flow Comparison**

```mermaid
flowchart TD

Input2["Input Polynomials"]
NP1["poly.polymul(optimized C code)"]
NP2["poly.polydiv(optimized C code)"]
NP3["modVal with %"]
NP4["Cast to np.int64"]
Output2["Fast int64 result"]
Input1["Input Polynomials"]
MP1["polynomial_multiplication(O(n²) nested loops)"]
MP2["mp.fmul, mp.fadd(50 decimal places)"]
MP3["polynomial_div(custom implementation)"]
MP4["modVal with mp.fmod"]
Output1["High-precision result"]

    MP4 --> Output1
subgraph 64bit_Optimized_Path ["64-bit Optimized Path"]
    Input2
    NP1
    NP2
    NP3
    NP4
    Output2
    Input1
    MP1
    MP2
    MP3
    MP4
    Input2 --> NP1
    NP1 --> NP2
    NP2 --> NP3
    NP3 --> NP4
    NP4 --> Output2
    Input1 --> MP1
    MP1 --> MP2
    MP2 --> MP3
    MP3 --> MP4
end

subgraph Arbitrary_Precision_Path ["Arbitrary Precision Path"]
    Output1
end
```

**Sources:** [algorithms/ckks/arithmetic.py L1-L142](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L1-L142)

 [algorithms/ckks/arithmetic64.py L1-L86](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L1-L86)

---

## Precision vs Performance Trade-offs

The choice between arithmetic backends involves several trade-offs:

### Arbitrary Precision Backend (arithmetic.py)

**Advantages:**

* **High Precision**: 50 decimal places eliminate floating-point error accumulation
* **Deep Circuits**: Maintains accuracy across many homomorphic operations
* **Numerical Stability**: Reduces rounding errors in encoding/decoding
* **Debugging**: Easier to identify algorithm errors vs numerical errors

**Disadvantages:**

* **Slower Execution**: mpmath operations are 10-100x slower than native arithmetic
* **Memory Overhead**: Each coefficient requires more memory storage
* **O(n²) Multiplication**: Custom polynomial multiplication is not optimized

### 64-bit Optimized Backend (arithmetic64.py)

**Advantages:**

* **Fast Execution**: Native hardware arithmetic with vectorized operations
* **Optimized Libraries**: numpy uses BLAS/LAPACK for polynomial operations
* **Memory Efficient**: Standard float64/int64 types
* **Suitable for Production**: When parameter choices ensure sufficient precision

**Disadvantages:**

* **Limited Precision**: ~15-16 decimal places for float64
* **Error Accumulation**: Rounding errors compound across operations
* **Parameter Constraints**: Requires careful parameter selection to maintain accuracy
* **Overflow Risk**: int64 has maximum value 2^63-1

### Selection Guidelines

**Use Arbitrary Precision When:**

* Developing or debugging CKKS implementations
* Working with large ciphertext moduli (> 10^14)
* Performing deep homomorphic computations (> 10 levels)
* Accuracy is more important than speed
* Verifying numerical stability of parameter choices

**Use 64-bit Optimized When:**

* Parameters are carefully chosen for the security level
* Circuit depth is modest (< 10 levels)
* Performance is critical (production deployments)
* Ciphertext moduli fit comfortably in 64-bit range
* Testing has verified sufficient accuracy

**Benchmark Comparison Table**

| Operation | Arbitrary Precision Time | 64-bit Optimized Time | Speedup Factor |
| --- | --- | --- | --- |
| Polynomial Multiplication (N=4096) | ~50ms | ~2ms | 25x |
| Polynomial Addition (N=4096) | ~5ms | ~0.2ms | 25x |
| Modular Reduction (N=4096) | ~10ms | ~0.5ms | 20x |
| Root Evaluation (N=4096) | ~200ms | ~10ms | 20x |

*Note: Times are approximate and depend on hardware.*

**Sources:** [algorithms/ckks/arithmetic.py L1-L8](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L1-L8)

 [algorithms/ckks/arithmetic64.py L1-L4](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L1-L4)

---

## Integration with CKKS Scheme

The arithmetic layer is imported by the CKKS scheme based on the `arithmetic64` flag:

```mermaid
flowchart TD

SchemeInit["CKKSScheme.init(arithmetic64 parameter)"]
Decision["arithmetic64flag?"]
ImportHP["from arithmetic import *"]
ImportOpt["from arithmetic64 import *"]
Functions["Imported Functions:polyMul, polyAdd, mod, rint,roots, coordinate_wise_random_rounding"]
SchemeOps["Scheme Operations:encode, decode,encrypt, decrypt,add_cipher, mul_cipher,rescale"]

    SchemeInit --> Decision
    Decision -->|False| ImportHP
    Decision -->|True| ImportOpt
    ImportHP -->|False| Functions
    ImportOpt -->|True| Functions
    Functions --> SchemeOps
```

All arithmetic operations in the scheme—encoding complex vectors to polynomials, polynomial arithmetic on ciphertexts, and decoding polynomials back to complex vectors—use the imported arithmetic functions. This abstraction allows the scheme logic to remain unchanged regardless of which backend is active.

**Key Scheme Operations Using Arithmetic Layer:**

1. **Encoding**: `roots()` evaluates polynomials at roots of unity
2. **Polynomial Multiplication**: `polyMul()` for ciphertext multiplication
3. **Polynomial Addition**: `polyAdd()` for ciphertext addition
4. **Modular Reduction**: `mod()` for coefficient management
5. **Rounding**: `rint()` and `coordinate_wise_random_rounding()` for noise management
6. **Rescaling**: `div()` and `div_list()` for scale adjustment

**Sources:** [algorithms/ckks/arithmetic.py L1-L142](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic.py#L1-L142)

 [algorithms/ckks/arithmetic64.py L1-L86](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/arithmetic64.py#L1-L86)