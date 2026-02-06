# CKKS Scheme

> **Relevant source files**
> * [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [Tutorial 3 - Benchmarks.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb)

## Purpose and Scope

This page documents the CKKS (Cheon-Kim-Kim-Song) encryption scheme as implemented in TenSEAL. CKKS enables homomorphic encryption over approximate real and complex numbers, making it suitable for privacy-preserving machine learning operations. This page covers the scheme's parameters, encoding/decoding mechanisms, SIMD batching capabilities, scaling factors, key types, and supported operations.

For information about the BFV scheme for exact integer arithmetic, see [BFV Scheme](/pfsongzw/TenSEAL/3.3.1-bfv-scheme). For general context management and lifecycle, see [TenSEAL Context](/pfsongzw/TenSEAL/3.2-tenseal-context). For machine learning applications using CKKS, see [Machine Learning Applications](/pfsongzw/TenSEAL/6-machine-learning-applications).

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

1-55](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L1-L55)

## Overview

CKKS is a Leveled Homomorphic Encryption scheme that supports approximate arithmetic over complex numbers (and by extension, real numbers). Unlike BFV which operates on exact integers, CKKS trades exactness for the ability to work with floating-point values, making it particularly well-suited for machine learning and signal processing applications where approximate results are acceptable.

The scheme enables SIMD (Single Instruction, Multiple Data) operations through batching, allowing multiple values to be encrypted in a single ciphertext and operated on in parallel. This significantly improves computational efficiency for vectorized operations common in machine learning.

```mermaid
flowchart TD

subgraph CKKS_Decryption_Pipeline ["CKKS Decryption Pipeline"]
end

subgraph CKKS_Encryption_Pipeline ["CKKS Encryption Pipeline"]
end

V["Vector of Real Numbers[1.5, 2.7, 3.1, ...]"]
E["EncodeTo Plaintext Polynomial"]
ENC["EncryptTo Ciphertext"]
CT["CiphertextReady for Operations"]
CT2["Encrypted Result"]
DEC["DecryptTo Plaintext Polynomial"]
D["DecodeTo Vector"]
V2["Vector of Real Numbers(Approximate)"]

    V --> E
    E --> ENC
    ENC --> CT
    CT2 --> DEC
    DEC --> D
    D --> V2
    CT --> CT2
```

**Key Characteristics:**

* **Approximate arithmetic**: Results have small rounding errors
* **SIMD batching**: Up to N/2 complex numbers per ciphertext (N = poly_modulus_degree)
* **Leveled encryption**: Limited multiplicative depth determined by coefficient modulus
* **Automatic management**: TenSEAL handles rescaling and relinearization by default

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

44-55](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L44-L55)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

422-430](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L422-L430)

## Parameters

CKKS requires three core parameters that balance security, computational capacity, precision, and performance.

### Parameter Configuration Table

| Parameter | Type | Purpose | Impact | Typical Values |
| --- | --- | --- | --- | --- |
| `poly_modulus_degree` | Power of 2 | Polynomial ring dimension | Security, batch size, performance | 4096, 8192, 16384 |
| `coeff_mod_bit_sizes` | List of integers | Prime sizes for coefficient modulus | Multiplicative depth, security | [40, 20, 40] to [60, 40, 40, 60] |
| `global_scale` | Power of 2 | Encoding precision | Decryption accuracy | 2^20 to 2^40 |

### poly_modulus_degree

The polynomial modulus degree (N) determines the size of the polynomial ring used for encryption. This parameter:

* **Must be a power of 2**: 1024, 2048, 4096, 8192, 16384, or 32768
* **Defines batch capacity**: Can batch up to N/2 complex numbers (or N real numbers) in a single ciphertext
* **Affects performance**: Larger values increase computation time and memory usage
* **Impacts security**: Larger values increase security level

**Example configurations:**

* Evaluation only: `poly_mod_degree = 4096` [Tutorial 1

293](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L293-L293)
* Training/deep computation: `poly_mod_degree = 8192` [Tutorial 1

509](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L509-L509)

 [Tutorial 2

536](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L536-L536)

### coeff_mod_bit_sizes

A list of bit sizes used to generate the coefficient modulus primes. This parameter:

* **Determines multiplicative depth**: The length of the list minus 2 indicates the maximum number of consecutive multiplications
* **Each element**: Must be ≤60 bits and congruent to 1 modulo 2×poly_modulus_degree
* **First and last elements**: Special primes used for scaling, typically larger (40-60 bits)
* **Middle elements**: Working primes consumed by multiplications (20-40 bits)

**Example configurations:**

```
# Evaluation context: depth ~1
coeff_mod_bit_sizes = [40, 20, 40]

# Training context: depth ~6
coeff_mod_bit_sizes = [40, 21, 21, 21, 21, 21, 21, 40]
```

**Sources:** [Tutorial 1

294](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L294-L294)

 [Tutorial 1

510](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L510-L510)

 [Tutorial 2

537](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L537-L537)

### global_scale

The scaling factor (Δ) controls the precision of the fixed-point representation used for encoding real numbers into polynomials.

* **Determines precision**: Larger scales provide more bits of precision
* **Consumed by operations**: Each multiplication consumes one level of scale
* **Must match prime sizes**: Typically set to 2^(middle_prime_bits)
* **Common values**: 2^20, 2^21, 2^26, 2^40

**Precision relationship:**

```
precision_bits ≈ log2(global_scale)
```

**Example configurations:**

* Moderate precision: `global_scale = 2^20` [Tutorial 1

298](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L298-L298)
* Standard precision: `global_scale = 2^21` [Tutorial 1

513](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L513-L513)

 [Tutorial 2

539](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L539-L539)
* High precision: `global_scale = 2^26` (for CNN inference)
* Very high precision: `global_scale = 2^40` [Tutorial 2

187](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L187-L187)

**Sources:** [Tutorial 1

298](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L298-L298)

 [Tutorial 1

513](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L513-L513)

 [Tutorial 2

187](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L187-L187)

 [Tutorial 2

539](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L539-L539)

## Context Creation

CKKS contexts are created using `ts.context()` with the `SCHEME_TYPE.CKKS` parameter:

```
# Basic CKKS context
context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[40, 21, 21, 21, 21, 21, 21, 40]
)
context.global_scale = 2 ** 21
context.generate_galois_keys()
```

```mermaid
flowchart TD

subgraph Context_Creation_Code_Flow ["Context Creation Code Flow"]
end

C["ts.context()"]
ST["ts.SCHEME_TYPE.CKKS"]
PMD["poly_modulus_degree"]
CM["coeff_mod_bit_sizes"]
CTX["TenSEALContext Object"]
GS["context.global_scale = 2**21"]
GK["context.generate_galois_keys()"]
RK["context.generate_relin_keys()(auto-generated)"]

    C --> ST
    C --> PMD
    C --> CM
    C --> CTX
    CTX --> GS
    CTX --> GK
    CTX --> RK
```

**Sources:** [Tutorial 1

296](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L296-L296)

 [Tutorial 1

512](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L512-L512)

 [Tutorial 2

200-206](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L200-L206)

 [Tutorial 2

538](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L538-L538)

## Key Types

CKKS requires multiple types of cryptographic keys for different operations.

### Key Generation and Purpose

```mermaid
flowchart TD

subgraph Operations_Requiring_Keys ["Operations Requiring Keys"]
end

subgraph Key_Hierarchy ["Key Hierarchy"]
end

SK["Secret KeyGenerated automaticallyNEVER SHARE"]
PK["Public KeyFor encryptionGenerated automatically"]
RK["Relinearization KeysFor size reduction after multiplicationcontext.generate_relin_keys()"]
GK["Galois KeysFor rotation operationscontext.generate_galois_keys()"]
ENC["EncryptionUses Public Key"]
DEC["DecryptionUses Secret Key"]
MUL["MultiplicationUses Relin Keys"]
ROT["Rotation/SummingUses Galois Keys"]

    SK --> PK
    SK --> RK
    SK --> GK
    PK --> ENC
    SK --> DEC
    RK --> MUL
    GK --> ROT
```

### Secret Key

The secret key is automatically generated during context creation and is used exclusively for decryption. This key must never be shared and should remain on the client side in privacy-preserving architectures.

**Usage:** Automatic decryption when calling `.decrypt()` on encrypted vectors/tensors.

### Public Encryption Key

Generated automatically from the secret key, this key enables encryption in a public-key setup. It can be safely shared with parties who need to encrypt data.

### Relinearization Keys

These keys reduce ciphertext size growth after multiplication operations. TenSEAL generates these automatically by default and applies relinearization after each encrypted multiplication.

**Generation:** Implicit during context creation
**Control:** Can be disabled by setting `context.auto_relin(False)`

### Galois Keys

Required for rotation operations on batched ciphertexts, which are essential for operations like summing encrypted vectors or performing convolutions.

**Generation:** `context.generate_galois_keys()` [Tutorial 1

300](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L300-L300)

 [Tutorial 2

540](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L540-L540)

**Required for:** `dot()`, `sum()`, `conv2d_im2col()`, matrix operations

**Sources:** [Tutorial 1

300](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L300-L300)

 [Tutorial 1

514](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L514-L514)

 [Tutorial 2

100-119](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L100-L119)

 [Tutorial 2

540](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L540-L540)

## Encoding and Encryption

CKKS encryption involves two distinct phases: encoding and encryption.

### Encoding Process

Encoding transforms a vector of real numbers into a plaintext polynomial. This process:

1. **Scales values** by the global_scale factor: `scaled = value × global_scale`
2. **Maps to polynomial coefficients** using discrete Fourier transform
3. **Supports batching** of up to N/2 complex numbers (or N real numbers)

```mermaid
flowchart TD

subgraph Encoding_Vector_to_Plaintext ["Encoding: Vector to Plaintext"]
end

V["Real Vector[1.5, 2.7, 3.1]"]
S["Scale by Δ[1.5×2²¹, 2.7×2²¹, ...]"]
DFT["Inverse DFTMap to Polynomial Coefficients"]
PP["Plaintext Polynomialp(x) = Σ aᵢxⁱ"]

    V --> S
    S --> DFT
    DFT --> PP
```

**Implicit in TenSEAL:** When creating `ts.ckks_vector()` or `ts.ckks_tensor()`, encoding happens automatically.

### Encryption Process

Encryption converts a plaintext polynomial into a ciphertext that can be homomorphically operated on:

1. **Samples error polynomials** for security
2. **Applies public key** to create ciphertext pair
3. **Adds noise** for semantic security

```mermaid
flowchart TD

subgraph Encryption_Plaintext_to_Ciphertext ["Encryption: Plaintext to Ciphertext"]
end

PP["Plaintext Polynomialp(x)"]
CT["Ciphertext(c₀, c₁)c₀ = pk₀×u + e + pc₁ = pk₁×u + e'"]
PK["Public Key(pk₀, pk₁)"]
ERR["Sample Errore, u"]

    PP --> CT
    PK --> CT
    ERR --> CT
```

**Implicit in TenSEAL:** When creating encrypted vectors/tensors, encryption happens automatically after encoding.

### Complete Pipeline in Code

```
# Direct encryption (encoding + encryption)
context = ts.context(ts.SCHEME_TYPE.CKKS, 8192, -1, [60, 40, 40, 60])
context.global_scale = 2 ** 40

# Vector of real numbers -> CKKSVector (encoded and encrypted)
enc_vec = ts.ckks_vector(context, [1.5, 2.7, 3.1, 4.2])

# Numpy array -> CKKSTensor (encoded and encrypted)
enc_tensor = ts.ckks_tensor(context, np.array([[1, 2], [3, 4]]))
```

**Sources:** [Tutorial 2

46-94](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L46-L94)

 [Tutorial 2

213-263](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L213-L263)

 [Tutorial 2

288-299](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L288-L299)

## SIMD Batching

SIMD (Single Instruction, Multiple Data) batching is a key efficiency feature of CKKS. A single ciphertext can encode up to N/2 complex numbers (or N real numbers when restricted to reals), where N is the `poly_modulus_degree`.

### Batching Capacity

| poly_modulus_degree | Max Complex Numbers | Max Real Numbers |
| --- | --- | --- |
| 4096 | 2048 | 4096 |
| 8192 | 4096 | 8192 |
| 16384 | 8192 | 16384 |

### Slot-wise Operations

Operations on batched ciphertexts are performed element-wise (slot-wise):

```
# Two vectors batched in single ciphertexts
v1 = ts.ckks_vector(context, [1, 2, 3, 4])  # 4 values in one ciphertext
v2 = ts.ckks_vector(context, [5, 6, 7, 8])

# Addition/multiplication happens element-wise
result = v1 + v2  # [6, 8, 10, 12] - single ciphertext operation
```

```mermaid
flowchart TD

subgraph SIMD_Batching_Illustration ["SIMD Batching Illustration"]
end

V1["Ciphertext 1Slot 0: 1.0Slot 1: 2.0Slot 2: 3.0Slot 3: 4.0"]
OP["Encrypted AdditionSingle Operation"]
V2["Ciphertext 2Slot 0: 5.0Slot 1: 6.0Slot 2: 7.0Slot 3: 8.0"]
R["Result CiphertextSlot 0: 6.0Slot 1: 8.0Slot 2: 10.0Slot 3: 12.0"]

    V1 --> OP
    V2 --> OP
    OP --> R
```

This batching is critical for machine learning where operations on vectors and matrices can be efficiently parallelized within a single ciphertext.

**Sources:** [Tutorial 2

244-249](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L244-L249)

## Automatic Operations

TenSEAL automatically manages two critical CKKS operations to maintain ciphertext health: relinearization and rescaling.

### Relinearization

After each encrypted multiplication, ciphertext size grows from 2 elements to 3 (or more). Relinearization reduces the size back to 2, preventing exponential growth and maintaining performance.

**Automatic by default:** TenSEAL applies relinearization after every encrypted multiplication
**Control:** Can be disabled with `context.auto_relin(False)`
**Requires:** Relinearization keys (generated automatically)

```
# Automatic relinearization (default)
result = enc_v1 * enc_v2  # Size 3 after mult -> relinearized to size 2

# Manual control
context.auto_relin(False)
result = enc_v1 * enc_v2  # Size remains 3
result.relinearize()       # Manual relinearization to size 2
```

### Rescaling

Each multiplication doubles the scale of the ciphertext, leading to exponential error growth. Rescaling divides the ciphertext by one prime from the coefficient modulus, restoring the scale to its original value.

**Automatic by default:** TenSEAL applies rescaling after each multiplication (encrypted or plaintext)
**Control:** Can be disabled with `context.auto_rescale(False)`
**Consumes:** One prime from the coefficient modulus per rescaling

```
# Automatic rescaling (default)
result = enc_v1 * enc_v2  # Scale doubled -> automatically rescaled

# Manual control
context.auto_rescale(False)
result = enc_v1 * enc_v2  # Scale doubled, not rescaled
result.rescale()           # Manual rescaling
```

### Multiplicative Depth

The number of primes in the coefficient modulus (excluding the first and last special primes) determines the maximum number of consecutive multiplications possible:

```
# depth ~6 configuration
coeff_mod_bit_sizes = [40, 21, 21, 21, 21, 21, 21, 40]
# 6 middle primes = supports ~6 consecutive multiplications
```

Each multiplication followed by rescaling consumes one prime. When all primes are consumed, no more multiplications are possible without re-encryption.

**Sources:** [Tutorial 2

123-143](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L123-L143)

 [Tutorial 1

428-430](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L428-L430)

## Supported Operations

CKKS supports a rich set of homomorphic operations on encrypted data.

### Arithmetic Operations

```mermaid
flowchart TD

subgraph Basic_Arithmetic_on_CKKSVectorCKKSTensor ["Basic Arithmetic on CKKSVector/CKKSTensor"]
end

ADD["add / +enc1 + enc2enc + plain"]
NOTE1["Depth: 0No rescaling"]
SUB["sub / -enc1 - enc2enc - plain"]
NEG["negate / --enc"]
MUL["mul / *enc1 * enc2enc * plain"]
NOTE2["Depth: 1Automatic rescalingAutomatic relinearization"]
SQ["squareenc.square()"]
POW["power / **enc ** n"]

    ADD --> NOTE1
    SUB --> NOTE1
    NEG --> NOTE1
    MUL --> NOTE2
    SQ --> NOTE2
    POW --> NOTE2
```

**Code examples:**

```
# Negation
result = -enc_tensor1  # [Tutorial 1:432]

# Addition
result = enc_tensor1 + enc_tensor2  # [Tutorial 1:357]
result = enc_tensor + plain_tensor  

# Subtraction  
result = enc_tensor1 - enc_tensor2  # [Tutorial 1:374]

# Multiplication
result = enc_tensor1 * enc_tensor2  # [Tutorial 1:396]
result = enc_tensor * plain_tensor  # [Tutorial 1:413]

# Power
result = enc_tensor ** 3  # [Tutorial 1:450]

# Square (more efficient than **2)
result = enc_tensor.square()
```

### Polynomial Evaluation

The `polyval()` operation evaluates a polynomial with encrypted values as the variable:

```
# Polynomial: 1 + X^2 + X^3
coeffs = [1, 0, 1, 1]  # constant, x, x^2, x^3
result = enc_x.polyval(coeffs)  # [Tutorial 1:467]

# Sigmoid approximation: σ(x) = 0.5 + 0.197x - 0.004x^3
sigmoid_coeffs = [0.5, 0.197, 0, -0.004]
result = enc_x.polyval(sigmoid_coeffs)  # [Tutorial 1:479, 489]
```

**Sources:** [Tutorial 1

467](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L467-L467)

 [Tutorial 1

479](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L479-L479)

 [Tutorial 1

489](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L489-L489)

### Vector and Matrix Operations

| Operation | Method | Description | Depth Cost |
| --- | --- | --- | --- |
| Dot product | `dot()` | Encrypted vector dot product | 1 (requires Galois keys) |
| Dot with plain | `dot_plain()` | Dot product with plaintext | 1 |
| Matrix multiplication | `mm()` / `mm_()` | Matrix multiplication | 1 (requires Galois keys) |
| Matrix-vector multiply | `matmul()` / `matmul_plain()` | Various matrix products | 1 |

**Code example:**

```
# Dot product
result = enc_x.dot(weight) + bias  # [Tutorial 1:256, 450]

# Matrix multiplication
result = enc_tensor.mm_(fc1_weight) + fc1_bias  # [Tutorial 2:604]
```

### Convolution Operations

For `CKKSVector` only (not `CKKSTensor`), specialized convolution support:

```
# Image to column encoding (preprocessing)
enc_input, windows_nb = ts.im2col_encoding(
    context, 
    plain_image,   # 28x28 matrix
    kernel_h=7,
    kernel_w=7, 
    stride=3
)  # [Tutorial 2:556]

# Encrypted convolution
result = enc_input.conv2d_im2col(kernel, windows_nb)  # [Tutorial 2:597]
```

**Sources:** [Tutorial 1

256](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L256-L256)

 [Tutorial 1

450](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L450-L450)

 [Tutorial 2

556-597](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L556-L597)

 [Tutorial 2

604](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L604-L604)

## Data Structures

TenSEAL provides three encrypted data structures for CKKS:

### CKKSVector

**Purpose:** Lightweight 1D encrypted vector
**Use case:** When tensor operations (reshape, broadcasting) are not needed
**Memory:** Smaller footprint than CKKSTensor

```
# Creation
vec = ts.ckks_vector(context, [1.0, 2.0, 3.0])

# Operations
result = vec.dot(weights) + bias
encrypted_conv = vec.conv2d_im2col(kernel, windows_nb)
```

**Special capability:** `conv2d_im2col()` operation [Tutorial 2

597](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L597-L597)

### CKKSTensor

**Purpose:** N-dimensional encrypted tensor with full tensor operations
**Use case:** When reshape, broadcasting, or tensor manipulations are needed
**Memory:** Larger footprint, more flexible

```
# Creation
tensor = ts.ckks_tensor(context, [[1, 2], [3, 4]])

# Tensor operations
reshaped = tensor.reshape([4, 1])
result = tensor.mm_(weight_matrix)
```

### PlainTensor

**Purpose:** Intermediate representation between Python/NumPy arrays and encrypted tensors
**Use case:** Usually implicit, but can be used explicitly for translation layer

```
# Explicit creation
plain = ts.plain_tensor([1, 2, 3, 4], [2, 2])

# Conversion to encrypted
encrypted = ts.ckks_tensor(context, plain)
```

```mermaid
flowchart TD

subgraph Capabilities ["Capabilities"]
end

subgraph Data_Structure_Hierarchy ["Data Structure Hierarchy"]
end

PY["Python List/NumPy Array"]
PT["PlainTensorts.plain_tensor()"]
VEC["CKKSVectorts.ckks_vector()"]
TENS["CKKSTensorts.ckks_tensor()"]
C1["1D operationsconv2d_im2collighter weight"]
C2["N-D operationsreshape, broadcastmore flexible"]

    PY --> PT
    PT --> VEC
    PT --> TENS
    PY --> VEC
    PY --> TENS
    VEC --> C1
    TENS --> C2
```

**Sources:** [Tutorial 2

213-237](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L213-L237)

 [Tutorial 2

267-299](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L267-L299)

## Usage Patterns

### Pattern 1: Encrypted Evaluation

Used when a client encrypts data and sends it to a server for evaluation without decryption on the server side.

```
# Client side: create context and encrypt
context = ts.context(ts.SCHEME_TYPE.CKKS, 4096, -1, [40, 20, 40])
context.global_scale = 2 ** 20
context.generate_galois_keys()

enc_x_test = [ts.ckks_vector(context, x.tolist()) for x in x_test]

# Server side: evaluate on encrypted data
def forward(enc_x):
    enc_out = enc_x.dot(weight) + bias
    return enc_out

# Client side: decrypt results
for enc_x in enc_x_test:
    enc_out = forward(enc_x)
    plain_out = enc_out.decrypt()
```

**Sources:** [Tutorial 1

288-327](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L288-L327)

 [Tutorial 1

363-388](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L363-L388)

### Pattern 2: Client-Server with Public Context

The client creates a context, makes it public (removes secret key), and sends it to the server along with encrypted data.

```
# Client: create and prepare context
context = create_ctx()
encrypted_image = prepare_input(context, image)

server_context = context.copy()
server_context.make_context_public()  # Remove secret key

# Serialize for transmission
ctx_bytes = server_context.serialize()
data_bytes = encrypted_image.serialize()

# Server: deserialize and evaluate
ctx = ts.context_from(ctx_bytes)
enc_input = ts.ckks_vector_from(ctx, data_bytes)
result = model(enc_input)

# Server: return encrypted result
result_bytes = result.serialize()

# Client: decrypt result
final_result = ts.ckks_vector_from(context, result_bytes).decrypt()
```

**Sources:** [Tutorial 2

664-751](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L664-L751)

### Pattern 3: Encrypted Training

Encrypt data once, perform multiple training iterations, periodically decrypt-reencrypt parameters.

```
# Encrypt training data
ctx_training = ts.context(ts.SCHEME_TYPE.CKKS, 8192, -1, 
                          [40, 21, 21, 21, 21, 21, 21, 40])
ctx_training.global_scale = 2 ** 21
ctx_training.generate_galois_keys()

enc_x_train = [ts.ckks_vector(ctx_training, x.tolist()) for x in x_train]
enc_y_train = [ts.ckks_vector(ctx_training, y.tolist()) for y in y_train]

# Training loop
for epoch in range(EPOCHS):
    model.encrypt(ctx_training)  # Encrypt parameters
    
    for enc_x, enc_y in zip(enc_x_train, enc_y_train):
        enc_out = model.forward(enc_x)
        model.backward(enc_x, enc_out, enc_y)
    
    model.update_parameters()
    model.decrypt()  # Decrypt for next iteration
```

**Sources:** [Tutorial 1

508-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L508-L698)

### Pattern 4: Convolutional Neural Network Inference

Specialized pattern using `im2col_encoding` for efficient encrypted convolutions.

```
# Prepare input with im2col encoding
enc_input, windows_nb = ts.im2col_encoding(
    context, plain_image, 
    kernel_h=7, kernel_w=7, stride=3
)

# Convolutional layer
channels = []
for kernel, bias in zip(conv_weights, conv_biases):
    y = enc_input.conv2d_im2col(kernel, windows_nb) + bias
    channels.append(y)

# Pack channels
out = ts.CKKSVector.pack_vectors(channels)

# Square activation
out.square_()

# Fully connected layer
out = out.mm_(fc_weight) + fc_bias
```

**Sources:** [Tutorial 2

519-626](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L519-L626)

## Parameter Selection Guidelines

### Security vs. Depth vs. Performance

| poly_modulus_degree | coeff_mod_bit_sizes | Security Level | Max Depth | Use Case |
| --- | --- | --- | --- | --- |
| 4096 | [40, 20, 40] | 128-bit | ~1 | Evaluation only |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | 128-bit | ~6 | Training, deep inference |
| 8192 | [31, 26, 26, 26, 26, 26, 26, 31] | 128-bit | ~6 | High-precision CNN |
| 16384 | [60, 40, 40, ..., 40, 60] | 128-bit | Variable | Research, maximum capacity |

### Precision vs. Scale

```
Precision bits ≈ log2(global_scale)
```

* `2^20`: ~20 bits precision, moderate accuracy
* `2^21`: ~21 bits precision, standard for training
* `2^26`: ~26 bits precision, high accuracy for multi-layer CNNs
* `2^40`: ~40 bits precision, very high accuracy

### Depth Calculation

```
Available depth = len(coeff_mod_bit_sizes) - 2
```

For `[40, 21, 21, 21, 21, 21, 21, 40]`: depth = 8 - 2 = 6

Each multiplication (followed by automatic rescaling) consumes 1 depth level.

**Sources:** [Tutorial 1

288-514](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L288-L514)

 [Tutorial 2

528-541](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L528-L541)

## Performance Considerations

### Operation Costs

| Operation | Relative Cost | Depth Consumption |
| --- | --- | --- |
| Addition/Subtraction | 1x | 0 |
| Negation | 1x | 0 |
| Plaintext multiplication | ~5x | 1 |
| Encrypted multiplication | ~50-100x | 1 |
| Relinearization | ~20x | 0 |
| Rotation (with Galois keys) | ~10-20x | 0 |

### Memory Requirements

**Context size (serialized):**

* Without Galois keys: ~78 bytes to 1 MB (depending on parameters)
* With Galois keys: Up to 87 MB [Tutorial 2

692-694](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L692-L694)

**Ciphertext size:**

* Proportional to `poly_modulus_degree × len(coeff_mod_bit_sizes)`
* Typical: ~476 KB for 8192 degree context [Tutorial 2

694](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L694-L694)

### Typical Timings

Based on Tutorial 1 and 2 examples:

* Encryption of 780 training samples: ~26 seconds [Tutorial 1

526](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L526-L526)
* Single encrypted epoch (780 samples): ~160 seconds [Tutorial 1

691](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L691-L691)
* CNN inference per image: ~2 seconds (Tutorial 4 reference)

**Sources:** [Tutorial 1

526](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L526-L526)

 [Tutorial 1

691](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L691-L691)

 [Tutorial 2

692-694](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L692-L694)