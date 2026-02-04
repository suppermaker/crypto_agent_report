# Encoders

> **Relevant source files**
> * [native/src/seal/batchencoder.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.cpp)
> * [native/src/seal/batchencoder.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h)
> * [native/src/seal/ckks.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.cpp)
> * [native/src/seal/ckks.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h)

## Introduction

Encoders in Microsoft SEAL form a critical component that transforms user data into plaintext polynomials suitable for homomorphic encryption. They provide the interface between the application's natural data types and the internal polynomial representation required by the underlying cryptographic schemes.

Microsoft SEAL provides two specialized encoder types:

1. **BatchEncoder**: Used with BFV and BGV schemes for encoding integers into plaintext polynomials that support SIMD-like operations.
2. **CKKSEncoder**: Used with the CKKS scheme for encoding vectors of real or complex numbers for approximate arithmetic.

The choice of encoder depends on the encryption scheme and the type of data being processed, as each encoder is designed for specific cryptographic and mathematical properties.

Sources: [native/src/seal/batchencoder.h L16-L50](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h#L16-L50)

 [native/src/seal/ckks.h L84-L105](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L84-L105)

## Encoder Types and Scheme Relationship

```mermaid
flowchart TD

subgraph Implementation_Details ["Implementation Details"]
end

subgraph Data_Types ["Data Types"]
end

subgraph Encoders ["Encoders"]
end

subgraph Encryption_Schemes ["Encryption Schemes"]
end

BFV["BFV Scheme"]
BGV["BGV Scheme"]
CKKS["CKKS Scheme"]
BE["BatchEncoder"]
CKKS_E["CKKSEncoder"]
INT["Integers (exact)"]
REAL["Real/Complex (approximate)"]
CRT["CRT Batching"]
FFT["FFT-like Transform"]

    BFV --> BE
    BGV --> BE
    CKKS --> CKKS
    BE --> INT
    BE --> CRT
```

Sources: [native/src/seal/batchencoder.h L16-L50](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h#L16-L50)

 [native/src/seal/ckks.h L84-L105](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L84-L105)

## BatchEncoder

The `BatchEncoder` class enables a technique known as "batching" for BFV and BGV schemes. This technique allows encoding multiple integer values into a single plaintext polynomial, with homomorphic operations applied in parallel across all values.

### Mathematical Background

Batching is based on the Chinese Remainder Theorem (CRT) and the properties of polynomial rings. When the plaintext modulus is a prime `p` such that `p ≡ 1 (mod 2N)` (where `N` is the polynomial modulus degree), the plaintext polynomial ring can be isomorphically transformed into a direct product of smaller fields.

This isomorphism allows viewing a single plaintext polynomial as a 2×(N/2) matrix of integers modulo `p`. Operations on the encrypted polynomials correspond to element-wise operations on this matrix, enabling SIMD-like functionality.

### Key Features

* **Slot Count**: Equal to the polynomial modulus degree (`N`)
* **Data Type**: Supports unsigned and signed integers (modulo plaintext modulus)
* **Requirements**: Requires a special plaintext modulus that supports batching
* **Matrix View**: Data can be conceptually organized as a 2×(N/2) matrix

Sources: [native/src/seal/batchencoder.h L16-L50](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h#L16-L50)

 [native/src/seal/batchencoder.cpp L17-L48](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.cpp#L17-L48)

### Main Methods

| Method | Description |
| --- | --- |
| `encode` | Transforms a vector of integers into a plaintext polynomial |
| `decode` | Extracts the original vector of integers from a plaintext polynomial |
| `slot_count` | Returns the number of slots available for batching |

Sources: [native/src/seal/batchencoder.h L64-L213](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h#L64-L213)

### Encoding Process

```mermaid
sequenceDiagram
  participant App
  participant BE
  participant PT
  participant NTT

  App->BE: encode(vector<uint64_t/int64_t>, destination)
  BE->PT: Validate input size and values
  BE->NTT: Resize plaintext
  NTT-->PT: Map values to matrix representation
  Note over BE,PT: Uses matrix_reps_index_map_
  BE->App: inverse_ntt_negacyclic_harvey()
```

Sources: [native/src/seal/batchencoder.cpp L110-L149](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.cpp#L110-L149)

 [native/src/seal/batchencoder.cpp L151-L193](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.cpp#L151-L193)

### Decoding Process

```mermaid
sequenceDiagram
  participant App
  participant BE
  participant PT
  participant NTT

  App->BE: decode(plaintext, destination, pool)
  BE->NTT: Validate plaintext
  BE->App: Allocate temporary buffer
```

Sources: [native/src/seal/batchencoder.cpp L278-L358](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.cpp#L278-L358)

## CKKSEncoder

The `CKKSEncoder` class is designed for the CKKS scheme and provides functionality for encoding vectors of complex or real numbers into plaintext polynomials. Unlike the `BatchEncoder`, the `CKKSEncoder` works with approximate arithmetic, enabling operations on floating-point data.

### Mathematical Background

The `CKKSEncoder` implements an approximation of the canonical embedding of the ring of integers Z[X]/(X^N+1) into C^(N/2). This allows encoding vectors of complex numbers into polynomials in a way that preserves the structure needed for homomorphic operations.

The encoding process involves an FFT-like transformation and scaling to convert floating-point values to integers that can be used in the polynomial representation.

### Key Features

* **Slot Count**: Equal to half the polynomial modulus degree (`N/2`)
* **Data Type**: Supports double-precision real and complex numbers
* **Scale Parameter**: Controls precision in the approximate arithmetic
* **Complex Conjugation**: Preserves complex conjugate relationships in encoding

Sources: [native/src/seal/ckks.h L84-L105](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L84-L105)

 [native/src/seal/ckks.cpp L13-L73](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.cpp#L13-L73)

### Main Methods

| Method | Description |
| --- | --- |
| `encode(vector/value, parms_id, scale, destination)` | Encodes vector/value with specified scale |
| `decode(plaintext, destination)` | Decodes plaintext back to vector of real/complex values |
| `slot_count` | Returns the number of available slots |

Sources: [native/src/seal/ckks.h L127-L441](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L127-L441)

### Scale Parameter

The scale parameter is a critical aspect of the CKKS encoding:

* Acts as a multiplicative factor applied to input values before encoding
* Determines the precision of the encoding (higher scale = higher precision)
* Consumes part of the "encryption budget" (coefficient modulus bits)
* Typically chosen as a power of 2 for efficient rescaling operations

Sources: [native/src/seal/ckks.h L132-L134](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L132-L134)

 [native/src/seal/ckks.cpp L102-L106](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.cpp#L102-L106)

### Encoding Process

```mermaid
sequenceDiagram
  participant App
  participant CKKS
  participant PT
  participant FFT

  App->CKKS: encode(values, parms_id, scale, destination)
  CKKS->FFT: Validate parameters
  CKKS->PT: Prepare complex conjugate pairs
  CKKS->App: transform_from_rev() (FFT-like transform)
```

Sources: [native/src/seal/ckks.h L444-L629](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L444-L629)

 [native/src/seal/ckks.cpp L75-L214](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.cpp#L75-L214)

### Decoding Process

```mermaid
sequenceDiagram
  participant App
  participant CKKS
  participant PT
  participant FFT

  App->CKKS: decode(plaintext, destination)
  CKKS->FFT: Validate plaintext
  CKKS->App: Transform from NTT domain
```

Sources: [native/src/seal/ckks.h L631-L741](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L631-L741)

## Comparison of Encoders

| Feature | BatchEncoder | CKKSEncoder |
| --- | --- | --- |
| Scheme | BFV and BGV | CKKS |
| Data Type | Integers | Real/Complex numbers |
| Arithmetic | Exact | Approximate |
| Slot Count | `N` | `N/2` |
| Special Requirements | Plaintext modulus must satisfy p ≡ 1 (mod 2N) | None specific to encoding |
| Scale Parameter | N/A | Required for precision control |

Sources: [native/src/seal/batchencoder.h L16-L50](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h#L16-L50)

 [native/src/seal/ckks.h L84-L105](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L84-L105)

## Encoder Construction and Validation

Both encoders require a valid `SEALContext` during construction and perform parameter validation:

```mermaid
flowchart TD

subgraph CKKSEncoder_Validation ["CKKSEncoder Validation"]
end

subgraph BatchEncoder_Validation ["BatchEncoder Validation"]
end

subgraph Constructor_Flow ["Constructor Flow"]
end

A["Constructor Input: SEALContext"]
B["Validate Parameters Set"]
C["Verify Scheme Compatibility"]
D["Check Additional Requirements"]
E["Initialize Internal State"]
D1["Check using_batching flag"]
D2["Calculate slot count (N)"]
D3["Initialize roots_of_unity_"]
D4["Generate matrix_reps_index_map_"]
E1["Calculate slot count (N/2)"]
E2["Initialize matrix_reps_index_map_"]
E3["Generate root powers"]
E4["Setup FFT handler"]

    A --> B
    B --> C
    C --> D
    D --> E
    D --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
```

Sources: [native/src/seal/batchencoder.cpp L17-L48](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.cpp#L17-L48)

 [native/src/seal/ckks.cpp L13-L73](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.cpp#L13-L73)

## Common Usage Patterns

When using encoders, the typical workflow involves:

1. Creating the encoder with a valid `SEALContext`
2. Preparing data in the appropriate format (vector of integers or real/complex numbers)
3. Encoding the data into a plaintext polynomial
4. Encrypting the plaintext (typically using an `Encryptor`)
5. Performing homomorphic operations (using an `Evaluator`)
6. Decrypting the result (using a `Decryptor`)
7. Decoding the plaintext back to the original data format

The choice between `BatchEncoder` and `CKKSEncoder` depends on the application requirements:

* Use `BatchEncoder` for exact integer arithmetic
* Use `CKKSEncoder` for approximate real/complex arithmetic

Sources: [native/src/seal/batchencoder.h L51-L247](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h#L51-L247)

 [native/src/seal/ckks.h L84-L775](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L84-L775)