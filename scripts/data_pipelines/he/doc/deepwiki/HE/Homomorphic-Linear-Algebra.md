# Homomorphic Linear Algebra

> **Relevant source files**
> * [algorithms/lightphe/models/Ciphertext.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py)
> * [algorithms/lightphe/models/Tensor.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py)

This page documents the homomorphic linear algebra operations supported by LightPHE on encrypted tensors. These operations enable mathematical computations on encrypted vectors and matrices without decryption, including element-wise addition, element-wise multiplication, scalar multiplication, and dot products.

For information about how floating-point numbers are encoded as fractions to enable these operations, see [Fraction Encoding](/pfsongzw/1213/5.1-fraction-encoding). For details on the parallel processing implementation used for large tensor operations, see [Parallel Processing](/pfsongzw/1213/5.2-parallel-processing).

## Overview

LightPHE provides homomorphic linear algebra through two primary classes:

* **`Ciphertext`**: Supports operations on individual encrypted values
* **`EncryptedTensor`**: Supports operations on encrypted vectors and matrices stored as lists of `Fraction` objects

The `EncryptedTensor` class implements Python's operator overloading protocol to provide intuitive mathematical notation for encrypted operations.

**Supported Operations**

| Operation | Operator | Operand Types | Return Type |
| --- | --- | --- | --- |
| Element-wise addition | `+` | `EncryptedTensor` + `EncryptedTensor` | `EncryptedTensor` |
| Element-wise multiplication | `*` | `EncryptedTensor` * `EncryptedTensor` | `EncryptedTensor` |
| Element-wise multiplication (plain) | `*` | `EncryptedTensor` * `list` | `EncryptedTensor` |
| Scalar multiplication | `*` | `EncryptedTensor` * `int/float` | `EncryptedTensor` |
| Dot product | `@` | `EncryptedTensor` @ `EncryptedTensor` | `EncryptedTensor` |
| Dot product (plain) | `@` | `EncryptedTensor` @ `list` | `EncryptedTensor` |

Sources: [algorithms/lightphe/models/Tensor.py L51-L352](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L51-L352)

## Class Architecture

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph Fraction_Class ["Fraction Class"]
end

subgraph EncryptedTensor_Class ["EncryptedTensor Class"]
end

ET["EncryptedTensor(Tensor.py:51)"]
FRACTIONS["fractions: List[Fraction]"]
CS["cs: Homomorphic"]
PRECISION["precision: int"]
FRAC["Fraction(Tensor.py:20)"]
DIVIDEND["dividend: encrypted value"]
ABS_DIVIDEND["abs_dividend: encrypted abs value"]
DIVISOR["divisor: encrypted divisor"]
SIGN["sign: int (+1 or -1)"]
ADD["add(Tensor.py:303)"]
MUL["mul(Tensor.py:164)"]
RMUL["rmul(Tensor.py:291)"]
MATMUL["matmul(Tensor.py:88)"]

    ET --> FRACTIONS
    ET --> CS
    ET --> PRECISION
    FRAC --> DIVIDEND
    FRAC --> DIVISOR
    FRAC --> SIGN
    ET --> ADD
    ET --> MUL
    ET --> RMUL
    ET --> MATMUL
    FRACTIONS --> FRAC
    ADD --> CS
    MUL --> CS
    MATMUL --> MUL
    MATMUL --> CS
```

**Diagram: EncryptedTensor Class Structure and Operations**

Sources: [algorithms/lightphe/models/Tensor.py L20-L352](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L20-L352)

## Element-wise Addition

The `__add__` method implements element-wise homomorphic addition between two encrypted tensors. Each corresponding pair of `Fraction` objects from the two tensors is added using the cryptosystem's `add` method.

### Operation Flow

```mermaid
flowchart TD

subgraph Output ["Output"]
end

subgraph Processing ["Processing"]
end

subgraph Input ["Input"]
end

T1["EncryptedTensor 1[Fraction₁, Fraction₂, ...]"]
T2["EncryptedTensor 2[Fraction₁, Fraction₂, ...]"]
LOOP["For each index i"]
ADD_DIV["cs.add(dividend₁, dividend₂)"]
ADD_ABS["cs.add(abs_dividend₁, abs_dividend₂)"]
SIGN_CALC["Calculate result sign"]
RESULT["EncryptedTensor[Result Fractions]"]

    T1 --> LOOP
    T2 --> LOOP
```

**Diagram: Element-wise Addition Data Flow**

### Implementation Details

The addition operation [algorithms/lightphe/models/Tensor.py L303-L351](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L303-L351)

:

1. **Validates tensor sizes**: Both tensors must have the same length
2. **Adds dividends**: Uses `cs.add()` for both `dividend` and `abs_dividend` fields
3. **Preserves divisors**: The divisor from the first tensor is used (divisors must be identical for proper addition)
4. **Calculates sign**:
* If both signs are negative, result is negative
* If signs differ, a warning is logged and the result is treated as positive (sign determination is ambiguous in PHE)

**Key Code Pattern**:

```
# Homomorphic addition of encrypted dividends
current_dividend = self.cs.add(
    ciphertext1=alpha_tensor.dividend, 
    ciphertext2=beta_tensor.dividend
)
```

Sources: [algorithms/lightphe/models/Tensor.py L303-L351](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L303-L351)

## Element-wise Multiplication

The `__mul__` method supports three distinct multiplication modes based on the operand type:

### Mode 1: Encrypted Tensor × Encrypted Tensor

Multiplies corresponding elements of two encrypted tensors homomorphically.

```mermaid
flowchart TD

subgraph Operation ["Operation"]
end

INPUT["EncryptedTensor * EncryptedTensor"]
CHECK["Validate lengths equal"]
MULT_DIV["cs.multiply(dividend₁, dividend₂)"]
MULT_ABS["cs.multiply(abs_dividend₁, abs_dividend₂)"]
MULT_DIVISOR["cs.multiply(divisor₁, divisor₂)"]
SIGN_CALC["sign = sign₁ * sign₂"]
OUTPUT["New EncryptedTensor"]

    INPUT --> CHECK
```

**Diagram: Encrypted Tensor Multiplication**

Implementation at [algorithms/lightphe/models/Tensor.py L175-L209](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L175-L209)

:

* Uses `cs.multiply()` for all three fraction components (dividend, abs_dividend, divisor)
* Computes sign as the product of input signs
* Returns a new `EncryptedTensor` with multiplied fractions

### Mode 2: Encrypted Tensor × Plain List

Multiplies an encrypted tensor element-wise with a plain list of scalars.

```mermaid
sequenceDiagram
  participant ET
  participant Utils
  participant CS

  ET->Utils: Validate lengths equal
  Utils-->ET: Check all values positive
  ET->CS: fractionize(plain_value)
  CS-->ET: c_abs_dividend, c_divisor
  Note over ET: Only compute divisor once (same for all)
```

**Diagram: Encrypted Tensor × Plain List Sequence**

Implementation at [algorithms/lightphe/models/Tensor.py L211-L259](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L211-L259)

:

* Requires all values (encrypted and plain) to be positive
* Each plain value is fractionized using `phe_utils.fractionize()`
* Uses scalar multiplication (`multiply_by_contant`) on encrypted dividends
* Optimizes by computing the divisor only once (it's the same for all elements)

### Mode 3: Encrypted Tensor × Scalar

Multiplies all elements by a single scalar (int or float).

Implementation at [algorithms/lightphe/models/Tensor.py L261-L285](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L261-L285)

:

* Extracts sign from scalar and uses absolute value
* Normalizes float scalars using `phe_utils.normalize_input()`
* Applies `cs.multiply_by_contant()` to both dividend and abs_dividend
* Preserves the original divisor (not multiplied)
* Result sign is the product of scalar sign and fraction sign

Sources: [algorithms/lightphe/models/Tensor.py L164-L289](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L164-L289)

## Dot Product Operation

The `__matmul__` method implements the dot product operation, which is fundamental for matrix multiplication and vector operations. It combines element-wise multiplication with summation.

### Algorithm

```mermaid
flowchart TD

subgraph Dot_Product_Algorithm ["Dot Product Algorithm"]
end

INPUT["tensor1 @ tensor2"]
MULT["Step 1: Element-wise multiplicationresult = tensor1 * tensor2"]
CHECK_SIZE["Check result size"]
SMALL["Size ≤ 10,000"]
LARGE["Size > 10,000"]
SERIAL["Serial summation:sum += fraction[i]"]
PARALLEL["Parallel summation:Split into chunksProcess with multiprocessing.Pool"]
RESULT["Return EncryptedTensorwith single Fraction"]
MAP_REDUCE["Map-reduce:Combine partial sums"]

    INPUT --> MULT
    SMALL --> SERIAL
    LARGE --> PARALLEL
    SERIAL --> RESULT
```

**Diagram: Dot Product Algorithm Flow**

### Serial Implementation

For tensors with ≤10,000 elements [algorithms/lightphe/models/Tensor.py L140-L160](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L140-L160)

:

1. **Initialize**: Cast the first fraction's `abs_dividend` to `Ciphertext`
2. **Accumulate**: Iterate through remaining fractions, adding each `abs_dividend` using the `+` operator
3. **Result**: Create a single `Fraction` with the summed dividend and common divisor

```mermaid
flowchart TD

F0["Fraction[0]"]
CAST0["cast_ciphertext()"]
SUM["sum_dividend"]
F1["Fraction[1]"]
CAST1["cast_ciphertext()"]
F2["Fraction[2]"]
CAST2["cast_ciphertext()"]
FN["Fraction[n]"]
CASTN["cast_ciphertext()"]
ADD1["sum_dividend += ..."]
ADD2["sum_dividend += ..."]
ADDN["sum_dividend += ..."]
FRAC["Single Fraction result"]

    F0 --> CAST0
    CAST0 --> SUM
    F1 --> CAST1
    F2 --> CAST2
    FN --> CASTN
    CAST1 --> ADD1
    CAST2 --> ADD2
    CASTN --> ADDN
    ADD1 --> SUM
    ADD2 --> SUM
    ADDN --> SUM
    SUM --> FRAC
```

**Diagram: Serial Dot Product Summation**

### Parallel Implementation

For tensors with >10,000 elements [algorithms/lightphe/models/Tensor.py L109-L139](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L109-L139)

:

1. **Chunk**: Split fractions into `cpu_count()` chunks using `chunkify()`
2. **Map**: Apply `sum_fractions_chunk()` to each chunk in parallel via `multiprocessing.Pool`
3. **Reduce**: Sum the partial results from all chunks
4. **Result**: Create a single `Fraction` with the total sum

**Helper Functions**:

* **`chunkify(lst, n)`** [algorithms/lightphe/models/Tensor.py L371-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L371-L381)

: Splits a list into n approximately equal chunks
* **`sum_fractions_chunk(fractions_chunk, cs)`** [algorithms/lightphe/models/Tensor.py L384-L389](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L384-L389)

: Sums a chunk of fractions using the cryptosystem
* **`cast_ciphertext(cs, value)`** [algorithms/lightphe/models/Tensor.py L354-L368](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L354-L368)

: Converts an encrypted integer value to a `Ciphertext` object

Sources: [algorithms/lightphe/models/Tensor.py L88-L162](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L88-L162)

 [algorithms/lightphe/models/Tensor.py L354-L389](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L354-L389)

## Cryptosystem Delegation Pattern

All `EncryptedTensor` operations ultimately delegate to the underlying `Homomorphic` cryptosystem interface. This enables the same tensor operations to work across all supported encryption schemes (Paillier, Damgård-Jurik, ElGamal, etc.).

```mermaid
flowchart TD

subgraph Cryptosystem_Implementations ["Cryptosystem Implementations"]
end

subgraph Homomorphic_Interface ["Homomorphic Interface"]
end

subgraph EncryptedTensor_Layer ["EncryptedTensor Layer"]
end

ET_ADD["EncryptedTensor.add()"]
ET_MUL["EncryptedTensor.mul()"]
ET_MATMUL["EncryptedTensor.matmul()"]
CS_ADD["cs.add(c1, c2)"]
CS_MUL["cs.multiply(c1, c2)"]
CS_MUL_CONST["cs.multiply_by_contant(c, k)"]
PAILLIER["Paillier"]
DAMGARD["DamgardJurik"]
ELGAMAL["ElGamal"]
OTHERS["...other cryptosystems"]
```

**Diagram: Cryptosystem Delegation Architecture**

### Delegation Methods

| EncryptedTensor Operation | Cryptosystem Method | Purpose |
| --- | --- | --- |
| Element-wise addition | `cs.add(ciphertext1, ciphertext2)` | Homomorphic addition of two ciphertexts |
| Element-wise multiplication (encrypted) | `cs.multiply(ciphertext1, ciphertext2)` | Homomorphic multiplication of two ciphertexts |
| Scalar multiplication | `cs.multiply_by_contant(ciphertext, constant)` | Multiply encrypted value by plaintext constant |

**Note**: The method name `multiply_by_contant` contains a typo (missing 's' in 'constant') but is preserved for backward compatibility.

Sources: [algorithms/lightphe/models/Tensor.py L164-L351](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L164-L351)

 [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

## Ciphertext Operations

While `EncryptedTensor` handles tensor operations, the `Ciphertext` class provides operations on individual encrypted values. These operations mirror the tensor operations but work on single values rather than lists.

```mermaid
flowchart TD

subgraph Delegated_Methods ["Delegated Methods"]
end

subgraph Ciphertext_Operations ["Ciphertext Operations"]
end

CIPHER["Ciphertext"]
C_ADD["add(other: Ciphertext)(Ciphertext.py:65)"]
C_MUL["mul(other: Ciphertext | int | float)(Ciphertext.py:81)"]
C_RMUL["rmul(constant: int | float)(Ciphertext.py:114)"]
C_XOR["xor(other: Ciphertext)(Ciphertext.py:124)"]
CS_ADD_M["cs.add()"]
CS_MUL_M["cs.multiply()"]
CS_MUL_CONST_M["cs.multiply_by_contant()"]
CS_XOR_M["cs.xor()"]
```

**Diagram: Ciphertext Operations**

### Ciphertext Multiplication Modes

The `Ciphertext.__mul__()` method [algorithms/lightphe/models/Ciphertext.py L81-L112](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L81-L112)

 supports three operand types:

1. **Ciphertext × Ciphertext**: Delegates to `cs.multiply()` for homomorphic multiplication
2. **Ciphertext × int**: Delegates to `cs.multiply_by_contant()` for scalar multiplication
3. **Ciphertext × float**: Normalizes the float using `phe_utils.normalize_input()`, then performs scalar multiplication

The `__rmul__` method [algorithms/lightphe/models/Ciphertext.py L114-L122](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L114-L122)

 enables reverse scalar multiplication (e.g., `5 * ciphertext`).

### XOR Operation

The `__xor__` method [algorithms/lightphe/models/Ciphertext.py L124-L138](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L124-L138)

 is unique to the Goldwasser-Micali cryptosystem, which supports XOR homomorphism for bit-wise operations.

Sources: [algorithms/lightphe/models/Ciphertext.py L65-L138](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L65-L138)

## Sign Handling in Addition

A unique challenge in homomorphic addition is determining the sign of the result when operands have different signs. Since the plaintext values are encrypted, the system cannot determine whether `|a| > |b|` to compute the correct sign.

### Sign Logic Table

| Operand 1 Sign | Operand 2 Sign | Result Sign | Notes |
| --- | --- | --- | --- |
| +1 | +1 | +1 | Both positive, result positive |
| -1 | -1 | -1 | Both negative, result negative |
| +1 | -1 | +1 | **Ambiguous**: treated as positive with warning |
| -1 | +1 | +1 | **Ambiguous**: treated as positive with warning |

Implementation at [algorithms/lightphe/models/Tensor.py L326-L347](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L326-L347)

:

```
if alpha_tensor.sign == -1 and beta_tensor.sign == -1:
    # Both negative: result is definitely negative
    current_tensor = Fraction(
        dividend=current_dividend,
        abs_dividend=current_abs_dividend,
        divisor=alpha_tensor.divisor,
        sign=-1,
    )
else:
    # Mixed or both positive: cannot determine sign in PHE
    if alpha_tensor.sign != beta_tensor.sign:
        logger.warn(
            f"{i}-th items of the vectors have different signs, and result's sign "
            "cannot be determined in PHE. Result will be shown for positive for this anyway."
        )
    current_tensor = Fraction(
        dividend=current_dividend,
        abs_dividend=current_dividend,  # Use current_dividend for both
        divisor=alpha_tensor.divisor,
        sign=1,
    )
```

This limitation is inherent to partially homomorphic encryption and applies to all PHE schemes implemented in LightPHE.

Sources: [algorithms/lightphe/models/Tensor.py L326-L347](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L326-L347)

## Performance Considerations

### Parallel Processing Threshold

The dot product operation switches from serial to parallel implementation at 10,000 elements [algorithms/lightphe/models/Tensor.py

109](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L109-L109)

 This threshold balances:

* **Serial overhead**: Simple iteration with minimal overhead
* **Parallel overhead**: Process spawning, inter-process communication, result aggregation
* **CPU utilization**: Maximizes CPU usage for large computations

### Multiprocessing Configuration

The parallel implementation [algorithms/lightphe/models/Tensor.py L111-L127](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L111-L127)

:

```
num_workers = min(
    len(encrypted_tensor.fractions), 
    multiprocessing.cpu_count()
)
```

* **Worker count**: Minimum of tensor size and CPU count prevents spawning unnecessary processes
* **Pool context**: Uses `contextlib.closing()` to ensure proper cleanup
* **Apply async**: Each chunk is processed asynchronously for maximum parallelism
* **Map-reduce pattern**: Partial sums are combined sequentially after parallel computation

For more details on the parallel processing implementation, see [Parallel Processing](/pfsongzw/1213/5.2-parallel-processing).

Sources: [algorithms/lightphe/models/Tensor.py L109-L139](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L109-L139)

## Limitations and Constraints

### Multiplicative Homomorphism Requirements

Element-wise multiplication of encrypted tensors [algorithms/lightphe/models/Tensor.py L175-L209](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L175-L209)

 requires a **multiplicative homomorphic** cryptosystem. Supported schemes:

* RSA (multiplicative)
* Regular ElGamal (multiplicative)

Additive-only schemes (Paillier, Damgård-Jurik, etc.) cannot perform `EncryptedTensor * EncryptedTensor` but can perform scalar multiplication.

### Plaintext Multiplication Sign Requirements

Element-wise multiplication with a plain list [algorithms/lightphe/models/Tensor.py L218-L224](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L218-L224)

 requires all values (both encrypted and plain) to be **positive**:

```
if any(i < 0 for i in other) or any(
    fraction.sign < 0 for fraction in self.fractions
):
    raise ValueError(
        "all items in the plain and encrypted tensor must be positive"
        " to perform element wise multiplication"
    )
```

This restriction exists because the fraction encoding scheme cannot properly handle sign propagation in mixed positive/negative multiplication within the homomorphic domain.

### Tensor Size Matching

All binary operations (`__add__`, `__mul__`, `__matmul__`) require **matching tensor sizes**:

```
if len(self.fractions) != len(other.fractions):
    raise ValueError("Tensor sizes must be equal in homomorphic multiplication")
```

Broadcasting (as in NumPy) is not supported.

Sources: [algorithms/lightphe/models/Tensor.py L175-L224](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L175-L224)

 [algorithms/lightphe/models/Tensor.py L311-L312](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L311-L312)