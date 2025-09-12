# Overview

> **Relevant source files**
> * [CHANGES.md](https://github.com/microsoft/SEAL/blob/7a931d55/CHANGES.md)
> * [CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt)
> * [README.md](https://github.com/microsoft/SEAL/blob/7a931d55/README.md)
> * [native/bench/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/bench/CMakeLists.txt)
> * [native/examples/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/CMakeLists.txt)
> * [native/src/seal/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/CMakeLists.txt)
> * [native/src/seal/seal.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/seal.h)
> * [native/src/seal/util/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/CMakeLists.txt)
> * [native/src/seal/util/fips202.c](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/fips202.c)
> * [native/tests/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/CMakeLists.txt)
> * [native/tests/seal/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/CMakeLists.txt)
> * [native/tests/seal/util/CMakeLists.txt](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/CMakeLists.txt)

Microsoft SEAL (Simple Encrypted Arithmetic Library) is an open-source homomorphic encryption library that enables performing computations directly on encrypted data without requiring decryption. This allows for privacy-preserving operations in scenarios where data confidentiality is crucial, such as secure cloud computing, privacy-preserving machine learning, and secure multiparty computation.

This page provides a high-level understanding of the library's architecture, components, and capabilities. For specific details on encryption schemes, see [Homomorphic Encryption Schemes](/microsoft/SEAL/2-homomorphic-encryption-schemes), and for information about mathematical foundations, see [Mathematical Foundation](/microsoft/SEAL/4-mathematical-foundation).

## Library Purpose and Capabilities

Microsoft SEAL implements homomorphic encryption (HE) schemes that allow mathematical operations to be performed directly on encrypted data. The results, when decrypted, match what would have been obtained by performing the same operations on the unencrypted data.

The library supports:

* Encrypted integer arithmetic using BFV and BGV schemes
* Encrypted approximate real/complex number arithmetic using the CKKS scheme
* Common homomorphic operations like addition, multiplication, and rotation
* Serialization for storing encrypted data and keys

```mermaid
flowchart TD

A["Microsoft SEAL"]
B["Encryption Schemes"]
C["Core Components"]
D["Mathematical Foundation"]
E["Utilities"]
B1["BFV"]
B2["BGV"]
B3["CKKS"]
C1["Context and Parameters"]
C2["Key Generation"]
C3["Encryption/Decryption"]
C4["Homomorphic Evaluation"]
C5["Encoders"]
D1["RNS Representation"]
D2["Number Theoretic Transform"]
D3["Modular Arithmetic"]
E1["Memory Management"]
E2["Serialization"]
E3["PRNG"]

    A --> B
    A --> C
    A --> D
    A --> E
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    D --> D1
    D --> D2
    D --> D3
    E --> E1
    E --> E2
    E --> E3
```

Sources: [README.md L96-L110](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L96-L110)

 [native/src/seal/seal.h L1-L29](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/seal.h#L1-L29)

## Core Architecture Components

Microsoft SEAL is organized around several key components that work together to provide homomorphic encryption functionality:

```mermaid
flowchart TD

A["SEALContext"]
B["EncryptionParameters"]
C1["scheme_type (bfv/bgv/ckks)"]
C2["poly_modulus_degree"]
C3["coeff_modulus"]
C4["plain_modulus (BFV/BGV only)"]
D["ContextData"]
E1["RNSTool"]
E2["NTTTables"]
E3["GaloisTool"]
F["KeyGenerator"]
G1["create_public_key()"]
G2["create_relin_keys()"]
G3["create_galois_keys()"]
H1["SecretKey"]
H2["PublicKey"]
H3["RelinKeys"]
H4["GaloisKeys"]
I["Encryptor"]
J1["encrypt()"]
J2["encrypt_symmetric()"]
J3["encrypt_zero()"]
K["Decryptor"]
L1["decrypt()"]
L2["invariant_noise_budget()"]
M["Plaintext"]
N["Ciphertext"]
O["Evaluator"]
P1["add/subtract"]
P2["multiply"]
P3["rotate_rows/rotate_columns"]
P4["relinearize"]
P5["mod_switch_to_next"]
P6["rescale_to_next (CKKS)"]
Q1["BatchEncoder (BFV/BGV)"]
Q2["CKKSEncoder (CKKS)"]

    F --> A
    I --> A
    K --> A
    O --> A
    Q1 --> A
    Q2 --> A
    I --> N
    K --> M
    N --> K
    Q1 --> M
    Q2 --> M
subgraph Encoders ["Encoders"]
    Q1
    Q2
end

subgraph Homomorphic_Operations ["Homomorphic Operations"]
    O
    P1
    P2
    P3
    P4
    P5
    P6
    O --> P1
    O --> P2
    O --> P3
    O --> P4
    O --> P5
    O --> P6
end

subgraph Data_Structures ["Data Structures"]
    M
    N
end

subgraph Cryptographic_Operations ["Cryptographic Operations"]
    F
    G1
    G2
    G3
    H1
    H2
    H3
    H4
    I
    J1
    J2
    J3
    K
    L1
    L2
    F --> G1
    F --> G2
    F --> G3
    F --> H1
    F --> H2
    F --> H3
    F --> H4
    I --> J1
    I --> J2
    I --> J3
    K --> L1
    K --> L2
end

subgraph Parameters_and_Context ["Parameters and Context"]
    A
    B
    C1
    C2
    C3
    C4
    D
    E1
    E2
    E3
    A --> B
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    A --> D
    D --> E1
    D --> E2
    D --> E3
end
```

Sources: [README.md L63-L110](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L63-L110)

 [native/src/seal/CMakeLists.txt L1-L58](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/CMakeLists.txt#L1-L58)

### Key Components Description

1. **SEALContext**: Central class that holds and manages encryption parameters and related data.
2. **EncryptionParameters**: Defines the parameters for the encryption scheme.
3. **KeyGenerator**: Generates cryptographic keys (secret key, public key, relinearization keys, Galois keys).
4. **Encryptor**: Encrypts plaintext data using public or secret keys.
5. **Decryptor**: Decrypts ciphertext back to plaintext using the secret key.
6. **Evaluator**: Performs homomorphic operations on encrypted data.
7. **Encoders**: Encode user data into plaintext polynomials: * **BatchEncoder**: For BFV/BGV schemes, enables batching multiple integers. * **CKKSEncoder**: For CKKS scheme, encodes vectors of real/complex numbers.

## Homomorphic Encryption Schemes

Microsoft SEAL supports three homomorphic encryption schemes:

```mermaid
flowchart TD

A["Homomorphic Encryption Schemes"]
B["BFV (Brakerski/Fan-Vercauteren)"]
C["BGV (Brakerski/Gentry/Vaikuntanathan)"]
D["CKKS (Cheon-Kim-Kim-Song)"]
E1["Integer Arithmetic"]
E2["Exact Computation"]
E3["BatchEncoder"]
F1["Integer Arithmetic"]
F2["Exact Computation"]
F3["BatchEncoder"]
G1["Real/Complex Arithmetic"]
G2["Approximate Computation"]
G3["CKKSEncoder"]
H["Homomorphic Operations"]
I1["Addition/Subtraction"]
I2["Multiplication"]
I3["Rotation"]
I4["Relinearization"]
I5["Rescaling (CKKS)"]

    A --> B
    A --> C
    A --> D
    B --> E1
    B --> E2
    B --> E3
    C --> F1
    C --> F2
    C --> F3
    D --> G1
    D --> G2
    D --> G3
    H --> I1
    H --> I2
    H --> I3
    H --> I4
    H --> I5
    B --> H
    C --> H
    D --> H
```

Sources: [README.md L96-L110](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L96-L110)

 [native/examples/CMakeLists.txt L22-L34](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/CMakeLists.txt#L22-L34)

| Scheme | Data Type | Computation | Encoder | Use Cases |
| --- | --- | --- | --- | --- |
| BFV | Integers | Exact | BatchEncoder | Arithmetic on encrypted integers, secure voting, database queries |
| BGV | Integers | Exact | BatchEncoder | Similar to BFV, but with different performance characteristics |
| CKKS | Real/Complex numbers | Approximate | CKKSEncoder | Machine learning on encrypted data, encrypted statistical analysis |

## Mathematical Foundation

The cryptographic operations in Microsoft SEAL rely on advanced mathematical concepts:

```mermaid
flowchart TD

C1["Memory Management"]
D1["Memory Pools"]
D2["Dynamic Arrays"]
C2["Serialization"]
D3["Compression (ZLIB/ZSTD)"]
D4["Object Saving/Loading"]
C3["Random Number Generation"]
D5["PRNG (Blake2xb/Shake256)"]
D6["Noise Generation"]
A1["RNS (Residue Number System)"]
B1["Modular Arithmetic"]
B2["Base Conversion"]
B3["RNS Representation"]
A2["NTT (Number Theoretic Transform)"]
B4["Fast Polynomial Multiplication"]
B5["Negacyclic Convolution"]
A3["Polynomial Arithmetic"]
B6["Polynomial Addition/Subtraction"]
B7["Polynomial Multiplication"]
B8["Coefficient Management"]

    A3 --> B6
subgraph Utility_Systems ["Utility Systems"]
    C1
    D1
    D2
    C2
    D3
    D4
    C3
    D5
    D6
    A1
    B1
    B2
    B3
    A2
    B4
    B5
    B6
    C1 --> D1
    C1 --> D2
    C2 --> D3
    C2 --> D4
    C3 --> D5
    C3 --> D6
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A2 --> B4
    A2 --> B5
end

subgraph Mathematical_Foundation ["Mathematical Foundation"]
    A3
    B7
    B8
    A3 --> B7
    A3 --> B8
end
```

Sources: [native/src/seal/util/CMakeLists.txt L1-L71](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/CMakeLists.txt#L1-L71)

 [native/src/seal/util/fips202.c L1-L611](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/fips202.c#L1-L611)

## Build System and Configuration

Microsoft SEAL uses CMake as its build system and supports various configuration options:

| CMake Option | Default | Description |
| --- | --- | --- |
| CMAKE_BUILD_TYPE | Release | Build configuration type |
| SEAL_BUILD_EXAMPLES | OFF | Build C++ examples |
| SEAL_BUILD_TESTS | OFF | Build tests |
| SEAL_BUILD_BENCH | OFF | Build performance benchmarks |
| SEAL_BUILD_DEPS | ON | Automatically download and build dependencies |
| SEAL_USE_INTEL_HEXL | OFF | Use Intel HEXL for low-level kernels |
| SEAL_USE_MSGSL | ON | Build with Microsoft GSL support |
| SEAL_USE_ZLIB | ON | Build with ZLIB support |
| SEAL_USE_ZSTD | ON | Build with Zstandard support |
| BUILD_SHARED_LIBS | OFF | Build shared instead of static libraries |
| SEAL_USE_CXX17 | ON | Build using C++17 features |

Sources: [CMakeLists.txt L1-L775](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L1-L775)

 [README.md L414-L432](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L414-L432)

## Language Support and Interoperability

Microsoft SEAL primarily provides a C++ API but also supports other languages through bindings:

```mermaid
flowchart TD

A["SEAL Core Library"]
B["C++ API"]
C["C Export API (SEAL_C)"]
D1["Native C++ Applications"]
D2["Language Bindings"]
E1[".NET API (SEALNet)"]
E2["Third-party Bindings"]
F1["Python"]
F2["JavaScript/WebAssembly"]
F3["Other Languages"]

    A --> B
    A --> C
    B --> D1
    C --> D2
    D2 --> E1
    D2 --> E2
    E2 --> F1
    E2 --> F2
    E2 --> F3
```

Sources: [CMakeLists.txt L499-L567](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L499-L567)

 [README.md L176-L182](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L176-L182)

## Examples and Usage

Microsoft SEAL includes native C++ examples that demonstrate the library's functionality:

1. BFV basics (integer arithmetic)
2. Data encoding techniques
3. Level management for CKKS
4. BGV basics
5. CKKS basics (real/complex number arithmetic)
6. Rotation operations
7. Serialization
8. Performance benchmarks

Sources: [native/examples/CMakeLists.txt L22-L34](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/CMakeLists.txt#L22-L34)

## Optional Dependencies

Microsoft SEAL can be enhanced with several optional dependencies:

1. **Intel HEXL**: Accelerates low-level cryptographic kernels, especially on processors with AVX512-IFMA52 instruction set
2. **Microsoft GSL**: Provides improved API extensions like `gsl::span` for more efficient data handling
3. **ZLIB and Zstandard**: Enable compressed serialization, with Zstandard offering significantly better performance (20-30x faster than ZLIB)

Sources: [README.md L124-L168](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L124-L168)

 [CMakeLists.txt L127-L231](https://github.com/microsoft/SEAL/blob/7a931d55/CMakeLists.txt#L127-L231)

## Limitations and Considerations

Homomorphic encryption in Microsoft SEAL has important limitations to consider:

1. Only specific types of computations are supported (primarily additions and multiplications)
2. Performance overhead is substantial compared to plaintext operations
3. Encrypted data is significantly larger than the original data
4. Different schemes (BFV/BGV vs. CKKS) have different precision characteristics
5. Programming with homomorphic encryption requires specific knowledge and patterns

For CKKS programming, Microsoft provides the [EVA compiler](https://GitHub.com/Microsoft/EVA) to simplify development.

Sources: [README.md L82-L95](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L82-L95)

 [README.md L225-L236](https://github.com/microsoft/SEAL/blob/7a931d55/README.md#L225-L236)