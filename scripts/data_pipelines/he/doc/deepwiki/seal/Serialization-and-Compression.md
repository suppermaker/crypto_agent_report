# Serialization and Compression

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/CMakeLists.txt)
> * [native/src/seal/ciphertext.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp)
> * [native/src/seal/ciphertext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h)
> * [native/src/seal/encryptionparams.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.cpp)
> * [native/src/seal/encryptionparams.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h)
> * [native/src/seal/kswitchkeys.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.cpp)
> * [native/src/seal/kswitchkeys.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h)
> * [native/src/seal/plaintext.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.cpp)
> * [native/src/seal/plaintext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h)
> * [native/src/seal/publickey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h)
> * [native/src/seal/seal.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/seal.h)
> * [native/src/seal/secretkey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h)
> * [native/src/seal/serialization.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp)
> * [native/src/seal/serialization.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h)
> * [native/src/seal/util/streambuf.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/streambuf.h)
> * [native/src/seal/util/ztools.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.cpp)
> * [native/src/seal/util/ztools.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.h)

## Purpose and Scope

This document describes SEAL's serialization and compression system, which enables saving and loading encrypted data structures to/from streams or memory buffers. All major SEAL objects (ciphertexts, plaintexts, keys, encryption parameters) support serialization with optional compression using ZLIB or Zstandard algorithms.

For information about the data structures being serialized, see [Data Structures](/pfsongzw/SEAL/4.5-data-structures). For memory management considerations, see [Memory Management](/pfsongzw/SEAL/6.1-memory-management).

---

## SEALHeader Structure

Every serialized SEAL object begins with a 16-byte `SEALHeader` that contains metadata about the serialized data. This header is critical for version compatibility, compression detection, and data validation.

### Header Format

```mermaid
flowchart TD

subgraph SEALHeader_16_bytes ["SEALHeader (16 bytes)"]
end

MAGIC["magicuint16_t2 bytesValue: 0xA15E"]
HSIZE["header_sizeuint8_t1 byteValue: 0x10"]
VMAJ["version_majoruint8_t1 byte"]
VMIN["version_minoruint8_t1 byte"]
COMPR["compr_modecompr_mode_type1 byte"]
RESV["reserveduint16_t2 bytes"]

    MAGIC --> HSIZE
    HSIZE --> VMAJ
    VMAJ --> VMIN
    VMIN --> COMPR
    COMPR --> RESV
    RESV --> SIZE
```

| Field | Type | Size | Description |
| --- | --- | --- | --- |
| `magic` | `uint16_t` | 2 bytes | Magic value `0xA15E` identifying SEAL data |
| `header_size` | `uint8_t` | 1 byte | Size of header in bytes (always `0x10`) |
| `version_major` | `uint8_t` | 1 byte | Major version number of SEAL |
| `version_minor` | `uint8_t` | 1 byte | Minor version number of SEAL |
| `compr_mode` | `compr_mode_type` | 1 byte | Compression mode used |
| `reserved` | `uint16_t` | 2 bytes | Reserved for future use |
| `size` | `uint64_t` | 8 bytes | Total size including header |

**Sources:** [native/src/seal/serialization.h L66-L91](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L66-L91)

---

## Serialization Architecture

The serialization system is built around a generic `Serialization` class that provides infrastructure for all SEAL objects. Individual classes implement specific serialization methods that are called by this infrastructure.

### Core Components

```mermaid
flowchart TD

subgraph Compression_Backends ["Compression Backends"]
end

subgraph ObjectSpecific_Methods ["Object-Specific Methods"]
end

subgraph SEAL_Objects_with_Serialization ["SEAL Objects with Serialization"]
end

subgraph Serialization_Infrastructure ["Serialization Infrastructure"]
end

SERIALIZATION["Serialization(static class)"]
SAVE_FUNC["Save()Generic save with compression"]
LOAD_FUNC["Load()Generic load with decompression"]
HEADER_SAVE["SaveHeader()"]
HEADER_LOAD["LoadHeader()"]
COMPR_EST["ComprSizeEstimate()"]
CIPHERTEXT["Ciphertext"]
PLAINTEXT["Plaintext"]
SECRETKEY["SecretKey"]
PUBLICKEY["PublicKey"]
RELINKEYS["RelinKeys"]
GALOISKEYS["GaloisKeys"]
ENCPARAMS["EncryptionParameters"]
SAVE_MEMBERS["save_members(ostream&)"]
LOAD_MEMBERS["load_members(istream&, SEALVersion)"]
SAVE_SIZE["save_size(compr_mode_type)"]
ZLIB["zlib_deflate_array_inplace()zlib_inflate_stream()"]
ZSTD["zstd_deflate_array_inplace()zstd_inflate_stream()"]
```

**Sources:** [native/src/seal/serialization.h L42-L345](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L42-L345)

 [native/src/seal/serialization.cpp L224-L492](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp#L224-L492)

### Serialization Flow

```mermaid
sequenceDiagram
  participant User
  participant Object
  participant Serialization
  participant Compression
  participant Stream

  User->Object: save(stream, compr_mode)
  Object->Serialization: save_size(compr_mode::none)
  Serialization->Stream: Save(save_members, raw_size, stream, compr_mode)
  Serialization->Object: Create SEALHeader
  Object->Stream: Write SEALHeader
  Serialization->Object: save_members(stream)
  Object->Serialization: Write data
  Serialization->Compression: Create temporary buffer
  Compression->Serialization: save_members(temp_stream)
  Serialization->Stream: Write to buffer
  Serialization->Object: compress buffer
  Object->User: Compressed data
```

**Sources:** [native/src/seal/serialization.cpp L224-L339](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp#L224-L339)

---

## Compression Modes

SEAL supports three compression modes, selectable at runtime via the `compr_mode_type` enum. Compression is transparent to the user and applied automatically during serialization.

### Available Modes

| Mode | Macro Required | Default Priority | Speed | Compression Ratio |
| --- | --- | --- | --- | --- |
| `compr_mode_type::none` | None | Lowest | Fastest | 1:1 (no compression) |
| `compr_mode_type::zlib` | `SEAL_USE_ZLIB` | Medium | Moderate | ~2-3:1 |
| `compr_mode_type::zstd` | `SEAL_USE_ZSTD` | Highest | Fast | ~2-4:1 |

The default compression mode is determined at compile time:

```
#if defined(SEAL_USE_ZSTD)
    static constexpr compr_mode_type compr_mode_default = compr_mode_type::zstd;
#elif defined(SEAL_USE_ZLIB)
    static constexpr compr_mode_type compr_mode_default = compr_mode_type::zlib;
#else
    static constexpr compr_mode_type compr_mode_default = compr_mode_type::none;
#endif
```

**Sources:** [native/src/seal/serialization.h L48-L54](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L48-L54)

### Compression Implementation

```mermaid
flowchart TD

subgraph Memory_Management ["Memory Management"]
end

subgraph Wrapper_Functions ["Wrapper Functions"]
end

subgraph Compression_Module_utilztools ["Compression Module (util/ztools)"]
end

ZLIB_DEFLATE["zlib_deflate_array_inplace()DynArray&"]
ZLIB_INFLATE["zlib_inflate_stream()istream&, ostream&"]
ZSTD_DEFLATE["zstd_deflate_array_inplace()DynArray&"]
ZSTD_INFLATE["zstd_inflate_stream()istream&, ostream&"]
ZLIB_BOUND["zlib_deflate_size_bound()"]
ZSTD_BOUND["zstd_deflate_size_bound()"]
ZLIB_WRITE["zlib_write_header_deflate_buffer()"]
ZSTD_WRITE["zstd_write_header_deflate_buffer()"]
POINTER_STORAGE["PointerStorageCustom allocator wrapper"]
MEMORY_POOL["MemoryPoolHandle"]
```

The compression backend uses custom allocators that integrate with SEAL's memory management system:

* **ZLIB**: Uses `z_stream` with custom `zalloc`/`zfree` callbacks
* **Zstandard**: Uses `ZSTD_customMem` with custom allocation functions
* **In-place compression**: Data is compressed directly into the input buffer to minimize allocations

**Sources:** [native/src/seal/util/ztools.h L18-L79](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.h#L18-L79)

 [native/src/seal/util/ztools.cpp L1-L800](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.cpp#L1-L800)

---

## Serialization Methods

All SEAL objects that support serialization provide a consistent interface with three primary methods:

### Standard Serialization Interface

```mermaid
flowchart TD

subgraph Internal_Implementation ["Internal Implementation"]
end

subgraph Public_Interface ["Public Interface"]
end

SAVE["save()Stream or memory bufferReturns bytes written"]
LOAD["load()Validates against SEALContextThrows on invalid data"]
UNSAFE_LOAD["unsafe_load()No validationUse only for trusted sources"]
SAVE_SIZE["save_size()Returns upper bound on size"]
SAVE_MEMBERS["save_members(ostream&)Protected/private method"]
LOAD_MEMBERS["load_members(istream&, SEALVersion)Protected/private method"]

    SAVE --> SAVE
    LOAD --> LOAD
```

### Method Signatures by Class

| Class | Save Method | Load Method | Unsafe Load |
| --- | --- | --- | --- |
| `Ciphertext` | `save(ostream&, compr_mode_type)` | `load(SEALContext&, istream&)` | `unsafe_load(SEALContext&, istream&)` |
| `Plaintext` | `save(ostream&, compr_mode_type)` | `load(SEALContext&, istream&)` | `unsafe_load(SEALContext&, istream&)` |
| `SecretKey` | `save(ostream&, compr_mode_type)` | `load(SEALContext&, istream&)` | `unsafe_load(SEALContext&, istream&)` |
| `PublicKey` | `save(ostream&, compr_mode_type)` | `load(SEALContext&, istream&)` | `unsafe_load(SEALContext&, istream&)` |
| `RelinKeys` | `save(ostream&, compr_mode_type)` | `load(SEALContext&, istream&)` | `unsafe_load(SEALContext&, istream&)` |
| `GaloisKeys` | `save(ostream&, compr_mode_type)` | `load(SEALContext&, istream&)` | `unsafe_load(SEALContext&, istream&)` |
| `EncryptionParameters` | `save(ostream&, compr_mode_type)` | `load(istream&)` | N/A |

**Sources:** [native/src/seal/ciphertext.h L466-L599](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L466-L599)

 [native/src/seal/plaintext.h L484-L649](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h#L484-L649)

 [native/src/seal/secretkey.h L114-L238](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L114-L238)

### Stream and Memory Buffer Variants

Each save/load method has two variants:

1. **Stream-based**: Operates on `std::ostream`/`std::istream`
2. **Buffer-based**: Operates on `seal_byte*` with size parameter

```
// Stream-based
streamoff save(ostream &stream, compr_mode_type compr_mode);
streamoff load(const SEALContext &context, istream &stream);

// Buffer-based
streamoff save(seal_byte *out, size_t size, compr_mode_type compr_mode);
streamoff load(const SEALContext &context, const seal_byte *in, size_t size);
```

**Sources:** [native/src/seal/ciphertext.h L479-L599](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L479-L599)

---

## Seeded Ciphertexts

Seeded ciphertexts are a space-saving optimization where the second polynomial of a fresh ciphertext is represented by a PRNG seed rather than explicit coefficient data. This reduces serialized size by approximately 50%.

### Seeded Ciphertext Structure

```mermaid
flowchart TD

subgraph Seeded_Ciphertext_Serialization ["Seeded Ciphertext Serialization"]
end

subgraph Regular_Ciphertext_Serialization ["Regular Ciphertext Serialization"]
end

SEED_HEADER["SEALHeader"]
SEED_META["Ciphertext Metadatasize = 2"]
SEED_DATA0["Polynomial 0(N × K uint64_t)"]
SEED_MARKER["Seed Marker0xFFFFFFFFFFFFFFFF"]
SEED_INFO["UniformRandomGeneratorInfoprng_type + seed bytes"]
REG_HEADER["SEALHeader"]
REG_META["Ciphertext Metadataparms_id, is_ntt_form,size, dimensions, scale"]
REG_DATA0["Polynomial 0(N × K uint64_t)"]
REG_DATA1["Polynomial 1(N × K uint64_t)"]
```

### Seed Expansion Process

When loading a seeded ciphertext, SEAL detects the seed marker and expands the second polynomial:

```mermaid
sequenceDiagram
  participant Load
  participant Check
  participant Expand
  participant PRNG
  participant Sample

  Load->Check: Read metadata
  Check-->Load: Read data (half size)
  Load->Expand: Check data(1)[0]
  Expand->PRNG: Returns true if 0xFFFFFFFFFFFFFFFF
  Expand->Sample: Load UniformRandomGeneratorInfo
  Sample->Expand: Resize to full size
```

**Sources:** [native/src/seal/ciphertext.cpp L118-L151](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L118-L151)

 [native/src/seal/ciphertext.cpp L249-L382](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L249-L382)

 [native/src/seal/ciphertext.h L696-L699](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L696-L699)

### Detection Logic

The `has_seed_marker()` method determines if a ciphertext is seeded:

```
inline bool has_seed_marker() const noexcept
{
    return (data_.size() && (size_ == 2)) ? 
        (data(1)[0] == 0xFFFFFFFFFFFFFFFFULL) : false;
}
```

The marker is placed at the first coefficient of the second polynomial location. If present, the remaining data is interpreted as `UniformRandomGeneratorInfo`.

**Sources:** [native/src/seal/ciphertext.h L696-L699](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L696-L699)

---

## Object-Specific Serialization

### Ciphertext Serialization

Ciphertext serialization handles several complexities including seeded ciphertexts, metadata, and support for different schemes (BFV, BGV, CKKS).

#### Serialized Data Structure

```mermaid
flowchart TD

subgraph Ciphertext_save_members ["Ciphertext save_members()"]
end

PARMS_ID["parms_id_type(4 × uint64_t)"]
IS_NTT["is_ntt_form_(seal_byte)"]
SIZE["size_(uint64_t)"]
POLY_DEG["poly_modulus_degree_(uint64_t)"]
COEFF_SIZE["coeff_modulus_size_(uint64_t)"]
SCALE["scale_(double)"]
CORR["correction_factor_(uint64_t)"]
DATA["data_ or seed"]

    SCALE --> CORR
    CORR --> DATA
```

**Key Implementation Details:**

* **Size calculation** considers seeded vs. unseeded format
* **BGV ciphertexts** are converted to NTT form during loading
* **Version-specific** seed expansion for backward compatibility (3.4, 3.5, 3.6+, 4.x)

**Sources:** [native/src/seal/ciphertext.cpp L153-L247](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L153-L247)

 [native/src/seal/ciphertext.cpp L249-L382](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L249-L382)

### EncryptionParameters Serialization

Parameters are serialized with scheme-specific handling:

```
void save_members(ostream &stream) const
{
    stream.write(&scheme, sizeof(uint8_t));
    stream.write(&poly_modulus_degree64, sizeof(uint64_t));
    stream.write(&coeff_modulus_size64, sizeof(uint64_t));
    for (const auto &mod : coeff_modulus_)
        mod.save(stream, compr_mode_type::none);
    plain_modulus_.save(stream, compr_mode_type::none);
}
```

**Sources:** [native/src/seal/encryptionparams.cpp L15-L49](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.cpp#L15-L49)

### Key Serialization

#### SecretKey

Secret keys use a special memory pool with `clear_on_destruction` enabled for security:

```
SecretKey(const SecretKey &copy)
{
    // Use custom memory pool with clear_on_destruction
    sk_ = copy.sk_;
}
```

**Sources:** [native/src/seal/secretkey.h L47-L56](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L47-L56)

#### KSwitchKeys (Base for RelinKeys and GaloisKeys)

Key switching keys are serialized as 2D arrays:

```mermaid
flowchart TD

subgraph KSwitchKeys_Structure ["KSwitchKeys Structure"]
end

subgraph For_each_key_array ["For each key array"]
end

DIM2["keys_dim2(uint64_t)Number of PublicKeys"]
PARMS["parms_id_type"]
DIM1["keys_dim1(uint64_t)Number of key arrays"]
KEYS["PublicKey objects"]

    PARMS --> DIM1
    DIM1 --> DIM2
    DIM2 --> KEYS
```

**Sources:** [native/src/seal/kswitchkeys.cpp L42-L140](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.cpp#L42-L140)

---

## Version Compatibility

SEAL maintains backward compatibility with serialized data from version 3.4 onwards. The `IsCompatibleVersion()` function determines if a header can be loaded:

### Version Support Matrix

| SEAL Version | Compatible | Notes |
| --- | --- | --- |
| 4.x (current) | ✓ | Full support |
| 3.6+ | ✓ | Full support |
| 3.5 | ✓ | Different seed expansion algorithm |
| 3.4 | ✓ | Legacy header format, AES-128 not supported |
| < 3.4 | ✗ | Incompatible |

### Version-Specific Handling

```
static bool IsCompatibleVersion(const SEALHeader &header) noexcept
{
    // Exact same version
    if (header.version_major == SEAL_VERSION_MAJOR && 
        header.version_minor == SEAL_VERSION_MINOR)
        return true;

    // Different major versions not supported (except 3)
    if (header.version_major != SEAL_VERSION_MAJOR && 
        header.version_major != 3)
        return false;

    // Support Microsoft SEAL 3.4 and above
    if (header.version_major == 3 && header.version_minor >= 4)
        return true;

    return false;
}
```

**Sources:** [native/src/seal/serialization.h L144-L165](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L144-L165)

### Legacy Header Upgrade

SEAL 3.4 used a different header format. The loader attempts automatic upgrade:

```mermaid
flowchart TD

LOAD["LoadHeader()"]
READ["Read 16 bytes"]
VALID["IsValidHeader()"]
LEGACY["Interpret asSEALHeader_3_4"]
CONVERT["Convert tocurrent format"]
RETURN["Return header"]

    LOAD --> READ
    READ --> VALID
    VALID --> LEGACY
    VALID --> RETURN
    LEGACY --> CONVERT
    CONVERT --> VALID
```

**Sources:** [native/src/seal/serialization.cpp L137-L183](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp#L137-L183)

 [native/src/seal/serialization.h L348-L377](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L348-L377)

---

## Usage Example

The following example demonstrates typical serialization workflow:

```
// Setup
EncryptionParameters parms(scheme_type::bfv);
// ... configure parameters ...
SEALContext context(parms);
KeyGenerator keygen(context);
Encryptor encryptor(context, keygen.public_key());
Ciphertext encrypted;

// Encrypt some data
Plaintext plain("1x^2 + 2x^1 + 3");
encryptor.encrypt(plain, encrypted);

// Save to stream with Zstandard compression
std::ofstream out("ciphertext.seal", std::ios::binary);
encrypted.save(out, compr_mode_type::zstd);
out.close();

// Load from stream
std::ifstream in("ciphertext.seal", std::ios::binary);
Ciphertext loaded;
loaded.load(context, in);  // Validates against context
in.close();

// Alternative: Save to memory buffer
size_t save_size = encrypted.save_size(compr_mode_type::zstd);
std::vector<seal_byte> buffer(save_size);
encrypted.save(buffer.data(), buffer.size(), compr_mode_type::zstd);

// Load from memory buffer
loaded.load(context, buffer.data(), buffer.size());
```

**Sources:** [native/examples/7_serialization.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/7_serialization.cpp)

 (referenced in examples list)

---

## Performance Considerations

### Size Estimation

Use `save_size(compr_mode_type::none)` to get the exact uncompressed size. For compressed size, use `ComprSizeEstimate()`:

```
size_t Serialization::ComprSizeEstimate(size_t in_size, compr_mode_type compr_mode)
{
    switch (compr_mode) {
#ifdef SEAL_USE_ZSTD
        case compr_mode_type::zstd:
            return ztools::zstd_deflate_size_bound(in_size);
#endif
#ifdef SEAL_USE_ZLIB
        case compr_mode_type::zlib:
            return ztools::zlib_deflate_size_bound(in_size);
#endif
        case compr_mode_type::none:
            return in_size;
    }
}
```

**Compression Bounds:**

* **ZLIB**: `in_size + (in_size >> 12) + (in_size >> 14) + (in_size >> 25) + 17`
* **Zstandard**: `in_size + (in_size >> 8) + conditional_overhead`

**Sources:** [native/src/seal/serialization.cpp L85-L109](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp#L85-L109)

 [native/src/seal/util/ztools.h L62-L74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.h#L62-L74)

### Memory Allocation

The compression system uses custom allocators to integrate with SEAL's memory pool system:

* In-place compression minimizes allocations
* Temporary buffers use `SafeByteBuffer` with expansion factor 1.3
* Custom allocators wrap `MemoryPoolHandle` via `PointerStorage`

**Sources:** [native/src/seal/util/ztools.cpp L29-L61](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ztools.cpp#L29-L61)

 [native/src/seal/util/streambuf.h L16-L82](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/streambuf.h#L16-L82)

### Compression Performance

Typical performance characteristics:

| Mode | Compression Speed | Decompression Speed | Ratio | Recommended Use |
| --- | --- | --- | --- | --- |
| None | N/A | N/A | 1:1 | Local processing, no I/O bottleneck |
| ZLIB | Moderate | Fast | 2-3:1 | Broad compatibility |
| Zstandard | Fast | Very Fast | 2-4:1 | Modern applications, **preferred** |

**Sources:** Example usage suggests Zstandard is 20-30× faster than ZLIB based on comment in examples

---

## Thread Safety

### Read Safety

* Reading serialized data from SEAL objects is thread-safe if no other thread is mutating the object
* Multiple threads can call `save()` on the same object simultaneously

### Write Operations

* `load()` and `unsafe_load()` mutate the object and are **not thread-safe**
* Use external synchronization when loading from multiple threads

### Memory Pools

* Compression operations use thread-safe memory pool allocation
* Can specify `clear_buffers` parameter for security-sensitive applications

**Sources:** [native/src/seal/ciphertext.h L48-L51](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L48-L51)

 [native/src/seal/secretkey.h L22-L25](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L22-L25)

---

## Error Handling

### Exception Types

| Exception | Thrown When |
| --- | --- |
| `std::invalid_argument` | Invalid compression mode, null pointers, invalid buffer sizes |
| `std::logic_error` | Incompatible version, invalid header, decompression failure |
| `std::runtime_error` | I/O operations fail |

### Validation Levels

1. **`save()`**: Validates data before serialization
2. **`load()`**: Full validation against `SEALContext`
3. **`unsafe_load()`**: Minimal validation, **trusted sources only**

### Best Practices

* Always use `load()` for untrusted data
* Check `save_size()` before allocating buffers
* Verify `IsValidHeader()` before processing
* Handle I/O exceptions appropriately

**Sources:** [native/src/seal/serialization.cpp L224-L492](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp#L224-L492)

 [native/src/seal/ciphertext.h L489-L528](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L489-L528)