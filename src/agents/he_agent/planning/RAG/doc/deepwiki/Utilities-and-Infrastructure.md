# Utilities and Infrastructure

> **Relevant source files**
> * [NOTICE](https://github.com/microsoft/SEAL/blob/7a931d55/NOTICE)
> * [native/examples/4_bgv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/4_bgv_basics.cpp)
> * [native/examples/8_performance.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp)
> * [native/src/seal/c/modulus.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/c/modulus.h)
> * [native/src/seal/kswitchkeys.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/kswitchkeys.cpp)
> * [native/src/seal/memorymanager.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h)
> * [native/src/seal/plaintext.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.cpp)
> * [native/src/seal/util/common.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/common.h)
> * [native/src/seal/util/pointer.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/pointer.h)
> * [native/src/seal/util/ztools.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp)
> * [native/src/seal/util/ztools.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.h)
> * [native/tests/seal/util/common.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/common.cpp)

## Overview

The utilities and infrastructure components in the Microsoft SEAL library provide essential supporting functionality for the core homomorphic encryption operations. This page documents the utility systems in SEAL, including memory management, serialization and compression mechanisms, common utility functions, and the pointer system. These components are designed to ensure efficient memory usage, safe arithmetic operations, portable serialization, and proper resource management.

For encryption schemes, see [Homomorphic Encryption Schemes](/microsoft/SEAL/2-homomorphic-encryption-schemes). For the mathematical foundations, see [Mathematical Foundation](/microsoft/SEAL/4-mathematical-foundation).

## Memory Management System

The memory management system in SEAL is designed to optimize the frequent memory allocations required by homomorphic encryption operations. Instead of relying on standard allocators, SEAL implements a pool-based memory allocation system.

### Memory Pool Architecture

```mermaid
flowchart TD

A["MemoryManager"]
B1["Global Memory Pool"]
B2["Thread-Local Memory Pool"]
B3["Custom Memory Pool"]
C1["MemoryPoolMT(Thread-safe)"]
C2["MemoryPoolMT(Thread-safe)"]
C3["MemoryPoolMT(Thread-safe)"]
C4["MemoryPoolST(Not Thread-safe)"]
D1["Memory Pool Items"]
D2["Memory Pool Items"]
D3["Memory Pool Items"]
D4["Memory Pool Items"]
E["MemoryPoolHandle"]
subgraph Memory_Management_Architecture ["Memory Management Architecture"]
    A
    B1
    B2
    B3
    C1
    C2
    C3
    C4
    D1
    D2
    D3
    D4
    E
    A --> B1
    A --> B2
    A --> B3
    B1 --> C1
    B2 --> C2
    B3 --> C3
    B3 --> C4
    C1 --> D1
    C2 --> D2
    C3 --> D3
    C4 --> D4
    E --> B1
    E --> B2
    E --> B3
end
```

Sources: [native/src/seal/memorymanager.h L28-L70](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L28-L70)

 [native/src/seal/memorymanager.h L71-L240](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L71-L240)

### Memory Pool Handle

The `MemoryPoolHandle` class manages pointers to memory pools, allowing objects to maintain references to specific memory pools for their allocations.

```mermaid
flowchart TD

A["Client Code"]
B["MemoryPoolHandle"]
C["Memory Pool"]
D["SEAL Objects(Evaluator, Ciphertext)"]
subgraph Memory_Pool_Handle_Usage ["Memory Pool Handle Usage"]
    A
    B
    C
    D
    A -->|Unsupported markdown: list| B
    B -->|Unsupported markdown: list| C
    D -->|Unsupported markdown: list| B
    D -->|Unsupported markdown: list| C
end
```

Sources: [native/src/seal/memorymanager.h L71-L240](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L71-L240)

Key features of the memory management system:

1. **Shared Global Memory Pool**: Used by default for all dynamic allocations
2. **Thread-Local Pools**: Avoid contention in multi-threaded applications
3. **Custom Memory Pools**: Can be created for special use cases
4. **Thread-Safety Options**: Both thread-safe and thread-unsafe pools available

The `MemoryManager` class provides profiles to control memory allocation behavior:

| Profile Class | Description | Use Case |
| --- | --- | --- |
| `MMProfGlobal` | Always uses global memory pool | Default profile |
| `MMProfThreadLocal` | Always uses thread-local memory pool | Multi-threaded applications |
| `MMProfNew` | Always creates new memory pools | Special cases with isolation needs |
| `MMProfFixed` | Always uses a specified memory pool | Dedicated pool for specific operations |

Sources: [native/src/seal/memorymanager.h L242-L546](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/memorymanager.h#L242-L546)

## Serialization and Compression

SEAL provides a robust serialization framework with optional compression to efficiently store and transmit encrypted data.

### Serialization and Compression Flow

```mermaid
flowchart TD

A["SEAL Object(Ciphertext, Plaintext)"]
B["Save Method"]
C["Serialized Data"]
D1["Raw Data"]
D2["ZLIB Compressed"]
D3["ZSTD Compressed"]
E["Stream/Buffer"]
F["Load Method"]
G["Deserialized Object"]
subgraph Serialization_Process ["Serialization Process"]
    A
    B
    C
    D1
    D2
    D3
    E
    F
    G
    A --> B
    B -->|ZLIB Compression| C
    C -->|No Compression| D1
    C -->|ZLIB Compression| D2
    C -->|ZSTD Compression| D3
    D1 -->|No Compression| E
    D2 -->|ZLIB Compression| E
    D3 -->|ZSTD Compression| E
    E --> F
    F --> G
end
```

Sources: [native/src/seal/util/ztools.cpp L28-L62](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L28-L62)

 [native/src/seal/util/ztools.cpp L65-L428](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L65-L428)

 [native/src/seal/util/ztools.cpp L432-L789](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L432-L789)

### Compression Options

SEAL supports multiple compression methods:

| Mode | Implementation | Trade-offs | Performance |
| --- | --- | --- | --- |
| `compr_mode_type::none` | No compression | Fastest, largest size | Preferred for local storage |
| `compr_mode_type::zlib` | ZLIB library | Good compression, moderate speed | General purpose |
| `compr_mode_type::zstd` | Zstandard library | Better compression, higher speed | Recommended default |

The compression implementation includes:

1. **Custom Memory Management**: Uses SEAL's memory pools for compression buffers
2. **Streaming Support**: Compresses/decompresses data streams efficiently
3. **Size Estimation**: Functions to estimate compressed size before allocating memory

Sources: [native/src/seal/util/ztools.h L20-L67](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.h#L20-L67)

 [native/examples/8_performance.cpp L84-L90](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L84-L90)

 [native/examples/8_performance.cpp L269-L291](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L269-L291)

## Common Utilities

SEAL provides a variety of utility functions in the `seal::util` namespace to handle common operations safely.

### Safe Arithmetic Operations

SEAL implements safe versions of arithmetic operations that check for overflow:

| Function | Purpose | Example |
| --- | --- | --- |
| `add_safe` | Addition with overflow checking | `add_safe(a, b)` |
| `sub_safe` | Subtraction with overflow checking | `sub_safe(a, b)` |
| `mul_safe` | Multiplication with overflow checking | `mul_safe(a, b)` |
| `fits_in<T>` | Check if value fits in type T | `fits_in<uint32_t>(value)` |

### Bit Manipulation Utilities

Efficient bit manipulation functions for cryptographic operations:

| Function | Purpose |
| --- | --- |
| `get_significant_bit_count` | Counts significant bits in a value |
| `hamming_weight` | Computes Hamming weight (population count) |
| `reverse_bits` | Reverses the bit order |
| `get_msb_index_generic` | Gets the most significant bit index |

Sources: [native/src/seal/util/common.h L21-L321](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/common.h#L21-L321)

 [native/src/seal/util/common.h L371-L433](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/common.h#L371-L433)

 [native/tests/seal/util/common.cpp L16-L296](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/common.cpp#L16-L296)

### Type Traits and Templates

SEAL extends standard type traits with custom implementations:

```mermaid
flowchart TD

A["Type Traits"]
B1["Standard Traits(C++ STL)"]
B2["SEAL Custom Traits"]
C1["IsUInt32"]
C2["IsUInt64"]
C3["VoidType"]
D1["is_uint32_v"]
D2["is_uint64_v"]
subgraph Type_Traits_Hierarchy ["Type Traits Hierarchy"]
    A
    B1
    B2
    C1
    C2
    C3
    D1
    D2
    A --> B1
    A --> B2
    B2 --> C1
    B2 --> C2
    B2 --> C3
    C1 --> D1
    C2 --> D2
end
```

Sources: [native/src/seal/util/common.h L21-L97](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/common.h#L21-L97)

 [native/src/seal/util/common.h L52-L81](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/common.h#L52-L81)

## Pointer System

SEAL implements a custom smart pointer system tailored for cryptographic operations with specialized memory management.

### Smart Pointer Architecture

```mermaid
flowchart TD

A["Client Code"]
B["Pointer"]
C["ConstPointer"]
D["Memory Pool Item"]
E1["Custom MemoryManagement"]
E2["RAIIResource Management"]
F1["Type-specificConstruction/Destruction"]
F2["ImmutableAccess"]
subgraph Smart_Pointer_System ["Smart Pointer System"]
    A
    B
    C
    D
    E1
    E2
    F1
    F2
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E1
    D --> E2
    B --> F1
    C --> F2
end
```

Sources: [native/src/seal/util/pointer.h L18-L526](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/pointer.h#L18-L526)

Key features of the pointer system:

1. **Resource Management**: Automatic memory release when pointers go out of scope
2. **Memory Pool Integration**: Direct allocation from SEAL's memory pools
3. **Type Safety**: Specialized handling for different data types
4. **Aliasing Control**: Support for both owning and non-owning pointers
5. **Type Conversion**: Safe conversion between compatible pointer types

The `Pointer<T>` class template provides:

* Constructors for different allocation scenarios
* Move semantics (no copy construction/assignment)
* Explicit ownership transfer through `acquire` methods
* Element access through `operator[]` and accessor methods

Sources: [native/src/seal/util/pointer.h L190-L526](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/pointer.h#L190-L526)

## Performance Considerations

The utility infrastructure significantly impacts SEAL's performance. Performance benchmarks show the impact of different utility choices:

| Operation | Impact of Utilities | Optimization Strategy |
| --- | --- | --- |
| Serialization | Compression can reduce size by 30-60% | Choose compression based on network/storage constraints |
| Memory Allocation | Pool-based allocation reduces fragmentation | Use appropriate memory pools for workload patterns |
| Arithmetic | Safe arithmetic adds overhead but prevents errors | Used internally for correctness guarantees |

The example code in `8_performance.cpp` demonstrates measuring these impacts:

Sources: [native/examples/8_performance.cpp L84-L90](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L84-L90)

 [native/examples/8_performance.cpp L269-L291](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L269-L291)

 [native/examples/8_performance.cpp L315-L342](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/8_performance.cpp#L315-L342)

## Integration with Core Components

The utilities are used extensively throughout SEAL's core components:

```mermaid
flowchart TD

A["Core Components"]
B["Encryption Parameters"]
C["Ciphertext/Plaintext"]
D["Evaluator"]
E["Utility Systems"]
F1["Memory Management"]
F2["Serialization"]
F3["Common Utilities"]
F4["Pointer System"]
subgraph Utilities_Integration ["Utilities Integration"]
    A
    B
    C
    D
    E
    F1
    F2
    F3
    F4
    A --> B
    A --> C
    A --> D
    E --> F1
    E --> F2
    E --> F3
    E --> F4
    B --> F1
    B --> F2
    C --> F1
    C --> F2
    C --> F4
    D --> F1
    D --> F3
end
```

Examples of integration:

1. **Plaintext Serialization**: Uses serialization utilities for saving/loading
2. **Ciphertext Operations**: Use memory pools for efficient temporary allocations
3. **Parameter Validation**: Uses safe arithmetic to prevent overflows

Sources: [native/src/seal/plaintext.cpp L204-L302](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.cpp#L204-L302)

 [native/src/seal/kswitchkeys.cpp L42-L144](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/kswitchkeys.cpp#L42-L144)

 [native/examples/4_bgv_basics.cpp L145-L176](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/4_bgv_basics.cpp#L145-L176)

## External Dependencies

SEAL relies on external libraries for some utility functions:

| Library | Purpose | License |
| --- | --- | --- |
| ZLIB | Data compression | zlib License |
| Zstandard | Data compression | BSD License |
| BLAKE2 | Cryptographic hashing | CC0 License |

Sources: [NOTICE L1-L48](https://github.com/microsoft/SEAL/blob/7a931d55/NOTICE#L1-L48)