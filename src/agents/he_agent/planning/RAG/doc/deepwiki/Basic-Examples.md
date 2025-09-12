# Basic Examples

> **Relevant source files**
> * [dotnet/examples/1_BFV_Basics.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/1_BFV_Basics.cs)
> * [dotnet/examples/2_Encoders.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs)
> * [dotnet/examples/3_Levels.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/3_Levels.cs)
> * [native/examples/1_bfv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp)
> * [native/examples/examples.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h)

## Purpose and Scope

This document provides a walkthrough of the basic examples in the Microsoft SEAL library, demonstrating fundamental usage patterns for homomorphic encryption. These examples serve as practical introduction to performing computations on encrypted data using the SEAL library. This page covers BFV basics, encoders, and levels - essential building blocks for more advanced homomorphic encryption applications. For more advanced examples such as rotation, serialization, and performance optimization, see [Advanced Examples](/microsoft/SEAL/8.2-advanced-examples).

## BFV Basics Example

The BFV (Brakerski/Fan-Vercaulen) scheme is one of the homomorphic encryption schemes supported by SEAL. This example demonstrates a simple polynomial evaluation on encrypted data.

### Setting Up Encryption Parameters

The first step in using SEAL is to set up the encryption parameters. For the BFV scheme, three parameters are essential:

1. Polynomial Modulus Degree (`poly_modulus_degree`)
2. Coefficient Modulus (`coeff_modulus`)
3. Plain Modulus (`plain_modulus`)

```mermaid
flowchart TD

A["Set Encryption Parameters"]
B["poly_modulus_degree = 4096"]
C["coeff_modulus = BFVDefault(poly_modulus_degree)"]
D["plain_modulus = 1024"]
E["SEALContext Creation"]
F["Parameter Validation"]

    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
```

Each parameter has a significant impact on security, performance, and computational capabilities:

| Parameter | Purpose | Impact |
| --- | --- | --- |
| Polynomial Modulus Degree | Determines security level and ciphertext size | Larger values enable more complex operations but decrease performance |
| Coefficient Modulus | Affects noise budget | Larger values increase initial noise budget but must stay within security bounds |
| Plain Modulus | Determines plaintext data type size | Affects noise budget consumption in multiplications |

Sources: [native/examples/1_bfv_basics.cpp L43-L126](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L43-L126)

 [dotnet/examples/1_BFV_Basics.cs L45-L122](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/1_BFV_Basics.cs#L45-L122)

### Key Components for Homomorphic Operations

After setting encryption parameters, we need to create several key components:

```mermaid
flowchart TD

A["SEALContext"]
B["KeyGenerator"]
C1["SecretKey"]
C2["PublicKey"]
C3["RelinKeys"]
D["Encryptor"]
E["Evaluator"]
F["Decryptor"]
G["Ciphertext"]
H["Plaintext"]

    A --> B
    B --> C1
    B --> C2
    B --> C3
    A --> D
    C2 --> D
    A --> E
    A --> F
    C1 --> F
    D --> G
    F --> H
    G --> F
    E --> G
```

Each component has a specific role:

* `KeyGenerator`: Creates the cryptographic keys
* `Encryptor`: Encrypts plaintexts into ciphertexts
* `Evaluator`: Performs homomorphic operations on ciphertexts
* `Decryptor`: Decrypts ciphertexts back to plaintexts

Sources: [native/examples/1_bfv_basics.cpp L162-L187](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L162-L187)

 [dotnet/examples/1_BFV_Basics.cs L175-L199](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/1_BFV_Basics.cs#L175-L199)

### Polynomial Evaluation Example

This example evaluates the polynomial `4x^4 + 8x^3 + 8x^2 + 8x + 4` for x = 6. It demonstrates two approaches:

1. A naive approach without relinearization
2. An optimized approach with relinearization

#### Naive Approach

```mermaid
flowchart TD

A["x = 6 (encrypted)"]
B["x^2 + 1"]
C["(x + 1)^2"]
D["4(x^2 + 1)"]
E["4(x^2 + 1)(x + 1)^2"]

    A --> B
    A --> C
    B --> D
    D --> E
    C --> E
```

This approach quickly consumes the noise budget due to the increasing size of ciphertexts after multiplication operations.

Sources: [native/examples/1_bfv_basics.cpp L212-L324](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L212-L324)

 [dotnet/examples/1_BFV_Basics.cs L224-L337](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/1_BFV_Basics.cs#L224-L337)

#### Optimized Approach with Relinearization

```mermaid
flowchart TD

A["Generate RelinKeys"]
B["x^2"]
C["Relinearize"]
D["x^2 + 1"]
E["x + 1"]
F["(x + 1)^2"]
G["Relinearize"]
H["4(x^2 + 1)"]
I["4(x^2 + 1)(x + 1)^2"]
J["Relinearize"]

    A --> B
    B --> C
    C --> D
    A --> E
    E --> F
    F --> G
    D --> H
    H --> I
    G --> I
    I --> J
```

Relinearization reduces ciphertext size after multiplication, which:

* Preserves more noise budget
* Improves computational efficiency
* Enables correct decryption of the final result

Sources: [native/examples/1_bfv_basics.cpp L353-L419](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L353-L419)

 [dotnet/examples/1_BFV_Basics.cs L365-L425](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/1_BFV_Basics.cs#L365-L425)

### Noise Budget Comparison

| Operation | Without Relinearization | With Relinearization |
| --- | --- | --- |
| Fresh Encryption | High | High |
| After x^2 | Medium | Medium |
| After (x+1)^2 | Medium | Medium |
| Final Result | Zero (decryption fails) | Sufficient (correct decryption) |

Sources: [native/examples/1_bfv_basics.cpp L235-L323](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L235-L323)

 [native/examples/1_bfv_basics.cpp L366-L397](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L366-L397)

## Encoders Example

Encoders transform data into plaintext polynomials that can be encrypted. SEAL provides two types of encoders:

1. `BatchEncoder`: For BFV and BGV schemes
2. `CKKSEncoder`: For CKKS scheme

### BatchEncoder (BFV/BGV)

BatchEncoder uses a technique called "batching" to encode multiple values into a single plaintext. This allows for SIMD-style operations on encrypted data.

```mermaid
flowchart TD

A["Input Data(vector of integers)"]
B["BatchEncoder.encode()"]
C["Plaintext"]
D["Encryptor.encrypt()"]
E["Ciphertext"]
F["Homomorphic Operations(element-wise on all slots)"]
G["Decryptor.decrypt()"]
H["Plaintext"]
I["BatchEncoder.decode()"]
J["Result Data(vector of integers)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Key characteristics of `BatchEncoder`:

* Works for BFV and BGV schemes
* Encodes integers modulo `plain_modulus`
* Allows `poly_modulus_degree` total slots arranged in a 2×(N/2) matrix
* All slots undergo the same operations simultaneously (SIMD-style parallelism)

Sources: [native/examples/2_encoders.cpp L30-L204](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L30-L204)

 [dotnet/examples/2_Encoders.cs L33-L206](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs#L33-L206)

### CKKSEncoder (CKKS)

CKKSEncoder enables operations on real or complex numbers by encoding them with scaling factors.

```mermaid
flowchart TD

A["Input Data(vector of real numbers)"]
B["CKKSEncoder.encode()with scale"]
C["Plaintext"]
D["Encryptor.encrypt()"]
E["Ciphertext"]
F["Homomorphic Operations(affects scale)"]
G["Decryptor.decrypt()"]
H["Plaintext"]
I["CKKSEncoder.decode()"]
J["Result Data(approximate results)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Key characteristics of `CKKSEncoder`:

* Works only for CKKS scheme
* Encodes real or complex numbers with a scale factor
* Provides `poly_modulus_degree/2` slots
* Results are approximate rather than exact
* Scale grows with multiplications (requires management)

Sources: [native/examples/2_encoders.cpp L206-L346](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L206-L346)

 [dotnet/examples/2_Encoders.cs L208-L347](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs#L208-L347)

### Encoder Comparison

| Feature | BatchEncoder | CKKSEncoder |
| --- | --- | --- |
| Scheme | BFV, BGV | CKKS |
| Data Type | Integers modulo plain_modulus | Real or complex numbers |
| Number of Slots | poly_modulus_degree | poly_modulus_degree/2 |
| Slot Arrangement | 2×(N/2) matrix | Vector |
| Results | Exact | Approximate |
| Main Advantage | SIMD operations on integers | Operations on real numbers |

Sources: [native/examples/2_encoders.cpp L195-L203](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L195-L203)

 [native/examples/2_encoders.cpp L340-L345](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L340-L345)

## Levels Example

The concept of "levels" in SEAL refers to different parameter sets in the modulus switching chain, which allows managing noise budget more effectively.

### Modulus Switching Chain

SEAL automatically creates a modulus switching chain when a `SEALContext` is constructed. Each level in the chain has a progressively smaller coefficient modulus.

```mermaid
flowchart TD

A["Original Parameterscoeff_modulus: {50, 30, 30, 50, 50}(special prime)"]
B["Level 4 (Key Level)"]
C["Level 3 (First Data Level)coeff_modulus: {50, 30, 30, 50}"]
D["Level 2coeff_modulus: {50, 30, 30}"]
E["Level 1coeff_modulus: {50, 30}"]
F["Level 0coeff_modulus: {50}"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Key characteristics:

* The highest level includes a special prime and is used for keys
* Data typically starts at level 3 (highest data level)
* Moving down the chain reduces ciphertext size but can't be reversed

Sources: [native/examples/3_levels.cpp L43-L85](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L43-L85)

 [dotnet/examples/3_Levels.cs L47-L84](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/3_Levels.cs#L47-L84)

### Accessing the Chain

The `SEALContext` provides methods to access different levels:

| Method | Purpose |
| --- | --- |
| `key_context_data()` / `KeyContextData` | Access key level |
| `first_context_data()` / `FirstContextData` | Access highest data level |
| `last_context_data()` / `LastContextData` | Access lowest level |

Each level has a `chain_index` and a unique `parms_id` to identify it.

Sources: [native/examples/3_levels.cpp L97-L161](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L97-L161)

 [dotnet/examples/3_Levels.cs L97-L162](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/3_Levels.cs#L97-L162)

### Modulus Switching and Noise Budget

Modulus switching moves ciphertexts down the chain, reducing their size but also potentially reducing noise budget.

```mermaid
flowchart TD

A["Fresh Encryption(Level 3)"]
B["Compute x^2(Consumes Noise Budget)"]
C["Compute x^4(Consumes More Noise Budget)"]
D["Is computationcomplete?"]
E["Continue Computingat Current Level"]
F["Modulus Switch Down(Reduces Size)"]
G["Smaller CiphertextSame Noise Budget"]

    A --> B
    B --> C
    C --> D
    D -->|No| E
    D -->|Yes| F
    E -->|No| D
    F -->|Yes| G
```

Benefits of modulus switching:

1. Reduced ciphertext size for transmission or storage
2. Improved computational efficiency for subsequent operations
3. Optimal performance when switching at appropriate noise budget levels

Sources: [native/examples/3_levels.cpp L245-L292](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L245-L292)

 [dotnet/examples/3_Levels.cs L248-L295](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/3_Levels.cs#L248-L295)

## Summary

These basic examples demonstrate the fundamental operations in the Microsoft SEAL library:

1. **BFV Basics**: Setting parameters, creating keys, encrypting, computing, and decrypting
2. **Encoders**: Converting data to plaintexts using BatchEncoder (BFV/BGV) or CKKSEncoder (CKKS)
3. **Levels**: Managing the modulus switching chain for noise budget and performance optimization

Understanding these concepts provides the foundation for building more complex homomorphic encryption applications with Microsoft SEAL.