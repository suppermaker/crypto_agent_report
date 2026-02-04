# Fraction Encoding

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/commons/phe_utils.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py)
> * [algorithms/lightphe/models/Tensor.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py)

## Purpose and Scope

This document explains how floating-point numbers are encoded as `Fraction` objects in LightPHE to enable homomorphic operations on encrypted decimal values. The fraction encoding scheme converts floats into a dividend/divisor representation where both components are encrypted separately, allowing mathematical operations while preserving precision.

For information about how these encrypted fractions are used in tensor operations, see [Homomorphic Linear Algebra](/pfsongzw/1213/5.3-homomorphic-linear-algebra). For details on the parallel processing of large encrypted tensors, see [Parallel Processing](/pfsongzw/1213/5.2-parallel-processing).

## The Challenge of Encrypting Floats

Homomorphic encryption schemes operate on integers within a finite modular space. However, real-world applications often require operating on floating-point numbers (e.g., machine learning embeddings, statistical computations). LightPHE solves this by representing floats as fractions where both the numerator and denominator are encrypted integers.

**Why not just multiply by a power of 10?** While you could convert `3.14` to `314` and track the scale factor separately, this approach fails for homomorphic operations. When you multiply two scaled values, the scale factors compound in ways that cannot be tracked on encrypted data. The fraction encoding allows the cryptosystem to handle these scale factors homomorphically.

Sources: [algorithms/lightphe/models/Tensor.py L20-L49](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L20-L49)

 [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L72)

## The Fraction Data Structure

```mermaid
classDiagram
    class Fraction {
        +Union[int, tuple, list] dividend
        +Union[int, tuple, list] abs_dividend
        +Union[int, tuple, list] divisor
        +int sign
        +init(dividend, abs_dividend, divisor, sign)
        +str() : str
    }
```

**Diagram: Fraction Class Structure**

The `Fraction` class stores four encrypted components:

| Field | Type | Description |
| --- | --- | --- |
| `dividend` | Encrypted int | The numerator, preserving the original sign |
| `abs_dividend` | Encrypted int | The absolute value of the numerator |
| `divisor` | Encrypted int | The denominator (always positive) |
| `sign` | Plain int | The sign of the fraction (+1 or -1) |

The `abs_dividend` field enables multiplication operations where negative values would complicate homomorphic computations. By tracking the absolute value separately and the sign in plaintext, operations can be performed on positive values while the final sign is computed separately.

Sources: [algorithms/lightphe/models/Tensor.py L20-L49](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L20-L49)

## Float-to-Fraction Conversion Process

```mermaid
flowchart TD

Input["Input: float value(e.g., 3.14159)"]
Fractionize["fractionize()function"]
Scale["Determine scaling_factor(10^precision)"]
Multiply["Multiply:int_value = value × scaling_factor"]
Modulo["Apply modulo:int_value % modulo"]
Adjust["Adjust scaling_factorif needed"]
Output["Output:(dividend, divisor)"]

    Input --> Fractionize
    Fractionize --> Scale
    Scale --> Multiply
    Multiply --> Modulo
    Modulo --> Adjust
    Adjust --> Output
    Adjust --> Scale
```

**Diagram: Float-to-Fraction Conversion Flow**

The `fractionize()` function converts a float to a (dividend, divisor) tuple:

1. **Determine scaling factor**: If precision is specified, use `10^precision`. Otherwise, infer from the number of decimal places.
2. **Scale the value**: Compute `integer_value = int(Decimal(value) × Decimal(scaling_factor)) % modulo`
3. **Adjust if needed**: If the scaling factor is too large or too small relative to the target precision, adjust both the value and scaling factor by factors of 10
4. **Return**: The tuple `(integer_value, scaling_factor)`

**Example:**

* Input: `3.14159`, precision=5
* Scaling factor: `10^5 = 100000`
* Integer value: `3.14159 × 100000 = 314159`
* Result: `(314159, 100000)` meaning `314159/100000 ≈ 3.14159`

Sources: [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L72)

## Encryption of Fractions

```mermaid
sequenceDiagram
  participant Client
  participant encrypt_float
  participant fractionize
  participant cs
  participant Fraction

  Client->encrypt_float: encrypt_float(m=3.14, divisor_encrypted, cs, precision=5)
  encrypt_float->Fraction: Create with encrypted_zero
  encrypt_float->cs: encrypt(m × 10^precision)
  cs-->encrypt_float: dividend_encrypted
  encrypt_float->cs: encrypt(abs(m) × 10^precision)
  cs-->encrypt_float: abs_dividend_encrypted
  encrypt_float->fractionize: fractionize(m, modulo, precision)
  fractionize-->encrypt_float: (dividend, divisor)
  encrypt_float->cs: encrypt(dividend)
  cs-->encrypt_float: dividend_encrypted
  encrypt_float->cs: encrypt(abs_dividend)
  cs-->encrypt_float: abs_dividend_encrypted
  encrypt_float->Fraction: new(dividend_encrypted, abs_dividend_encrypted, divisor_encrypted, sign)
  Fraction-->Client: Fraction object
```

**Diagram: Fraction Encryption Sequence**

The `encrypt_float()` function handles three cases:

### Case 1: Zero (Most Common)

When `m == 0`, a pre-computed `encrypted_zero` is reused for all fraction components. This optimization is important since zero appears frequently in sparse data (e.g., VGG-Face embeddings).

### Case 2: Integer

* Multiply by `10^precision` to maintain scale consistency with floats
* Encrypt the scaled value: `encrypt((m % modulo) × 10^precision)`
* Encrypt the absolute value separately if negative

### Case 3: Float

* Call `fractionize()` to convert to (dividend, divisor) tuple
* Encrypt the dividend: `encrypt(dividend)`
* Encrypt the absolute dividend if negative
* Use the pre-encrypted `divisor_encrypted` (which is always `10^precision`)

**Key optimization:** The divisor is pre-encrypted once as `10^precision` and reused for all elements in a tensor, since all fractions in a tensor share the same precision.

Sources: [algorithms/lightphe/__init__.py L383-L468](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L468)

## Precision Control

The `precision` parameter controls how many decimal places are preserved during encryption and operations:

| Precision | Scaling Factor | Example: 3.14159 | Encrypted As |
| --- | --- | --- | --- |
| 1 | 10 | 3.1 | 31/10 |
| 3 | 1000 | 3.142 | 3142/1000 |
| 5 | 100000 | 3.14159 | 314159/100000 |

**Dynamic adjustment logic** in `fractionize()`:

* If `scaling_factor > 10^precision`: Discard excess precision by integer division
* If `scaling_factor < 10^(precision-1)`: Multiply both value and scaling factor by 10

This ensures the scaling factor stays close to `10^precision` while handling edge cases where the natural decimal representation would require more or fewer digits.

**Precision-performance tradeoff:**

* Higher precision → larger encrypted values → slower operations
* Lower precision → loss of accuracy in decimal operations
* Default is 5 decimal places, which balances accuracy and performance

Sources: [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L72)

 [algorithms/lightphe/__init__.py L47-L56](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L47-L56)

## Sign Handling Strategy

```mermaid
flowchart TD

subgraph Why_abs_dividend ["Why abs_dividend?"]
end

subgraph Signed_Value_Encoding ["Signed Value Encoding"]
end

Mult["Multiplication Operations"]
Positive["Work on positive values"]
SignTrack["Track sign separately"]
Value["Value: -3.14"]
Sign["sign = -1(plaintext)"]
Dividend["dividend = encrypt(-314)"]
AbsDividend["abs_dividend = encrypt(314)"]
Divisor["divisor = encrypt(100)"]

    Mult --> Positive
    Positive --> SignTrack
    Value --> Sign
    Value --> Dividend
    Value --> AbsDividend
    Value --> Divisor
```

**Diagram: Sign Handling Architecture**

LightPHE maintains three representations of the numerator:

1. **`dividend`**: Signed encrypted value (positive or negative in modular space)
2. **`abs_dividend`**: Encrypted absolute value (always positive)
3. **`sign`**: Plaintext sign indicator (+1 or -1)

**Rationale:**

When performing homomorphic multiplication of two fractions, the cryptosystem multiplies:

* `abs_dividend1 × abs_dividend2` → Always produces a positive result
* The signs are multiplied separately: `sign1 × sign2`

This avoids complications with negative modular arithmetic in homomorphic operations. During addition, if signs differ, the result's sign may be indeterminate without decryption, so LightPHE logs a warning.

**Implementation details:**

```
# From encrypt_float function
if m >= 0:
    dividend_encrypted = encrypt(dividend)
    abs_dividend_encrypted = dividend_encrypted  # Same for positive
    sign = 1
else:
    dividend_encrypted = encrypt(dividend)        # Negative in modular space
    abs_dividend_encrypted = encrypt(abs_dividend) # Positive value
    sign = -1
```

Sources: [algorithms/lightphe/__init__.py L383-L468](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L468)

 [algorithms/lightphe/models/Tensor.py L186-L209](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L186-L209)

## Homomorphic Operations on Fractions

### Multiplication

For two fractions `a/b` and `c/d`, the product is `(a×c)/(b×d)`:

```
dividend_result = multiply(dividend1, dividend2)
abs_dividend_result = multiply(abs_dividend1, abs_dividend2)
divisor_result = multiply(divisor1, divisor2)
sign_result = sign1 × sign2
```

The cryptosystem's `multiply()` operation is performed on all encrypted components, while signs are multiplied in plaintext.

Sources: [algorithms/lightphe/models/Tensor.py L186-L209](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L186-L209)

### Addition

For two fractions with the same denominator `a/d` and `b/d`, the sum is `(a+b)/d`:

```
dividend_result = add(dividend1, dividend2)
abs_dividend_result = add(abs_dividend1, abs_dividend2)
divisor_result = divisor1  # Same denominator
sign_result = (depends on whether signs match)
```

**Caveat:** If signs differ, the result's sign cannot be determined without decryption. LightPHE logs a warning and assumes positive.

Sources: [algorithms/lightphe/models/Tensor.py L303-L351](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L303-L351)

### Scalar Multiplication

When multiplying an encrypted fraction by a plaintext constant `k`:

```
dividend_result = multiply_by_constant(dividend, k)
abs_dividend_result = multiply_by_constant(abs_dividend, k)
divisor_result = divisor  # Unchanged
sign_result = sign × sign(k)
```

This uses the cryptosystem's `multiply_by_contant()` method (note the typo in the method name exists in the codebase).

Sources: [algorithms/lightphe/models/Tensor.py L261-L285](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L261-L285)

## Decryption of Fractions

To decrypt a `Fraction` back to a float:

```
# From __decrypt_tensors method
sign = fraction.sign
abs_dividend = cs.decrypt(fraction.abs_dividend)
divisor = cs.decrypt(fraction.divisor)
result = sign * abs_dividend / divisor
```

The process:

1. Decrypt the `abs_dividend` to get the numerator's absolute value
2. Decrypt the `divisor` to get the denominator
3. Compute the floating-point division
4. Apply the sign

**Why decrypt abs_dividend instead of dividend?** The absolute value ensures a positive integer that can be safely divided by the divisor without modular arithmetic complications.

Sources: [algorithms/lightphe/__init__.py L274-L299](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L274-L299)

## Memory and Performance Considerations

**Pre-computation optimizations:**

* `encrypted_zero` is computed once and reused for all zero values in a tensor
* `divisor_encrypted` (`10^precision`) is computed once per tensor encryption

**Multiprocessing:** For large tensors, fraction encryption is parallelized across CPU cores. Each worker encrypts a subset of values independently.

**Storage overhead:** Each encrypted float requires four values (dividend, abs_dividend, divisor, sign), plus cryptosystem metadata. This is approximately 4× the storage of encrypting a single integer.

Sources: [algorithms/lightphe/__init__.py L218-L273](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L273)

 [algorithms/lightphe/models/Tensor.py L109-L162](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L109-L162)

## Example: Complete Encryption Flow

```mermaid
flowchart TD

A["3.14159"]
B["fractionize()"]
C["314159, 100000"]
D["encrypt(314159)"]
E["encrypt(100000)"]
F["Fraction object"]
G["sign = +1"]
H["abs_dividend= encrypt(314159)"]

    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    G --> F
    H --> F
```

**Diagram: Example Encryption of 3.14159**

Step-by-step for encrypting `3.14159` with precision=5:

1. **Fractionize**: Convert to `(314159, 100000)`
2. **Encrypt dividend**: `dividend_encrypted = cs.encrypt(314159)`
3. **Set abs_dividend**: Since positive, `abs_dividend_encrypted = dividend_encrypted`
4. **Use pre-encrypted divisor**: `divisor_encrypted = cs.encrypt(100000)` (computed once)
5. **Set sign**: `sign = 1`
6. **Create Fraction**: `Fraction(dividend_encrypted, abs_dividend_encrypted, divisor_encrypted, 1)`

The resulting `Fraction` object can now participate in homomorphic operations while preserving approximately 5 decimal places of precision.

Sources: [algorithms/lightphe/__init__.py L428-L459](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L428-L459)

 [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L72)