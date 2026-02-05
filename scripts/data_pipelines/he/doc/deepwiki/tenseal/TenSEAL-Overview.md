# TenSEAL Overview

> **Relevant source files**
> * [README.md](https://github.com/pfsongzw/TenSEAL/blob/90faf603/README.md)
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)

## Purpose and Scope

This page introduces TenSEAL, a Python library for performing homomorphic encryption operations on tensors. It provides an overview of the library's architecture, core components, and encryption schemes. This overview establishes foundational concepts that are expanded in subsequent wiki sections.

For hands-on introduction to using TenSEAL, see [Getting Started](/pfsongzw/TenSEAL/2-getting-started). For detailed information about encryption schemes, see [Encryption Schemes](/pfsongzw/TenSEAL/3.3-encryption-schemes). For machine learning applications, see [Machine Learning Applications](/pfsongzw/TenSEAL/6-machine-learning-applications).

**Sources:** [Tutorial 0 - Getting Started.ipynb

7-18](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L7-L18)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

5-19](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L5-L19)

---

## What is TenSEAL?

TenSEAL is a library that enables homomorphic encryption (HE) operations on tensors, allowing computations to be performed directly on encrypted data without decryption. The library is built as a C++ implementation with a Python API layer, providing both performance and ease of use.

**Core Characteristics:**

| Characteristic | Description |
| --- | --- |
| **Backend** | Built on Microsoft SEAL, a C++ library implementing BFV and CKKS schemes |
| **Interface** | Python API (`tenseal` module) with C++ implementation underneath |
| **Data Structures** | Encrypted vectors and tensors supporting arithmetic operations |
| **Encryption Schemes** | BFV (exact integer arithmetic) and CKKS (approximate real numbers) |
| **Primary Use Case** | Privacy-preserving machine learning and secure computation |

**Homomorphic encryption** allows operations on ciphertexts that produce encrypted results which, when decrypted, correspond to operations performed on the original plaintexts. For example:

```
# Conceptual example from the library
x_encrypted = HE.encrypt(x)
y_encrypted = HE.encrypt(y)
z_encrypted = x_encrypted + y_encrypted
z = HE.decrypt(z_encrypted)  # z = x + y
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

7-51](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L7-L51)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

25-42](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L25-L42)

---

## Library Architecture

```mermaid
flowchart TD

subgraph Microsoft_SEAL_Backend ["Microsoft SEAL Backend"]
end

subgraph Operations ["Operations"]
end

subgraph Encrypted_Data_Types ["Encrypted Data Types"]
end

subgraph Core_Context_Object ["Core Context Object"]
end

subgraph Python_API_Layer ["Python API Layer"]
end

TS["tenseal module(ts)"]
CONTEXT["ts.context()"]
VEC_FACTORY["Vector Factories:ts.bfv_vector()ts.ckks_vector()ts.ckks_tensor()"]
HELPERS["Helper Functions:ts.im2col_encoding()ts.context_from()ts.ckks_vector_from()"]
CTX["TenSEALContext"]
CTX_PROPS["Properties:- is_private()- is_public()- auto_relin- auto_rescale- auto_mod_switch- global_scale"]
CTX_KEYS["Key Management:- secret_key()- generate_galois_keys()- make_context_public()"]
CTX_SERIAL["Serialization:- serialize()- copy()"]
BFV["BFVVector(integer vectors)"]
CKKSV["CKKSVector(float vectors)"]
CKKST["CKKSTensor(N-dimensional tensors)"]
PLAIN["PlainTensor(unencrypted tensors)"]
BASIC["Basic Arithmetic:+, -, *, **negate(), square()"]
ADVANCED["Advanced:mm(), matmul()dot(), dot_plain()conv2d_im2col()polyval()"]
PACKING["Vector Operations:pack_vectors()"]
SEAL["C++ Implementation_tenseal_cpp"]
BFV_SCHEME["BFV Scheme"]
CKKS_SCHEME["CKKS Scheme"]

    TS --> CONTEXT
    TS --> HELPERS
    CONTEXT --> CTX
    CTX --> CTX
    BFV --> BASIC
    CKKSV --> BASIC
    CKKST --> BASIC
    CKKSV --> ADVANCED
    CKKST --> ADVANCED
    CKKSV --> PACKING
    CTX --> SEAL
    BFV --> BFV
```

**Diagram: TenSEAL Library Architecture and Code Entities**

This diagram maps the library's structure to actual Python API elements. The `tenseal` module (imported as `ts`) provides factory functions for creating contexts and encrypted data structures. All operations flow through the `TenSEALContext` object, which manages encryption parameters and keys. The C++ backend (`_tenseal_cpp`) implements the actual cryptographic operations.

**Sources:** [Tutorial 0 - Getting Started.ipynb

54-130](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L54-L130)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

174-210](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L174-L210)

---

## Encryption Schemes

TenSEAL supports two homomorphic encryption schemes from Microsoft SEAL:

### BFV Scheme

**Purpose:** Exact integer arithmetic

**Data Type:** `BFVVector`

**Creation:**

```
context = ts.context(ts.SCHEME_TYPE.BFV, 
                     poly_modulus_degree=4096, 
                     plain_modulus=1032193)
encrypted_vector = ts.bfv_vector(context, [60, 66, 73, 81, 90])
```

**Key Parameters:**

* `poly_modulus_degree`: Polynomial degree (must be power of 2)
* `plain_modulus`: Modulus for plaintext space
* `coeff_mod_bit_sizes`: Coefficient modulus bit sizes

**Supported Operations:** Element-wise addition, subtraction, multiplication

**Limitations:** Limited multiplicative depth, no division or square root

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-91](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L91)

 [Tutorial 0 - Getting Started.ipynb

170-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L170-L174)

### CKKS Scheme

**Purpose:** Approximate arithmetic over real/complex numbers

**Data Types:** `CKKSVector`, `CKKSTensor`

**Creation:**

```
context = ts.context(ts.SCHEME_TYPE.CKKS, 
                     poly_modulus_degree=8192, 
                     coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = 2 ** 40
encrypted_vector = ts.ckks_vector(context, [1.0, 2.5, 3.7, 4.2])
encrypted_tensor = ts.ckks_tensor(context, numpy_array)
```

**Key Parameters:**

* `poly_modulus_degree`: Polynomial degree (affects batch size: N/2 slots)
* `coeff_mod_bit_sizes`: List of prime bit sizes (length determines multiplicative depth)
* `global_scale`: Encoding precision (typically 2^20 to 2^60)

**Special Features:**

* SIMD batching (encrypt multiple values in one ciphertext)
* Automatic rescaling after multiplications
* Support for polynomial evaluation (`polyval()`)
* Advanced operations: matrix multiplication, convolution

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

44-96](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L44-L96)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

196-210](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L196-L210)

### Scheme Comparison

| Feature | BFV | CKKS |
| --- | --- | --- |
| **Number Type** | Integers | Real/Complex |
| **Precision** | Exact | Approximate |
| **Batch Encoding** | Limited | Full SIMD support |
| **ML Suitability** | Low | High |
| **Typical Use Cases** | Database queries, voting | Neural networks, signal processing |

**Sources:** [Tutorial 0 - Getting Started.ipynb

25-51](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L25-L51)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

44-96](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L44-L96)

---

## Key Components

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph Encryption_and_Encoding ["Encryption and Encoding"]
end

subgraph TenSEALContext_State ["TenSEALContext State"]
end

subgraph Context_Creation_and_Configuration ["Context Creation and Configuration"]
end

CREATE["ts.context(scheme, poly_mod, ...)"]
SCHEME_BFV["ts.SCHEME_TYPE.BFV"]
SCHEME_CKKS["ts.SCHEME_TYPE.CKKS"]
PARAMS["Parameters:poly_modulus_degreeplain_modulus (BFV)coeff_mod_bit_sizes"]
PRIVATE["Private Contextis_private() = True"]
PUBLIC["Public Contextis_public() = True"]
SK["secret_key()"]
GK["generate_galois_keys()"]
MCP["make_context_public()"]
BFV_VEC["ts.bfv_vector(ctx, data)"]
CKKS_VEC["ts.ckks_vector(ctx, data)"]
CKKS_TEN["ts.ckks_tensor(ctx, data)"]
PLAIN_TEN["ts.plain_tensor(data, shape)"]
IM2COL["ts.im2col_encoding(ctx, img, ...)"]
DECRYPT["vec.decrypt()"]
SERIALIZE["vec.serialize()ctx.serialize()"]
DESERIAL["ts.ckks_vector_from(ctx, bytes)ts.context_from(bytes)"]
OPS["Arithmetic Operations:+, -, *, **mm_(), dot(), polyval()"]

    CREATE --> PARAMS
    CREATE --> PRIVATE
    PRIVATE --> SK
    PRIVATE --> GK
    PRIVATE --> MCP
    MCP --> PUBLIC
    OPS --> DECRYPT
    SERIALIZE --> DESERIAL
```

**Diagram: TenSEAL API Workflow and Code Symbols**

This diagram traces the complete workflow using actual API functions and methods. Context creation uses `ts.context()` with scheme types and parameters. The context can transition from private (with `secret_key()`) to public (via `make_context_public()`). Encryption uses type-specific factory functions. All operations return encrypted results that can be decrypted, serialized, or used in further computations.

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-130](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L130)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

196-262](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L196-L262)

---

## TenSEALContext: Central Configuration Object

The `TenSEALContext` class is the central object managing all cryptographic parameters and keys. Every encryption and computation operation requires a context.

### Key Management Features

| Feature | Method/Property | Description |
| --- | --- | --- |
| **Secret Key Access** | `context.secret_key()` | Retrieves secret key (only in private mode) |
| **Public Transition** | `context.make_context_public()` | Drops secret key, makes context public |
| **State Checking** | `context.is_private()``context.is_public()` | Check if context has secret key |
| **Galois Keys** | `context.generate_galois_keys()` | Generate keys for rotations/packing |
| **Serialization** | `context.serialize()` | Convert to bytes for transmission |
| **Copying** | `context.copy()` | Create independent copy |

### Automatic Optimization Features

The context manages several automatic features (enabled by default):

| Property | Default | Purpose |
| --- | --- | --- |
| `context.auto_relin` | `True` | Automatic relinearization after multiplication |
| `context.auto_rescale` | `True` | Automatic rescaling after multiplication (CKKS only) |
| `context.auto_mod_switch` | `True` | Automatic modulus switching |
| `context.global_scale` | User-defined | Default scale for CKKS encoding |

**Sources:** [Tutorial 0 - Getting Started.ipynb

54-130](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L54-L130)

 [Tutorial 0 - Getting Started.ipynb

332-391](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L391)

---

## Data Types and Operations

### Encrypted Data Types

```mermaid
flowchart TD

subgraph CKKS_Scheme ["CKKS Scheme"]
end

subgraph BFV_Scheme ["BFV Scheme"]
end

CKKS_V["CKKSVector"]
CKKS_V_OPS["Operations:Basic: +, -, *, **negate(), square()power(), polyval()Advanced:dot(), dot_plain()mm_(), matmul()conv2d_im2col()pack_vectors()"]
CKKS_T["CKKSTensor"]
CKKS_T_OPS["Operations:All CKKSVector opsPlus:reshape(), transpose()Broadcasting support"]
PLAIN_T["PlainTensor"]
BFV_V["BFVVector"]
BFV_OPS["Supported Operations:+ add, add_plain- sub, sub_plain* mul, mul_plaindecrypt(), serialize()"]
```

**Diagram: Encrypted Data Type Hierarchy**

### Operation Categories

**Basic Arithmetic:**

* Addition: `encrypted1 + encrypted2`, `encrypted + plaintext`
* Subtraction: `encrypted1 - encrypted2`, `encrypted - plaintext`
* Multiplication: `encrypted1 * encrypted2`, `encrypted * plaintext`
* Power: `encrypted ** power`
* Negation: `-encrypted`
* Square: `encrypted.square()`

**Advanced Operations (CKKS only):**

* Polynomial evaluation: `encrypted.polyval([coefficients])`
* Matrix multiplication: `encrypted.mm_(matrix)`, `encrypted.matmul(matrix)`
* Dot product: `encrypted.dot(other)`, `encrypted.dot_plain(plaintext)`
* Convolution: `encrypted.conv2d_im2col(kernel, windows_nb)`
* Vector packing: `CKKSVector.pack_vectors([vec1, vec2, ...])`

**Performance Consideration:**
Ciphertext-to-plaintext (c2p) operations are significantly faster than ciphertext-to-ciphertext (c2c) operations. Use plaintext for non-sensitive values.

**Sources:** [Tutorial 0 - Getting Started.ipynb

136-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L136-L325)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

303-334](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L303-L334)

---

## Typical Usage Pattern

```mermaid
sequenceDiagram
  participant User
  participant Context
  participant Vector
  participant Backend

  User->Context: ts.context(SCHEME_TYPE, params)
  Context->Backend: Initialize encryption parameters
  User->Context: Generate secret, public keys
  User->Context: generate_galois_keys()
  User->Vector: Set global_scale (CKKS)
  Vector->Backend: ts.ckks_vector(context, data)
  Backend-->Vector: Encode + Encrypt
  User->Vector: Ciphertext
  Vector->Backend: Arithmetic operations
  Backend-->Vector: HE operations
  Note over Backend: Auto relinearization
  User->Context: Result ciphertext
  User->Context: make_context_public()
  User->Vector: serialize()
  User->Vector: serialize()
  Vector->Context: decrypt()
  Vector->Backend: Get secret key
  Backend-->User: Decrypt + Decode
```

**Diagram: Typical TenSEAL Workflow Sequence**

This sequence shows the standard pattern: create context with parameters, optionally generate galois keys, set scale, encrypt data, perform operations (with automatic optimizations), and finally decrypt. For client-server scenarios, the context is made public before serialization.

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-391](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L391)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

517-754](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L517-L754)

---

## Client-Server Privacy-Preserving Architecture

TenSEAL supports a privacy-preserving deployment pattern where computation occurs on encrypted data:

```mermaid
flowchart TD

subgraph Server_Side ["Server Side"]
end

subgraph Network ["Network"]
end

subgraph Client_Side ["Client Side"]
end

C_DATA["Private Data"]
C_CTX["Create Contextts.context(...)"]
C_ENC["Encrypt Datats.ckks_vector(ctx, data)"]
C_PUB["Make Publicctx.make_context_public()"]
C_SER["Serializectx.serialize()vec.serialize()"]
C_DEC["Decrypt Resultresult.decrypt()"]
SEND_CTX["Serialized Public Context"]
SEND_DATA["Serialized Encrypted Data"]
SEND_RESULT["Serialized Encrypted Result"]
S_DESER["Deserializets.context_from(bytes)ts.ckks_vector_from(ctx, bytes)"]
S_MODEL["Load Model(plaintext weights)"]
S_COMP["Compute on Encryptedmodel.forward(enc_input)"]
S_SER["Serialize Resultresult.serialize()"]
```

**Diagram: Client-Server Encrypted Computation Flow**

**Key Privacy Properties:**

* Server never sees plaintext data (only encrypted)
* Server never sees intermediate computation results (stay encrypted)
* Server never has secret key (cannot decrypt)
* Client never reveals secret key
* All computation occurs on ciphertexts

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

500-754](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L500-L754)

---

## Wiki Organization

This wiki is organized into the following sections:

| Section | Purpose | Key Pages |
| --- | --- | --- |
| **[Getting Started](/pfsongzw/TenSEAL/2-getting-started)** | Hands-on introduction | Context creation, basic encryption, simple operations |
| **[Core Concepts](/pfsongzw/TenSEAL/3-core-concepts)** | Foundational theory | [HE Fundamentals](/pfsongzw/TenSEAL/3.1-homomorphic-encryption-fundamentals), [Context](/pfsongzw/TenSEAL/3.2-tenseal-context), [Schemes](/pfsongzw/TenSEAL/3.3-encryption-schemes) |
| **[Working with Encrypted Data](/pfsongzw/TenSEAL/4-working-with-encrypted-data)** | Data structures & operations | [Vectors/Tensors](/pfsongzw/TenSEAL/4.1-encrypted-vectors-and-tensors), [Basic Ops](/pfsongzw/TenSEAL/4.2-basic-operations), [Advanced Ops](/pfsongzw/TenSEAL/4.3-advanced-operations), [Auto Features](/pfsongzw/TenSEAL/4.4-automatic-optimization-features) |
| **[Parameter Selection](/pfsongzw/TenSEAL/5-parameter-selection-and-performance)** | Performance optimization | [Understanding Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters), [Benchmarking](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis), [Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs) |
| **[Machine Learning](/pfsongzw/TenSEAL/6-machine-learning-applications)** | ML applications | [Logistic Regression](/pfsongzw/TenSEAL/6.1-encrypted-logistic-regression), [Neural Networks](/pfsongzw/TenSEAL/6.2-encrypted-neural-networks), [Deployment](/pfsongzw/TenSEAL/6.2.3-client-server-deployment) |
| **[Best Practices](/pfsongzw/TenSEAL/7-best-practices-and-guidelines)** | Guidelines | Data preparation, model design, deployment |

### Learning Path

**Beginners:** Start with [Getting Started](/pfsongzw/TenSEAL/2-getting-started) → [Core Concepts](/pfsongzw/TenSEAL/3-core-concepts) → [Working with Encrypted Data](/pfsongzw/TenSEAL/4-working-with-encrypted-data)

**ML Practitioners:** Start with [Machine Learning Applications](/pfsongzw/TenSEAL/6-machine-learning-applications) after [Getting Started](/pfsongzw/TenSEAL/2-getting-started)

**Performance Tuners:** Focus on [Parameter Selection and Performance](/pfsongzw/TenSEAL/5-parameter-selection-and-performance)

**Sources:** [Tutorial 0 - Getting Started.ipynb

1-440](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L1-L440)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

1-814](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L1-L814)

---

## Key Limitations and Considerations

| Limitation | Impact | Mitigation |
| --- | --- | --- |
| **Approximate Arithmetic (CKKS)** | Precision loss accumulates | Choose appropriate `global_scale`, limit operation depth |
| **Multiplicative Depth** | Limited by `coeff_mod_bit_sizes` length | Plan computation graph, optimize parameter selection |
| **Computation Overhead** | 100-10000x slower than plaintext | Use c2p operations when possible, batch operations |
| **Ciphertext Size** | ~476KB per MNIST image (example) | Optimize parameters, compress when possible |
| **Non-Linear Functions** | Not directly supported | Use polynomial approximations (e.g., `polyval()`) |

**Sources:** [Tutorial 0 - Getting Started.ipynb

293-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L293-L325)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

61-143](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L61-L143)