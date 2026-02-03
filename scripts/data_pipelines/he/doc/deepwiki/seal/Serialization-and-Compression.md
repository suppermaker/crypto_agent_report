# Serialization and Compression

> **Relevant source files**
> * [native/src/seal/kswitchkeys.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/kswitchkeys.cpp)
> * [native/src/seal/plaintext.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.cpp)
> * [native/src/seal/util/ztools.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp)
> * [native/src/seal/util/ztools.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.h)

## Purpose and Scope

This document details the serialization and compression mechanisms within Microsoft SEAL, which are essential for persistently storing encrypted data and cryptographic keys or transmitting them across networks. These utilities allow SEAL objects to be converted to and from binary formats with optional compression to reduce storage and bandwidth requirements.

The serialization framework handles various SEAL objects such as encryption parameters, plaintexts, ciphertexts, and keys. The compression component offers support for ZLIB and Zstandard (ZSTD) compression algorithms to reduce the size of serialized data.

For information about memory management used by the serialization system, see [Memory Management](/microsoft/SEAL/5.1-memory-management).

## Serialization Architecture

The serialization system in SEAL provides a common framework for saving and loading cryptographic objects. All serializable objects follow a consistent pattern with `save` and `load` methods.

```

```

The serialization process follows these steps:

1. Each serializable object implements private `save_members` and `load_members` methods
2. The public `save` method wraps the object-specific serialization with a common header
3. The public `load` method parses the header and invokes the object-specific deserialization
4. Compression is optionally applied based on the specified compression mode

Sources: [native/src/seal/plaintext.cpp L204-L229](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.cpp#L204-L229)

 [native/src/seal/kswitchkeys.cpp L42-L84](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/kswitchkeys.cpp#L42-L84)

## Binary Format

Every serialized SEAL object follows a common binary format consisting of a header followed by object data.

```mermaid
flowchart TD

subgraph SEALHeader ["SEALHeader"]
end

subgraph Binary_Format ["Binary Format"]
end

C["Magic (2 bytes)"]
D["Version (1 byte)"]
E["Compression Mode (1 byte)"]
F["Size (8 bytes)"]
A["SEALHeader"]
B["Object Data"]

    C --> D
    D --> E
    E --> F
    A --> B
```

The SEALHeader contains:

* **Magic**: A 2-byte identifier (0x5348 = "SH" in ASCII)
* **Version**: A 1-byte version number for compatibility
* **Compression Mode**: A 1-byte value indicating the compression algorithm used (none, ZLIB, or ZSTD)
* **Size**: The total size (in bytes) of the serialized data including the header

Sources: [native/src/seal/util/ztools.cpp L390-L425](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L390-L425)

 [native/src/seal/util/ztools.cpp L750-L785](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L750-L785)

## Compression Mechanisms

SEAL supports two compression libraries: ZLIB and Zstandard (ZSTD). The implementation conditionally includes either or both based on compile-time flags.

```mermaid
flowchart TD

A["Serialization Request"]
B["Compression Mode?"]
C["Direct Serialization"]
D["ZLIB Compression"]
E["ZSTD Compression"]
F["zlib_deflate_array_inplace"]
G["zstd_deflate_array_inplace"]
H["Write Header & Data"]

    A --> B
    B --> C
    B --> D
    B --> E
    D --> F
    E --> G
    F --> H
    G --> H
    C --> H
```

### ZLIB Compression

When ZLIB compression is enabled, SEAL utilizes the zlib library for compression and decompression. The compression level defaults to `Z_DEFAULT_COMPRESSION`. The implementation:

1. Processes large inputs in chunks to handle memory limitations
2. Uses custom memory allocation with SEAL's memory pools
3. Supports in-place compression to minimize memory overhead

Sources: [native/src/seal/util/ztools.cpp L65-L430](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L65-L430)

 [native/src/seal/util/ztools.h L33-L40](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.h#L33-L40)

### Zstandard Compression

When ZSTD compression is enabled, SEAL uses the Zstandard library, which offers better compression ratios and performance compared to ZLIB. The implementation follows a similar pattern to ZLIB:

1. Custom memory allocation through SEAL's memory manager
2. In-place compression to minimize memory usage
3. Streaming API for handling large data

Sources: [native/src/seal/util/ztools.cpp L432-L791](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L432-L791)

 [native/src/seal/util/ztools.h L54-L60](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.h#L54-L60)

### Compression Size Bounds

For both compression algorithms, SEAL provides utility functions to estimate the upper bound of compressed data size:

```
// For ZLIB
template <typename SizeT>
SEAL_NODISCARD SizeT zlib_deflate_size_bound(SizeT in_size)
{
    return util::add_safe<SizeT>(in_size, in_size >> 12, in_size >> 14, in_size >> 25, SizeT(17));
}

// For ZSTD
template <typename SizeT>
SEAL_NODISCARD SizeT zstd_deflate_size_bound(SizeT in_size)
{
    return util::add_safe<SizeT>(
        in_size, in_size >> 8,
        (in_size < (SizeT(128) << 10)) ? (((SizeT(128) << 10) - in_size) >> 11) : SizeT(0));
}
```

Sources: [native/src/seal/util/ztools.h L62-L74](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.h#L62-L74)

## Implementation Details

### Memory Management

All compression operations use SEAL's memory manager through `MemoryPoolHandle`. The implementation defines a `PointerStorage` class that maintains pointers for custom memory allocation in compression libraries.

```

```

Sources: [native/src/seal/util/ztools.cpp L34-L57](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L34-L57)

 [native/src/seal/util/ztools.cpp L87-L120](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L87-L120)

 [native/src/seal/util/ztools.cpp L470-L502](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L470-L502)

### Buffer Management

The compression functions process data in chunks of fixed size (256 KB by default). This serves two purposes:

1. Limiting memory usage when compressing large inputs
2. Ensuring compatibility with the size limitations of compression libraries (e.g., ZLIB's 4 GB limit)

For in-place compression, a temporary buffer is used during compression, and the result is copied back to the original buffer when complete.

Sources: [native/src/seal/util/ztools.cpp

32](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L32-L32)

 [native/src/seal/util/ztools.cpp L123-L295](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L123-L295)

 [native/src/seal/util/ztools.cpp L505-L666](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L505-L666)

### Stream Operations

For stream-based operations, the framework provides:

1. Functions for deflating (compressing) arrays in-place
2. Functions for inflating (decompressing) from streams
3. Functions for writing headers and compressed data to streams

All stream operations temporarily modify the stream's exception mask to enable precise control over error handling.

Sources: [native/src/seal/util/ztools.cpp L297-L388](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L297-L388)

 [native/src/seal/util/ztools.cpp L668-L748](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L668-L748)

## Integration with Core Data Structures

The serialization and compression framework is integrated with SEAL's core data structures. Each serializable class follows a consistent pattern:

1. Implement `save_members` to serialize class-specific data
2. Implement `load_members` to deserialize and validate class-specific data
3. Use the public `save` and `load` methods which handle the common header and optional compression

### Example: Plaintext Serialization

The `Plaintext` class implements serialization as follows:

```
void Plaintext::save_members(ostream &stream) const
{
    // Save parms_id, coeff_count, scale
    stream.write(reinterpret_cast<const char *>(&parms_id_), sizeof(parms_id_type));
    uint64_t coeff_count64 = static_cast<uint64_t>(coeff_count_);
    stream.write(reinterpret_cast<const char *>(&coeff_count64), sizeof(uint64_t));
    stream.write(reinterpret_cast<const char *>(&scale_), sizeof(double));
    
    // Save actual data without compression (handled by higher-level save method)
    data_.save(stream, compr_mode_type::none);
}
```

Sources: [native/src/seal/plaintext.cpp L204-L229](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.cpp#L204-L229)

### Example: KSwitchKeys Serialization

The `KSwitchKeys` class demonstrates handling more complex objects:

```
void KSwitchKeys::save_members(ostream &stream) const
{
    // Save parms_id
    stream.write(reinterpret_cast<const char *>(&parms_id_), sizeof(parms_id_type));
    
    // Save the dimensions of the keys matrix
    uint64_t keys_dim1 = static_cast<uint64_t>(keys_.size());
    stream.write(reinterpret_cast<const char *>(&keys_dim1), sizeof(uint64_t));
    
    // Iterate through and save each key
    for (size_t index = 0; index < keys_dim1; index++)
    {
        uint64_t keys_dim2 = static_cast<uint64_t>(keys_[index].size());
        stream.write(reinterpret_cast<const char *>(&keys_dim2), sizeof(uint64_t));
        
        for (size_t j = 0; j < keys_dim2; j++)
        {
            keys_[index][j].save(stream, compr_mode_type::none);
        }
    }
}
```

Sources: [native/src/seal/kswitchkeys.cpp L42-L84](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/kswitchkeys.cpp#L42-L84)

## Compression Performance Considerations

When choosing a compression algorithm, consider:

| Compression Mode | Advantages | Disadvantages | When to Use |
| --- | --- | --- | --- |
| `none` | - Fastest serialization- No extra dependencies | - Largest data size | For small data or when speed is critical |
| `zlib` | - Widely supported- Good compatibility | - Slower than ZSTD- Lower compression ratio | When compatibility is required |
| `zstd` | - Best compression ratio- Fast compression/decompression | - Newer library- May not be available everywhere | For large data when performance matters |

Both compression options use intelligent chunking to handle very large objects, with the maximum output size in a single compression round capped at 4 GB.

Sources: [native/src/seal/util/ztools.cpp L79-L84](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L79-L84)

 [native/src/seal/util/ztools.cpp L462-L467](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ztools.cpp#L462-L467)

## Usage Pattern

The typical usage pattern for serialization and compression in SEAL is:

```mermaid
sequenceDiagram
  participant App
  participant Object
  participant Serializer
  participant Compressor

  App->Object: save(stream, compression_mode)
  Object->Serializer: Prepare header
  Serializer->Compressor: save_members(stream)
  Compressor-->Serializer: Compress data
  Serializer->App: Compressed data
  App->Object: Final binary data in stream
  Object->Serializer: load(context, stream)
  Serializer->Compressor: Parse header
  Compressor-->Serializer: Decompress data
  Object-->App: Decompressed data
```

For custom implementations, ensure to:

1. Add proper error handling for I/O operations
2. Consider memory constraints for large objects
3. Choose appropriate compression based on your needs
4. Validate loaded data before using it

Sources: [native/src/seal/plaintext.cpp L231-L302](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.cpp#L231-L302)

 [native/src/seal/kswitchkeys.cpp L86-L144](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/kswitchkeys.cpp#L86-L144)