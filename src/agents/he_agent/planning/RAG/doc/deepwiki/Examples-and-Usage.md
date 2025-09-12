# Examples and Usage

> **Relevant source files**
> * [dotnet/examples/1_BFV_Basics.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/1_BFV_Basics.cs)
> * [dotnet/examples/2_Encoders.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs)
> * [dotnet/examples/3_Levels.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/3_Levels.cs)
> * [native/examples/1_bfv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp)
> * [native/examples/examples.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h)

This document provides a comprehensive overview of the examples included with Microsoft SEAL and how to use them to learn homomorphic encryption concepts. The examples progressively introduce more complex functionality, helping users understand how to implement homomorphic encryption in their applications.

For information about the core components that make up the SEAL library, see [Core Components](/microsoft/SEAL/3-core-components). For details on the mathematical foundation underlying these examples, see [Mathematical Foundation](/microsoft/SEAL/4-mathematical-foundation).

## Overview of Examples

Microsoft SEAL includes a collection of examples in both C++ (in the `native/examples` directory) and C# (in the `dotnet/examples` directory) that demonstrate the library's capabilities in a structured, progressive manner.

```mermaid
flowchart TD

A["Basic Examples"]
A1["BFV Basics"]
A2["Encoders"]
A3["Levels"]
B["Advanced Examples"]
B1["BGV Basics"]
B2["CKKS Basics"]
B3["Rotation"]
B4["Serialization"]
B5["Performance Tests"]

    A --> A1
    A --> A2
    A --> A3
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    A --> B
```

Sources: [native/examples/examples.h L23-L37](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h#L23-L37)

## Basic Examples

### BFV Basics

The BFV (Brakerski/Fan-Vercauteren) scheme is a homomorphic encryption scheme that allows computations on encrypted integers.

```mermaid
flowchart TD

A["Set Parameters"]
B["Create SEALContext"]
C["Generate Keys"]
C1["SecretKey"]
C2["PublicKey"]
C3["RelinKeys"]
D["Plaintext"]
E["Encryptor"]
F["Ciphertext"]
G["Decryptor"]
H["Decrypted Result"]
I["Evaluator"]
J["Add/Subtract"]
K["Multiply"]
L["Square"]
M["Relinearize"]
N["Result Ciphertext"]

    C1 --> G
    C2 --> E
    F --> I
    C3 --> M
subgraph Homomorphic_Operations ["Homomorphic Operations"]
    I
    J
    K
    L
    M
    N
    I --> J
    I --> K
    I --> L
    I --> M
    J --> N
    K --> N
    L --> N
    M --> N
end

subgraph EncryptionDecryption ["Encryption/Decryption"]
    D
    E
    F
    G
    H
    D --> E
    E --> F
    F --> G
    G --> H
end

subgraph Setup_Phase ["Setup Phase"]
    A
    B
    C
    C1
    C2
    C3
    A --> B
    B --> C
    C --> C1
    C --> C2
    C --> C3
end
```

Sources: [native/examples/1_bfv_basics.cpp L9-L435](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L9-L435)

The BFV example demonstrates a polynomial evaluation: computing `4(x^2+1)(x+1)^2` where `x = 6`. It shows:

1. How to set up encryption parameters: * `poly_modulus_degree`: Determines the size of plaintexts and security level * `coeff_modulus`: Affects the noise budget and security level * `plain_modulus`: Determines the plaintext data type size
2. Key components used in BFV:

| Component | Purpose |
| --- | --- |
| `EncryptionParameters` | Configures the encryption scheme parameters |
| `SEALContext` | Validates parameters and provides context for operations |
| `KeyGenerator` | Generates secret key, public key, and relinearization keys |
| `Encryptor` | Encrypts plaintexts into ciphertexts |
| `Evaluator` | Performs homomorphic operations on ciphertexts |
| `Decryptor` | Decrypts ciphertexts back to plaintexts |

1. The importance of noise budget: * Fresh ciphertexts have a certain "noise budget" (measured in bits) * Operations (especially multiplications) consume this budget * Once the budget reaches zero, decryption becomes unreliable * Relinearization helps preserve noise budget
2. Two computational approaches: * A naive method without relinearization that quickly exhausts noise budget * An optimized approach using relinearization that preserves noise budget

Sources: [native/examples/1_bfv_basics.cpp L13-L42](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L13-L42)

 [native/examples/1_bfv_basics.cpp L162-L188](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L162-L188)

 [native/examples/1_bfv_basics.cpp L252-L324](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L252-L324)

 [native/examples/1_bfv_basics.cpp L353-L396](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L353-L396)

### Encoders

Microsoft SEAL provides two encoders to convert user data into plaintext polynomials:

```mermaid
flowchart TD

A2["Real/Complex Vector"]
B2["CKKSEncoder.encode()"]
C2["Plaintext"]
D2["Encryption"]
E2["Approximate Operations"]
F2["Decryption"]
G2["CKKSEncoder.decode()"]
H2["Approximate Result Vector"]
A1["Integer Matrix"]
B1["BatchEncoder.encode()"]
C1["Plaintext"]
D1["Encryption"]
E1["SIMD-like Operations"]
F1["Decryption"]
G1["BatchEncoder.decode()"]
H1["Result Matrix"]

    G2 --> H2
subgraph CKKSEncoder_RealComplex_Data ["CKKSEncoder (Real/Complex Data)"]
    H2
end

subgraph BatchEncoder_Integer_Data ["BatchEncoder (Integer Data)"]
    A2
    B2
    C2
    D2
    E2
    F2
    G2
    A1
    B1
    C1
    D1
    E1
    F1
    G1
    H1
    A2 --> B2
    B2 --> C2
    C2 --> D2
    D2 --> E2
    E2 --> F2
    F2 --> G2
    A1 --> B1
    B1 --> C1
    C1 --> D1
    D1 --> E1
    E1 --> F1
    F1 --> G1
    G1 --> H1
end
```

Sources: [native/examples/2_encoders.cpp L9-L29](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L9-L29)

 [native/examples/2_encoders.cpp L30-L204](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L30-L204)

 [native/examples/2_encoders.cpp L206-L346](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L206-L346)

#### BatchEncoder

The BatchEncoder (for BFV and BGV schemes) allows plaintexts to be viewed as 2-by-(N/2) matrices, where N is the `poly_modulus_degree`. This enables SIMD-like operations where computations are performed on all elements simultaneously.

Key features:

* Works with BFV and BGV schemes
* Requires a special `plain_modulus` (a prime congruent to 1 modulo 2*poly_modulus_degree)
* Encodes a matrix of integers modulo `plain_modulus`
* Enables parallel operations on all matrix elements

Example usage points:

* Create a `BatchEncoder` from a `SEALContext`
* Prepare data as a flattened vector
* Encode the vector into a plaintext
* Perform homomorphic operations that apply to all elements at once
* Decrypt and decode to recover results

Sources: [native/examples/2_encoders.cpp L35-L50](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L35-L50)

 [native/examples/2_encoders.cpp L85-L104](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L85-L104)

 [native/examples/2_encoders.cpp L122-L135](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L122-L135)

 [native/examples/2_encoders.cpp L168-L192](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L168-L192)

#### CKKSEncoder

The CKKSEncoder (for CKKS scheme only) enables operations on vectors of real or complex numbers, providing approximate results.

Key features:

* Works exclusively with the CKKS scheme
* No `plain_modulus` parameter (CKKS doesn't use it)
* Encodes vectors of real or complex numbers
* Uses a scale parameter to control precision
* Provides approximate (not exact) results
* Scale increases after multiplications

Example usage points:

* Create a `CKKSEncoder` from a `SEALContext`
* Encode data with an appropriate scale (e.g., 2^30)
* Perform operations, noting that scale increases with multiplications
* Decrypt and decode to recover approximate results

Sources: [native/examples/2_encoders.cpp L210-L223](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L210-L223)

 [native/examples/2_encoders.cpp L256-L269](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L256-L269)

 [native/examples/2_encoders.cpp L274-L294](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L274-L294)

 [native/examples/2_encoders.cpp L330-L338](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L330-L338)

### Levels

The "levels" concept in SEAL refers to the modulus switching chain, which is critical for managing noise growth and computational efficiency.

```mermaid
flowchart TD

A["Key Level (Highest)"]
B["Highest Data Level"]
C["Intermediate Levels"]
D["Lowest Level"]
E1["Keys (SecretKey, PublicKey, etc.)"]
E2["Fresh Ciphertexts"]
F1["Evaluator.mod_switch_to_next()"]
G1["Move Down Chain"]
F2["Evaluator.mod_switch_to()"]
H["Benefits"]
I1["Smaller Ciphertexts"]
I2["Faster Computations"]
I3["Managed Noise Growth"]

    F1 --> G1
    F2 --> G1
    H --> I1
    H --> I2
    H --> I3

    E1 --> A
    E2 --> B
subgraph Modulus_Switching_Chain ["Modulus Switching Chain"]
    A
    B
    C
    D
    A --> B
    B --> C
    C --> D
end
```

Sources: [native/examples/3_levels.cpp L10-L331](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L10-L331)

Key concepts:

1. Chain Structure: * The chain consists of parameter sets with decreasing coefficient modulus sizes * Each level has a unique `parms_id` identifying its parameters * The highest level (key level) includes a special prime in the coefficient modulus * Keys are created at the key level * Fresh ciphertexts are created at the highest data level (one below key level) * Each level down has one fewer prime in the coefficient modulus
2. Modulus Switching Operations: * `Evaluator.mod_switch_to_next()`: Switches to the next level down * `Evaluator.mod_switch_to()`: Switches to a specific level by `parms_id` * You can only switch down the chain, never up
3. Benefits: * Smaller ciphertexts at lower levels (faster operations) * Controlled noise growth (sometimes no impact on noise budget) * More efficient resource usage * Optimized performance when switching at appropriate points

Example usage:

* Create a coefficient modulus with multiple primes for a multi-level chain
* Perform heavy computations at higher levels
* Switch to lower levels when appropriate to improve performance
* Send/store ciphertexts at the lowest level if no further computation is needed

Sources: [native/examples/3_levels.cpp L13-L44](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L13-L44)

 [native/examples/3_levels.cpp L83-L96](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L83-L96)

 [native/examples/3_levels.cpp L200-L219](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L200-L219)

 [native/examples/3_levels.cpp L245-L281](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L245-L281)

## Advanced Examples

Microsoft SEAL includes additional examples that build on the basic concepts:

### BGV Basics

The BGV (Brakerski-Gentry-Vaikuntanathan) scheme is similar to BFV but uses a different approach to noise management. It supports computation on integers modulo the plaintext modulus.

Sources: [native/examples/examples.h

29](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h#L29-L29)

### CKKS Basics

The CKKS (Cheon-Kim-Kim-Song) scheme is designed for approximate arithmetic on real and complex numbers. This example expands on the CKKSEncoder introduction with more detailed operations.

Sources: [native/examples/examples.h

31](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h#L31-L31)

### Rotation

This example demonstrates how to perform cyclic rotations on encrypted vectors, which is essential for many practical applications including matrix operations.

```mermaid
flowchart TD

A["Encrypted Vector"]
B["Evaluator.rotate_vector()"]
C["GaloisKeys"]
D["Rotated Encrypted Vector"]

    A --> B
    C --> B
    B --> D
```

Sources: [native/examples/examples.h

33](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h#L33-L33)

### Serialization

The serialization example shows how to save and load encrypted data and keys for storage or transmission between different systems.

```mermaid
flowchart TD

A1["SEAL Objects"]
B1["Serialization"]
C1["Binary Data"]
B2["Deserialization"]
A2["SEAL Objects"]

    C1 --> B2
subgraph Loading ["Loading"]
    B2
    A2
    B2 --> A2
end

subgraph Saving ["Saving"]
    A1
    B1
    C1
    A1 --> B1
    B1 --> C1
end
```

Sources: [native/examples/examples.h

35](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h#L35-L35)

### Performance Tests

This example provides benchmarks for various operations, helping users understand the performance characteristics of different schemes and parameters.

Sources: [native/examples/examples.h

37](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h#L37-L37)

## Typical Application Workflow

A typical workflow using Microsoft SEAL might follow these steps:

```mermaid
flowchart TD

A["Select Encryption Scheme"]
B["Set Parameters"]
C["Generate Keys"]
D["Encode Data"]
E["Encrypt Data"]
F["Perform Homomorphic Operations"]
G["Modulus Switch if Needed"]
H["Continue Operations or Decrypt"]
I["Decrypt Results"]
J["Decode Results"]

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

Sources: [native/examples/1_bfv_basics.cpp L9-L435](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L9-L435)

 [native/examples/2_encoders.cpp L30-L346](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L30-L346)

 [native/examples/3_levels.cpp L10-L331](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L10-L331)

The examples provided with Microsoft SEAL cover all these steps in detail, offering a comprehensive foundation for building privacy-preserving applications using homomorphic encryption.