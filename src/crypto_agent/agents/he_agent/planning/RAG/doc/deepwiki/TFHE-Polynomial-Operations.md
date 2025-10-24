# TFHE Polynomial Operations

> **Relevant source files**
> * [algorithms/tfhe/numeric_functions.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py)
> * [algorithms/tfhe/polynomials.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py)

## Purpose and Scope

This document describes the polynomial data structures and operations used in the TFHE cryptosystem implementation. Polynomials are fundamental to TFHE's cryptographic operations, as all encryption, bootstrapping, and homomorphic gate operations rely on polynomial arithmetic modulo X^N+1.

This page covers three polynomial representations (`IntPolynomialArray`, `TorusPolynomialArray`, `LagrangeHalfCPolynomialArray`), FFT/IFFT transformations for efficient multiplication, and polynomial arithmetic operations including addition, multiplication, and specialized operations like multiplication by X^a.

For higher-level TFHE operations that use these polynomials, see:

* LWE encryption and key switching: [TFHE LWE Primitives](/pfsongzw/py-he/4.2-tfhe-lwe-primitives)
* Bootstrapping procedures: [TFHE Bootstrapping](/pfsongzw/py-he/4.3-tfhe-bootstrapping)
* Boolean logic gates: [TFHE Homomorphic Gates](/pfsongzw/py-he/4.4-tfhe-homomorphic-gates)
* Torus32 numeric types and conversions: [TFHE Numeric Functions](/pfsongzw/py-he/4.6-tfhe-numeric-functions)

**Sources:** [algorithms/tfhe/polynomials.py L1-L230](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L1-L230)

## Polynomial Data Structures

TFHE uses three distinct polynomial representations optimized for different computational tasks. All polynomials work modulo X^N+1, where N is the polynomial size (typically 1024).

### Polynomial Type Hierarchy

```mermaid
flowchart TD

INT["IntPolynomialArraycoefficients: int32[N]Use: TGSW keys, counters"]
TORUS["TorusPolynomialArraycoefficients: Torus32[N]Use: LWE encryption, TLWE"]
LAGRANGE["LagrangeHalfCPolynomialArraycoefficients: complex128[N/2]Use: FFT multiplication"]

    INT -->|int_polynomial_ifft()| LAGRANGE
    TORUS -->|torus_polynomial_ifft()| LAGRANGE
    LAGRANGE -->|torus_polynomial_fft()| TORUS
subgraph Frequency_Domain_Polynomials ["Frequency Domain Polynomials"]
    LAGRANGE
end

subgraph Coefficient_Domain_Polynomials ["Coefficient Domain Polynomials"]
    INT
    TORUS
end
```

**Sources:** [algorithms/tfhe/polynomials.py L9-L39](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L9-L39)

### IntPolynomialArray

`IntPolynomialArray` represents integer polynomials with 32-bit signed coefficients. This type is used for TGSW keys and discrete polynomial operations.

| Field | Type | Description |
| --- | --- | --- |
| `coefs` | `NDArray[numpy.int32]` | Polynomial coefficients of shape `(..., N)` |
| `polynomial_size` | `int` | Size N of the polynomial ring |
| `shape` | `Tuple[int, ...]` | Shape of the array (excluding coefficient dimension) |

The structure is initialized with a given polynomial size N and array shape:

```
def __init__(self, N: int, shape: Tuple[int, ...]) -> None:
    self.coefs = numpy.empty(shape + (N,), numpy.int32)
    self.polynomial_size = N
    self.shape = shape
```

**Sources:** [algorithms/tfhe/polynomials.py L9-L15](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L9-L15)

### TorusPolynomialArray

`TorusPolynomialArray` represents polynomials with coefficients in the Torus32 space (32-bit modular integers treated as elements of ℝ/ℤ scaled by 2^32). This is the primary polynomial type for encrypted data in TFHE.

| Field | Type | Description |
| --- | --- | --- |
| `coefs_t` | `NDArray[Torus32]` | Torus polynomial coefficients of shape `(..., N)` |
| `polynomial_size` | `int` | Size N of the polynomial ring |
| `shape` | `Tuple[int, ...]` | Shape of the array (excluding coefficient dimension) |

The class provides a factory method to construct from existing arrays:

```
@classmethod
def from_arr(cls, arr: NDArray[Torus32]) -> "TorusPolynomialArray":
    obj = cls(arr.shape[-1], arr.shape[:-1])
    obj.coefs_t = arr
    return obj
```

**Sources:** [algorithms/tfhe/polynomials.py L17-L29](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L17-L29)

### LagrangeHalfCPolynomialArray

`LagrangeHalfCPolynomialArray` represents polynomials in the frequency domain using complex coefficients. This representation enables efficient multiplication via FFT. The "Half" in the name refers to storing only N/2 complex coefficients (exploiting the symmetry of real-valued FFTs).

| Field | Type | Description |
| --- | --- | --- |
| `coefs_c` | `NDArray[numpy.complex128]` | Complex coefficients of shape `(..., N/2)` |
| `polynomial_size` | `int` | Size N of the polynomial ring (must be even) |
| `shape` | `Tuple[int, ...]` | Shape of the array (excluding coefficient dimension) |

The polynomial size must be even to support the half-complex representation:

```
def __init__(self, N: int, shape: Tuple[int, ...]) -> None:
    assert N % 2 == 0
    self.coefs_c = numpy.empty(shape + (N // 2,), numpy.complex128)
```

**Sources:** [algorithms/tfhe/polynomials.py L31-L39](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L31-L39)

## FFT/IFFT Transformations

FFT transformations convert polynomials between coefficient representation and frequency (Lagrange) representation to enable efficient multiplication. TFHE uses numpy's FFT functions with custom pre/post-processing to handle the X^N+1 modulus.

### FFT Transformation Pipeline

```mermaid
flowchart TD

F1["LagrangeHalfCPolynomialArray"]
F2["prepare_fft_input()Insert zeros at even indices"]
F3["numpy.fft.irfft()Inverse real FFT"]
F4["prepare_fft_output()Scale and convert to int32"]
F5["TorusPolynomialArray"]
I1["IntPolynomialArrayor TorusPolynomialArray"]
I2["prepare_ifft_input()Double array sizeNegate second half"]
I3["numpy.fft.rfft()Real FFT"]
I4["prepare_ifft_output()Extract odd indices"]
I5["LagrangeHalfCPolynomialArray"]
subgraph Inverse_Transform_FFT ["Inverse Transform (FFT)"]
    F1
    F2
    F3
    F4
    F5
    I1
    I2
    I3
    I4
    I5
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F4 --> F5
    I1 --> I2
    I2 --> I3
    I3 --> I4
    I4 --> I5
end

subgraph Forward_Transform_IFFT ["Forward Transform (IFFT)"]
end
```

**Sources:** [algorithms/tfhe/polynomials.py L65-L143](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L65-L143)

### Integer Polynomial to Lagrange (int_polynomial_ifft)

The `int_polynomial_ifft()` function transforms an `IntPolynomialArray` to `LagrangeHalfCPolynomialArray`:

1. **Flatten**: Convert multi-dimensional polynomial arrays to 2D for batch processing
2. **Prepare Input**: Create a 2N-length array with coefficients scaled by 1/2 and negated second half
3. **Apply FFT**: Use numpy's real FFT (`rfft`) which returns N+1 complex values
4. **Extract Result**: Take odd indices [1, 3, 5, ..., N-1] to get N/2 complex coefficients

The preparation step handles the X^N+1 modulus by exploiting the negacyclic property.

**Sources:** [algorithms/tfhe/polynomials.py L84-L95](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L84-L95)

### Torus Polynomial to Lagrange (torus_polynomial_ifft)

The `torus_polynomial_ifft()` function is similar to `int_polynomial_ifft()` but scales Torus32 coefficients by 1/2^33 to convert from the torus representation:

```
prepare_ifft_input(in_arr, a, 1 / 2**33, N)
```

This scaling factor accounts for both the FFT normalization (1/2) and the Torus32 to floating-point conversion (1/2^32).

**Sources:** [algorithms/tfhe/polynomials.py L97-L108](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L97-L108)

### Lagrange to Torus Polynomial (torus_polynomial_fft)

The `torus_polynomial_fft()` function performs the inverse transformation from frequency domain back to coefficient domain:

1. **Prepare Input**: Create N+1 complex array with zeros at even indices and Lagrange coefficients at odd indices
2. **Apply IFFT**: Use numpy's inverse real FFT (`irfft`) returning 2N real values
3. **Scale and Convert**: Multiply by `(2^32 / N) * (2 * N)` and convert to int32

The scaling factor combines the original libtfhe scaling (2^32 / N) with Julia's FFT scaling (2 * N).

**Sources:** [algorithms/tfhe/polynomials.py L128-L143](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L128-L143)

### FFT Helper Functions

The transformation process uses several helper functions:

| Function | Purpose |
| --- | --- |
| `prepare_ifft_input()` | Doubles array size, scales coefficients, negates second half |
| `prepare_ifft_output()` | Extracts odd-indexed complex values from FFT output |
| `prepare_fft_input()` | Inserts zeros at even indices for inverse FFT |
| `prepare_fft_output()` | Scales and converts floating-point to int32 |
| `coefs()` | Extracts coefficient array from any polynomial type |
| `flat_coefs()` | Flattens multi-dimensional coefficient arrays |
| `polynomial_size()` | Returns N for any polynomial type |

**Sources:** [algorithms/tfhe/polynomials.py L41-L126](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L41-L126)

## Polynomial Arithmetic

### Multiplication in Lagrange Space

Polynomial multiplication is performed efficiently in the Lagrange (frequency) domain as element-wise multiplication:

```
def lagrange_polynomial_mul(
    result: LagrangeHalfCPolynomialArray,
    a: LagrangeHalfCPolynomialArray,
    b: LagrangeHalfCPolynomialArray,
) -> None:
    numpy.copyto(result.coefs_c, a.coefs_c * b.coefs_c)
```

This implements polynomial multiplication modulo X^N+1 in O(N) time, compared to O(N^2) in coefficient representation.

**Sources:** [algorithms/tfhe/polynomials.py L165-L172](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L165-L172)

### Addition with Multiplication (torus_polynomial_add_mul)

The `torus_polynomial_add_mul()` function combines addition and multiplication in a single operation:

```
result += poly1 * poly2  (all operations modulo X^N+1)
```

### Polynomial Multiplication Workflow

```mermaid
flowchart TD

INPUT1["poly1: IntPolynomialArray"]
INPUT2["poly2: TorusPolynomialArray"]
OUTPUT["result: TorusPolynomialArray(accumulated)"]
STEP1["int_polynomial_ifft(tmp1, poly1)"]
STEP2["torus_polynomial_ifft(tmp2, poly2)"]
STEP3["lagrange_polynomial_mul(tmp3, tmp1, tmp2)"]
STEP4["torus_polynomial_fft(tmpr, tmp3)"]
STEP5["torus_polynomial_add_to(result, tmpr)"]
TMP1["tmp1: LagrangeHalfCPolynomialArray"]
TMP2["tmp2: LagrangeHalfCPolynomialArray"]
TMP3["tmp3: LagrangeHalfCPolynomialArray"]
TMPR["tmpr: TorusPolynomialArray"]

    INPUT1 --> STEP1
    INPUT2 --> STEP2
    STEP1 --> STEP3
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> STEP5
    STEP5 --> OUTPUT
    STEP1 --> TMP1
    STEP2 --> TMP2
    STEP3 --> TMP3
    STEP4 --> TMPR
```

This operation is fundamental to bootstrapping and gate operations, where integer polynomials (from keys) are multiplied with torus polynomials (from ciphertexts).

**Sources:** [algorithms/tfhe/polynomials.py L145-L158](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L145-L158)

### Addition Operations

Direct addition of torus polynomials is performed in coefficient space:

```
def torus_polynomial_add_to(
    result: TorusPolynomialArray, poly2: TorusPolynomialArray
) -> None:
    result.coefs_t = cast(NDArray[Torus32], result.coefs_t + poly2.coefs_t)
```

The cast is necessary because numpy array addition returns a generic array type, but we know the result is still Torus32.

**Sources:** [algorithms/tfhe/polynomials.py L179-L184](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L179-L184)

### Clear Operations

Setting polynomials to zero:

| Function | Polynomial Type | Implementation |
| --- | --- | --- |
| `lagrange_polynomial_clear()` | `LagrangeHalfCPolynomialArray` | `coefs_c.fill(0)` |
| `torus_polynomial_clear()` | `TorusPolynomialArray` | `coefs_t.fill(0)` |

**Sources:** [algorithms/tfhe/polynomials.py L161-L177](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L161-L177)

## Specialized Polynomial Operations

### Multiplication by X^a (torus_polynomial_mul_by_xai)

Multiplication by X^a implements a rotation and negation pattern due to the X^N+1 modulus:

```
result[i] = X^a * source[i]
```

For polynomial coefficients, this operation:

* If a < N: Rotates coefficients left by a positions, negating the wrapped-around portion
* If a ≥ N: Equivalent to X^(a-N), rotating left by (a-N) and negating the non-wrapped portion

### X^a Multiplication Algorithm

```mermaid
flowchart TD

START["Input: polynomial P, shift a"]
CHECK["Is a < N?"]
CASE1["Case a < N:result[0:a] = -source[N-a:N]result[a:N] = source[0:N-a]"]
CASE2["Case a ≥ N (aa = a-N):result[0:aa] = source[N-aa:N]result[aa:N] = -source[0:N-aa]"]
RESULT["Output: X^a * P (mod X^N+1)"]

    START -->|Yes| CHECK
    CHECK -->|Yes| CASE1
    CHECK -->|No| CASE2
    CASE1 -->|Yes| RESULT
    CASE2 -->|No| RESULT
```

The implementation handles batched operations where `ais` is an array of shift amounts:

```
for i in range(out.shape[0]):
    ai = ais[i]
    if ai < N:
        out_c[i, :ai] = -in_c[i, (N - ai) : N]
        out_c[i, ai:N] = in_c[i, : (N - ai)]
    else:
        aa = ai - N
        out_c[i, :aa] = in_c[i, (N - aa) : N]
        out_c[i, aa:N] = -in_c[i, : (N - aa)]
```

**Sources:** [algorithms/tfhe/polynomials.py L213-L230](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L213-L230)

### Multiplication by (X^a - 1) (torus_polynomial_mul_by_xai_minus_one)

This operation computes:

```
result = (X^a - 1) * source = X^a * source - source
```

It combines the rotation-and-negate pattern of X^a multiplication with subtraction of the original polynomial:

* If a < N: * `result[0:a] = -source[N-a:N] - source[0:a]` * `result[a:N] = source[0:N-a] - source[a:N]`
* If a ≥ N (aa = a-N): * `result[0:aa] = source[N-aa:N] - source[0:aa]` * `result[aa:N] = -source[0:N-aa] - source[aa:N]`

This operation is crucial for bootstrapping's blind rotation, where it accumulates rotated polynomials weighted by TGSW key bits.

**Sources:** [algorithms/tfhe/polynomials.py L187-L211](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L187-L211)

## Polynomial Operations Summary

The polynomial operations in TFHE form a complete arithmetic system optimized for homomorphic evaluation:

| Operation Category | Functions | Use Case |
| --- | --- | --- |
| **Type Conversion** | `int_polynomial_ifft`, `torus_polynomial_ifft`, `torus_polynomial_fft` | Transform between coefficient and frequency domains for efficient multiplication |
| **Arithmetic** | `lagrange_polynomial_mul`, `torus_polynomial_add_to`, `torus_polynomial_add_mul` | Basic polynomial algebra |
| **Rotation** | `torus_polynomial_mul_by_xai`, `torus_polynomial_mul_by_xai_minus_one` | Bootstrapping blind rotation |
| **Initialization** | `lagrange_polynomial_clear`, `torus_polynomial_clear` | Reset accumulators |
| **Accessors** | `coefs`, `flat_coefs`, `polynomial_size` | Generic polynomial manipulation |

### Code Entity Reference

```mermaid
flowchart TD

CLASS1["IntPolynomialArray"]
CLASS2["TorusPolynomialArray"]
CLASS3["LagrangeHalfCPolynomialArray"]
FFT1["int_polynomial_ifft"]
FFT2["torus_polynomial_ifft"]
FFT3["torus_polynomial_fft"]
OP1["lagrange_polynomial_mul"]
OP2["torus_polynomial_add_mul"]
OP3["torus_polynomial_add_to"]
ROT1["torus_polynomial_mul_by_xai"]
ROT2["torus_polynomial_mul_by_xai_minus_one"]
HELP1["prepare_ifft_input"]
HELP2["prepare_fft_output"]
HELP3["coefs / flat_coefs"]

    CLASS1 --> FFT1
    CLASS2 --> FFT2
    CLASS3 --> FFT3
    FFT1 --> CLASS3
    FFT2 --> CLASS3
    FFT3 --> CLASS2
    CLASS3 --> OP1
    CLASS2 --> OP2
    CLASS2 --> OP3
    CLASS2 --> ROT1
    CLASS2 --> ROT2
    FFT1 --> HELP1
    FFT3 --> HELP2
    CLASS1 --> HELP3
    CLASS2 --> HELP3
    CLASS3 --> HELP3
subgraph Helper_Functions ["Helper Functions"]
    HELP1
    HELP2
    HELP3
end

subgraph Rotation_Operations ["Rotation Operations"]
    ROT1
    ROT2
end

subgraph Arithmetic_Operations ["Arithmetic Operations"]
    OP1
    OP2
    OP3
end

subgraph FFT_Transforms ["FFT Transforms"]
    FFT1
    FFT2
    FFT3
end

subgraph polynomialspy_Classes ["polynomials.py Classes"]
    CLASS1
    CLASS2
    CLASS3
end
```

All polynomial operations preserve the modulo X^N+1 property and maintain the appropriate numeric types (int32 for `IntPolynomialArray`, Torus32 for `TorusPolynomialArray`, complex128 for `LagrangeHalfCPolynomialArray`).

**Sources:** [algorithms/tfhe/polynomials.py L1-L230](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L1-L230)