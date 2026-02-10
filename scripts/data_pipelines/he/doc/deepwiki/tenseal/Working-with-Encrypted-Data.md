# Working with Encrypted Data

> **Relevant source files**
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)

## Purpose and Scope

This page provides an overview of TenSEAL's encrypted data structures and the fundamental concepts for performing computations on encrypted data. It covers the available data types (`BFVVector`, `CKKSVector`, `CKKSTensor`, `PlainTensor`), the encryption/decryption lifecycle, and how operations are evaluated on ciphertexts.

For detailed information on specific topics, see:

* **Data structure details and serialization**: [Encrypted Vectors and Tensors](/pfsongzw/TenSEAL/4.1-encrypted-vectors-and-tensors)
* **Arithmetic operations**: [Basic Operations](/pfsongzw/TenSEAL/4.2-basic-operations)
* **Matrix multiplication, convolution, and advanced features**: [Advanced Operations](/pfsongzw/TenSEAL/4.3-advanced-operations)
* **Automatic relinearization, rescaling, and modulus switching**: [Automatic Optimization Features](/pfsongzw/TenSEAL/4.4-automatic-optimization-features)
* **Context creation and key management**: [TenSEAL Context](/pfsongzw/TenSEAL/3.2-tenseal-context)
* **Scheme-specific details**: [BFV Scheme](/pfsongzw/TenSEAL/3.3.1-bfv-scheme) and [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme)

---

## Encrypted Data Types Overview

TenSEAL provides four primary data structures for working with encrypted data, each serving different use cases:

| Type | Scheme | Dimensionality | Data Type | Primary Use Case |
| --- | --- | --- | --- | --- |
| `BFVVector` | BFV | 1D | Integers | Exact integer computations |
| `CKKSVector` | CKKS | 1D | Real/Complex | Machine learning (compact storage) |
| `CKKSTensor` | CKKS | N-D | Real/Complex | Machine learning (tensorial operations) |
| `PlainTensor` | N/A | N-D | Any | Intermediate representation for encryption |

**Sources:** [Tutorial 0 - Getting Started.ipynb

169-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L169-L174)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

275-282](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L275-L282)

### Encrypted Data Type Hierarchy

```mermaid
flowchart TD

subgraph CKKS_Scheme__Approximate_Real_Encryption ["CKKS Scheme - Approximate Real Encryption"]
end

subgraph BFV_Scheme__Integer_Encryption ["BFV Scheme - Integer Encryption"]
end

subgraph Plain_Data_Representations ["Plain Data Representations"]
end

LIST["Python List/NumPy Array"]
PT["PlainTensorts.plain_tensor()"]
BFVV["BFVVectorts.bfv_vector()"]
CKKSV["CKKSVectorts.ckks_vector()"]
CKKST["CKKSTensorts.ckks_tensor()"]

    LIST --> PT
    PT --> BFVV
    PT --> CKKSV
    PT --> CKKST
    LIST --> BFVV
    LIST --> CKKSV
    LIST --> CKKST
    BFVV --> LIST
    CKKSV --> LIST
    CKKST --> LIST
    CKKSV --> CKKST
    CKKST --> CKKSV
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

213-282](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L213-L282)

---

## The Encryption/Decryption Lifecycle

### Encoding and Encryption Pipeline

Homomorphic encryption in TenSEAL involves two distinct stages: **encoding** (converting data to polynomial representation) and **encryption** (converting plaintext polynomial to ciphertext). These operations are performed automatically when creating encrypted vectors or tensors.

```mermaid
flowchart TD

subgraph TenSEAL_Context ["TenSEAL Context"]
end

subgraph Encryption_Stage ["Encryption Stage"]
end

subgraph Encoding_Stage ["Encoding Stage"]
end

subgraph User_Input ["User Input"]
end

DATA["Raw Data[60, 66, 73, 81, 90]"]
ENCODE["Encode to Plaintext PolynomialScheme-specific encoding"]
PT["Plaintext PolynomialCoefficients in polynomial ring"]
ENCRYPT["Encrypt with Public Keyor Secret Key (symmetric mode)"]
CT["CiphertextBFVVector/CKKSVector/CKKSTensor"]
CTX["TenSEALContext- Scheme parameters- Keys- Auto features"]
DECRYPT["Decrypt with Secret Key"]
DECODE["Decode Polynomial"]
RESULT["Decrypted ResultPython List"]

    DATA --> ENCODE
    ENCODE --> PT
    PT --> ENCRYPT
    ENCRYPT --> CT
    CTX --> ENCODE
    CTX --> ENCRYPT
    CT --> DECRYPT
    DECRYPT --> DECODE
    DECODE --> RESULT
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

25-51](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L25-L51)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

241-262](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L241-L262)

### CKKS-Specific Encoding Details

For CKKS, the encoding process converts vectors of real or complex numbers into plaintext polynomials using a scaling factor for precision control:

```mermaid
flowchart TD

subgraph Precision_Control ["Precision Control"]
end

subgraph SIMD_Batching ["SIMD Batching"]
end

subgraph CKKS_Encoding_Process ["CKKS Encoding Process"]
end

VEC["Real/Complex VectorN/2 elements max(N = poly_modulus_degree)"]
SCALE["Apply Scaling Factorglobal_scale or specified scalee.g., 2^20, 2^40"]
POLY["Plaintext PolynomialCoefficients in Z[X]/(X^N + 1)"]
BATCH["Batching Property:Operations applied slot-wiseEnables vectorization"]
PREC["Scaling factor controls:- Binary precision- Approximation error- Noise budget"]

    VEC --> SCALE
    SCALE --> POLY
    POLY --> BATCH
    SCALE --> PREC
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

61-93](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L61-L93)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

241-262](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L241-L262)

---

## Creating Encrypted Data

### Direct Construction from Plain Data

TenSEAL provides factory functions that handle encoding and encryption in a single step:

**BFVVector Creation:**

```
# Tutorial 0 example
context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)
plain_vector = [60, 66, 73, 81, 90]
encrypted_vector = ts.bfv_vector(context, plain_vector)
```

**CKKSTensor Creation:**

```
# Tutorial 2 example
context = ts.context(ts.SCHEME_TYPE.CKKS, 8192, coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = pow(2, 40)

# From list with explicit shape
encrypted_tensor = ts.ckks_tensor(context, [1,2,3,4], [2,2])

# From NumPy array
encrypted_from_np = ts.ckks_tensor(context, np.array([5,6,7,8]).reshape([2,2]))
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

169-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L169-L174)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

286-300](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L286-L300)

### Two-Stage Construction via PlainTensor

For more control, data can first be wrapped in a `PlainTensor`, then encrypted:

```mermaid
flowchart TD

DATA["Raw DataList or NumPy array"]
PT["PlainTensorts.plain_tensor(data, shape)"]
ENC["Encrypted Tensorts.ckks_tensor(ctx, pt)"]

    DATA --> PT
    PT --> ENC
    DATA --> ENC
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

213-237](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L213-L237)

---

## Operation Evaluation Modes

TenSEAL supports two modes of operation evaluation, each with different performance characteristics:

### Ciphertext-to-Plaintext (c2p) Operations

Operations between an encrypted value and a plaintext value. These are **significantly faster** than ciphertext-to-ciphertext operations.

```mermaid
flowchart TD

CT1["Encrypted VectorCiphertext"]
PT["Plaintext Vector[1, 2, 3, 4, 5]"]
EVAL["c2p EvaluationSpecial algorithmFaster execution"]
RESULT["Encrypted ResultCiphertext"]

    CT1 --> EVAL
    PT --> EVAL
    EVAL --> RESULT
```

### Ciphertext-to-Ciphertext (c2c) Operations

Operations between two encrypted values. These are **slower** but necessary when both operands must remain private.

```mermaid
flowchart TD

CT1["Encrypted Vector 1Ciphertext"]
CT2["Encrypted Vector 2Ciphertext"]
EVAL["c2c EvaluationComplex algorithmSlower execution"]
RESULT["Encrypted ResultCiphertext"]

    CT1 --> EVAL
    CT2 --> EVAL
    EVAL --> RESULT
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

293-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L293-L325)

### Performance Comparison

The performance difference between c2p and c2c operations is substantial:

| Operation Type | Example | Relative Performance |
| --- | --- | --- |
| c2p multiplication | `encrypted_vector * [1, 2, 3, 4, 5]` | ~12x faster (1.5ms) |
| c2c multiplication | `encrypted_vector1 * encrypted_vector2` | Baseline (18.7ms) |

**Key Principle:** Never encrypt plaintext values unnecessarily. If data does not need privacy protection, use c2p operations.

**Sources:** [Tutorial 0 - Getting Started.ipynb

300-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L300-L325)

---

## Operation Categories

TenSEAL provides three categories of operations on encrypted data:

### Basic Arithmetic Operations

Element-wise operations that work on all encrypted types:

* **Addition:** `encrypted1 + encrypted2` or `encrypted + plaintext`
* **Subtraction:** `encrypted1 - encrypted2` or `encrypted - plaintext`
* **Multiplication:** `encrypted1 * encrypted2` or `encrypted * plaintext`
* **Negation:** `-encrypted`
* **Power:** `encrypted ** n` (integer exponent)
* **Polynomial evaluation:** `encrypted.polyval([coefficients])`

For detailed documentation, see [Basic Operations](/pfsongzw/TenSEAL/4.2-basic-operations).

**Sources:** [Tutorial 0 - Getting Started.ipynb

181-291](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L181-L291)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

305-497](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L305-L497)

### Advanced Operations

Operations for machine learning and linear algebra:

* **Matrix multiplication:** `mm()`, `mm_()`, `matmul()`, `matmul_plain()`
* **Dot product:** `dot()`, `dot_plain()`
* **Convolution:** `conv2d_im2col()` (requires im2col encoding)
* **Vector packing:** `CKKSVector.pack_vectors()`

For detailed documentation, see [Advanced Operations](/pfsongzw/TenSEAL/4.3-advanced-operations).

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

305-333](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L305-L333)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

### Automatic Optimization Operations

Operations performed automatically by TenSEAL after certain computations (unless disabled):

* **Relinearization:** Reduces ciphertext size after multiplication
* **Rescaling:** Controls approximation error growth (CKKS only)
* **Modulus switching:** Manages noise budget (BFV)

These can be disabled via context flags (`auto_relin`, `auto_rescale`, `auto_mod_switch`).

For detailed documentation, see [Automatic Optimization Features](/pfsongzw/TenSEAL/4.4-automatic-optimization-features).

**Sources:** [Tutorial 0 - Getting Started.ipynb

332-366](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L366)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

123-142](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L123-L142)

---

## Decryption and Result Retrieval

### Decryption Methods

All encrypted types provide a `decrypt()` method that requires access to the secret key:

**BFVVector Decryption:**

```
# Returns Python list directly
result = encrypted_vector.decrypt()
# Output: [60, 66, 73, 81, 90]
```

**CKKSTensor/CKKSVector Decryption:**

```
# Returns PlainTensor, call tolist() for Python list
result = encrypted_tensor.decrypt().tolist()
# Output: [[1, 2], [3, 4]]
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

198-236](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L198-L236)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

340-342](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L340-L342)

### Secret Key Requirements

```mermaid
flowchart TD

CTX_PRIVATE["Private Contextis_private() = TrueHolds secret key"]
CTX_PUBLIC["Public Contextis_public() = TrueNo secret key"]
ENCRYPT["Encryption Operationencrypt()"]
DECRYPT["Decryption Operationdecrypt()"]
EVALUATE["Evaluation Operations+, -, *, mm, etc."]
SK["Secret Keycontext.secret_key()"]
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

95-130](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L95-L130)

---

## Common Operations Example

### Complete Workflow

The following diagram illustrates a typical workflow for encrypted computation:

```mermaid
flowchart TD

subgraph subGraph3 ["subGraph3"]
end

subgraph subGraph2 ["subGraph2"]
end

subgraph subGraph1 ["subGraph1"]
end

subgraph subGraph0 ["subGraph0"]
end

CREATE_CTX["Create TenSEALContextts.context(SCHEME, params)"]
GEN_KEYS["Generate KeysAutomatic on context creation"]
SET_SCALE["Set global_scale (CKKS)context.global_scale = 2^20"]
PLAIN_DATA["Plain Data[60, 66, 73, 81, 90]"]
ENCRYPT_OP["Encryptts.bfv_vector(context, data)"]
ENCRYPTED["Encrypted VectorBFVVector instance"]
OP1["Add plaintextencrypted + [1, 2, 3, 4, 5]"]
OP2["Subtract encryptedresult1 - encrypted"]
OP3["Multiply ciphertextsresult2 * result1"]
DECRYPT_OP["Decryptresult.decrypt()"]
FINAL["Final ResultPython list"]

    ENCRYPTED --> OP1
    OP1 --> OP2
    OP2 --> OP3
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-291](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L291)

---

## Size and Shape Properties

### Querying Encrypted Data Properties

Encrypted vectors and tensors expose metadata without requiring decryption:

| Property | Method | Description | Return Type |
| --- | --- | --- | --- |
| Size | `size()` | Number of elements | `int` |
| Shape | `shape` | Tensor dimensions | `list` (CKKSTensor) or `int` (vectors) |

Example:

```
# BFVVector
encrypted_vector.size()  # Returns: 5

# CKKSTensor  
encrypted_tensor.shape   # Returns: [2, 2]
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

169-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L169-L174)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

286-300](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L286-L300)

---

## Operation Compatibility Matrix

Different encrypted types support different operation sets:

| Operation | BFVVector | CKKSVector | CKKSTensor |
| --- | --- | --- | --- |
| Element-wise add/sub/mul | ✓ | ✓ | ✓ |
| Negation | ✓ | ✓ | ✓ |
| Power | ✓ | ✓ | ✓ |
| Polynomial evaluation | ✗ | ✓ | ✓ |
| Matrix multiplication | ✗ | ✓ | ✓ |
| Dot product | ✗ | ✓ | ✓ |
| Convolution (im2col) | ✗ | ✓ | ✗ |
| Reshape/broadcast | ✗ | ✗ | ✓ |
| Vector packing | ✗ | ✓ | ✗ |

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

305-333](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L305-L333)

---

## Next Steps

For more detailed information on specific aspects of working with encrypted data:

* **[Encrypted Vectors and Tensors](/pfsongzw/TenSEAL/4.1-encrypted-vectors-and-tensors)** - Detailed documentation on data structure creation, properties, and serialization
* **[Basic Operations](/pfsongzw/TenSEAL/4.2-basic-operations)** - Complete reference for arithmetic operations and polynomial evaluation
* **[Advanced Operations](/pfsongzw/TenSEAL/4.3-advanced-operations)** - Linear algebra operations including matrix multiplication and convolution
* **[Automatic Optimization Features](/pfsongzw/TenSEAL/4.4-automatic-optimization-features)** - Understanding and controlling relinearization, rescaling, and modulus switching

For understanding how to configure the encryption context and select appropriate parameters:

* **[TenSEAL Context](/pfsongzw/TenSEAL/3.2-tenseal-context)** - Context lifecycle, key management, and configuration
* **[Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters)** - Parameter meanings and interdependencies
* **[Security vs Performance Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs)** - Balancing security, depth, precision, and performance