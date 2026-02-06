# Homomorphic Encryption Fundamentals

> **Relevant source files**
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)

## Purpose and Scope

This page explains the core principles of homomorphic encryption (HE) as implemented in TenSEAL. It covers the fundamental operations that enable computation on encrypted data, the encryption/decryption pipeline, and the key types required for different operations. This material provides the conceptual foundation for understanding TenSEAL's encryption schemes and operations.

For details about TenSEAL's context object that manages keys and parameters, see [TenSEAL Context](/pfsongzw/TenSEAL/3.2-tenseal-context). For information about specific encryption schemes (BFV and CKKS), see [Encryption Schemes](/pfsongzw/TenSEAL/3.3-encryption-schemes). For practical examples of creating and using encrypted data, see [Working with Encrypted Data](/pfsongzw/TenSEAL/4-working-with-encrypted-data).

## What is Homomorphic Encryption

**Homomorphic Encryption (HE)** is a cryptographic technique that allows computations to be performed directly on encrypted data without requiring decryption. The results of these computations, when decrypted, match the results that would have been obtained by performing the same operations on the original plaintext data.

This property enables privacy-preserving computation scenarios where:

* A client encrypts sensitive data locally
* A server performs computations on the encrypted data without seeing the original values
* The client receives and decrypts the results

The mathematical property can be expressed as:

```
Decrypt(Encrypt(X) ⊕ Encrypt(Y)) = X ⊕ Y
```

where ⊕ represents a homomorphic operation (addition or multiplication).

**Sources:** [Tutorial 0 - Getting Started.ipynb

25-51](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L25-L51)

## The Homomorphic Encryption Pipeline

The complete HE workflow involves multiple stages that transform data from its original form through encryption, computation, and back to plaintext.

### Complete Encryption-Computation-Decryption Flow

```mermaid
flowchart TD

subgraph Client_Side__Decryption ["Client Side - Decryption"]
end

subgraph Computation_Domain ["Computation Domain"]
end

subgraph Client_Side__Encryption ["Client Side - Encryption"]
end

P1["Plaintext Data[60, 66, 73, 81, 90]"]
ENC["Encryption Functionts.bfv_vector()ts.ckks_vector()"]
C1["CiphertextBFVVector / CKKSVector"]
C1_COMP["Encrypted Operand 1"]
C2_COMP["Encrypted Operand 2"]
OP["Homomorphic Operations+, -, *, **, polyval"]
C_RESULT["Encrypted Result"]
DEC["Decryption Function.decrypt()"]
P_RESULT["Plaintext Result"]

    P1 --> ENC
    ENC --> C1
    C1 --> C1
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

33-46](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L33-L46)

 [Tutorial 0 - Getting Started.ipynb

170-199](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L170-L199)

### Encoding vs Encryption

For schemes like CKKS, the pipeline includes an additional **encoding** step that maps real/complex numbers into polynomial representations before encryption:

```mermaid
flowchart TD

subgraph Ciphertext_Domain ["Ciphertext Domain"]
end

subgraph Polynomial_Domain ["Polynomial Domain"]
end

subgraph Plaintext_Domain ["Plaintext Domain"]
end

RAW["Raw DataFloat/Integer Arrays"]
ENCODE["EncodingValues → Polynomial Coefficients"]
PLAIN_POLY["Plaintext PolynomialPlainTensor"]
DECODE["DecodingPolynomial Coefficients → Values"]
ENCRYPT["EncryptionPolynomial → Ciphertext"]
CIPHER["Encrypted PolynomialCKKSTensor / BFVVector"]
DECRYPT["DecryptionCiphertext → Polynomial"]

    RAW --> ENCODE
    ENCRYPT --> CIPHER
    CIPHER --> DECRYPT
    DECODE --> RAW
```

In TenSEAL, the encoding and encryption steps are typically combined in a single function call (e.g., `ts.ckks_tensor(context, data)`), which internally performs both operations. The `PlainTensor` class serves as an intermediate representation when explicit control over encoding is needed.

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

241-263](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L241-L263)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

214-237](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L214-L237)

## Cryptographic Keys in Homomorphic Encryption

HE schemes require multiple types of keys, each serving a specific purpose in the encryption, decryption, and computation pipeline.

### Key Types and Their Roles

```mermaid
flowchart TD

subgraph Decryption_Operations ["Decryption Operations"]
end

subgraph Computation_Operations ["Computation Operations"]
end

subgraph Encryption_Operations ["Encryption Operations"]
end

subgraph Key_Generation ["Key Generation"]
end

CTX["TenSEALContextts.context()"]
SK["Secret Keycontext.secret_key()"]
PK["Public KeyAuto-generated"]
RELIN["Relinearization KeysAuto-generated"]
GALOIS["Galois Keyscontext.generate_galois_keys()"]
ENC_DATA["Plaintext Data"]
ENC_OP["EncryptionUses: Public Key"]
CIPHER["Ciphertext"]
MULT["MultiplicationUses: Relin Keys"]
ROTATE["Vector RotationUses: Galois Keys"]
ADD["AdditionNo special keys"]
DEC_CIPHER["Ciphertext"]
DEC_OP["DecryptionUses: Secret Key"]
DEC_RESULT["Plaintext Result"]

    CTX --> SK
    CTX --> PK
    CTX --> RELIN
    CTX --> GALOIS
    CIPHER --> MULT
    CIPHER --> ROTATE
    CIPHER --> ADD
    RELIN --> MULT
    GALOIS --> ROTATE
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-123](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L123)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

100-121](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L100-L121)

### Key Management Table

| Key Type | Purpose | Required For | Storage Location |
| --- | --- | --- | --- |
| **Secret Key** | Decryption | `.decrypt()` operations | Client only (private) |
| **Public Key** | Encryption | `ts.bfv_vector()`, `ts.ckks_tensor()` | Can be shared with server |
| **Relinearization Keys** | Reduce ciphertext size after multiplication | Automatic after `*` operations | Can be shared with server |
| **Galois Keys** | Enable vector rotations and packing | `conv2d_im2col()`, vector summing | Can be shared with server |

### Context State Transitions

The `TenSEALContext` can transition between private and public states:

```mermaid
flowchart TD

PRIVATE["Private Contextcontext.is_private() = TrueContains secret key"]
PUBLIC["Public Contextcontext.is_public() = TrueSecret key dropped"]
DEC1["✓ Decryption"]
DEC2["✗ Decryption"]
ENC1["✓ Encryption"]
ENC2["✓ Encryption"]

    PRIVATE --> PUBLIC
    PRIVATE --> DEC1
    PUBLIC --> DEC2
    PRIVATE --> ENC1
    PUBLIC --> ENC2
```

When a context is made public using `context.make_context_public()`, the secret key is permanently dropped. This is useful for client-server scenarios where the server needs to perform computations but should never be able to decrypt the data.

**Sources:** [Tutorial 0 - Getting Started.ipynb

95-123](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L95-L123)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

689-701](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L689-L701)

## Types of Homomorphic Operations

TenSEAL supports two fundamental types of operations that differ in performance characteristics and computational requirements.

### Ciphertext-to-Plaintext (c2p) vs Ciphertext-to-Ciphertext (c2c)

| Operation Type | Description | Performance | Use Case |
| --- | --- | --- | --- |
| **c2p** | Operation between encrypted and plaintext data | Fast | Public parameters (e.g., model weights) |
| **c2c** | Operation between two encrypted values | Slower | Both values must remain private |

```mermaid
flowchart TD

subgraph c2c_Operations__Slower ["c2c Operations - Slower"]
end

subgraph c2p_Operations__Fast ["c2p Operations - Fast"]
end

C2["encrypted_vector1BFVVector"]
OP2["encrypted_vector1 * encrypted_vector2"]
C3["encrypted_vector2BFVVector"]
RESULT2["Encrypted result~18.7ms"]
C1["encrypted_vectorBFVVector"]
OP1["encrypted_vector * plain"]
RESULT1["Encrypted result~1.5ms"]

    C2 --> OP2
    C3 --> OP2
    OP2 --> RESULT2
    C1 --> OP1
    P1 --> OP1
    OP1 --> RESULT1
```

**Performance Comparison:** As demonstrated in [Tutorial 0 - Getting Started.ipynb

300-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L300-L325)

 c2c multiplication is approximately **12x slower** than c2p multiplication for the same vector size. Therefore, data that doesn't require privacy protection (such as machine learning model parameters) should remain in plaintext form.

**Sources:** [Tutorial 0 - Getting Started.ipynb

293-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L293-L325)

## Supported Homomorphic Operations

TenSEAL implements the following operations that can be performed directly on encrypted data:

### Basic Arithmetic Operations

| Operation | Notation | Supported Operand Combinations | Code Example |
| --- | --- | --- | --- |
| Addition | `+` | c2c, c2p | `encrypted_vector + [1, 2, 3]` |
| Subtraction | `-` | c2c, c2p | `encrypted_vector - other_encrypted` |
| Multiplication | `*` | c2c, c2p | `encrypted_vector * [2, 3, 4]` |
| Negation | `-` | Unary | `-encrypted_vector` |
| Power | `**` | Encrypted base, integer exponent | `encrypted_vector ** 3` |

### Advanced Operations

| Operation | Method | Description | Use Case |
| --- | --- | --- | --- |
| Polynomial Evaluation | `.polyval(coeffs)` | Evaluates polynomial with encrypted input | Sigmoid approximation |
| Dot Product | `.dot()` / `.dot_plain()` | Vector dot product | Neural network layers |
| Matrix Multiplication | `.mm()` / `.matmul()` | Matrix-vector or matrix-matrix product | Linear transformations |
| Convolution | `.conv2d_im2col()` | 2D convolution using im2col encoding | CNN inference |

**Example polynomial evaluation** from [Tutorial 2 - Working with Approximate Numbers.ipynb

465-474](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L465-L474)

:

```
# Evaluates 1 + X^2 + X^3 on encrypted data
result = encrypted_tensor.polyval([1, 0, 1, 1])
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

186-290](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L186-L290)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

305-333](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L305-L333)

## Noise Growth and Management

Homomorphic encryption introduces computational noise that grows with each operation, particularly multiplications. If noise exceeds a certain threshold, decryption fails or produces incorrect results.

### Noise Management Mechanisms

```mermaid
flowchart TD

subgraph Parameter_Configuration ["Parameter Configuration"]
end

subgraph Automatic_Noise_Control ["Automatic Noise Control"]
end

subgraph Noise_Growth_Sources ["Noise Growth Sources"]
end

INIT["Initial EncryptionSmall noise added"]
ADD_OP["Addition OperationsLinear noise growth"]
MULT_OP["Multiplication OperationsExponential noise growth"]
AUTO_RELIN["Auto Relinearizationcontext.auto_relin = TrueReduces ciphertext size"]
AUTO_RESCALE["Auto Rescalecontext.auto_rescale = TrueManages noise (CKKS only)"]
AUTO_MOD["Auto Modulus Switchcontext.auto_mod_switch = TrueReduces modulus chain"]
COEFF_MOD["Coefficient Modulus Chaincoeff_mod_bit_sizesDetermines multiplicative depth"]
POLY_DEG["Polynomial Degreepoly_modulus_degreeAffects security and capacity"]
```

**Automatic Features in TenSEAL:**

TenSEAL enables three automatic optimization features by default, accessible through the context:

* `context.auto_relin`: Automatically relinearizes after multiplications to keep ciphertext size at 2 elements
* `context.auto_rescale`: Automatically rescales after multiplications (CKKS only) to manage noise growth
* `context.auto_mod_switch`: Automatically switches to a smaller modulus when appropriate

These features can be checked or disabled as shown in [Tutorial 0 - Getting Started.ipynb

339-363](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L339-L363)

:

```
print("Automatic relinearization is:", ("on" if context.auto_relin else "off"))
print("Automatic rescaling is:", ("on" if context.auto_rescale else "off"))
print("Automatic modulus switching is:", ("on" if context.auto_mod_switch else "off"))
```

### Multiplicative Depth

The **multiplicative depth** is the number of sequential multiplication operations supported before noise exceeds the threshold. This is determined by the length of the coefficient modulus chain (number of primes in `coeff_mod_bit_sizes`).

For example, with `coeff_mod_bit_sizes=[40, 21, 21, 21, 21, 21, 21, 40]`, the scheme supports approximately 6 levels of multiplication (the middle primes), with the first and last primes reserved for special purposes.

**Sources:** [Tutorial 0 - Getting Started.ipynb

332-391](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L391)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

122-144](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L122-L144)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

527-541](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L527-L541)

## TenSEAL Implementation Architecture

TenSEAL provides a Python API that wraps the Microsoft SEAL C++ library, offering simplified access to homomorphic encryption operations.

### TenSEAL Code Entity Mapping

```mermaid
flowchart TD

subgraph Microsoft_SEAL_Backend ["Microsoft SEAL Backend"]
end

subgraph Encrypted_Data_Types ["Encrypted Data Types"]
end

subgraph Context_Object ["Context Object"]
end

subgraph Python_API_Layer ["Python API Layer"]
end

TS_CONTEXT["ts.context()Factory function"]
TS_BFV["ts.bfv_vector()Integer encryption"]
TS_CKKS_V["ts.ckks_vector()Float vector encryption"]
TS_CKKS_T["ts.ckks_tensor()Float tensor encryption"]
TS_PLAIN["ts.plain_tensor()Intermediate representation"]
CTX_OBJ["TenSEALContextHolds keys and parameters"]
SCHEME["scheme: SCHEME_TYPE.BFVor SCHEME_TYPE.CKKS"]
PARAMS["poly_modulus_degreeplain_modulus (BFV)coeff_mod_bit_sizesglobal_scale (CKKS)"]
BFV_VEC["BFVVectorExact integer operations"]
CKKS_VEC["CKKSVectorApproximate real numbersLightweight"]
CKKS_TEN["CKKSTensorN-dimensional arraysAdvanced reshaping"]
SEAL["Microsoft SEAL C++Core HE implementation"]
```

### Creating Encrypted Data in Code

The typical workflow for creating encrypted vectors/tensors in TenSEAL:

1. **Create context** with scheme and parameters:

```
context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)
```
2. **Encrypt data** using the appropriate function:

```
# For integers (BFV)
encrypted_vector = ts.bfv_vector(context, [60, 66, 73, 81, 90])

# For real numbers (CKKS)
encrypted_tensor = ts.ckks_tensor(context, [[1, 2], [3, 4]])
```
3. **Perform operations** using standard Python operators:

```
result = encrypted_vector + [1, 2, 3, 4, 5]  # c2p addition
result = result * other_encrypted  # c2c multiplication
```
4. **Decrypt results** when ready:

```
plaintext_result = result.decrypt()
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-83](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L83)

 [Tutorial 0 - Getting Started.ipynb

147-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L147-L174)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

225-301](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L225-L301)

## Scheme Selection Guide

TenSEAL supports two encryption schemes with different characteristics:

| Aspect | BFV | CKKS |
| --- | --- | --- |
| **Data Type** | Exact integers | Approximate real/complex numbers |
| **Arithmetic** | Exact results | Approximate results with precision control |
| **Primary Use Cases** | Database queries, voting systems | Machine learning, signal processing |
| **Encoding** | Direct integer mapping | Real ↔ Polynomial via FFT-like transform |
| **Special Features** | Plain modulus parameter | Scaling factor, SIMD batching |
| **Multiplicative Depth** | Limited by parameter selection | Better depth support with rescaling |

For machine learning applications demonstrated in tutorials 1-4, **CKKS** is the recommended scheme because:

* It supports approximate arithmetic over real numbers
* SIMD batching enables efficient vector operations
* Automatic rescaling manages noise growth through multiple layers
* Polynomial evaluation enables non-linear activation approximations

**Sources:** [Tutorial 0 - Getting Started.ipynb

7-51](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L7-L51)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

25-56](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L25-L56)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

61-94](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L61-L94)

## Summary

Homomorphic encryption in TenSEAL enables:

* **Privacy-preserving computation**: Operations on encrypted data without decryption
* **Flexible schemes**: BFV for exact integers, CKKS for approximate reals
* **Automatic optimization**: Relinearization, rescaling, and modulus switching handled transparently
* **Rich operations**: Basic arithmetic, polynomial evaluation, matrix operations, and convolutions
* **Key management**: Secret keys for decryption, public keys for computation, specialized keys for advanced operations

The fundamental pipeline—encryption → computation → decryption—remains consistent across all use cases, with TenSEAL abstracting the complex cryptographic details behind a simple Python interface.