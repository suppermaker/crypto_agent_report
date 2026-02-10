# Basic Operations

> **Relevant source files**
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)

## Purpose and Scope

This page documents the basic arithmetic operations available on encrypted data structures in TenSEAL. These operations include element-wise addition, subtraction, multiplication, exponentiation, negation, and polynomial evaluation. All operations preserve homomorphic properties, allowing computation directly on encrypted data without decryption.

For information about the encrypted data structures themselves (`BFVVector`, `CKKSVector`, `CKKSTensor`), see [Encrypted Vectors and Tensors](/pfsongzw/TenSEAL/4.1-encrypted-vectors-and-tensors). For advanced operations like matrix multiplication and convolution, see [Advanced Operations](/pfsongzw/TenSEAL/4.3-advanced-operations).

**Sources:** [Tutorial 0 - Getting Started.ipynb

136-296](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L136-L296)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

304-497](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L304-L497)

## Operation Categories

TenSEAL supports two fundamental categories of operations on encrypted data:

| Operation Type | Description | Performance Characteristics | Example |
| --- | --- | --- | --- |
| **Ciphertext-to-Ciphertext (c2c)** | Operations between two encrypted values | Slower; requires more complex HE evaluation | `encrypted_a + encrypted_b` |
| **Ciphertext-to-Plaintext (c2p)** | Operations between encrypted and plaintext values | Significantly faster; plaintext values don't need encryption overhead | `encrypted_a + [1, 2, 3]` |

**Important:** Never encrypt plaintext values unnecessarily just to perform operations. Ciphertext-to-plaintext operations are more efficient and should be used whenever the plaintext operand does not need privacy protection.

**Sources:** [Tutorial 0 - Getting Started.ipynb

296-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L296-L325)

### Operation Performance Comparison

```mermaid
flowchart TD

subgraph CiphertexttoCiphertext_c2c ["Ciphertext-to-Ciphertext (c2c)"]
end

subgraph CiphertexttoPlaintext_c2p ["Ciphertext-to-Plaintext (c2p)"]
end

ENC2["Encrypted Vector A"]
C2C_OP["Complex Evaluation~18ms"]
ENC3["Encrypted Vector B"]
RESULT2["Encrypted Result"]
ENC1["Encrypted Vector"]
C2P_OP["Efficient Evaluation~1.5ms"]
PLAIN["Plain Vector[1,2,3,4,5]"]
RESULT1["Encrypted Result"]
```

**Performance Benchmark:** The c2p multiplication is approximately **12x faster** than c2c multiplication for typical vector operations.

**Sources:** [Tutorial 0 - Getting Started.ipynb

300-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L300-L325)

## Element-wise Arithmetic Operations

### Addition

Addition is supported both between two encrypted tensors (c2c) and between an encrypted tensor and a plaintext value (c2p). The operation is performed element-wise across the vectors or tensors.

**BFV Example:**

```
# Setup from Tutorial 0
plain_vector = [60, 66, 73, 81, 90]
encrypted_vector = ts.bfv_vector(context, plain_vector)

# Ciphertext-to-plaintext addition
add_result = encrypted_vector + [1, 2, 3, 4, 5]
# Decrypts to: [61, 68, 76, 85, 95]

# Ciphertext-to-ciphertext addition
encrypted_add = add_result + sub_result
# Decrypts to: [120, 132, 146, 162, 180]
```

**CKKS Example:**

```
# Setup from Tutorial 2
plain1 = ts.plain_tensor([1,2,3,4], [2,2])
encrypted_tensor1 = ts.ckks_tensor(context, plain1)
encrypted_tensor2 = ts.ckks_tensor(context, plain2)

# Encrypted tensor addition
result = encrypted_tensor1 + encrypted_tensor2
# Element-wise addition of 2x2 tensors
```

**API Methods:**

* `BFVVector.__add__(other)` - BFV vector addition
* `CKKSVector.__add__(other)` - CKKS vector addition
* `CKKSTensor.__add__(other)` - CKKS tensor addition
* Supports both encrypted and plaintext operands

**Sources:** [Tutorial 0 - Getting Started.ipynb

186-200](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L186-L200)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

349-361](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L349-L361)

### Subtraction

Subtraction follows the same pattern as addition, supporting both c2c and c2p operations element-wise.

**BFV Example:**

```
sub_result = encrypted_vector - [1, 2, 3, 4, 5]
# Decrypts to: [59, 64, 70, 77, 85]

encrypted_sub = encrypted_add - encrypted_vector
# Decrypts to: [60, 66, 73, 81, 90]
```

**CKKS Example:**

```
result = encrypted_tensor1 - encrypted_tensor2
# Element-wise subtraction
```

**API Methods:**

* `BFVVector.__sub__(other)` - BFV vector subtraction
* `CKKSVector.__sub__(other)` - CKKS vector subtraction
* `CKKSTensor.__sub__(other)` - CKKS tensor subtraction

**Sources:** [Tutorial 0 - Getting Started.ipynb

202-218](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L202-L218)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

364-378](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L364-L378)

### Multiplication

Element-wise multiplication is a fundamental operation in homomorphic encryption. For encrypted-to-encrypted multiplication, TenSEAL automatically performs **relinearization** and **rescaling** (for CKKS) to manage ciphertext size and noise growth.

```mermaid
flowchart TD

subgraph Multiplication_Operation_Flow ["Multiplication Operation Flow"]
end

INPUT1["Encrypted Input A"]
MULT_OP["Element-wise Multiplication"]
INPUT2["Encrypted or Plain Input B"]
CHECK["Input BEncrypted?"]
RELIN["Automatic Relinearizationcontext.auto_relin = True"]
OUTPUT["Encrypted ResultSize = 2"]
RESCALE["Automatic Rescaling (CKKS)context.auto_rescale = True"]

    CHECK --> RELIN
    CHECK --> OUTPUT
    RELIN --> RESCALE
    RESCALE --> OUTPUT
```

**BFV Example:**

```
mul_result = encrypted_vector * [1, 2, 3, 4, 5]
# Decrypts to: [60, 132, 219, 324, 450]

encrypted_mul = encrypted_add * encrypted_sub
# Decrypts to: [7200, 8712, 10658, 13122, 16200]
```

**CKKS Example:**

```
# Encrypted-to-encrypted multiplication
result = encrypted_tensor1 * encrypted_tensor2

# Encrypted-to-plaintext multiplication  
plain = ts.plain_tensor([5,6,7,8], [2,2])
result = encrypted_tensor1 * plain
```

**Automatic Optimizations:**

* **Relinearization:** Reduces ciphertext size from K+1 to 2 after multiplication
* **Rescaling (CKKS only):** Manages scaling factor to prevent approximation error growth

**Sources:** [Tutorial 0 - Getting Started.ipynb

220-290](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L220-L290)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

380-420](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L380-L420)

 [Tutorial 0 - Getting Started.ipynb

332-356](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L356)

## Unary Operations

### Negation

Negation inverts the sign of all elements in an encrypted vector or tensor.

**CKKS Example:**

```
result = -encrypted_tensor1
# If plain1 = [[1,2],[3,4]], result decrypts to [[-1,-2],[-3,-4]]
```

**API Methods:**

* `BFVVector.__neg__()`
* `CKKSVector.__neg__()`
* `CKKSTensor.__neg__()`

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

422-437](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L422-L437)

### Square

Squaring is equivalent to `power(2)` but may be optimized internally. Available on CKKS tensors.

**API Methods:**

* `CKKSTensor.square()` - Returns new squared tensor
* `CKKSTensor.square_()` - In-place squaring (used in neural network layers)

**Usage in Neural Networks:**

```
# From ConvMNIST model in Tutorial 2
out = ts.CKKSVector.pack_vectors(channels)
out.square_()  # Activation function
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

### Power

Exponentiation raises each element to a specified integer power. This consumes multiplicative depth proportional to the power value.

**CKKS Example:**

```
result = encrypted_tensor1 ** 3
# If plain1 = [[1,2],[3,4]], result decrypts to [[1,8],[27,64]]
```

**API Methods:**

* `CKKSVector.__pow__(power)` - CKKS vector power
* `CKKSTensor.__pow__(power)` - CKKS tensor power

**Performance Note:** Each multiplication level consumes one prime from the coefficient modulus. For `power = 3`, this requires 2 multiplication levels (x² then x² * x).

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

440-454](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L440-L454)

## Polynomial Evaluation

### Overview

The `polyval` operation evaluates a polynomial with encrypted data as the variable. This is a powerful primitive for approximating non-linear functions like sigmoid, which are otherwise not directly computable on encrypted data.

**Polynomial Form:** Given coefficients `[c₀, c₁, c₂, ..., cₙ]`, computes:

```
P(X) = c₀ + c₁X + c₂X² + ... + cₙXⁿ
```

### Basic Polynomial Evaluation

**Example: P(X) = 1 + X² + X³**

```
result = encrypted_tensor1.polyval([1, 0, 1, 1])
# Coefficients: [c₀=1, c₁=0, c₂=1, c₃=1]
# If X = [[1,2],[3,4]]
# Result = [[3, 13], [37, 85]]
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

456-473](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L456-L473)

### Function Approximation: Sigmoid

A critical use case for polynomial evaluation is approximating activation functions in encrypted neural networks. The sigmoid function cannot be directly computed on encrypted data, but can be approximated using a degree-3 polynomial.

**Sigmoid Approximation:**

```
σ(x) ≈ 0.5 + 0.197x - 0.004x³
```

```mermaid
flowchart TD

subgraph Sigmoid_Approximation_on_Encrypted_Data ["Sigmoid Approximation on Encrypted Data"]
end

ENC_INPUT["Encrypted Input X"]
POLYVAL["polyval operationcoeffs = [0.5, 0.197, 0, -0.004]"]
EXPAND["Expand to polynomial:P(X) = 0.5 + 0.197X + 0·X² - 0.004X³"]
EVAL["Homomorphic Evaluation:- Compute X²- Compute X³- Multiply by coefficients- Sum terms"]
ENC_OUTPUT["Encrypted Result≈ sigmoid(X)"]

    POLYVAL --> EXPAND
    EXPAND --> EVAL
```

**Implementation Example:**

```
# From Tutorial 2
result = encrypted_tensor1.polyval([0.5, 0.197, 0, -0.004])
# Approximates sigmoid activation on encrypted data
```

**Multiplicative Depth:** This approximation requires depth = 3 (for computing X³), consuming 3 primes from the coefficient modulus.

**Reference:** This approximation is from the paper ["Logistic regression over encrypted data from fully homomorphic encryption"](https://eprint.iacr.org/2018/462.pdf) by Hao Chen et al.

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

475-496](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L475-L496)

## Supported Operations by Type

The following table summarizes which operations are available for each encrypted data type:

| Operation | BFVVector | CKKSVector | CKKSTensor | Notes |
| --- | --- | --- | --- | --- |
| `__add__` (addition) | ✓ | ✓ | ✓ | c2c and c2p |
| `__sub__` (subtraction) | ✓ | ✓ | ✓ | c2c and c2p |
| `__mul__` (multiplication) | ✓ | ✓ | ✓ | c2c and c2p |
| `__neg__` (negation) | ✓ | ✓ | ✓ | Unary operation |
| `__pow__` (power) | ✗ | ✓ | ✓ | CKKS only |
| `square()` | ✗ | ✓ | ✓ | CKKS only |
| `polyval()` | ✗ | ✓ | ✓ | CKKS only |

**BFV Limitations:** BFV is designed for exact integer arithmetic and does not support power or polynomial evaluation. For these operations, use CKKS scheme.

**Sources:** [Tutorial 0 - Getting Started.ipynb

176-182](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L176-L182)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

304-333](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L304-L333)

## Operation Implementation Details

### Python Operator Overloading

TenSEAL provides intuitive Python syntax through operator overloading:

```
# These are equivalent:
result1 = encrypted_vector.__add__(plain_vector)
result2 = encrypted_vector + plain_vector

# These are equivalent:
result3 = encrypted_tensor.__mul__(other_encrypted)  
result4 = encrypted_tensor * other_encrypted
```

### Automatic Context Management

All operations automatically use the `TenSEALContext` associated with the encrypted data structure. The context holds:

* Encryption scheme parameters
* Cryptographic keys (secret, public, relinearization, Galois)
* Global scale factor (for CKKS)
* Automatic optimization flags (`auto_relin`, `auto_rescale`, `auto_mod_switch`)

**Example Context Configuration:**

```
# From Tutorial 0
context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)

# Automatic features are enabled by default
assert context.auto_relin == True
assert context.auto_rescale == True  
assert context.auto_mod_switch == True
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-92](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L92)

 [Tutorial 0 - Getting Started.ipynb

332-365](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L365)

### Return Types and Method Chaining

Operations return new encrypted objects of the same type, enabling method chaining:

```
# Method chaining example
result = (encrypted_vector + [1, 2, 3])
         .subtract([0, 1, 0])
         .multiply(encrypted_other)
         
# Each operation returns an encrypted object
```

## Decryption for Verification

All encrypted types provide a `decrypt()` method that requires the secret key from the context:

```
# BFV decryption
plain_result = encrypted_vector.decrypt()  # Returns list

# CKKS decryption  
plain_result = encrypted_tensor.decrypt()  # Returns PlainTensor
plain_list = encrypted_tensor.decrypt().tolist()  # Convert to list
```

**Security Note:** The `decrypt()` method will fail if called on a public context (after `make_context_public()` has been called). Only the party holding the secret key can decrypt.

**Sources:** [Tutorial 0 - Getting Started.ipynb

198-200](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L198-L200)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

340-342](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L340-L342)

## Performance Considerations

### Multiplicative Depth Consumption

Each multiplication operation (including those within `polyval` and `power`) consumes one level of multiplicative depth:

| Operation | Depth Consumed | Notes |
| --- | --- | --- |
| Addition | 0 | No depth consumption |
| Subtraction | 0 | No depth consumption |
| Negation | 0 | No depth consumption |
| Multiplication (c2p) | 0 | Plain multiplication doesn't consume depth |
| Multiplication (c2c) | 1 | Consumes one prime from coefficient modulus |
| `power(n)` | ⌈log₂(n)⌉ | Using binary exponentiation |
| `polyval([..., cₙ])` | ⌈log₂(n)⌉ | Degree n polynomial |

**Planning Depth:** When designing encrypted computations, count the maximum depth needed and ensure your coefficient modulus has enough primes. See [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters) for details.

### Memory and Computational Cost

```mermaid
flowchart TD

subgraph Operation_Cost_Hierarchy_Low_to_High ["Operation Cost Hierarchy (Low to High)"]
end

NEG["NegationCheapest"]
ADD["Addition/SubtractionLow Cost"]
MUL_C2P["c2p MultiplicationModerate Cost"]
MUL_C2C["c2c MultiplicationHigh Cost"]
POLY["Polynomial EvaluationHighest Cost"]

    NEG --> ADD
```

**Optimization Strategies:**

1. **Prefer c2p over c2c:** Use plaintext operands when they don't need encryption
2. **Batch operations:** Utilize SIMD slots efficiently by encoding multiple values
3. **Minimize depth:** Reduce the number of sequential multiplications
4. **Use lower-degree polynomials:** For function approximation, balance accuracy vs. depth

**Sources:** [Tutorial 0 - Getting Started.ipynb

296-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L296-L325)

## Code References Summary

| Functionality | Primary Source | Line Numbers |
| --- | --- | --- |
| BFV basic operations | Tutorial 0 - Getting Started.ipynb | 170-290 |
| CKKS tensor operations | Tutorial 2 - Working with Approximate Numbers.ipynb | 286-420 |
| Polynomial evaluation | Tutorial 2 - Working with Approximate Numbers.ipynb | 456-496 |
| c2c vs c2p performance | Tutorial 0 - Getting Started.ipynb | 300-325 |
| Context auto features | Tutorial 0 - Getting Started.ipynb | 332-365 |
| Sigmoid approximation | Tutorial 2 - Working with Approximate Numbers.ipynb | 475-496 |