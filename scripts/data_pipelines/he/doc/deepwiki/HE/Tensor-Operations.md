# Tensor Operations

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/commons/phe_utils.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py)
> * [algorithms/lightphe/models/Tensor.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py)

## Purpose and Scope

This document explains how LightPHE supports homomorphic operations on encrypted tensors (vectors and matrices). When a list is passed to the `encrypt` method, LightPHE creates an `EncryptedTensor` object that supports element-wise addition, element-wise and scalar multiplication, and dot products - all performed directly on encrypted data without decryption.

For detailed information about the float encoding mechanism, see [Fraction Encoding](/pfsongzw/1213/5.1-fraction-encoding). For parallel processing implementation details, see [Parallel Processing](/pfsongzw/1213/5.2-parallel-processing). For supported linear algebra operations, see [Homomorphic Linear Algebra](/pfsongzw/1213/5.3-homomorphic-linear-algebra).

**Sources:** [algorithms/lightphe/__init__.py L160-L195](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L195)

 [algorithms/lightphe/models/Tensor.py L51-L352](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L51-L352)

---

## Data Structures

### EncryptedTensor Class

The `EncryptedTensor` class is the core data structure for homomorphic tensor operations. It stores a list of encrypted values encoded as `Fraction` objects, along with a reference to the cryptosystem and precision setting.

**Class Attributes:**

| Attribute | Type | Description |
| --- | --- | --- |
| `fractions` | `List[Fraction]` | List of encrypted tensor elements, each represented as a `Fraction` |
| `cs` | `Homomorphic` | Reference to the cryptosystem (with private key removed) |
| `precision` | `int` | Number of decimal places preserved during encryption (default: 5) |

The class implements Python's magic methods to enable natural mathematical operations: `__add__`, `__mul__`, `__rmul__`, and `__matmul__` for dot products.

**Sources:** [algorithms/lightphe/models/Tensor.py L51-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L51-L72)

### Fraction Class

The `Fraction` class encodes a single encrypted number (integer or float) as a rational number to enable homomorphic arithmetic while preserving precision and sign information.

**Class Attributes:**

| Attribute | Type | Description |
| --- | --- | --- |
| `dividend` | `Union[int, tuple, list]` | Encrypted numerator (may be negative) |
| `abs_dividend` | `Union[int, tuple, list]` | Encrypted absolute value of numerator |
| `divisor` | `Union[int, tuple, list]` | Encrypted denominator (always positive) |
| `sign` | `int` | Sign of the value: `1` for positive, `-1` for negative |

The separation of `dividend` and `abs_dividend` is crucial because homomorphic encryption schemes cannot directly compare or determine the sign of encrypted values. By storing both the signed and unsigned versions, operations can track signs explicitly.

**Sources:** [algorithms/lightphe/models/Tensor.py L20-L49](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L20-L49)

---

## Tensor Encryption Workflow

```mermaid
sequenceDiagram
  participant User
  participant LightPHE
  participant encrypt_float
  participant phe_utils
  participant Cryptosystem
  participant Pool

  User->LightPHE: encrypt([1.5, 2.7, 3.14])
  LightPHE->Cryptosystem: __encrypt_tensors()
  LightPHE->Cryptosystem: encrypt(0) → encrypted_zero
  LightPHE->Pool: encrypt(10^precision) → divisor_encrypted
  Pool->encrypt_float: Create worker pool
  encrypt_float->Cryptosystem: encrypt_float(value, divisor_encrypted, cs, precision, encrypted_zero)
  encrypt_float->phe_utils: Return Fraction(encrypted_zero, divisor_encrypted)
  phe_utils-->encrypt_float: encrypt(value * 10^precision)
  encrypt_float->Cryptosystem: Create Fraction with encrypted dividend
  encrypt_float-->Pool: fractionize(value, modulo, precision)
  Pool-->LightPHE: integer_value, scaling_factor
  LightPHE-->User: encrypt(integer_value)
```

**Tensor Encryption Process**

### Pre-computation Phase

Before encrypting individual elements, the system pre-computes two commonly needed encrypted values to avoid redundant encryption operations:

1. **Encrypted zero** (`encrypted_zero`): Used when a tensor element is exactly zero, which is common in sparse data structures like neural network embeddings.
2. **Encrypted divisor** (`divisor_encrypted`): The value `10^precision` encrypted once and reused for all elements.

This optimization is implemented in [algorithms/lightphe/__init__.py L229-L230](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L229-L230)

### Parallel Encryption

The system determines the number of worker processes based on available CPU cores and tensor size:

```
num_workers = min(len(tensor), 2 * multiprocessing.cpu_count())
```

Each element is encrypted by a separate worker process using `pool.apply_async`, which calls the `encrypt_float` function. The workers run in parallel, and results are collected via the `tqdm` progress bar iterator.

**Sources:** [algorithms/lightphe/__init__.py L218-L273](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L273)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

### Float-to-Fraction Encoding

The `encrypt_float` function handles three cases:

1. **Zero values**: Directly use pre-computed `encrypted_zero` [algorithms/lightphe/__init__.py L402-L409](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L402-L409)
2. **Integer values**: Multiply by `10^precision` to align with divisor, then encrypt [algorithms/lightphe/__init__.py L410-L427](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L410-L427)
3. **Float values**: Use `phe_utils.fractionize` to convert to integer representation, then encrypt [algorithms/lightphe/__init__.py L428-L459](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L428-L459)

The `fractionize` function in [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L72)

 converts a float like `3.14159` with `precision=5` into an integer `314159` and scaling factor `100000`, which are then stored as encrypted dividend and divisor.

**Sources:** [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

 [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L72)

---

## Tensor Decryption Workflow

```mermaid
flowchart TD

Start["EncryptedTensor"]
Loop["For each Fraction in fractions"]
ExtractSign["Extract sign from Fraction"]
DecryptDiv["Decrypt abs_dividend → abs_numerator"]
DecryptDivisor["Decrypt divisor → denominator"]
Compute["Compute: sign * abs_numerator / denominator"]
Append["Append to plain_tensor list"]
Check["More fractions?"]
Return["Return plain_tensor: List[Union[int, float]]"]

    Start --> Loop
    Loop --> ExtractSign
    Loop --> DecryptDiv
    Loop --> DecryptDivisor
    DecryptDiv --> Compute
    DecryptDivisor --> Compute
    ExtractSign --> Compute
    Compute --> Append
    Append --> Check
    Check --> Loop
    Check --> Return
```

**Tensor Decryption Process**

The decryption process is straightforward and serial. For each `Fraction` in the `EncryptedTensor`:

1. Extract the `sign` field (stored in plaintext)
2. Decrypt `abs_dividend` to get the absolute numerator
3. Decrypt `divisor` to get the denominator
4. Compute: `result = sign * abs_numerator / divisor`

This recovers the original value with the precision specified during encryption. The implementation is in [algorithms/lightphe/__init__.py L274-L299](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L274-L299)

**Example:**

* Encrypted: `Fraction(dividend=E(314159), abs_dividend=E(314159), divisor=E(100000), sign=1)`
* Decrypted: `sign=1`, `abs_dividend=314159`, `divisor=100000`
* Result: `1 * 314159 / 100000 = 3.14159`

**Sources:** [algorithms/lightphe/__init__.py L274-L299](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L274-L299)

---

## Homomorphic Operations

### Element-wise Addition

```mermaid
flowchart TD

A["EncryptedTensor Afractions: [Fa1, Fa2, Fa3]"]
Add["add"]
B["EncryptedTensor Bfractions: [Fb1, Fb2, Fb3]"]
Loop["For i in range(len(fractions))"]
AddDiv["cs.add(Fai.dividend, Fbi.dividend)"]
AddAbsDiv["cs.add(Fai.abs_dividend, Fbi.abs_dividend)"]
KeepDivisor["Keep Fai.divisor"]
ComputeSign["Compute result sign"]
NewFrac["New Fraction(dividend, abs_dividend, divisor, sign)"]
Result["EncryptedTensorfractions: [Fr1, Fr2, Fr3]"]

    A --> Add
    B --> Add
    Add --> Loop
    Loop --> AddDiv
    Loop --> AddAbsDiv
    Loop --> KeepDivisor
    Loop --> ComputeSign
    AddDiv --> NewFrac
    AddAbsDiv --> NewFrac
    KeepDivisor --> NewFrac
    ComputeSign --> NewFrac
    NewFrac --> Result
```

**Addition Implementation**

The `__add__` method performs element-wise addition of two encrypted tensors. Since both tensors share the same encrypted divisor (assuming they were encrypted with the same precision), only the dividends need to be added homomorphically.

**Sign Handling:**

* If both fractions have `sign = -1`: Result has `sign = -1`
* If signs differ: Result sign is indeterminate (a limitation of PHE); the system assumes positive and logs a warning [algorithms/lightphe/models/Tensor.py L336-L340](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L336-L340)
* If both positive: Result has `sign = 1`

**Sources:** [algorithms/lightphe/models/Tensor.py L303-L352](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L303-L352)

### Scalar and Element-wise Multiplication

The `__mul__` method supports three multiplication modes:

| Mode | Example | Behavior |
| --- | --- | --- |
| **Scalar (int/float)** | `encrypted_tensor * 5` | Multiply each element by constant using `cs.multiply_by_constant` |
| **Plain tensor (list)** | `encrypted_tensor * [2, 3, 4]` | Element-wise multiplication with plaintext values |
| **Encrypted tensor** | `encrypted_tensor1 * encrypted_tensor2` | Element-wise homomorphic multiplication |

```mermaid
flowchart TD

Start["mul(other)"]
CheckType["Type of 'other'?"]
ETMul["Element-wise encrypted multiplication"]
ListMul["Element-wise plaintext multiplication"]
ScalarMul["Scalar multiplication"]
Error["Raise ValueError"]
ETLoop["For each i:cs.multiply(Ai.dividend, Bi.dividend)cs.multiply(Ai.abs_dividend, Bi.abs_dividend)cs.multiply(Ai.divisor, Bi.divisor)"]
ETFrac["Create new Fractionssign = Ai.sign * Bi.sign"]
ListLoop["For each i:fractionize(list[i])Ciphertext * plaintext_dividendCiphertext * plaintext_divisor"]
ListFrac["Create new Fractions"]
ScalarLoop["For each fraction:cs.multiply_by_constant(dividend, scalar)cs.multiply_by_constant(abs_dividend, scalar)"]
ScalarFrac["Keep same divisorUpdate sign if scalar < 0"]
Return["Return EncryptedTensor"]

    Start --> CheckType
    CheckType --> ETMul
    CheckType --> ListMul
    CheckType --> ScalarMul
    CheckType --> Error
    ETMul --> ETLoop
    ETLoop --> ETFrac
    ListMul --> ListLoop
    ListLoop --> ListFrac
    ScalarMul --> ScalarLoop
    ScalarLoop --> ScalarFrac
    ETFrac --> Return
    ListFrac --> Return
    ScalarFrac --> Return
```

**Key Implementation Details:**

1. **Encrypted × Encrypted** [algorithms/lightphe/models/Tensor.py L175-L209](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L175-L209)

: Multiplies all three components (dividend, abs_dividend, divisor) homomorphically. The result's precision is `2 * original_precision`.
2. **Encrypted × Plaintext List** [algorithms/lightphe/models/Tensor.py L211-L259](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L211-L259)

: Uses `fractionize` to convert each plaintext value, then performs homomorphic multiplication with constants.
3. **Encrypted × Scalar** [algorithms/lightphe/models/Tensor.py L261-L285](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L261-L285)

: Uses the cryptosystem's `multiply_by_constant` method, which is more efficient than full homomorphic multiplication.

**Sources:** [algorithms/lightphe/models/Tensor.py L164-L289](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L164-L289)

### Dot Product (Matrix Multiplication)

```mermaid
sequenceDiagram
  participant User
  participant EncTensor
  participant Mul
  participant Matmul
  participant Chunk
  participant Pool
  participant Sum

  User->EncTensor: tensor1 @ tensor2
  EncTensor->Matmul: __matmul__(tensor2)
  Matmul->Mul: self.__mul__(tensor2)
  Mul-->Matmul: element_wise_product (EncryptedTensor)
  Matmul->Chunk: chunkify(fractions, num_workers)
  Chunk-->Matmul: List of chunks
  Matmul->Pool: apply_async(sum_fractions_chunk, chunk, cs)
  Pool->Sum: sum_fractions_chunk(chunk, cs)
  Sum-->Pool: Sequentially add fractions in chunk
  Pool-->Matmul: Partial sum (Ciphertext)
  Matmul-->User: List of partial_sums
```

**Dot Product Implementation**

The `__matmul__` method computes the dot product of two tensors: `A · B = Σ(Ai × Bi)`. The implementation has two phases:

1. **Element-wise multiplication**: Calls `__mul__` to compute `[A1×B1, A2×B2, ..., An×Bn]`
2. **Summation**: Adds all products together

**Parallel Processing for Large Tensors:**

When the tensor has more than 10,000 elements [algorithms/lightphe/models/Tensor.py

109](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L109-L109)

 the summation phase uses multiprocessing:

1. Split fractions into chunks using `chunkify(fractions, num_workers)` [algorithms/lightphe/models/Tensor.py L371-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L371-L381)
2. Each worker computes partial sum for its chunk via `sum_fractions_chunk` [algorithms/lightphe/models/Tensor.py L384-L389](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L384-L389)
3. Main process performs map-reduce to combine partial sums [algorithms/lightphe/models/Tensor.py L130-L133](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L130-L133)

For small tensors, a simple serial summation loop is used [algorithms/lightphe/models/Tensor.py L140-L160](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L140-L160)

**Sources:** [algorithms/lightphe/models/Tensor.py L88-L162](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L88-L162)

 [algorithms/lightphe/models/Tensor.py L371-L389](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L371-L389)

---

## Helper Functions and Utilities

### cast_ciphertext

The `cast_ciphertext` function [algorithms/lightphe/models/Tensor.py L354-L368](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L354-L368)

 converts raw encrypted values (integers or tuples) into `Ciphertext` objects that support operator overloading for homomorphic operations. It infers the algorithm name from the cryptosystem class and wraps the value appropriately.

**Usage:**

```
# Convert encrypted dividend to Ciphertext for addition
sum_dividend = cast_ciphertext(cs=self.cs, value=encrypted_tensor.fractions[0].abs_dividend)
```

### chunkify

The `chunkify` function [algorithms/lightphe/models/Tensor.py L371-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L371-L381)

 splits a list into approximately equal chunks for parallel processing. It handles remainder elements by distributing them across the first few chunks.

**Example:**

```
chunks = chunkify([1,2,3,4,5,6,7], n=3)
# Returns: [[1,2,3], [4,5], [6,7]]
```

### sum_fractions_chunk

The `sum_fractions_chunk` function [algorithms/lightphe/models/Tensor.py L384-L389](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L384-L389)

 is the worker function for parallel summation. It receives a chunk of `Fraction` objects and returns their sum as a `Ciphertext`.

**Sources:** [algorithms/lightphe/models/Tensor.py L354-L389](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L354-L389)

---

## Precision Considerations

The `precision` parameter determines how many decimal places are preserved during tensor operations. It is set during `LightPHE` initialization [algorithms/lightphe/__init__.py

53](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L53-L53)

 and defaults to 5.

**Trade-offs:**

| Precision | Pros | Cons |
| --- | --- | --- |
| Low (1-3) | Smaller ciphertexts, faster operations | Loss of accuracy for floats |
| Medium (5) | Good balance for most applications | Default setting |
| High (7-10) | Maximum accuracy | Larger ciphertexts, slower operations, potential overflow |

**Note:** After homomorphic multiplication of two encrypted tensors, the effective precision doubles (e.g., `precision=5` becomes `precision=10`), which must be accounted for during decryption.

**Sources:** [algorithms/lightphe/__init__.py L47-L56](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L47-L56)

 [algorithms/lightphe/__init__.py L383-L389](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L389)

---

## Usage Example

```
from lightphe import LightPHE

# Initialize with desired precision
phe = LightPHE(algorithm_name="Paillier", precision=5)

# Encrypt tensors
tensor1 = phe.encrypt([1.5, 2.0, 3.5])
tensor2 = phe.encrypt([0.5, 1.0, 1.5])

# Homomorphic operations
result_add = tensor1 + tensor2          # Element-wise addition
result_mul = tensor1 * 2                # Scalar multiplication  
result_elem_mul = tensor1 * tensor2     # Element-wise multiplication
result_dot = tensor1 @ tensor2          # Dot product

# Decrypt results
plain_add = phe.decrypt(result_add)     # [2.0, 3.0, 5.0]
plain_dot = phe.decrypt(result_dot)     # [8.5] (single element)
```

**Sources:** [algorithms/lightphe/__init__.py L160-L195](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L195)

 [algorithms/lightphe/models/Tensor.py L88-L352](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L88-L352)