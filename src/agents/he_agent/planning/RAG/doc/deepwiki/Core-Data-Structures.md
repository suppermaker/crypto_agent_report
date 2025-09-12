# Core Data Structures

> **Relevant source files**
> * [dotnet/src/Serialization.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/Serialization.cs)
> * [native/src/seal/ciphertext.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.cpp)
> * [native/src/seal/ciphertext.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.h)
> * [native/src/seal/encryptionparams.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptionparams.cpp)
> * [native/src/seal/encryptionparams.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptionparams.h)
> * [native/src/seal/kswitchkeys.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/kswitchkeys.h)
> * [native/src/seal/plaintext.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.h)
> * [native/src/seal/publickey.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/publickey.h)
> * [native/src/seal/secretkey.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/secretkey.h)
> * [native/src/seal/serialization.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.cpp)
> * [native/src/seal/serialization.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.h)
> * [native/src/seal/util/streambuf.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/streambuf.h)
> * [native/tests/seal/serialization.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/serialization.cpp)

This page documents the fundamental data structures in Microsoft SEAL that store encrypted data, unencrypted data, cryptographic keys, and provide serialization capabilities. These structures form the backbone of SEAL's homomorphic encryption system. For information about encryption parameters and context, see [Encryption Parameters and Context](/microsoft/SEAL/3.1-encryption-parameters-and-context).

## Overview of Core Data Structures

Microsoft SEAL defines several key data structures that work together to enable homomorphic encryption operations:

```mermaid
flowchart TD

C["Ciphertext"]
C1["Encrypted data container"]
P["Plaintext"]
P1["Unencrypted data container"]
SK["SecretKey"]
SK1["Private decryption key"]
PK["PublicKey"]
PK1["Public encryption key"]
KS["KSwitchKeys"]
KS1["Base class for specialized keys"]
RK["RelinKeys"]
RK1["Relinearization keys"]
GK["GaloisKeys"]
GK1["Rotation/conjugation keys"]
META["Metadata"]
M1["parms_id"]
M2["serialization support"]
M3["memory management"]

    C --> META
    P --> META
    SK --> META
    PK --> META
    KS --> META
subgraph Common_Properties ["Common Properties"]
    META
    M1
    M2
    M3
    META --> M1
    META --> M2
    META --> M3
end

subgraph Cryptographic_Keys ["Cryptographic Keys"]
    SK
    SK1
    PK
    PK1
    KS
    KS1
    RK
    RK1
    GK
    GK1
    SK --> SK1
    PK --> PK1
    KS --> KS1
    RK --> RK1
    GK --> GK1
    KS --> RK
    KS --> GK
end

subgraph Primary_Data_Containers ["Primary Data Containers"]
    C
    C1
    P
    P1
    C --> C1
    P --> P1
end
```

Sources: [native/src/seal/ciphertext.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.h)

 [native/src/seal/plaintext.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.h)

 [native/src/seal/secretkey.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/secretkey.h)

 [native/src/seal/publickey.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/publickey.h)

 [native/src/seal/kswitchkeys.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/kswitchkeys.h)

## Data Structure Internals and Memory Management

All core data structures in SEAL manage memory carefully for performance and security reasons:

```mermaid
classDiagram
    class Ciphertext {
        -DynArray<uint64_t> data_
        -parms_id_type parms_id_
        -bool is_ntt_form_
        -size_t size_
        -size_t poly_modulus_degree_
        -size_t coeff_modulus_size_
        -double scale_
        -uint64_t correction_factor_
        +reserve(context, size_capacity)
        +resize(context, size)
        +save()/load()
    }
    class Plaintext {
        -DynArray<uint64_t> data_
        -parms_id_type parms_id_
        -size_t coeff_count_
        -double scale_
        +reserve(capacity)
        +resize(coeff_count)
        +save()/load()
    }
    class DynArray {
        -T* data_
        -size_t size_
        -size_t capacity_
        -MemoryPoolHandle pool_
        +reserve(capacity)
        +resize(size)
    }
    Ciphertext -- DynArray : "stores data in"
    Plaintext -- DynArray : "stores data in"
```

Sources: [native/src/seal/ciphertext.h L56-L716](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.h#L56-L716)

 [native/src/seal/plaintext.h L56-L1160](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.h#L56-L1160)

### Memory Management

All SEAL data structures use a custom memory management system with these key features:

1. **MemoryPoolHandle**: A reference-counted handle to a memory pool
2. **DynArray**: A dynamic array implementation that allocates from a memory pool
3. **Reserve/Resize Operations**: Methods to control memory allocation precisely
4. **Security Features**: Options for clearing sensitive data from memory

Memory pools allow SEAL to efficiently reuse memory and avoid costly system allocations during intensive computation.

Sources: [native/src/seal/ciphertext.h L39-L46](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.h#L39-L46)

 [native/src/seal/plaintext.h L32-L40](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.h#L32-L40)

## Ciphertext Structure

The `Ciphertext` class is the primary container for encrypted data in SEAL.

### Internal Representation

A ciphertext contains:

1. A backing array of polynomial data in CRT form (Residue Number System)
2. Metadata about encryption parameters and state

```mermaid
flowchart TD

C["Ciphertext"]
A["data_ : DynArrayUnsupported markdown: del"]
M["Metadata"]
M1["parms_id_: unique identifier"]
M2["is_ntt_form_: NTT transform state"]
M3["size_: number of polynomials"]
M4["poly_modulus_degree_: polynomial degree"]
M5["coeff_modulus_size_: number of primes"]
M6["scale_: for CKKS encoding"]
M7["correction_factor_: for BGV scheme"]
P0["Polynomial 0 (c₀)"]
P1["Polynomial 1 (c₁)"]
P2["Polynomial 2+ (optional)"]
C0["Coefficients in RNS form"]
C1["Coefficients in RNS form"]
C2["Coefficients in RNS form"]
subgraph Ciphertext_Structure ["Ciphertext Structure"]
    C
    A
    M
    M1
    M2
    M3
    M4
    M5
    M6
    M7
    P0
    P1
    P2
    C0
    C1
    C2
    C --> A
    C --> M
    M --> M1
    M --> M2
    M --> M3
    M --> M4
    M --> M5
    M --> M6
    M --> M7
    A --> P0
    A --> P1
    A --> P2
    P0 --> C0
    P1 --> C1
    P2 --> C2
end
```

The size of a ciphertext is determined by:

* The number of polynomials it contains (at least 2)
* The polynomial modulus degree
* The number of primes in the coefficient modulus

Sources: [native/src/seal/ciphertext.h L26-L48](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.h#L26-L48)

 [native/src/seal/ciphertext.cpp L16-L37](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.cpp#L16-L37)

### Key Properties

* **Size**: The number of polynomials (≥ 2) in the ciphertext
* **Capacity**: How many polynomials can fit in the current allocation
* **Polynomial Modulus Degree**: Affects the number of coefficients in each polynomial
* **Coefficient Modulus Size**: Number of primes in the coefficient modulus
* **Scale**: Used in the CKKS scheme for approximate encoding
* **Correction Factor**: Used in the BGV scheme
* **Is NTT Form**: Whether the polynomials are in NTT transformed form

Sources: [native/src/seal/ciphertext.h L410-L669](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.h#L410-L669)

## Plaintext Structure

The `Plaintext` class stores unencrypted data that can be used for encryption or as the result of decryption.

### Internal Representation

A plaintext contains:

* A backing array of polynomial coefficients
* Metadata including coefficient count and (for CKKS) scale

```mermaid
flowchart TD

P["Plaintext"]
A["data_ : DynArrayUnsupported markdown: del"]
M["Metadata"]
M1["parms_id_: zero for non-NTT form"]
M2["coeff_count_: number of coefficients"]
M3["scale_: for CKKS scheme"]
C0["Coefficient 0"]
C1["Coefficient 1"]
CN["..."]
subgraph Plaintext_Structure ["Plaintext Structure"]
    P
    A
    M
    M1
    M2
    M3
    C0
    C1
    CN
    P --> A
    P --> M
    M --> M1
    M --> M2
    M --> M3
    A --> C0
    A --> C1
    A --> CN
end
```

Sources: [native/src/seal/plaintext.h L26-L55](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.h#L26-L55)

### Scheme-Specific Behavior

* **BFV/BGV**: Each coefficient is a 64-bit word
* **CKKS**: Stored in NTT-transformed form with respect to coefficient modulus primes
* **Representation**: Can be constructed from coefficients or hexadecimal string

Sources: [native/src/seal/plaintext.h L42-L47](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.h#L42-L47)

## Key Structures

SEAL implements several key types, all derived from common serialization principles:

### SecretKey

* Contains a polynomial with special structure
* Stored as a `Plaintext` with special memory allocation settings
* Has critical security requirements (memory cleared on destruction)

Sources: [native/src/seal/secretkey.h L32-L296](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/secretkey.h#L32-L296)

### PublicKey

* Implemented as a special `Ciphertext` (encrypts zero)
* Contains two polynomials
* Used for encryption operations

Sources: [native/src/seal/publickey.h L26-L267](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/publickey.h#L26-L267)

### KSwitchKeys, RelinKeys, and GaloisKeys

* `KSwitchKeys`: Base class for key switching operations
* `RelinKeys`: Used for relinearization (derived from KSwitchKeys)
* `GaloisKeys`: Used for rotation operations (derived from KSwitchKeys)
* Internally stores vectors of `PublicKey` objects

Sources: [native/src/seal/kswitchkeys.h L36-L342](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/kswitchkeys.h#L36-L342)

## Serialization System

All core data structures implement serialization capabilities through a common framework.

### Serialization Format

```mermaid
flowchart TD

SH["SEALHeader (16 bytes)"]
H1["Magic number (2 bytes)"]
H2["Header size (1 byte)"]
H3["Version major (1 byte)"]
H4["Version minor (1 byte)"]
H5["Compression mode (1 byte)"]
H6["Reserved (2 bytes)"]
H7["Data size (8 bytes)"]
D["Serialized Data (Compressed/Uncompressed)"]
M["Member Variables"]
A["Array Data"]
subgraph Serialized_Data_Format ["Serialized Data Format"]
    SH
    H1
    H2
    H3
    H4
    H5
    H6
    H7
    D
    M
    A
    SH --> H1
    SH --> H2
    SH --> H3
    SH --> H4
    SH --> H5
    SH --> H6
    SH --> H7
    SH --> D
    D --> M
    D --> A
end
```

Sources: [native/src/seal/serialization.h L66-L94](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.h#L66-L94)

### Compression Options

The `compr_mode_type` enum defines compression options:

| Mode | Description |
| --- | --- |
| `none` | No compression |
| `zlib` | ZLIB compression (if SEAL_USE_ZLIB is defined) |
| `zstd` | Zstandard compression (if SEAL_USE_ZSTD is defined) |

Sources: [native/src/seal/serialization.h L23-L35](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.h#L23-L35)

### Serialization Process

The serialization workflow involves:

1. Computing the size required for serialized data
2. Creating a header with metadata
3. Appending serialized data (with optional compression)
4. Writing to a stream or memory location

Loading reverses this process with validation:

1. Reading and validating the header
2. Decompressing the data (if compressed)
3. Deserializing into the object
4. Validating the loaded data against context (optional)

The Serialization class provides static methods for these operations:

```
// Saving
Save(save_members, raw_size, stream, compr_mode, clear_buffers)
Save(save_members, raw_size, out, size, compr_mode, clear_buffers)

// Loading
Load(load_members, stream, clear_buffers)
Load(load_members, in, size, clear_buffers)
```

Each data structure implements these methods:

* `save_size()`: Calculate serialized size
* `save()`: Save to stream or memory
* `load()`: Load from stream or memory with validation
* `unsafe_load()`: Load without validation (for trusted sources)

Sources: [native/src/seal/serialization.cpp L224-L339](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.cpp#L224-L339)

 [native/src/seal/serialization.cpp L341-L492](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.cpp#L341-L492)

### Cross-Platform and Cross-Version Support

* **Version Compatibility**: Includes version checking in the header
* **Legacy Support**: Can load data from previous SEAL versions (3.4+)
* **.NET Interop**: Serialization format is consistent between C++ and .NET APIs

Sources: [native/src/seal/serialization.h L144-L165](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.h#L144-L165)

 [dotnet/src/Serialization.cs L72-L94](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/Serialization.cs#L72-L94)

## Memory Management Considerations

The core data structures have specialized memory management features:

### Memory Security

* **SecretKey**: Uses memory pools with `clear_on_destruction` enabled
* **Serialization**: Optionally clears temporary buffers

### Performance Optimization

* **reserve()**: Pre-allocates memory without initialization
* **resize()**: Changes size with potential reallocation
* **shrink_to_fit()**: Reduces memory usage after operations

### Usage Guidelines

* Pre-allocate with appropriate capacity when creating many objects
* Consider using `reserve()` before operations that increase size
* Be aware that resizing frequently can cause performance issues

Sources: [native/src/seal/ciphertext.h L160-L207](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.h#L160-L207)

 [native/src/seal/plaintext.h L200-L250](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.h#L200-L250)