# Advanced Examples

> **Relevant source files**
> * [NOTICE](https://github.com/microsoft/SEAL/blob/7a931d55/NOTICE)
> * [dotnet/examples/1_BFV_Basics.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/1_BFV_Basics.cs)
> * [dotnet/examples/2_Encoders.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs)
> * [dotnet/examples/3_Levels.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/3_Levels.cs)
> * [native/examples/1_bfv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp)
> * [native/examples/4_bgv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/4_bgv_basics.cpp)
> * [native/examples/8_performance.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp)
> * [native/examples/examples.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h)
> * [native/src/seal/c/modulus.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/modulus.h)
> * [native/src/seal/memorymanager.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h)
> * [native/src/seal/util/common.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/common.h)
> * [native/src/seal/util/pointer.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/pointer.h)
> * [native/tests/seal/util/common.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/common.cpp)

## Purpose and Scope

This page explores advanced features of Microsoft SEAL through detailed examples that build upon the foundational concepts covered in [Basic Examples](/microsoft/SEAL/8.1-basic-examples). We'll examine:

1. Rotation operations for manipulating encrypted vectors
2. Serialization of cryptographic objects for storage and transmission
3. Performance optimization techniques and benchmarking

These examples demonstrate practical techniques essential for building real-world applications with homomorphic encryption.

## Rotation Operations

Rotation operations in homomorphic encryption allow for manipulating the positions of elements within encrypted vectors, enabling complex data transformations without decryption.

### How Batching and Rotation Work Together

When using the BatchEncoder (BFV/BGV) or CKKSEncoder (CKKS), data is structured into slots within a single ciphertext. Rotation operations allow shifting these slots, which enables powerful vector processing capabilities.

```mermaid
flowchart TD

A1["Slots[0:3] = [1, 2, 3, 4]"]
A2["Slots[4:7] = [5, 6, 7, 8]"]
B1["Slots[0:3] = [2, 3, 4, 1]"]
B2["Slots[4:7] = [6, 7, 8, 5]"]
C1["Slots[0:3] = [5, 6, 7, 8]"]
C2["Slots[4:7] = [1, 2, 3, 4]"]

    A1 -->|evaluator.rotate_rows(1)| B1
    A2 -->|evaluator.rotate_rows(1)| B2
    A1 -->|evaluator.rotate_columns()| C1
    A2 -->|evaluator.rotate_columns()| C2
subgraph After_rotate_columns ["After rotate_columns()"]
    C1
    C2
end

subgraph After_rotate_rows1 ["After rotate_rows(1)"]
    B1
    B2
end

subgraph Original_Batched_Data ["Original Batched Data"]
    A1
    A2
end
```

### Key Components for Rotation

Performing rotations requires special Galois keys, which must be generated before any rotation operation:

```mermaid
flowchart TD

A["KeyGenerator"]
B["GaloisKeys"]
C["Evaluator"]
D["Rotated Ciphertext"]
E["Column-Swapped Ciphertext"]

    A -->|create_galois_keys()| B
    B --> C
    C -->|rotate_rows(ciphertext, steps, galois_keys)| D
    C -->|rotate_columns(ciphertext, galois_keys)| E
```

### Important Rotation Methods

The `Evaluator` class provides these key rotation methods:

* `rotate_rows(ciphertext, steps, galois_keys)`: Shifts slot elements horizontally
* `rotate_columns(ciphertext, galois_keys)`: Swaps rows in the batched representation
* `conjugate(ciphertext, galois_keys)`: Performs complex conjugation (CKKS only)

Rotation operations have performance implications, with rotation by a single step typically being faster than random-step rotations. This is demonstrated in the performance example:

```
evaluator.rotate_rows_inplace(encrypted, 1, gal_keys);      // Single-step rotation
evaluator.rotate_rows_inplace(encrypted, random_step, gal_keys);  // Random-step rotation
```

Sources: [native/examples/8_performance.cpp L231-L248](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L231-L248)

## Serialization

Serialization enables saving and loading cryptographic objects for storage or transmission, which is essential for practical applications.

### The Serialization Process

```mermaid
flowchart TD

A["SEAL Object"]
B["Binary Data"]
C["Compression Mode"]
D1["Raw Format"]
D2["ZLIB Compressed"]
D3["ZSTD Compressed"]
E["Storage/Transmission"]
F["Restored SEAL Object"]

    A -->|save()| B
    B -->|save()| C
    C -->|None| D1
    C -->|ZLIB| D2
    C -->|ZSTD| D3
    D1 -->|File/Network| E
    D2 -->|File/Network| E
    D3 -->|File/Network| E
    E -->|load()| F
```

### Serializable Objects

Microsoft SEAL allows serialization of all major cryptographic objects:

| Object Type | Purpose | Serialized Format |
| --- | --- | --- |
| SecretKey | Decryption | Binary data (keep secure!) |
| PublicKey | Encryption | Binary data (can be shared) |
| RelinKeys | Relinearization | Binary data (can be shared) |
| GaloisKeys | Rotation operations | Binary data (can be shared) |
| Plaintext | Unencrypted data | Binary data |
| Ciphertext | Encrypted data | Binary data |

### Compression Options

Three compression modes are available when serializing objects:

1. `compr_mode_type::none`: No compression, fastest but largest size
2. `compr_mode_type::zlib`: ZLIB compression, good balance between size and speed
3. `compr_mode_type::zstd`: Zstandard compression, best compression ratio

The performance example demonstrates serialization with different compression modes:

```
// No compression
size_t buf_size = encrypted.save_size(compr_mode_type::none);
encrypted.save(buf.data(), buf_size, compr_mode_type::none);

// ZLIB compression (if available)
buf_size = encrypted.save_size(compr_mode_type::zlib);
encrypted.save(buf.data(), buf_size, compr_mode_type::zlib);

// ZSTD compression (if available)
buf_size = encrypted.save_size(compr_mode_type::zstd);
encrypted.save(buf.data(), buf_size, compr_mode_type::zstd);
```

Sources: [native/examples/8_performance.cpp L264-L291](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L264-L291)

## Performance Optimization

Understanding and optimizing performance is critical for practical applications of homomorphic encryption.

### Benchmarking Core Operations

The performance example demonstrates comprehensive benchmarking of all major operations:

```mermaid
flowchart TD

A["Setup Parameters"]
B["Generate Keys"]
C["Prepare Test Data"]
D["Benchmark Operations"]
E1["Encoding/Decoding"]
E2["Encryption/Decryption"]
E3["Homomorphic Operations"]
E4["Key Operations"]
E5["Serialization"]
F1["Addition"]
F2["Multiplication"]
F3["Square"]
G1["Relinearization"]
G2["Rotation"]
H["Calculate Average Times"]
I["Report Results"]

    A --> B
    B --> C
    C --> D
    D --> E1
    D --> E2
    D --> E3
    D --> E4
    D --> E5
    E3 --> F1
    E3 --> F2
    E3 --> F3
    E4 --> G1
    E4 --> G2
    H --> I
    E1 --> H
    E2 --> H
    F1 --> H
    F2 --> H
    F3 --> H
    G1 --> H
    G2 --> H
    E5 --> H
```

### Key Performance Findings

The performance example measures execution time for:

* **Batching/Encoding**: Converting data into the encrypted format
* **Encryption/Decryption**: The core cryptographic operations
* **Homomorphic Operations**: Add, multiply, square, multiply_plain
* **Ciphertext Management**: Relinearization to reduce ciphertext size
* **Vector Manipulation**: Rotations for vector transformations
* **Serialization**: Different compression modes and their impact

Here's a typical output showing relative costs of operations:

```
Average batch: XXX microseconds
Average unbatch: XXX microseconds
Average encrypt: XXX microseconds
Average decrypt: XXX microseconds
Average add: XXX microseconds
Average multiply: XXX microseconds
Average multiply plain: XXX microseconds
Average square: XXX microseconds
Average relinearize: XXX microseconds
Average rotate rows one step: XXX microseconds
Average rotate rows random: XXX microseconds
Average rotate columns: XXX microseconds
Average serialize ciphertext: XXX microseconds
```

Sources: [native/examples/8_performance.cpp L299-L342](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L299-L342)

### Memory Management Considerations

The SEAL library provides sophisticated memory management capabilities to optimize performance:

```mermaid
flowchart TD

A["MemoryManager"]
B["Memory Pools"]
C1["Global Pool"]
C2["Thread-Local Pool"]
C3["New Pool"]
D["SEAL Operations"]
E["Optimized Memory Allocation"]
F["Reduced Overhead"]

    A -->|Thread isolation| B
    B -->|Default| C1
    B -->|Thread isolation| C2
    B -->|Custom usage| C3
    C1 -->|Default| D
    C2 -->|Thread isolation| D
    C3 -->|Custom usage| D
    D -->|Thread isolation| E
    E -->|Thread isolation| F
```

Proper memory management is particularly important for operations that create many intermediate allocations, such as complex homomorphic operations or batch processing of many ciphertexts.

Sources: [native/src/seal/memorymanager.h L28-L70](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L28-L70)

## Optimizing Computational Depth

Advanced examples demonstrate techniques for managing computational depth and noise budget:

### Modulus Switching Chain

Modulus switching reduces ciphertext coefficient modulus, decreasing ciphertext size and noise growth at the cost of some initial noise budget:

```mermaid
flowchart TD

A["Original Ciphertext"]
B["Level N-1 Ciphertext"]
C["Level N-2 Ciphertext"]
D["Level 0 Ciphertext"]
E["Tradeoffs"]

    A -->|evaluator.mod_switch_to_next()| B
    B -->|evaluator.mod_switch_to_next()| C
    C -->|Continue...| D
    A -->|evaluator.mod_switch_to_next()| E
    D -->|Small SizeReduced PrecisionLess Noise Budget| E
```

Strategic modulus switching is demonstrated in both the levels and BGV examples:

```
// Compute a high-depth operation
evaluator.square_inplace(encrypted);
evaluator.relinearize_inplace(encrypted, relin_keys);
// Switch to next level to control noise growth
evaluator.mod_switch_to_next_inplace(encrypted);
```

Sources: [native/examples/3_levels.cpp L245-L267](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L245-L267)

 [native/examples/4_bgv_basics.cpp L164-L187](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/4_bgv_basics.cpp#L164-L187)

### Performance vs. Precision Tradeoffs

The examples demonstrate important tradeoffs between:

* **Ciphertext Size**: Larger coefficients = larger ciphertexts
* **Noise Budget**: Critical for determining maximum computation depth
* **Performance**: Lower-level ciphertexts are faster to process
* **Precision**: Higher levels maintain more precision (especially in CKKS)

## Conclusion

These advanced examples demonstrate sophisticated techniques essential for building practical applications with homomorphic encryption:

1. **Rotation operations** enable complex data manipulations on encrypted vectors
2. **Serialization** allows for storing and transmitting encrypted data
3. **Performance optimization** techniques improve computational efficiency

Understanding these advanced capabilities is critical for developing efficient and practical homomorphic encryption applications.

For implementation details, refer to the full example code in the SEAL repository:

* Rotation example: `native/examples/6_rotation.cpp`
* Serialization example: `native/examples/7_serialization.cpp`
* Performance example: `native/examples/8_performance.cpp`